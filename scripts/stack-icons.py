#!/usr/bin/env python3
"""Builds profile/stack-extra.svg: tiles in the skillicons.dev style for tools it doesn't cover.

Logos come from simple-icons (CC0). Run: python3 scripts/stack-icons.py
"""
import re
import urllib.request

SIMPLE_ICONS = "https://raw.githubusercontent.com/simple-icons/simple-icons/develop/icons/{}.svg"
BG = "#242938"
PER_LINE = 11
# (slug or None, logo colour, text for tiles without a logo)
TILES = [
    ("claude", "#D97757", None),
    (None, "#D97757", ">_"),  # Claude Code
    (None, "#FFFFFF", "Codex"),
    (None, "#FFFFFF", "T3"),  # T3 Chat
    ("googlegemini", "#8E75B2", None),
    ("expo", "#FFFFFF", None),
    ("drizzle", "#C5F74F", None),
    ("reactquery", "#FF4154", None),
    ("zod", "#408AFF", None),
    ("eslint", "#8080F2", None),
    ("prettier", "#F7B93E", None),
    ("shadcnui", "#FFFFFF", None),
    ("lucide", "#F56565", None),
    ("framer", "#0099FF", None),
    ("betterauth", "#FFFFFF", None),
    ("turbopack", "#FF1E56", None),
    ("whatsapp", "#25D366", None),
]


def logo_path(slug):
    svg = urllib.request.urlopen(SIMPLE_ICONS.format(slug), timeout=30).read().decode()
    return re.search(r'<path d="([^"]+)"', svg).group(1)


def tile(x, y, slug, colour, text):
    rect = f'<rect width="256" height="256" rx="60" fill="{BG}"/>'
    if slug:
        body = f'<path transform="translate(53 53) scale(6.25)" fill="{colour}" d="{logo_path(slug)}"/>'
    else:
        size = 120 if len(text) <= 2 else 64
        body = (f'<text x="128" y="128" dy="0.35em" text-anchor="middle" fill="{colour}" '
                f'font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" '
                f'font-weight="700" font-size="{size}">{text.replace(">", "&gt;")}</text>')
    return f'<g transform="translate({x} {y})">{rect}{body}</g>'


rows = (len(TILES) + PER_LINE - 1) // PER_LINE
cols = min(len(TILES), PER_LINE)
vw, vh = cols * 300 - 44, rows * 300 - 44
tiles = [tile((i % PER_LINE) * 300, (i // PER_LINE) * 300, *t) for i, t in enumerate(TILES)]
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{vw * 48 / 256}" height="{vh * 48 / 256}" '
       f'viewBox="0 0 {vw} {vh}" fill="none">' + "".join(tiles) + "</svg>\n")
with open("profile/stack-extra.svg", "w") as f:
    f.write(svg)
print(f"wrote profile/stack-extra.svg: {len(TILES)} tiles")
