"""Generate the SVG sheets for the profile README (blueprint style).

Everything is drawn at the width GitHub actually shows a profile README (about
840 px), so text renders near its real size. Each asset has a light and a dark
variant; the README picks one with <picture>.

Run:  python scripts/build_assets.py
"""
from __future__ import annotations

import shutil
import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets"
W = 840  # full-width sheets

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,monospace"

THEMES = {
    "light": dict(bg="#ffffff", grid="#edf1fb", panel="#f5f8ff", line="#d3dcf0", ink="#0b1220",
                  muted="#4f5b73", acc="#1f4fff", acc2="#e8eeff", on="#ffffff", ok="#0f7a55", okbg="#ddf4ea"),
    "dark": dict(bg="#0d1117", grid="#141d30", panel="#111a2c", line="#283657", ink="#e8edf7",
                 muted="#9aa6bd", acc="#7b98ff", acc2="#17234a", on="#0d1117", ok="#3ecf8e", okbg="#0f2a20"),
}


# ------------------------------------------------------------------ primitives
def svg(w, h, body, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{escape(label)}"><title>{escape(label)}</title>{body}</svg>\n')


def tx(x, y, s, size, fill, weight=400, font=SANS, anchor="start", ls=0):
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}" letter-spacing="{ls}">{escape(s)}</text>')


def ln(x1, y1, x2, y2, c, w=1, dash=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}"{d}/>'


