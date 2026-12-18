"""Generate the profile README as an architect's drawing set.

Sheets: 01 title, 02 system figure, 03 component datasheets, 04 revision history,
05 bill of materials, plus an approval stamp and contact plates. Every asset is
written in a light and a dark variant; the README picks one with <picture>.

Run:  python scripts/build_assets.py
"""
from __future__ import annotations

import shutil
import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets"

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,monospace"
DWG = "PG-2026"
REV = "H"
SHEETS = 5

THEMES = {
    "light": dict(bg="#ffffff", grid="#eef2fb", grid2="#dfe6f6", panel="#f5f8ff", line="#c9d4ee",
                  ink="#0b1220", muted="#56627a", acc="#1f4fff", acc2="#e6ecff", ok="#0f7a55", okbg="#ddf4ea"),
    "dark": dict(bg="#0d1117", grid="#111a2b", grid2="#17243f", panel="#101a2e", line="#26355a",
                 ink="#e8edf7", muted="#8d99b0", acc="#6b8cff", acc2="#16224a", ok="#3ecf8e", okbg="#0f2a20"),
}


# ------------------------------------------------------------------ primitives
def svg(w, h, body, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{escape(label)}"><title>{escape(label)}</title>{body}</svg>\n')


def tx(x, y, s, size, fill, weight=400, font=SANS, anchor="start", ls=0, extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}" letter-spacing="{ls}" {extra}>{escape(s)}</text>')


def ln(x1, y1, x2, y2, stroke, w=1, dash=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{w}"{d}/>'


def paper(t, w, h, pid):
    """Background, drafting grid and a drawing frame with zone markers."""
    b = [f'<defs><pattern id="m{pid}" width="20" height="20" patternUnits="userSpaceOnUse">'
         f'<path d="M20 0H0V20" fill="none" stroke="{t["grid"]}" stroke-width="1"/></pattern>'
         f'<pattern id="M{pid}" width="100" height="100" patternUnits="userSpaceOnUse">'
         f'<rect width="100" height="100" fill="url(#m{pid})"/>'
         f'<path d="M100 0H0V100" fill="none" stroke="{t["grid2"]}" stroke-width="1"/></pattern></defs>',
         f'<rect width="{w}" height="{h}" fill="{t["bg"]}"/>',
         f'<rect x="14" y="14" width="{w-28}" height="{h-28}" fill="url(#M{pid})"/>',
         f'<rect x="4" y="4" width="{w-8}" height="{h-8}" fill="none" stroke="{t["line"]}"/>',
         f'<rect x="14" y="14" width="{w-28}" height="{h-28}" fill="none" stroke="{t["acc"]}" stroke-width="1.5"/>']
    cols = max(2, round((w - 28) / 150))
    for i in range(cols):
        x = 14 + (w - 28) * (i + .5) / cols
        for y in (11, h - 7):
            b.append(tx(x, y, str(i + 1), 7.5, t["muted"], font=MONO, anchor="middle"))
        if i:
            xx = 14 + (w - 28) * i / cols
            b += [ln(xx, 4, xx, 14, t["line"]), ln(xx, h - 14, xx, h - 4, t["line"])]
    rows = max(1, round((h - 28) / 150))
    for j in range(rows):
        y = 14 + (h - 28) * (j + .5) / rows + 3
        for x in (9, w - 9):
            b.append(tx(x, y, "ABCDEFGH"[j], 7.5, t["muted"], font=MONO, anchor="middle"))
    return b


def tab(t, n, title):
    """Sheet label, top left, and drawing number, top right."""
    w = 30 + len(title) * 7.9
    return [f'<rect x="14" y="14" width="{w + 44:.0f}" height="30" fill="{t["acc"]}"/>',
            tx(28, 34, f"{n:02d}", 12, t["bg"], 700, MONO),
            tx(58, 34, title.upper(), 12, t["bg"], 600, MONO, ls=1.2)]


def stamp_no(t, w, n):
    return [tx(w - 30, 34, f"DWG {DWG} · SHEET {n:02d}/{SHEETS:02d} · REV {REV}", 11, t["muted"], font=MONO, anchor="end", ls=.6)]


def caption(t, x, y, s):
    return [tx(x, y, s, 11, t["muted"], font=MONO, ls=1)]


def pulse(cx, cy, r, fill, dur="2.4s"):
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"><animate attributeName="r" values="{r};{r*2.6};{r}" '
            f'dur="{dur}" repeatCount="indefinite"/><animate attributeName="opacity" values=".55;0;.55" dur="{dur}" '
            f'repeatCount="indefinite"/></circle><circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"/>')


def packets(path_id, fill, n=2, dur=3.2, r=3.2):
    out = []
    for k in range(n):
        out.append(f'<circle r="{r}" fill="{fill}" opacity="0"><animateMotion dur="{dur}s" begin="{k*dur/n:.2f}s" '
                   f'repeatCount="indefinite" rotate="auto"><mpath href="#{path_id}"/></animateMotion>'
                   f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.1;.85;1" dur="{dur}s" '
                   f'begin="{k*dur/n:.2f}s" repeatCount="indefinite"/></circle>')
    return out


# ------------------------------------------------------------------ sheet 01
LAYERS = [("Data platform", "Medallion · Bronze → Gold"), ("Retrieval", "hybrid RAG · reranking"),
          ("Agents", "LangGraph · MCP tools"), ("Guardrails", "evals · tracing · HITL")]


def sheet_title(t):
    w, h = 1200, 470
    b = paper(t, w, h, "a")
    b += stamp_no(t, w, 1)
    b.append(tx(60, 74, "DRAWING SET · PROFILE OF", 12, t["acc"], 600, MONO, ls=2.4))
    b.append(tx(58, 146, "Parth Goswami", 64, t["ink"], 750, ls=-2))
    # dimension line under the name
    x1, x2, y = 60, 500, 172
    b += [ln(x1, y - 8, x1, y + 8, t["acc"]), ln(x2, y - 8, x2, y + 8, t["acc"]), ln(x1, y, 214, y, t["acc"]),
          ln(346, y, x2, y, t["acc"]),
          f'<path d="M{x1} {y}l9 -4v8z M{x2} {y}l-9 -4v8z" fill="{t["acc"]}"/>',
          tx(280, y + 4, "6+ YRS · SOFTWARE", 11, t["acc"], 600, MONO, anchor="middle", ls=.8)]
    b.append(tx(60, 226, "AI / Data Solutions Architect", 31, t["acc"], 650, ls=-.6))
    b.append(tx(60, 268, "I make enterprise AI trustworthy by architecting", 19, t["muted"]))
    b.append(tx(60, 294, "the data underneath it.", 19, t["muted"]))
    rows = [("NOW", "Infineon Technologies · Data & AI Architecture"),
            ("PREV", "Motorola Solutions · AI Software Engineer"),
            ("EDU", "M.Eng. Automotive Software Engineering")]
    for i, (k, v) in enumerate(rows):
        yy = 348 + i * 30
        b.append(ln(60, yy + 10, 560, yy + 10, t["line"], dash="2 3"))
        b.append(tx(60, yy, k, 11, t["acc"], 700, MONO, ls=1.2))
        b.append(tx(112, yy, v, 14.5, t["ink"]))
    b.append(pulse(552, 343, 3.2, t["ok"]))  # "current" marker on the NOW row

    # isometric layer stack
    cx, hw, hh, th, gap, top = 820, 150, 62, 14, 58, 108
    ys = [top + (3 - i) * gap for i in range(4)]          # index 0 = data platform (bottom)
    shaft = f'M{cx} {ys[0] + hh + 26} L{cx} {ys[3] - hh - 22}'
    b.append(f'<path id="shaft" d="{shaft}" fill="none"/>')
    b.append(ln(cx, ys[0] + hh + 26, cx, ys[3] - hh - 22, t["acc"], 1, "3 5"))
    for i in range(4):
        y = ys[i]
        hot = i == 3
        face = t["acc2"] if hot else t["panel"]
        b.append(f'<path d="M{cx-hw} {y} L{cx} {y+hh} L{cx+hw} {y} L{cx+hw} {y+th} L{cx} {y+hh+th} L{cx-hw} {y+th}Z" '
                 f'fill="{t["grid2"]}" stroke="{t["acc"]}" stroke-width="1"/>')
        b.append(f'<path d="M{cx-hw} {y} L{cx} {y-hh} L{cx+hw} {y} L{cx} {y+hh}Z" fill="{face}" fill-opacity=".94" '
                 f'stroke="{t["acc"]}" stroke-width="{1.6 if hot else 1}"/>')
        b.append(tx(cx - hw + 26, y + 4, f"L{i+1}", 10, t["acc"], 700, MONO))
        # leader + label
        lx = 1010
        b.append(ln(cx + hw, y, lx - 8, y, t["acc"], 1))
        b.append(f'<circle cx="{cx+hw}" cy="{y}" r="2.6" fill="{t["acc"]}"/>')
        b.append(tx(lx, y - 2, LAYERS[i][0], 15, t["ink"], 650))
        b.append(tx(lx, y + 15, LAYERS[i][1], 10.5, t["muted"], font=MONO))
    b += packets("shaft", t["acc"], n=3, dur=3.6, r=3.6)
    b += caption(t, 676, 404, "FIG. 01 — LAYERED ARCHITECTURE, DATA UP")

    # title block
    bx, by, bw, bh = 676, 416, 510, 40
    b.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="{t["bg"]}" stroke="{t["acc"]}"/>')
    cells = [("DRAWN BY", "P. GOSWAMI"), ("LOCATION", "MUNICH, DE"), ("SCALE", "1:1"), ("SHEET", f"01 / {SHEETS:02d}")]
    cw = bw / len(cells)
    for i, (k, v) in enumerate(cells):
        x = bx + i * cw
        if i:
            b.append(ln(x, by, x, by + bh, t["acc"]))
        b.append(tx(x + 10, by + 14, k, 8.5, t["muted"], font=MONO, ls=1))
        b.append(tx(x + 10, by + 31, v, 12.5, t["ink"], 650, MONO))
    return svg(w, h, "".join(b), "Parth Goswami, AI / Data Solutions Architect in Munich. I make enterprise AI "
               "trustworthy by architecting the data underneath it. Now at Infineon Technologies, previously "
               "AI Software Engineer at Motorola Solutions, M.Eng. student.")


# ------------------------------------------------------------------ sheet 02
def sheet_system(t):
    w, h = 1200, 520
    b = paper(t, w, h, "b")
    b += tab(t, 2, "System · PerfLab") + stamp_no(t, w, 2)

    def box(x, y, bw, bh, title, sub, hot=False, mono_title=True):
        out = [f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="3" fill="{t["acc2"] if hot else t["bg"]}" '
               f'stroke="{t["acc"] if hot else t["line"]}" stroke-width="{1.5 if hot else 1}"/>']
        out.append(tx(x + 14, y + 27, title, 14 if hot else 13.5, t["ink"], 700 if hot else 600, MONO if mono_title else SANS))
        out.append(tx(x + 14, y + 48, sub, 12, t["muted"]))
        return out

    srcs = [("Frametime captures", "PresentMon · FrameView"), ("Service logs", "Kubernetes · deploy events"),
            ("Known issues", "release notes · bug reports")]
    comps = [("framescope", "regression gate", "false alarms 24% → ~5%"),
             ("loglens-mcp", "6 MCP log tools", "99,827 errors clustered in 6 s"),
             ("issue-memory", "hybrid RAG · LIVE", "600 issues indexed")]
    ys = [110, 236, 362]
    for i, y in enumerate(ys):
        b += box(60, y, 220, 66, srcs[i][0], srcs[i][1], mono_title=False)
        b += box(370, y, 250, 66, comps[i][0], comps[i][1], hot=True)
        b.append(tx(374, y + 86, "▲ " + comps[i][2], 10.5, t["acc"], 600, MONO))
        pid = f"e{i}"
        b.append(f'<path id="{pid}" d="M280 {y+33} L370 {y+33}" fill="none" stroke="{t["acc"]}" stroke-width="1.2"/>')
        b += packets(pid, t["acc"], n=1, dur=2.2 + i * .3)
        my = y + 33
        pid2 = f"f{i}"
        b.append(f'<path id="{pid2}" d="M620 {my} L660 {my} L660 271 L700 271" fill="none" stroke="{t["acc"]}" stroke-width="1.2"/>')
        b += packets(pid2, t["acc"], n=1, dur=2.6, r=3)
    # agent
    b.append(f'<rect x="700" y="206" width="220" height="130" rx="3" fill="{t["acc"]}"/>')
    b.append(tx(718, 238, "triage-agent", 16, t["bg"], 700, MONO))
    b.append(tx(718, 262, "LangGraph root-cause", 12.5, t["bg"]))
    b.append(tx(718, 280, "agent · evidence-checked", 12.5, t["bg"]))
    b.append(tx(718, 298, "report", 12.5, t["bg"]))
    b.append(tx(718, 324, "top-1 RCA 4/8 → 8/8", 10.5, t["bg"], 700, MONO))
    # gate
    gx, gy = 990, 271
    b.append(f'<path id="g1" d="M920 {gy} L950 {gy}" fill="none" stroke="{t["acc"]}" stroke-width="1.2"/>')
    b.append(f'<path d="M{gx} {gy-40} L{gx+40} {gy} L{gx} {gy+40} L{gx-40} {gy}Z" fill="{t["okbg"]}" stroke="{t["ok"]}" stroke-width="1.5"/>')
    b.append(tx(gx, gy - 2, "HUMAN", 10, t["ok"], 700, MONO, anchor="middle"))
    b.append(tx(gx, gy + 11, "APPROVAL", 10, t["ok"], 700, MONO, anchor="middle"))
    b.append(tx(gx, gy + 64, "nothing ships", 10.5, t["muted"], font=MONO, anchor="middle"))
    b.append(tx(gx, gy + 78, "without a person", 10.5, t["muted"], font=MONO, anchor="middle"))
    b.append(f'<path id="g2" d="M{gx+40} {gy} L1070 {gy}" fill="none" stroke="{t["ok"]}" stroke-width="1.2" stroke-dasharray="4 4"/>')
    b.append(f'<rect x="1070" y="{gy-26}" width="96" height="52" rx="3" fill="{t["bg"]}" stroke="{t["line"]}"/>')
    b.append(tx(1118, gy - 2, "TICKET", 12, t["ink"], 700, MONO, anchor="middle"))
    b.append(tx(1118, gy + 14, "+ evidence", 10.5, t["muted"], font=MONO, anchor="middle"))
    b += packets("g1", t["acc"], n=1, dur=1.6) + packets("g2", t["ok"], n=1, dur=2.4)
    # column labels
    for x, s in ((60, "INPUTS"), (370, "COMPONENTS · 4 REPOS"), (700, "REASONING"), (950, "CONTROL")):
        b.append(tx(x, 92, s, 10, t["muted"], 600, MONO, ls=1.6))
    b += caption(t, 60, 488, "FIG. 02 — AI-ASSISTED PERFORMANCE TESTING & INCIDENT TRIAGE · METRICS FROM SYNTHETIC REPLAYS")
    return svg(w, h, "".join(b), "PerfLab system diagram: frametime captures feed framescope, service logs feed "
               "loglens-mcp, known issues feed issue-memory; all three feed triage-agent, whose report must pass "
               "human approval before a ticket is filed.")


# ------------------------------------------------------------------ sheet 03 datasheets
CARDS = [
    ("C-01", "triage-agent", "4/8 → 8/8", "top-1 root cause · synthetic replay",
     "LangGraph root-cause agent; human approval before any ticket", "LangGraph · Prometheus · Chaos Mesh · Langfuse", False),
    ("C-02", "loglens-mcp", "6 s", "99,827 errors clustered · synthetic",
     "MCP server with six log tools using statistical tests, not thresholds", "FastMCP · Drain3 · pandas", False),
    ("C-03", "framescope", "24% → ~5%", "change-point false alarms",
     "Statistically gated frametime regression detection with checked LLM reports", "FastAPI · TimescaleDB · Next.js", False),
    ("C-04", "issue-memory", "600", "graphics issues indexed",
     "Known-issue RAG over NVIDIA release notes with an evaluation harness", "BM25 + BGE · reranking · FastAPI", True),
    ("C-05", "judge-the-judge", "+23.1 pp", "criterion score · 299 dev cases",
     "Policy-grounded LLM judge with claim-level checks. 2nd place, SIXT Hackathon 2026", "Python · LLM-as-judge · Vercel", True),
    ("C-06", "routeguard", "20 Hz", "layered safety loop",
     "Autonomous driving stack on a Raspberry Pi 5 with an AI agent and edge–cloud split", "Python · JavaScript · Raspberry Pi 5", False),
]


def datasheet(t, code, name, metric, mlabel, func, stack, live):
    w, h = 590, 270
    b = [f'<rect width="{w}" height="{h}" fill="{t["bg"]}"/>',
         f'<rect x="1" y="1" width="{w-2}" height="{h-2}" fill="none" stroke="{t["acc"]}" stroke-width="1.2"/>']
    # header strip
    b.append(f'<rect x="1" y="1" width="{w-2}" height="40" fill="{t["acc2"]}"/>')
    b.append(ln(1, 41, w - 1, 41, t["acc"], 1.2))
    b.append(f'<rect x="1" y="1" width="64" height="40" fill="{t["acc"]}"/>')
    b.append(tx(33, 26, code, 12.5, t["bg"], 700, MONO, anchor="middle"))
    b.append(tx(80, 27, name, 16, t["ink"], 700, MONO))
    if live:
        b.append(f'<rect x="{w-90}" y="11" width="74" height="20" rx="10" fill="{t["okbg"]}"/>')
        b.append(pulse(w - 77, 21, 3.2, t["ok"], "1.8s"))
        b.append(tx(w - 66, 25.5, "LIVE", 10.5, t["ok"], 700, MONO, ls=1))
    else:
        b.append(tx(w - 18, 26, "SOURCE ↗", 10.5, t["acc"], 700, MONO, anchor="end", ls=1))
    # metric
    b.append(tx(24, 104, metric, 40, t["acc"], 750, ls=-1.2))
    b.append(tx(24, 128, mlabel.upper(), 10, t["muted"], 600, MONO, ls=.8))
    # spec rows
    y = 156
    for k, v in (("FUNCTION", func), ("BUILT WITH", stack)):
        b.append(ln(24, y - 14, w - 24, y - 14, t["line"], 1, "2 3"))
        lines = textwrap.wrap(v, 56)[:2]
        b.append(tx(24, y + 4, k, 9.5, t["acc"], 700, MONO, ls=1))
        for i, s in enumerate(lines):
            b.append(tx(120, y + 4 + i * 20, s, 14, t["ink"] if k == "FUNCTION" else t["muted"]))
        y += 22 + 20 * len(lines)
    return svg(w, h, "".join(b), f"{code} {name}: {func}. Key result {metric}, {mlabel}.")


# ------------------------------------------------------------------ sheet 04 revisions
REVS = [
    ("H", "SEP 2026 – NOW", "Working Student, Data & AI Architecture", "Infineon Technologies · Munich", "Excel → Medallion platform + enterprise RAG", True),
    ("G", "MAR 2026 – NOW", "M.Eng. Automotive Software Engineering", "Deggendorf Institute of Technology", "Sem. 1 grade 1.6 · 2nd, SIXT Hackathon 2026", True),
    ("F", "JUN 2024 – FEB 2026", "AI Software Engineer, Cloud Platform Engineering", "Motorola Solutions · Bengaluru", "MCP tools for 115 apps · 30% less debugging", False),
    ("E", "AUG 2022 – JUN 2024", "AI/ML Core Member (part-time)", "Google Developer Student Clubs · DSC CHARUSAT", "ML sessions, mentoring · GCP workshops", False),
    ("D", "MAY 2022 – JUN 2024", "Software Engineer Intern, Cloud Platform & DevOps", "Motorola Solutions · Bengaluru", "2nd, Summer Innovation Hackathon 2023", False),
    ("C", "2021 – 2024", "B.Tech. Computer Engineering", "Charotar University of Science and Technology", "≈ 1.9 on the German scale", False),
    ("B", "AUG 2020 – JUN 2022", "Python Developer Intern", "Swabhav Techlabs · Remote", "Django · Flask · REST APIs · SQL", False),
    ("A", "2018 – 2021", "Diploma, Computer Engineering", "Maharaja Sayajirao University of Baroda", "≈ 1.6 on the German scale", False),
]


def sheet_revisions(t):
    w = 1200
    rh, top = 58, 96
    h = top + 30 + rh * len(REVS) + 56
    b = paper(t, w, h, "c")
    b += tab(t, 4, "Revision history") + stamp_no(t, w, 4)
    cols = [(40, "REV"), (96, "DATE"), (270, "CHANGE"), (790, "NOTES")]
    x0, x1 = 40, w - 40
    b.append(f'<rect x="{x0}" y="{top}" width="{x1-x0}" height="30" fill="{t["acc2"]}" stroke="{t["acc"]}"/>')
    for x, s in cols:
        b.append(tx(x + 14, top + 20, s, 10.5, t["acc"], 700, MONO, ls=1.4))
    for i, (rev, date, role, org, note, cur) in enumerate(REVS):
        y = top + 30 + i * rh
        fill = t["panel"] if cur else t["bg"]
        b.append(f'<rect x="{x0}" y="{y}" width="{x1-x0}" height="{rh}" fill="{fill}" stroke="{t["line"]}"/>')
        if i == 0:
            b.append(f'<rect x="{x0}" y="{y}" width="4" height="{rh}" fill="{t["acc"]}"/>')
        b.append(f'<circle cx="{x0+30}" cy="{y+rh/2}" r="13" fill="{t["acc"] if cur else "none"}" stroke="{t["acc"]}"/>')
        b.append(tx(x0 + 30, y + rh / 2 + 4.5, rev, 12.5, t["bg"] if cur else t["acc"], 700, MONO, anchor="middle"))
        b.append(tx(110, y + 34, date, 11.5, t["muted"], 600, MONO))
        b.append(tx(284, y + 26, role, 15, t["ink"], 650))
        b.append(tx(284, y + 45, org, 12.5, t["muted"]))
        b.append(tx(804, y + 34, note, 12.5, t["ink"] if cur else t["muted"]))
        if cur and i == 0:
            b.append(pulse(x1 - 22, y + rh / 2, 3.4, t["ok"]))
    for x, _ in cols[1:]:
        b.append(ln(x, top, x, top + 30 + rh * len(REVS), t["line"]))
    b += caption(t, 40, h - 30, "CAREER AS DRAWING REVISIONS · NEWEST FIRST · GRADES ARE ESTIMATED GERMAN EQUIVALENTS")
    return svg(w, h, "".join(b), "Career history. " + " ".join(f"{d}: {r}, {o}. {n}." for _, d, r, o, n, _ in REVS))


# ------------------------------------------------------------------ sheet 05 BOM
BOM = [
    ("Agents & tools", "LangGraph, AI agents, MCP / FastMCP, REST API design"),
    ("Retrieval", "RAG, BM25, BGE embeddings, reranking, LLM evaluation"),
    ("Machine learning", "PyTorch, data preprocessing, model experimentation, computer vision, YOLO"),
    ("Data platform", "Medallion Architecture, PostgreSQL, TimescaleDB, Elasticsearch, pgvector, Apache Spark, SQL"),
    ("Governance", "Guardrails, prompt-injection mitigation, structured outputs, human-in-the-loop, Langfuse, OpenTelemetry"),
    ("Backend", "FastAPI, Django, Flask, REST APIs, server-side validation, testing"),
    ("Cloud platform", "Azure, Google Cloud Platform, Kubernetes (AKS / EKS / GKE), Docker, Linux, Azure DevOps, Jenkins, GitHub Actions, Prometheus, Grafana, ELK"),
    ("Performance", "FrameView, PresentMon, frametime analysis, regression testing, anomaly detection"),
    ("Languages", "Python, TypeScript, Java, SQL, Bash"),
    ("Certifications", "Azure AZ-900, AZ-104, AZ-400 · Dataiku Core, Advanced, ML Practitioner · English C1"),
]


def sheet_bom(t):
    w, top = 1200, 96
    rows = [(k, textwrap.wrap(v, 96)) for k, v in BOM]
    heights = [24 + 21 * len(ls) for _, ls in rows]
    h = top + 30 + sum(heights) + 56
    b = paper(t, w, h, "d")
    b += tab(t, 5, "Bill of materials") + stamp_no(t, w, 5)
    x0, x1 = 40, w - 40
    b.append(f'<rect x="{x0}" y="{top}" width="{x1-x0}" height="30" fill="{t["acc2"]}" stroke="{t["acc"]}"/>')
    for x, s in ((x0, "ITEM"), (110, "SUBSYSTEM"), (300, "PARTS")):
        b.append(tx(x + 14, top + 20, s, 10.5, t["acc"], 700, MONO, ls=1.4))
    y = top + 30
    for i, ((k, ls), rh) in enumerate(zip(rows, heights)):
        b.append(f'<rect x="{x0}" y="{y}" width="{x1-x0}" height="{rh}" fill="{t["bg"]}" stroke="{t["line"]}"/>')
        b.append(tx(x0 + 14, y + 27, f"{i+1:02d}", 12, t["acc"], 700, MONO))
        b.append(tx(124, y + 27, k, 14.5, t["ink"], 650))
        for j, s in enumerate(ls):
            b.append(tx(314, y + 27 + j * 21, s, 14, t["muted"]))
        y += rh
    for x in (110, 300):
        b.append(ln(x, top, x, y, t["line"]))
    b += caption(t, 40, h - 30, "TOOLKIT · GROUPED BY SUBSYSTEM")
    return svg(w, h, "".join(b), "Toolkit. " + " ".join(f"{k}: {v}." for k, v in BOM))


# ------------------------------------------------------------------ approval stamp + contact plates
def approval(t):
    w, h = 1200, 210
    b = paper(t, w, h, "e")
    b.append(f'<g transform="rotate(-3 600 105)">'
             f'<rect x="250" y="44" width="700" height="122" rx="6" fill="none" stroke="{t["acc"]}" stroke-width="3"/>'
             f'<rect x="259" y="53" width="682" height="104" rx="3" fill="none" stroke="{t["acc"]}" stroke-width="1"/>'
             + tx(600, 88, "APPROVED FOR", 15, t["acc"], 700, MONO, anchor="middle", ls=6)
             + tx(600, 124, "AI / DATA SOLUTIONS ARCHITECT ROLES", 26, t["acc"], 800, MONO, anchor="middle", ls=1.5)
             + tx(600, 147, "IN GERMANY · CONTACT BELOW", 12, t["acc"], 600, MONO, anchor="middle", ls=3)
             + '</g>')
    return svg(w, h, "".join(b), "Open to AI and data solutions architect roles in Germany.")


PLATES = [("portfolio", "PORTFOLIO", "divinecodes1.github.io"), ("linkedin", "LINKEDIN", "in/divinecodes"),
          ("email", "EMAIL", "parth.goswami838@gmail.com")]


def plate(t, label, value):
    w, h = 380, 64
    b = [f'<rect x="1" y="1" width="{w-2}" height="{h-2}" fill="{t["bg"]}" stroke="{t["acc"]}" stroke-width="1.2"/>',
         f'<rect x="1" y="1" width="6" height="{h-2}" fill="{t["acc"]}"/>',
         tx(24, 26, label, 10.5, t["acc"], 700, MONO, ls=1.8),
         tx(24, 47, value, 15, t["ink"], 600),
         tx(w - 22, 40, "→", 20, t["acc"], 700, anchor="end")]
    return svg(w, h, "".join(b), f"{label.title()}: {value}")


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "components").mkdir(parents=True)
    (OUT / "contact").mkdir()
    for mode, t in THEMES.items():
        (OUT / f"01-title-{mode}.svg").write_text(sheet_title(t), encoding="utf-8")
        (OUT / f"02-system-{mode}.svg").write_text(sheet_system(t), encoding="utf-8")
        (OUT / f"04-revisions-{mode}.svg").write_text(sheet_revisions(t), encoding="utf-8")
        (OUT / f"05-bom-{mode}.svg").write_text(sheet_bom(t), encoding="utf-8")
        (OUT / f"06-approval-{mode}.svg").write_text(approval(t), encoding="utf-8")
        for c in CARDS:
            (OUT / "components" / f"{c[1]}-{mode}.svg").write_text(datasheet(t, *c), encoding="utf-8")
        for slug, label, value in PLATES:
            (OUT / "contact" / f"{slug}-{mode}.svg").write_text(plate(t, label, value), encoding="utf-8")
    print(len(list(OUT.rglob("*.svg"))), "svg files written")


if __name__ == "__main__":
    main()
