#!/usr/bin/env python3
"""Builds the README cards in profile/cards/: one for what I'm working on (NOW) and one per
open source project (PROJECTS), plus the README blocks that show them.

To add a project, add a line to PROJECTS and run: python3 scripts/oss-cards.py
The blocks between the now:start/now:end and projects:start/projects:end markers are rewritten.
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

# (name, role, description, url): shown full width under "Currently".
NOW = ("Hala AI", "Founder",
       "AI agents that answer business calls, WhatsApp, Instagram and web chats in Arabic, English and French",
       "https://www.tryhala.ai")

W, H = 520, 88
WIDE = 1060
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def card(name, desc, w=W, role=None):
    limit = 66 if w == W else 140
    assert len(desc) <= limit, f"{name}: description is longer than {limit} characters"
    tag = ""
    if role:
        tw = 14 + 7.4 * len(role)
        tag = (f'<rect class="role" x="{w - 22 - tw:.1f}" y="22" width="{tw:.1f}" height="24" rx="12" '
               f'fill="#1f6feb" fill-opacity="0.15" stroke="#1f6feb" stroke-opacity="0.5"/>'
               f'<text class="role" x="{w - 22 - tw / 2:.1f}" y="38.5" text-anchor="middle" fill="#79c0ff">{escape(role)}</text>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{H}" viewBox="0 0 {w} {H}">
<style>
text{{font-family:{SANS}}}
.title{{font-size:19px;font-weight:600;animation:in .6s ease-out both}}
.desc{{font-size:13px;animation:in .6s ease-out .15s both}}
.role{{font-size:12px;font-weight:600;animation:in .6s ease-out both}}
@keyframes in{{from{{opacity:0;transform:translateY(6px)}}to{{opacity:1;transform:none}}}}
@media (prefers-reduced-motion:reduce){{text,rect{{animation:none}}}}
</style>
<rect x="0.5" y="0.5" width="{w - 1}" height="{H - 1}" rx="12" fill="#0d1117" stroke="#30363d"/>
<text class="title" x="22" y="40" fill="#e6edf3">{escape(name)}</text>
<text class="desc" x="22" y="63" fill="#8b949e">{escape(desc)}</text>{tag}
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

name, role, desc, url = NOW
path = f"profile/cards/{slug(name)}.svg"
with open(path, "w") as f:
    f.write(card(name, desc, WIDE, role))
alt = escape(f"{name} ({role}): {desc}", quote=True)
blocks = {
    "now": f'<p>\n  <a href="{url}"><img src="./{path}" width="98.5%" alt="{alt}" /></a>\n</p>',
    "projects": "<p>\n" + "\n".join(links) + "\n</p>",
}
readme = open("README.md").read()
for marker, block in blocks.items():
    pattern = f"<!-- {marker}:start -->.*?<!-- {marker}:end -->"
    replacement = f"<!-- {marker}:start -->\n{block}\n<!-- {marker}:end -->"
    readme, n = re.subn(pattern, lambda _: replacement, readme, flags=re.S)
    assert n == 1, f"README.md needs the {marker}:start / {marker}:end markers"
open("README.md", "w").write(readme)
print(f"wrote {len(PROJECTS) + 1} cards and the README blocks")
