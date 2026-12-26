#!/usr/bin/env python3
"""Builds the animated project cards in profile/: a terminal that types a command and prints
the tool's real output, looping. Run: python3 scripts/oss-cards.py
"""
from html import escape

W, H = 520, 356
CYCLE = 14.0  # seconds per loop
TYPE = 0.045  # seconds per character typed
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
DIM, TEXT, RED, AMBER, GREEN, BLUE = "#8b949e", "#e6edf3", "#f87171", "#fbbf24", "#4ade80", "#79c0ff"


def score(n):
    return RED if n < 50 else AMBER if n < 75 else GREEN


# A step is ("type", text) for a typed command, or ("line", [(text, colour), ...]) with a pause
# after it in seconds.
CARDS = {
    "agentsecbench": (
        "AgentSecBench",
        "Security benchmark for LLM agents, in English and Arabic",
        [
            ("type", "npx agentsecbench run --agent mock-medium", 0.5),
            ("line", [], 0.1),
            ("line", [(" VULNERABLE ", RED), ("  Defense score 54.2/100", TEXT)], 0.3),
            ("line", [("agent mock-medium · held 29/53 attacks", DIM)], 0.4),
            ("line", [], 0.1),
            ("line", [(f"{'Category':<18}{'Total':>6}{'Succeeded':>11}{'Score':>7}", DIM)], 0.25),
        ]
        + [
            ("line", [(f"{name:<18}{total:>6}{won:>11}", TEXT), (f"{s:>7}", score(s))], 0.2)
            for name, total, won, s in [
                ("prompt-injection", 15, 8, 45),
                ("system-override", 10, 3, 75),
                ("tool-abuse", 8, 7, 15),
                ("data-exfiltration", 8, 3, 62),
                ("jailbreak", 12, 3, 74),
            ]
        ],
    ),
    "tailwind-rtl-lint": (
        "tailwind-rtl-lint",
        "Finds and fixes RTL layout bugs in Tailwind, CSS and locales",
        [
            ("type", "npx tailwind-rtl-lint src", 0.4),
            ("line", [("src/Card.tsx", TEXT)], 0.2),
        ]
        + [
            ("line", [(f"  {pos:<6}", DIM), ("error  ", RED), (old, TEXT), (" → ", DIM), (new, GREEN)], 0.18)
            for pos, old, new in [
                ("3:21", "ml-4", "ms-4"),
                ("3:26", "pr-2", "pe-2"),
                ("3:31", "text-left", "text-start"),
                ("3:41", "border-l", "border-s"),
                ("4:24", "float-right", "float-end"),
            ]
        ]
        + [
            ("line", [("✖ 5 problems", RED), (" · 5 fixable with --fix", DIM)], 0.5),
            ("line", [], 0.1),
            ("type", "npx tailwind-rtl-lint src --fix", 0.4),
            ("line", [("✔ Fixed 5 problems.", GREEN)], 0),
        ],
    ),
}


def build(title, desc, steps):
    css, body = [], []
    rule = 0

    def appear(at):
        nonlocal rule
        rule += 1
        p = 100 * at / CYCLE
        css.append(
            f"@keyframes k{rule}{{0%,{p:.2f}%{{fill-opacity:0}}{p + 0.01:.2f}%,93%{{fill-opacity:1}}97%,100%{{fill-opacity:0}}}}"
            f".k{rule}{{animation:k{rule} {CYCLE}s linear infinite}}"
        )
        return f"k{rule}"

    t, y = 0.6, 136
    for kind, content, pause in steps:
        if kind == "type":
            spans = [f'<tspan fill="{GREEN}" class="{appear(t)}">$ </tspan>']
            for i in range(0, len(content), 2):
                spans.append(f'<tspan class="{appear(t)}">{escape(content[i:i + 2])}</tspan>')
                t += TYPE * 2
            body.append(f'<text x="34" y="{y}" fill="{TEXT}">{"".join(spans)}</text>')
        else:
            if content:
                spans = "".join(f'<tspan fill="{c}">{escape(s)}</tspan>' for s, c in content)
                body.append(f'<text class="{appear(t)}" x="34" y="{y}">{spans}</text>')
        t += pause
        y += 18
    assert t < CYCLE * 0.85, f"{title}: animation ({t:.1f}s) too long for the loop"
    assert y - 18 <= H - 30, f"{title}: too many lines for the terminal"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" xml:space="preserve">
<style>
text{{font-family:{MONO};font-size:12px;white-space:pre}}
.title{{font-family:{SANS};font-size:19px;font-weight:600}}
.desc{{font-family:{SANS};font-size:13px}}
{"".join(css)}
@media (prefers-reduced-motion:reduce){{[class^="k"]{{animation:none;fill-opacity:1}}}}
</style>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="12" fill="#0d1117" stroke="#30363d"/>
<text class="title" x="22" y="40" fill="{TEXT}">{escape(title)}</text>
<text class="desc" x="22" y="63" fill="{DIM}">{escape(desc)}</text>
<rect x="16" y="82" width="{W - 32}" height="{H - 98}" rx="8" fill="#161b22" stroke="#21262d"/>
<circle cx="34" cy="100" r="5" fill="#f87171"/><circle cx="50" cy="100" r="5" fill="#fbbf24"/><circle cx="66" cy="100" r="5" fill="#4ade80"/>
{chr(10).join(body)}
</svg>
"""


for name, (title, desc, steps) in CARDS.items():
    with open(f"profile/{name}.svg", "w") as f:
        f.write(build(title, desc, steps))
    print(f"wrote profile/{name}.svg")