def frame(t, w, h, grid=False, pid="g"):
    """One clean border with corner ticks: the only 'drawing' ornament we keep."""
    b = [f'<rect width="{w}" height="{h}" rx="12" fill="{t["bg"]}"/>']
    if grid:
        b.append(f'<defs><pattern id="{pid}" width="24" height="24" patternUnits="userSpaceOnUse">'
                 f'<path d="M24 0H0V24" fill="none" stroke="{t["grid"]}"/></pattern></defs>'
                 f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="12" fill="url(#{pid})"/>')
    b.append(f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="12" fill="none" stroke="{t["line"]}"/>')
    k = 14
    for x, y, dx, dy in ((10, 10, 1, 1), (w - 10, 10, -1, 1), (10, h - 10, 1, -1), (w - 10, h - 10, -1, -1)):
        b.append(f'<path d="M{x} {y + dy*k}V{y}H{x + dx*k}" fill="none" stroke="{t["acc"]}" stroke-width="2"/>')
    return b


def pulse(cx, cy, r, c, dur="2.2s"):
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{c}"><animate attributeName="r" values="{r};{r*2.4};{r}" '
            f'dur="{dur}" repeatCount="indefinite"/><animate attributeName="opacity" values=".5;0;.5" dur="{dur}" '
            f'repeatCount="indefinite"/></circle><circle cx="{cx}" cy="{cy}" r="{r}" fill="{c}"/>')


def packets(pid, c, n=1, dur=2.6, r=3.5, delay=0.0):
    out = []
    for k in range(n):
        b = delay + k * dur / n
        out.append(f'<circle r="{r}" fill="{c}" opacity="0"><animateMotion dur="{dur}s" begin="{b:.2f}s" '
                   f'repeatCount="indefinite"><mpath href="#{pid}"/></animateMotion><animate attributeName="opacity" '
                   f'values="0;1;1;0" keyTimes="0;.1;.85;1" dur="{dur}s" begin="{b:.2f}s" repeatCount="indefinite"/></circle>')
    return out


# ------------------------------------------------------------------ hero
LAYERS = ["Data platform", "Retrieval", "Agents", "Guardrails"]


def hero(t):
    w, h = W, 330
    b = frame(t, w, h, grid=True, pid="hg")
    b.append(tx(40, 56, "AI / DATA SOLUTIONS ARCHITECT · MUNICH", 13, t["acc"], 700, MONO, ls=1.6))
    b.append(tx(38, 112, "Parth Goswami", 50, t["ink"], 750, ls=-1.6))
    b.append(tx(40, 150, "I make enterprise AI trustworthy", 20, t["muted"]))
    b.append(tx(40, 176, "by architecting the data underneath it.", 20, t["muted"]))
    rows = [("NOW", "Infineon · Data & AI Architecture"), ("PREV", "Motorola Solutions · AI Software Engineer"),
            ("EDU", "M.Eng. Automotive Software Engineering")]
    for i, (k, v) in enumerate(rows):
        y = 226 + i * 30
        b.append(tx(40, y, k, 12.5, t["acc"], 700, MONO, ls=1))
        b.append(tx(96, y, v, 16, t["ink"]))
    b.append(pulse(372, 221, 4, t["ok"]))

    # isometric layer stack
    cx, hw, hh, th, gap = 588, 108, 44, 12, 46
    ys = [250 - i * gap for i in range(4)]
    b.append(f'<path id="shaft" d="M{cx} {ys[0]+hh+18} L{cx} {ys[3]-hh-14}" fill="none"/>')
    b.append(ln(cx, ys[0] + hh + 18, cx, ys[3] - hh - 14, t["acc"], 1.2, "3 5"))
    for i, y in enumerate(ys):
        hot = i == 3
        b.append(f'<path d="M{cx-hw} {y}L{cx} {y+hh}L{cx+hw} {y}V{y+th}L{cx} {y+hh+th}L{cx-hw} {y+th}Z" '
                 f'fill="{t["acc2"]}" stroke="{t["acc"]}"/>')
        b.append(f'<path d="M{cx-hw} {y}L{cx} {y-hh}L{cx+hw} {y}L{cx} {y+hh}Z" fill="{t["acc2"] if hot else t["panel"]}" '
                 f'stroke="{t["acc"]}" stroke-width="{1.8 if hot else 1.1}"/>')
        b.append(tx(cx + hw + 14, y + 5, LAYERS[i], 14.5, t["ink"] if hot else t["muted"], 700 if hot else 500))
    b += packets("shaft", t["acc"], n=3, dur=3.3, r=4)
    return svg(w, h, "".join(b), "Parth Goswami, AI / Data Solutions Architect in Munich. I make enterprise AI "
               "trustworthy by architecting the data underneath it. Now at Infineon; previously AI Software "
               "Engineer at Motorola Solutions; M.Eng. student.")


# ------------------------------------------------------------------ contact buttons
BUTTONS = [("portfolio", "Portfolio"), ("linkedin", "LinkedIn"), ("email", "Email")]


def button(t, label):
    w, h = 270, 50
    b = [f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="10" fill="{t["acc"]}"/>',
         tx(22, 32, label, 17, t["on"], 650),
         tx(w - 22, 32, "↗", 18, t["on"], 700, anchor="end")]
    return svg(w, h, "".join(b), label)


# ------------------------------------------------------------------ stats
STATS = [("115", "internal apps wired", "into AI via MCP"), ("30%", "less debugging time", "at Motorola Solutions"),
         ("2 × 2nd", "hackathon places", "SIXT 2026 · Motorola 2023"), ("6+ yrs", "building software", "since 2020")]


def stats(t):
    w, h = W, 124
    b = frame(t, w, h)
    cw = (w - 40) / len(STATS)
    for i, (n, a, c) in enumerate(STATS):
        x = 20 + i * cw + 20
        if i:
            b.append(ln(20 + i * cw, 28, 20 + i * cw, h - 28, t["line"]))
        b.append(tx(x, 56, n, 32, t["acc"], 750, ls=-1))
        b.append(tx(x, 82, a, 14.5, t["ink"], 600))
        b.append(tx(x, 101, c, 13, t["muted"]))
    return svg(w, h, "".join(b), "In numbers: " + "; ".join(f"{n} {a} {c}" for n, a, c in STATS))


# ------------------------------------------------------------------ system
def system(t):
    w, h = W, 324
    b = frame(t, w, h, grid=True, pid="sg")
    b.append(tx(30, 44, "HOW THE PERFLAB REPOS FIT TOGETHER", 13, t["acc"], 700, MONO, ls=1.4))
    comps = [("framescope", "frametime regressions"), ("loglens-mcp", "log analysis tools"),
             ("issue-memory", "known-issue RAG")]
    ys = [74, 146, 218]
    for i, y in enumerate(ys):
        b.append(f'<rect x="30" y="{y}" width="210" height="54" rx="8" fill="{t["bg"]}" stroke="{t["acc"]}" stroke-width="1.4"/>')
        b.append(tx(46, y + 24, comps[i][0], 15.5, t["ink"], 700, MONO))
        b.append(tx(46, y + 43, comps[i][1], 13.5, t["muted"]))
        pid = f"p{i}"
        b.append(f'<path id="{pid}" d="M240 {y+27} H280 V173 H320" fill="none" stroke="{t["acc"]}" stroke-width="1.4"/>')
        b += packets(pid, t["acc"], dur=2.4, delay=i * .5)
    b.append(f'<rect x="320" y="124" width="200" height="98" rx="8" fill="{t["acc"]}"/>')
    b.append(tx(340, 156, "triage-agent", 17, t["on"], 700, MONO))
    b.append(tx(340, 180, "finds the root cause", 14, t["on"]))
    b.append(tx(340, 199, "and cites the evidence", 14, t["on"]))
    gx, gy = 610, 173
    b.append(f'<path id="q1" d="M520 {gy} H{gx-46}" fill="none" stroke="{t["acc"]}" stroke-width="1.4"/>')
    b.append(f'<path d="M{gx} {gy-46}L{gx+46} {gy}L{gx} {gy+46}L{gx-46} {gy}Z" fill="{t["okbg"]}" stroke="{t["ok"]}" stroke-width="1.8"/>')
    b.append(tx(gx, gy - 3, "HUMAN", 12, t["ok"], 800, MONO, anchor="middle"))
    b.append(tx(gx, gy + 13, "APPROVES", 12, t["ok"], 800, MONO, anchor="middle"))
    b.append(f'<path id="q2" d="M{gx+46} {gy} H700" fill="none" stroke="{t["ok"]}" stroke-width="1.4" stroke-dasharray="5 4"/>')
    b.append(f'<rect x="700" y="{gy-27}" width="110" height="54" rx="8" fill="{t["bg"]}" stroke="{t["line"]}" stroke-width="1.4"/>')
    b.append(tx(755, gy + 5, "Ticket", 16, t["ink"], 700, anchor="middle"))
    b += packets("q1", t["acc"], dur=1.6) + packets("q2", t["ok"], dur=2.2)
    b.append(tx(30, 306, "Nothing is filed without a person signing off.", 14, t["muted"]))
    return svg(w, h, "".join(b), "PerfLab: framescope, loglens-mcp and issue-memory feed triage-agent, which finds the "
               "root cause with evidence; a human approves before any ticket is filed.")


# ------------------------------------------------------------------ project cards
CARDS = [
    ("triage-agent", "4/8 → 8/8", "top-1 root cause · synthetic replay", "LangGraph agent that diagnoses incidents; a human approves every ticket.", False),
    ("loglens-mcp", "6 s", "to cluster 99,827 synthetic errors", "MCP server with six log-analysis tools, built on statistics, not thresholds.", False),
    ("framescope", "24% → ~5%", "false regression alarms", "Catches frametime regressions in game captures, with checked LLM reports.", False),
    ("issue-memory", "600", "graphics issues searchable", "Known-issue RAG with hybrid search, reranking and an evaluation harness.", True),
    ("judge-the-judge", "+23.1 pp", "criterion score · 299 dev cases", "Policy-grounded LLM judge with claim-level checks. SIXT Hackathon 2026.", True),
    ("routeguard", "20 Hz", "safety loop on the car", "Autonomous driving stack on a Raspberry Pi 5 with an AI agent.", False),
]


def card(t, name, metric, mlabel, desc, live):
    w, h = 410, 200
    b = [f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="12" fill="{t["bg"]}" stroke="{t["line"]}" stroke-width="1.2"/>',
         f'<path d="M10 24V10H24" fill="none" stroke="{t["acc"]}" stroke-width="2"/>',
         tx(24, 42, name, 17, t["ink"], 700, MONO)]
    if live:
        b.append(f'<rect x="{w-84}" y="24" width="64" height="24" rx="12" fill="{t["okbg"]}"/>')
        b.append(pulse(w - 70, 36, 3.5, t["ok"]))
        b.append(tx(w - 60, 41, "LIVE", 12, t["ok"], 800, MONO, ls=.8))
    else:
        b.append(tx(w - 22, 42, "↗", 18, t["acc"], 700, anchor="end"))
    b.append(tx(24, 96, metric, 36, t["acc"], 750, ls=-1))
    b.append(tx(24, 120, mlabel, 14.5, t["muted"], 500))
    b.append(ln(24, 138, w - 24, 138, t["line"]))
    for i, s in enumerate(textwrap.wrap(desc, 46)[:2]):
        b.append(tx(24, 164 + i * 21, s, 15, t["ink"]))
    return svg(w, h, "".join(b), f"{name}: {desc} {metric} {mlabel}.")


# ------------------------------------------------------------------ career
CAREER = [
    ("2026 –", "Working Student, Data & AI Architecture", "Infineon Technologies", True),
    ("2026 –", "M.Eng. Automotive Software Engineering", "Deggendorf Inst. of Technology", True),
    ("2024 – 26", "AI Software Engineer", "Motorola Solutions", False),
    ("2022 – 24", "AI/ML Core Member (part-time)", "Google Developer Student Clubs", False),
    ("2022 – 24", "Software Engineer Intern", "Motorola Solutions", False),
    ("2021 – 24", "B.Tech. Computer Engineering", "CHARUSAT", False),
    ("2020 – 22", "Python Developer Intern", "Swabhav Techlabs", False),
    ("2018 – 21", "Diploma, Computer Engineering", "MSU Baroda", False),
]


def career(t):
    rh, top = 36, 62
    w, h = W, top + rh * len(CAREER) + 18
    b = frame(t, w, h)
    b.append(tx(30, 42, "REVISION HISTORY · CAREER", 13, t["acc"], 700, MONO, ls=1.4))
    x_line = 140
    b.append(ln(x_line, top + 4, x_line, top + rh * len(CAREER) - 14, t["line"], 2))
    for i, (d, role, org, cur) in enumerate(CAREER):
        y = top + i * rh + 14
        b.append(tx(30, y + 5, d, 13.5, t["muted"], 600, MONO))
        b.append(f'<circle cx="{x_line}" cy="{y}" r="6" fill="{t["acc"] if cur else t["bg"]}" stroke="{t["acc"]}" stroke-width="2"/>')
        b.append(tx(162, y + 5, role, 15.5, t["ink"], 650 if cur else 500))
        b.append(tx(w - 30, y + 5, org, 14.5, t["acc"] if cur else t["muted"], 600 if cur else 400, anchor="end"))
    return svg(w, h, "".join(b), "Career: " + "; ".join(f"{d} {r}, {o}" for d, r, o, _ in CAREER))


# ------------------------------------------------------------------ closing stamp
def stamp(t):
    w, h = W, 120
    b = [f'<g transform="rotate(-2.5 420 60)">'
         f'<rect x="150" y="18" width="540" height="84" rx="8" fill="{t["bg"]}" stroke="{t["acc"]}" stroke-width="3"/>'
         f'<rect x="158" y="26" width="524" height="68" rx="5" fill="none" stroke="{t["acc"]}"/>'
         + tx(420, 54, "OPEN TO", 13, t["acc"], 800, MONO, anchor="middle", ls=5)
         + tx(420, 82, "AI / DATA SOLUTIONS ARCHITECT ROLES", 21, t["acc"], 800, MONO, anchor="middle", ls=.5)
         + '</g>']
    return svg(w, h, "".join(b), "Open to AI / Data Solutions Architect roles in Germany.")


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "cards").mkdir(parents=True)
    for mode, t in THEMES.items():
        for name, fn in (("hero", hero), ("stats", stats), ("system", system), ("career", career), ("stamp", stamp)):
            (OUT / f"{name}-{mode}.svg").write_text(fn(t), encoding="utf-8")
        for slug, label in BUTTONS:
            (OUT / f"btn-{slug}-{mode}.svg").write_text(button(t, label), encoding="utf-8")
        for c in CARDS:
            (OUT / "cards" / f"{c[0]}-{mode}.svg").write_text(card(t, *c), encoding="utf-8")
    print(len(list(OUT.rglob("*.svg"))), "svg files written")


if __name__ == "__main__":
    main()
