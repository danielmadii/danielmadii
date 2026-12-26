#!/usr/bin/env python3
"""Builds a card per open source project in profile/cards/ and the README grid that shows them.

To add a project, add a line to PROJECTS and run: python3 scripts/oss-cards.py
The grid in README.md between the projects:start and projects:end markers is rewritten.
"""
import os
import re
from html import escape

# (name, description, url). Descriptions are one line, up to 66 characters.
PROJECTS = [
    ("AgentSecBench", "Security benchmark for LLM agents, in English and Arabic",
     "https://github.com/danielmadii/AgentSecBench"),
    ("tailwind-rtl-lint", "Finds and fixes RTL layout bugs in Tailwind, CSS and locales",
     "https://github.com/danielmadii/tailwind-rtl-lint"),
]

W, H = 520, 88
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def card(name, desc):
    assert len(desc) <= 66, f"{name}: description is longer than 66 characters"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<style>
text{{font-family:{SANS}}}
.title{{font-size:19px;font-weight:600;animation:in .6s ease-out both}}
.desc{{font-size:13px;animation:in .6s ease-out .15s both}}
@keyframes in{{from{{opacity:0;transform:translateY(6px)}}to{{opacity:1;transform:none}}}}
@media (prefers-reduced-motion:reduce){{text{{animation:none}}}}
</style>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="12" fill="#0d1117" stroke="#30363d"/>
<text class="title" x="22" y="40" fill="#e6edf3">{escape(name)}</text>
<text class="desc" x="22" y="63" fill="#8b949e">{escape(desc)}</text>
</svg>
"""


os.makedirs("profile/cards", exist_ok=True)
links = []
for name, desc, url in PROJECTS:
    path = f"profile/cards/{slug(name)}.svg"
    with open(path, "w") as f:
        f.write(card(name, desc))
    alt = escape(f"{name}: {desc}", quote=True)
    links.append(f'  <a href="{url}"><img src="./{path}" width="49%" alt="{alt}" /></a>')

grid = "<!-- projects:start -->\n<p>\n" + "\n".join(links) + "\n</p>\n<!-- projects:end -->"
readme = open("README.md").read()
readme, n = re.subn(r"<!-- projects:start -->.*?<!-- projects:end -->", lambda _: grid, readme, flags=re.S)
assert n == 1, "README.md needs the projects:start / projects:end markers"
open("README.md", "w").write(readme)
print(f"wrote {len(PROJECTS)} cards and the README grid")
