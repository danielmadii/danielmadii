#!/usr/bin/env python3
"""Builds profile/stack.svg: the whole stack as one grid of skillicons.dev-style tiles.

Tiles come from skillicons.dev where it has the icon, otherwise from a simple-icons (CC0) logo
on the same dark tile, or a text tile. Run: python3 scripts/stack-icons.py
"""
import re
import urllib.request

SKILLICONS = "https://skillicons.dev/icons?i={}"
SIMPLE_ICONS = "https://raw.githubusercontent.com/simple-icons/simple-icons/develop/icons/{}.svg"
BG = "#242938"
PER_LINE = 17

# ("skill", id) | ("simple", slug, colour) | ("text", text, colour)
TILES = [
    ("skill", "ts"), ("skill", "js"), ("skill", "html"), ("skill", "css"), ("skill", "nodejs"),
    ("skill", "react"), ("skill", "nextjs"), ("skill", "tailwind"), ("skill", "python"),
    ("skill", "php"), ("skill", "wordpress"), ("skill", "mysql"), ("skill", "postgres"),
    ("skill", "supabase"), ("skill", "redis"), ("skill", "mongodb"), ("skill", "prisma"),
    ("skill", "docker"), ("skill", "kubernetes"), ("skill", "aws"), ("skill", "gcp"),
    ("skill", "vercel"), ("skill", "cloudflare"), ("skill", "nginx"), ("skill", "githubactions"),
    ("skill", "vitest"), ("skill", "npm"), ("skill", "linux"), ("skill", "bash"), ("skill", "git"),
    ("skill", "github"), ("skill", "vscode"), ("skill", "figma"),
    ("simple", "claude", "#D97757"),
    ("text", ">_", "#D97757"),  # Claude Code
    ("text", "Codex", "#FFFFFF"),
    ("text", "T3", "#FFFFFF"),  # T3 Chat
    ("simple", "googlegemini", "#8E75B2"),
    ("simple", "expo", "#FFFFFF"),
    ("simple", "drizzle", "#C5F74F"),
    ("simple", "reactquery", "#FF4154"),
    ("simple", "zod", "#408AFF"),
    ("simple", "eslint", "#8080F2"),
    ("simple", "prettier", "#F7B93E"),
    ("simple", "postcss", "#DD3A0A"),
    ("simple", "shadcnui", "#FFFFFF"),
    ("simple", "lucide", "#F56565"),
    ("simple", "framer", "#0099FF"),
    ("simple", "betterauth", "#FFFFFF"),
    ("simple", "turbopack", "#FF1E56"),
    ("simple", "whatsapp", "#25D366"),
]


def fetch(url):
    # skillicons.dev refuses urllib's default user agent.
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (stack-icons.py)"})
    return urllib.request.urlopen(request, timeout=30).read().decode()


def body(kind, value, colour=None):
    if kind == "skill":
        svg = fetch(SKILLICONS.format(value))
        inner = svg[svg.index(">") + 1 : svg.rindex("</svg>")]
        return inner.strip()
    rect = f'<rect width="256" height="256" rx="60" fill="{BG}"/>'
    if kind == "simple":
        d = re.search(r'<path d="([^"]+)"', fetch(SIMPLE_ICONS.format(value))).group(1)
        return f'{rect}<path transform="translate(53 53) scale(6.25)" fill="{colour}" d="{d}"/>'
    size = 120 if len(value) <= 2 else 64
    return (f'{rect}<text x="128" y="128" dy="0.35em" text-anchor="middle" fill="{colour}" '
            f'font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" '
            f'font-weight="700" font-size="{size}">{value.replace(">", "&gt;")}</text>')


rows = (len(TILES) + PER_LINE - 1) // PER_LINE
cols = min(len(TILES), PER_LINE)
vw, vh = cols * 300 - 44, rows * 300 - 44
groups = [
    f'<g transform="translate({(i % PER_LINE) * 300} {(i // PER_LINE) * 300})">{body(*t)}</g>'
    for i, t in enumerate(TILES)
]
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
       f'width="{vw * 48 / 256}" height="{vh * 48 / 256}" viewBox="0 0 {vw} {vh}" fill="none">'
       + "".join(groups) + "</svg>\n")
with open("profile/stack.svg", "w") as f:
    f.write(svg)
print(f"wrote profile/stack.svg: {len(TILES)} tiles, {rows} rows of {cols}")
