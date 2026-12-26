#!/usr/bin/env python3
"""Builds the README cards in profile/cards/: full-width cards for VENTURES and a two-column
grid for open source PROJECTS, plus the README blocks that show them.

To add one, add a line to VENTURES or PROJECTS and run: python3 scripts/oss-cards.py
The blocks between the ventures:start/ventures:end and projects:start/projects:end markers
are rewritten.
"""
import base64
import glob
import hashlib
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

# (name, role or None, description, url): full-width cards under "Ventures", in this order.
# A logo in profile/logos/<slug>.png, if present, is drawn beside the name on a white tile.
VENTURES = [
    ("MetaEmpires", None,
     "AI products and business systems: automation, sales and order management, websites and apps",
     "https://www.metaempires.com"),
    ("Hala AI", None,
     "AI agents that answer business calls, WhatsApp, Instagram and web chats in Arabic, English and French",
     "https://www.tryhala.ai"),
    ("VentureIndex", None,
     "The index of internet businesses: verified revenue, growth, rankings and benchmarks",
     "https://venture-index-woad.vercel.app"),
]

W, H = 520, 88
WIDE = 1060
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def save(name, svg):
    """Writes the card under a content-hashed name, so GitHub's image cache never shows a stale one."""
    path = f"profile/cards/{slug(name)}-{hashlib.sha1(svg.encode()).hexdigest()[:8]}.svg"
    with open(path, "w") as f:
        f.write(svg)
    written.add(path)
    return path


def logo(name, x, y, size):
    """The brand's PNG logo from profile/logos/<slug>.png on a white rounded tile, or ""."""
    path = f"profile/logos/{slug(name)}.png"
    if not os.path.exists(path):
        return ""
    data = base64.b64encode(open(path, "rb").read()).decode()
    pad, inner = 4, size - 8
    clip = f"clip-{slug(name)}"
    return (f'<g class="title"><rect x="{x}" y="{y}" width="{size}" height="{size}" rx="10" fill="#ffffff"/>'
            f'<clipPath id="{clip}"><rect x="{x + pad}" y="{y + pad}" width="{inner}" height="{inner}" rx="7"/></clipPath>'
            f'<image x="{x + pad}" y="{y + pad}" width="{inner}" height="{inner}" clip-path="url(#{clip})" '
            f'href="data:image/png;base64,{data}"/></g>')


def card(name, desc, w=W, role=None):
    limit = 66 if w == W else 140
    assert len(desc) <= limit, f"{name}: description is longer than {limit} characters"
    tag = ""
    if role:
        tw = 14 + 7.4 * len(role)
        tag = (f'<rect class="role" x="{w - 22 - tw:.1f}" y="22" width="{tw:.1f}" height="24" rx="12" '
               f'fill="#1f6feb" fill-opacity="0.15" stroke="#1f6feb" stroke-opacity="0.5"/>'
               f'<text class="role" x="{w - 22 - tw / 2:.1f}" y="38.5" text-anchor="middle" fill="#79c0ff">{escape(role)}</text>')
    mark = logo(name, 22, (H - 44) / 2, 44)
    tx = 80 if mark else 22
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
{mark}
<text class="title" x="{tx}" y="40" fill="#e6edf3">{escape(name)}</text>
<text class="desc" x="{tx}" y="63" fill="#8b949e">{escape(desc)}</text>{tag}
</svg>
"""


os.makedirs("profile/cards", exist_ok=True)
written = set()
links = []
for name, desc, url in PROJECTS:
    path = save(name, card(name, desc))
    alt = escape(f"{name}: {desc}", quote=True)
    links.append(f'  <a href="{url}"><img src="./{path}" width="49%" alt="{alt}" /></a>')

wide = []
for name, role, desc, url in VENTURES:
    path = save(name, card(name, desc, WIDE, role))
    alt = escape(f"{name} ({role}): {desc}" if role else f"{name}: {desc}", quote=True)
    wide.append(f'  <a href="{url}"><img src="./{path}" width="98.5%" alt="{alt}" /></a>')
blocks = {
    "ventures": "<p>\n" + "\n".join(wide) + "\n</p>",
    "projects": "<p>\n" + "\n".join(links) + "\n</p>",
}
readme = open("README.md").read()
for marker, block in blocks.items():
    pattern = f"<!-- {marker}:start -->.*?<!-- {marker}:end -->"
    replacement = f"<!-- {marker}:start -->\n{block}\n<!-- {marker}:end -->"
    readme, n = re.subn(pattern, lambda _: replacement, readme, flags=re.S)
    assert n == 1, f"README.md needs the {marker}:start / {marker}:end markers"
open("README.md", "w").write(readme)
for old in set(glob.glob("profile/cards/*.svg")) - written:
    os.remove(old)
print(f"wrote {len(VENTURES) + len(PROJECTS)} cards and the README blocks")
