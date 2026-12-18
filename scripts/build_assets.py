"""Generate the theme-aware SVG assets used by the profile README.

Run:  python scripts/build_assets.py
Writes assets/*.svg in light and dark variants (GitHub picks one via <picture>).
"""
from __future__ import annotations

import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets"

FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,monospace"

THEMES = {
    "light": dict(bg="#ffffff", panel="#f6f8fc", line="#dfe5f0", ink="#0b1220",
                  muted="#536079", acc="#1f4fff", acc2="#e8eeff", ok="#12805c", okbg="#e3f5ee"),
    "dark": dict(bg="#0d1117", panel="#0f1626", line="#1e2940", ink="#e8edf7",
                 muted="#8b97ad", acc="#6b8cff", acc2="#141f3d", ok="#3ecf8e", okbg="#0f2a20"),
}


def svg(w: int, h: int, body: str, title: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">'
            f'<title>{escape(title)}</title>{body}</svg>\n')


def text(x, y, s, *, size, fill, weight=400, font=FONT, anchor="start", ls=0):
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" '
            f'letter-spacing="{ls}">{escape(s)}</text>')


# ---------------------------------------------------------------- banner
LAYERS = [
    ("04", "Guardrails", "evals · tracing · human approval"),
    ("03", "Agents", "LangGraph · MCP tools"),
    ("02", "Retrieval", "hybrid RAG · reranking"),
    ("01", "Data platform", "Medallion · Bronze → Gold"),
]


def banner(t: dict) -> str:
    w, h = 1200, 340
    b = [f'<rect width="{w}" height="{h}" rx="16" fill="{t["bg"]}" stroke="{t["line"]}"/>']
    # dotted grid on the right half
    b.append(f'<defs><pattern id="g" width="22" height="22" patternUnits="userSpaceOnUse">'
             f'<circle cx="1.5" cy="1.5" r="1.2" fill="{t["line"]}"/></pattern></defs>')
    b.append(f'<rect x="640" y="1" width="559" height="{h-2}" fill="url(#g)"/>')
    b.append(text(56, 74, "PARTH GOSWAMI · MUNICH", size=14, fill=t["acc"], weight=600, font=MONO, ls=2))
    b.append(text(56, 134, "AI / Data", size=50, fill=t["ink"], weight=700, ls=-1.5))
    b.append(text(56, 190, "Solutions Architect", size=50, fill=t["ink"], weight=700, ls=-1.5))
    for i, line in enumerate(["I make enterprise AI trustworthy by architecting",
                              "the data underneath it."]):
        b.append(text(56, 238 + i * 28, line, size=19, fill=t["muted"]))
    b.append(text(56, 306, "Infineon · ex-Motorola Solutions · M.Eng.", size=13,
                  fill=t["muted"], font=MONO))
    # layer stack
    x0, y0, lw, lh, gap = 700, 48, 440, 54, 10
    for i, (n, name, sub) in enumerate(LAYERS):
        y = y0 + i * (lh + gap)
        top = i == 0
        b.append(f'<rect x="{x0}" y="{y}" width="{lw}" height="{lh}" rx="10" '
                 f'fill="{t["acc2"] if top else t["panel"]}" stroke="{t["acc"] if top else t["line"]}"/>')
        b.append(text(x0 + 20, y + 33, n, size=13, fill=t["acc"], weight=600, font=MONO))
        b.append(text(x0 + 58, y + 34, name, size=18, fill=t["ink"], weight=600))
        b.append(text(x0 + lw - 20, y + 33, sub, size=13, fill=t["muted"], font=MONO, anchor="end"))
    return svg(w, h, "".join(b), "Parth Goswami, AI / Data Solutions Architect")


# ---------------------------------------------------------------- cards
CARDS = [
    ("triage-agent", "Agents", "LangGraph root-cause agent. Evidence-checked reports and human approval before any ticket is filed.", "human-in-the-loop", False),
    ("loglens-mcp", "MCP", "MCP server with six log-analysis tools: Drain3 clustering, deploy correlation and window diffs.", "6 MCP tools", False),
    ("issue-memory", "RAG", "Known-issue RAG with hybrid BM25 + vector retrieval, reranking and an evaluation harness.", "600-issue demo", True),
    ("framescope", "Performance", "Statistically gated frametime regression detection for PresentMon / FrameView captures.", "API + dashboard", False),
    ("judge-the-judge", "LLM evaluation", "Policy-grounded LLM judge with claim-level checks. 2nd place, SIXT Hackathon 2026.", "2nd place", True),
    ("routeguard", "Edge AI", "Autonomous driving stack on a Raspberry Pi 5 with layered safety and an edge–cloud decision split.", "Raspberry Pi 5", False),
]


def card(t: dict, name: str, tag: str, desc: str, stat: str, live: bool) -> str:
    w, h = 580, 184
    b = [f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="14" fill="{t["bg"]}" stroke="{t["line"]}"/>']
    tw = 14 + len(tag) * 7.6
    b.append(f'<rect x="28" y="26" width="{tw:.0f}" height="24" rx="12" fill="{t["acc2"]}"/>')
    b.append(text(28 + tw / 2, 42, tag.upper(), size=11, fill=t["acc"], weight=600, font=MONO, anchor="middle", ls=0.6))
    if live:
        b.append(f'<rect x="{w-112}" y="26" width="84" height="24" rx="12" fill="{t["okbg"]}"/>')
        b.append(f'<circle cx="{w-98}" cy="38" r="4" fill="{t["ok"]}"/>')
        b.append(text(w - 88, 42, "LIVE", size=11, fill=t["ok"], weight=700, font=MONO, ls=0.8))
    else:
        b.append(text(w - 28, 42, stat, size=12, fill=t["muted"], font=MONO, anchor="end"))
    b.append(text(28, 88, name, size=22, fill=t["ink"], weight=700, ls=-0.4))
    b.append(text(w - 28, 88, "↗", size=20, fill=t["acc"], anchor="end"))
    for i, line in enumerate(textwrap.wrap(desc, 56)[:3]):
        b.append(text(28, 120 + i * 24, line, size=16.5, fill=t["muted"]))
    return svg(w, h, "".join(b), f"{name}: {desc}")


def main() -> None:
    (OUT / "cards").mkdir(parents=True, exist_ok=True)
    for mode, t in THEMES.items():
        (OUT / f"banner-{mode}.svg").write_text(banner(t), encoding="utf-8")
        for c in CARDS:
            (OUT / "cards" / f"{c[0]}-{mode}.svg").write_text(card(t, *c), encoding="utf-8")
    print("wrote", sorted(p.relative_to(ROOT).as_posix() for p in OUT.rglob("*.svg")))


if __name__ == "__main__":
    main()
