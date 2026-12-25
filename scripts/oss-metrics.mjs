#!/usr/bin/env node
// Measures open source reach the way maintainer programs usually do: merged PRs to other
// people's repos, external contributors, npm downloads and dependents, and Scorecard.
//
//   node scripts/oss-metrics.mjs [github-user] [npm-maintainer]
//
// Needs a GitHub token in GITHUB_TOKEN, or a logged-in `gh` CLI.

import { execFileSync } from "node:child_process";
import { appendFileSync } from "node:fs";

const user = process.argv[2] ?? "danielmadii";
const npmUser = process.argv[3] ?? "metaempires";
// Orgs whose repos count as your own (you admin them), so PRs there aren't "external".
const ownOrgs = (process.env.OWN_ORGS ?? "metaempires").split(",").filter(Boolean);

const token = process.env.GITHUB_TOKEN || execFileSync("gh", ["auth", "token"], { encoding: "utf8" }).trim();
const since = new Date(Date.now() - 365 * 864e5).toISOString().slice(0, 10);

async function gh(path, params = {}) {
  const url = new URL(path, "https://api.github.com");
  for (const [k, v] of Object.entries(params)) url.searchParams.set(k, String(v));
  const res = await fetch(url, { headers: { authorization: `Bearer ${token}`, accept: "application/vnd.github+json" } });
  if (!res.ok) throw new Error(`GitHub ${res.status} for ${url.pathname}: ${await res.text()}`);
  return res.json();
}

async function json(url) {
  const res = await fetch(url);
  return res.ok ? res.json() : null;
}

async function searchAll(q) {
  const items = [];
  for (let page = 1; page <= 10; page++) {
    const r = await gh("/search/issues", { q, per_page: 100, page });
    items.push(...r.items);
    if (items.length >= r.total_count || r.items.length < 100) return { total: r.total_count, items };
  }
  return { total: items.length, items };
}

/** GitHub's "Used by" counts; there is no API for them, so they're read from the dependents page. */
async function githubDependents(repo) {
  const res = await fetch(`https://github.com/${repo}/network/dependents`);
  if (!res.ok) return { repos: null, packages: null };
  const html = (await res.text()).replace(/\s+/g, " ");
  const num = (label) => {
    const m = html.match(new RegExp(`([\\d,]+) ${label}`));
    return m ? Number(m[1].replaceAll(",", "")) : 0;
  };
  return { repos: num("Repositories"), packages: num("Packages") };
}

const exclusions = [`-user:${user}`, ...ownOrgs.map((o) => `-org:${o}`)].join(" ");
const external = await searchAll(`author:${user} is:pr is:merged merged:>=${since} ${exclusions}`);
const externalRepos = new Map();
for (const pr of external.items) {
  const repo = pr.repository_url.split("/repos/")[1];
  externalRepos.set(repo, (externalRepos.get(repo) ?? 0) + 1);
}

const repos = (await gh(`/users/${user}/repos`, { per_page: 100, type: "owner" })).filter((r) => !r.fork && !r.archived && !r.private);
const repoRows = [];
for (const r of repos) {
  const prs = await searchAll(`repo:${r.full_name} is:pr is:merged merged:>=${since} -author:${user}`);
  const people = new Set(prs.items.filter((p) => p.user.type !== "Bot" && !p.user.login.endsWith("[bot]")).map((p) => p.user.login));
  const deps = await githubDependents(r.full_name);
  const scorecard = await json(`https://api.scorecard.dev/projects/github.com/${r.full_name}`);
  repoRows.push({ name: r.full_name, stars: r.stargazers_count, contributors: people.size, ...deps, scorecard: scorecard?.score ?? null });
}
repoRows.sort((a, b) => b.contributors - a.contributors || b.stars - a.stars);

const search = await json(`https://registry.npmjs.org/-/v1/search?text=maintainer:${npmUser}&size=250`);
const pkgRows = [];
for (const { package: p } of search?.objects ?? []) {
  const dl = await json(`https://api.npmjs.org/downloads/point/last-month/${p.name}`);
  const dd = await json(`https://api.deps.dev/v3alpha/systems/npm/packages/${encodeURIComponent(p.name)}/versions/${p.version}:dependents`);
  pkgRows.push({ name: p.name, version: p.version, downloads: dl?.downloads ?? 0, dependents: dd?.dependentCount ?? 0 });
}
pkgRows.sort((a, b) => b.downloads - a.downloads);

const totalDownloads = pkgRows.reduce((s, p) => s + p.downloads, 0);
const maxRepoDependents = Math.max(0, ...repoRows.map((r) => r.repos ?? 0));
const maxPkgDependents = Math.max(0, ...repoRows.map((r) => r.packages ?? 0), ...pkgRows.map((p) => p.dependents));
const maxContributors = Math.max(0, ...repoRows.map((r) => r.contributors));
const check = (ok) => (ok ? "✅" : "⬜");
const pct = (n, of) => `${Math.min(100, Math.round((n / of) * 100))}%`;

const lines = [
  `# Open source metrics for @${user}`,
  "",
  `Window: merged since ${since}. Generated ${new Date().toISOString().slice(0, 10)}.`,
  "",
  "| Criterion | Target | Now | Progress |",
  "|---|---|---|---|",
  `| ${check(external.total >= 100)} Merged PRs to repos you don't own (12 months) | 100 | ${external.total} | ${pct(external.total, 100)} |`,
  `| ${check(maxContributors >= 20)} External contributors to one repo (12 months) | 20 | ${maxContributors} | ${pct(maxContributors, 20)} |`,
  `| ${check(maxRepoDependents >= 500)} Dependent repos | 500 | ${maxRepoDependents} | ${pct(maxRepoDependents, 500)} |`,
  `| ${check(maxPkgDependents >= 100)} Dependent packages | 100 | ${maxPkgDependents} | ${pct(maxPkgDependents, 100)} |`,
  `| ${check(totalDownloads >= 200_000)} Monthly downloads (npm) | 200,000 | ${totalDownloads.toLocaleString("en")} | ${pct(totalDownloads, 200_000)} |`,
  "",
  "## External merged PRs by repo",
  "",
  ...(externalRepos.size ? [...externalRepos].sort((a, b) => b[1] - a[1]).map(([r, n]) => `- ${r}: ${n}`) : ["None yet."]),
  "",
  "## Your repos",
  "",
  "| Repo | Stars | External contributors | Used by (repos / packages) | Scorecard |",
  "|---|---:|---:|---|---:|",
  ...repoRows.map((r) => `| ${r.name} | ${r.stars} | ${r.contributors} | ${r.repos ?? "?"} / ${r.packages ?? "?"} | ${r.scorecard ?? "–"} |`),
  "",
  "## npm packages",
  "",
  "| Package | Version | Downloads (last month) | Dependents (deps.dev) |",
  "|---|---|---:|---:|",
  ...pkgRows.map((p) => `| ${p.name} | ${p.version} | ${p.downloads.toLocaleString("en")} | ${p.dependents} |`),
  "",
  "OpenSSF criticality scores have no public API; run [criticality_score](https://github.com/ossf/criticality_score) to check a repo.",
];

const out = lines.join("\n");
console.log(out);
if (process.env.GITHUB_STEP_SUMMARY) appendFileSync(process.env.GITHUB_STEP_SUMMARY, out + "\n");
