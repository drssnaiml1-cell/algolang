"""Generate AlgoLang's animated README figures (AlgoProfessor letterhead style: ivory paper, gold waves and
coloured 3D blocks; pure SVG, no dependencies).

    python tools/make_figures.py          # writes docs/images/sections/*.svg and docs/images/apps/*.svg

Section figures are drawn from the specs below. Application figures are drawn *from the programs
themselves*: every flow in enterprise-apps/*/programs/*.algo is compiled, turned into its data-flow graph
(algoc.flow_graph) and laid out automatically, so a figure can never disagree with its code. Re-run the
script after you change a program; CI checks that the committed figures are up to date.

The SVGs animate with CSS and SMIL only (no scripts), so they move on GitHub, in browsers and in the
docs, and they stand still for readers who ask for reduced motion.
"""
from __future__ import annotations

import sys
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
OUT = ROOT / "docs" / "images"
W = 1280

# Letterhead palette: ivory paper, gold rules and waves, navy ink.
PAPER0, PAPER1, PAPER2 = "#FFFEFA", "#FCF8EE", "#F7EFDC"
WAVE1, WAVE2, RULE = "#EADBB4", "#F3E8CC", "#E4D3A6"
NAVY0, NAVY1, NAVY2 = "#0E1B33", "#14284B", "#1F3A66"
CARD, PANEL_B, PANEL_G = "#FFFFFF", "#EDF3FB", "#EEF6EA"
GOLD, GOLD2, GOLDTXT = "#C9A227", "#B8901F", "#9A7414"
INK, SOFT, MUTED = "#14284B", "#46546F", "#7A8496"
GREEN, RED, BLUE = "#3E9B54", "#C8503C", "#4A8ED6"
# Block colours, as in the AlgoLang paper figures.
C_AGENT, C_CHECK, C_CIRC, C_BACK = "#2A9D8F", "#D4567A", "#8B6CC1", "#4A8ED6"
C_MITI, C_CONF, C_HUMAN, C_GREY = "#E8915A", "#5BB55E", "#D9A520", "#9AA1A9"
CYCLE = [C_AGENT, C_BACK, C_CHECK, C_CIRC, C_MITI, C_CONF, C_HUMAN]
SANS = '"Segoe UI", "Helvetica Neue", Helvetica, Arial, sans-serif'
MONO = '"SFMono-Regular", Consolas, "Liberation Mono", Menlo, monospace'


def x(s):
    return escape(str(s), {'"': "&quot;"})


def clip(s, n):
    s = str(s)
    return s if len(s) <= n else s[: max(1, n - 1)].rstrip() + "…"


def wrap(s, n, lines=2):
    words, out, cur = str(s).split(), [], ""
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) <= n:
            cur = f"{cur} {w}".strip()
        else:
            if cur:
                out.append(cur)
            cur = w
    if cur:
        out.append(cur)
    if len(out) > lines:
        out = out[:lines]
        out[-1] = clip(out[-1] + " …", n)
    return out


def shade(col, f):
    """Lighten (f > 0) or darken (f < 0) a #rrggbb colour."""
    r, g, b = (int(col[i:i + 2], 16) for i in (1, 3, 5))
    if f >= 0:
        r, g, b = (round(c + (255 - c) * f) for c in (r, g, b))
    else:
        r, g, b = (round(c * (1 + f)) for c in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


def block3d(x0, y0, w, h, col, d=9, front=None, dash=False):
    """A 3D block: front face, lighter top, darker side (the paper-figure style)."""
    fr = front or col
    st = f' stroke-dasharray="5 3"' if dash else ""
    return (f'<polygon points="{x0:.1f},{y0:.1f} {x0 + d:.1f},{y0 - d:.1f} {x0 + w + d:.1f},{y0 - d:.1f} {x0 + w:.1f},{y0:.1f}" '
            f'fill="{shade(col, .35)}" stroke="{shade(col, -.35)}" stroke-width=".8"/>'
            f'<polygon points="{x0 + w:.1f},{y0:.1f} {x0 + w + d:.1f},{y0 - d:.1f} {x0 + w + d:.1f},{y0 + h - d:.1f} {x0 + w:.1f},{y0 + h:.1f}" '
            f'fill="{shade(col, -.28)}" stroke="{shade(col, -.35)}" stroke-width=".8"/>'
            f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fr}" stroke="{shade(col, -.35)}" '
            f'stroke-width="{1.4 if dash else .8}"{st}/>')


def panel(x0, y0, w, h, fill, label=""):
    """A dashed rounded panel with an italic label, as in the paper figures."""
    lab = (f'<text x="{x0 + 14:.1f}" y="{y0 + 20:.1f}" fill="{SOFT}" font-size="13" font-style="italic">{x(label)}</text>'
           if label else "")
    return (f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{h:.1f}" rx="12" fill="{fill}" '
            f'stroke="#8C8C8C" stroke-width="1.2" stroke-dasharray="6 4"/>{lab}')


def legend_row(items, y, x0=40):
    """Colour squares with labels, as in the paper figures' legends."""
    out = []
    for name, col in items:
        out.append(f'<rect x="{x0}" y="{y - 10}" width="14" height="14" fill="{col}" stroke="{shade(col, -.35)}" stroke-width=".6"/>'
                   f'<text x="{x0 + 20}" y="{y + 2}" fill="{SOFT}" font-size="12.5">{x(name)}</text>')
        x0 += 34 + len(name) * 7.0
    return "".join(out)


# ───────────────────────────── shared frame ─────────────────────────────
def frame(h, caption, title, subtitle="", body="", extra_css="", right=""):
    sub = f'<text x="40" y="96" fill="{SOFT}" font-size="16">{x(clip(subtitle, 120))}</text>' if subtitle else ""
    # Letterhead waves along the bottom edge.
    waves = (f'<path d="M0 {h - 58} C {W * .22:.0f} {h - 92}, {W * .45:.0f} {h - 20}, {W * .7:.0f} {h - 52} '
             f'S {W - 120} {h - 84}, {W} {h - 60} L{W} {h} L0 {h} Z" fill="url(#wave)" opacity=".85"/>'
             f'<path d="M0 {h - 30} C {W * .3:.0f} {h - 58}, {W * .55:.0f} {h - 6}, {W * .8:.0f} {h - 34} '
             f'S {W - 60} {h - 40}, {W} {h - 26} L{W} {h} L0 {h} Z" fill="{WAVE1}" opacity=".55"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" aria-label="{x(title)}">
  <title>{x(title)}</title>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{PAPER0}"/><stop offset=".6" stop-color="{PAPER1}"/><stop offset="1" stop-color="{PAPER2}"/></linearGradient>
    <linearGradient id="wave" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{WAVE2}"/><stop offset="1" stop-color="{WAVE1}"/></linearGradient>
    <linearGradient id="gold" x1="0" x2="1"><stop offset="0" stop-color="#E2C35C"/><stop offset="1" stop-color="{GOLD}"/></linearGradient>
    <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="{GOLD}" stroke-opacity=".07"/></pattern>
    <marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="#2F3B52"/></marker>
    <marker id="arrc" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="{C_CIRC}"/></marker>
    <filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    <filter id="lift" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="2" stdDeviation="2.5" flood-color="#8a6d1f" flood-opacity=".16"/></filter>
  </defs>
  <style>
    text {{ font-family: {SANS}; }}
    .mono {{ font-family: {MONO}; }}
    .wire {{ fill: none; stroke: #2F3B52; stroke-width: 1.6; marker-end: url(#arr); }}
    .flow {{ fill: none; stroke: {GOLD}; stroke-width: 1.6; stroke-dasharray: 6 6; animation: dash 1.1s linear infinite; }}
    .ctl {{ fill: none; stroke: {C_CIRC}; stroke-opacity: .8; stroke-width: 1.4; stroke-dasharray: 3 4; marker-end: url(#arrc); animation: dash 2.2s linear infinite; }}
    .card {{ fill: {CARD}; stroke: {RULE}; stroke-width: 1.2; filter: url(#lift); }}
    .glow {{ animation: glow 3.6s ease-in-out infinite; }}
    .rise {{ animation: rise 1.2s cubic-bezier(.2,.8,.2,1) both; }}
    .fade {{ opacity: 0; animation: fade 7s ease-in-out infinite; }}
    .pulse {{ animation: pulse 2.4s ease-in-out infinite; }}
    @keyframes dash {{ to {{ stroke-dashoffset: -24; }} }}
    @keyframes glow {{ 0%, 100% {{ stroke-opacity: .2; }} 50% {{ stroke-opacity: .9; }} }}
    @keyframes rise {{ from {{ transform: translateY(12px); }} to {{ transform: none; }} }}
    @keyframes fade {{ 0%, 6% {{ opacity: 0; }} 14%, 88% {{ opacity: 1; }} 100% {{ opacity: 0; }} }}
    @keyframes pulse {{ 0%, 100% {{ opacity: .6; }} 50% {{ opacity: 1; }} }}
    {extra_css}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} .fade {{ opacity: 1; }} }}
  </style>
  <rect width="{W}" height="{h}" fill="url(#bg)"/>
  <rect width="{W}" height="{h}" fill="url(#grid)"/>
  {waves}
  <rect x=".75" y=".75" width="{W - 1.5}" height="{h - 1.5}" fill="none" stroke="{RULE}" stroke-width="1.5"/>
  <rect width="{W}" height="4" fill="url(#gold)"/>
  <text x="40" y="40" fill="{GOLDTXT}" font-size="13" letter-spacing="2.6" font-weight="700">{x(caption.upper())}</text>
  <text x="40" y="72" fill="{INK}" font-size="26" font-weight="700">{x(clip(title, 80))}</text>
  {sub}
  {right}
{body}
  <text x="{W - 40}" y="{h - 14}" fill="{GOLDTXT}" fill-opacity=".85" font-size="11" text-anchor="end">AlgoLang · AlgoProfessor AI R&amp;D Solutions</text>
</svg>
'''


def dot(path_id, delay=0.0, dur=1.6, color=None):
    return (f'<circle r="4.5" fill="{color or GOLD}" stroke="#fff" stroke-width="1" filter="url(#soft)"><animateMotion dur="{dur}s" '
            f'begin="{delay:.2f}s" repeatCount="indefinite"><mpath href="#{path_id}"/></animateMotion></circle>')


def badge(cx, cy, n, col=C_AGENT):
    """A small numbered 3D block."""
    return (block3d(cx - 13, cy - 11, 26, 24, col, d=6) +
            f'<text x="{cx}" y="{cy + 6}" fill="#fff" font-size="13" font-weight="800" text-anchor="middle">{x(n)}</text>')


# ───────────────────────────── layouts ─────────────────────────────
def cards(spec, cols=None):
    items = spec["items"]
    cols = cols or spec.get("cols") or min(5, len(items))
    rows = (len(items) + cols - 1) // cols
    gap, top = 18, 124 if spec.get("subtitle") else 100
    cw = (W - 80 - gap * (cols - 1)) / cols
    ch = spec.get("card_h", 118)
    h = top + rows * (ch + gap) + 44
    chars = int((cw - 34) / 7.6)
    out = []
    for i, it in enumerate(items):
        r, c = divmod(i, cols)
        x0, y0 = 40 + c * (cw + gap), top + r * (ch + gap)
        col = CYCLE[i % len(CYCLE)]
        delay = (i * 0.12) % 3.6
        out.append(f'<g class="rise" style="animation-delay:{i * 0.08:.2f}s">')
        out.append(f'<rect x="{x0:.1f}" y="{y0}" width="{cw:.1f}" height="{ch}" rx="10" class="card"/>')
        out.append(f'<rect x="{x0:.1f}" y="{y0}" width="{cw:.1f}" height="5" rx="2" fill="{col}"/>')
        out.append(f'<rect x="{x0:.1f}" y="{y0}" width="{cw:.1f}" height="{ch}" rx="10" fill="none" stroke="{col}" '
                   f'stroke-width="1.4" class="glow" style="animation-delay:{delay:.2f}s"/>')
        out.append(badge(x0 + 24, y0 + 30, it.get("n", i + 1), col))
        out.append(f'<text x="{x0 + 50:.1f}" y="{y0 + 35}" fill="{INK}" font-size="16" font-weight="700">'
                   f'{x(clip(it["t"], int((cw - 62) / 8.6)))}</text>')
        for j, line in enumerate(wrap(it.get("d", ""), chars, spec.get("lines", 3))):
            out.append(f'<text x="{x0 + 18:.1f}" y="{y0 + 64 + j * 19}" fill="{SOFT}" font-size="13.5">{x(line)}</text>')
        if it.get("tag"):
            out.append(f'<text x="{x0 + cw - 14:.1f}" y="{y0 + ch - 12}" fill="{shade(col, -.25)}" font-size="12" '
                       f'text-anchor="end" class="mono">{x(it["tag"])}</text>')
        out.append("</g>")
    return frame(h, spec["caption"], spec["title"], spec.get("subtitle", ""), "\n".join(out))


def pipeline(spec):
    steps = spec["steps"]
    n = len(steps)
    top = 142 if spec.get("subtitle") else 120
    gap = 52
    d = 10
    bw = (W - 80 - d - gap * (n - 1)) / n
    bh = spec.get("box_h", 152)
    h = top + bh + (84 if spec.get("note") else 56)
    out, paths, dots = [], [], []
    for i, st in enumerate(steps):
        x0 = 40 + i * (bw + gap)
        col = CYCLE[i % len(CYCLE)]
        out.append(f'<g class="rise" style="animation-delay:{i * 0.12:.2f}s">')
        out.append(block3d(x0, top, bw, bh, col, d=d, front=shade(col, .86)))
        out.append(f'<rect x="{x0:.1f}" y="{top}" width="{bw:.1f}" height="40" fill="{col}"/>')
        out.append(f'<text x="{x0 + 14:.1f}" y="{top + 26}" fill="#fff" font-size="15.5" font-weight="700">'
                   f'{i + 1} · {x(clip(st[0], int((bw - 40) / 8.4)))}</text>')
        for j, line in enumerate(wrap(st[1], int((bw - 28) / 7.4), 4)):
            out.append(f'<text x="{x0 + 14:.1f}" y="{top + 64 + j * 18}" fill="{INK}" font-size="13">{x(line)}</text>')
        if len(st) > 2 and st[2]:
            out.append(f'<text x="{x0 + 14:.1f}" y="{top + bh - 14}" fill="{shade(col, -.3)}" font-size="12" class="mono">'
                       f'{x(clip(st[2], int((bw - 24) / 7.2)))}</text>')
        out.append("</g>")
        if i < n - 1:
            a, b, y = x0 + bw + d + 4, x0 + bw + gap - 4, top + bh / 2
            pid = f"p{i}"
            paths.append(f'<path id="{pid}" d="M{a:.1f} {y} L{b:.1f} {y}" class="wire"/>')
            dots.append(dot(pid, i * 0.35, 1.1))
    if spec.get("note"):
        out.append(f'<text x="40" y="{top + bh + 40}" fill="{SOFT}" font-size="14">{x(spec["note"])}</text>')
    return frame(h, spec["caption"], spec["title"], spec.get("subtitle", ""), "\n".join(out + paths + dots))


def terminal(spec):
    lines = spec["lines"]
    top = 112 if spec.get("subtitle") else 96
    lh = 27
    th = 44 + lh * len(lines) + 22
    h = top + th + 50
    n = len(lines)
    cycle = max(8.0, n * 0.7 + 3)
    css = f".tl {{ animation: type {cycle:.1f}s ease-out infinite both; }} " \
          f"@keyframes type {{ 0% {{ opacity: 0; }} 3% {{ opacity: 1; }} 94% {{ opacity: 1; }} 100% {{ opacity: 0; }} }} " \
          f"@media (prefers-reduced-motion: reduce) {{ .tl {{ opacity: 1; }} }}"
    out = [f'<rect x="40" y="{top}" width="{W - 80}" height="{th}" rx="12" fill="{NAVY0}" stroke="{GOLD}" stroke-opacity=".6" filter="url(#lift)"/>',
           f'<circle cx="64" cy="{top + 20}" r="6" fill="#e0705c"/><circle cx="84" cy="{top + 20}" r="6" fill="#e9c75a"/>'
           f'<circle cx="104" cy="{top + 20}" r="6" fill="#6cc28a"/>',
           f'<text x="126" y="{top + 25}" fill="#7f8db0" font-size="13" class="mono">{x(spec.get("window", "terminal"))}</text>']
    for i, (cmd, comment) in enumerate(lines):
        y = top + 60 + i * lh
        delay = i * (cycle - 3) / n
        is_out = cmd.startswith("→")
        body = (f'<tspan fill="#6cc28a">{x(cmd)}</tspan>' if is_out else
                f'<tspan fill="#e9c75a">$ </tspan><tspan fill="#e8e4d8">{x(cmd)}</tspan>')
        if comment:
            body += f'<tspan fill="#6f7d9e">   # {x(comment)}</tspan>'
        out.append(f'<text x="64" y="{y}" font-size="15" class="mono tl" style="animation-delay:{delay:.2f}s" '
                   f'xml:space="preserve">{body}</text>')
    out.append(f'<rect x="64" y="{top + 60 + n * lh - 14}" width="10" height="18" fill="#e9c75a" class="pulse"/>')
    return frame(h, spec["caption"], spec["title"], spec.get("subtitle", ""), "\n".join(out), css)


def bars(spec):
    data = spec["bars"]
    top = 136 if spec.get("subtitle") else 114
    bh, gap = 34, 20
    h = top + len(data) * (bh + gap) + 64
    mx = max(v for _, v, _ in data)
    lw, scale = 190, (W - 80 - 190 - 340) / mx
    css = ".bar { transform-box: fill-box; transform-origin: left center; animation: grow 4.5s cubic-bezier(.2,.8,.2,1) infinite; } " \
          "@keyframes grow { 0% { transform: scaleX(0); } 30%, 85% { transform: scaleX(1); } 100% { transform: scaleX(0); } }"
    out = []
    for i, (label, v, ex) in enumerate(data):
        y = top + i * (bh + gap)
        col = CYCLE[i % len(CYCLE)]
        out.append(f'<text x="40" y="{y + 23}" fill="{INK}" font-size="16" font-weight="700">{x(label)}</text>')
        out.append(f'<rect x="{40 + lw}" y="{y}" width="{mx * scale:.0f}" height="{bh}" fill="{CARD}" stroke="{RULE}"/>')
        out.append(f'<g class="bar" style="animation-delay:{i * 0.15:.2f}s">{block3d(40 + lw, y, v * scale, bh, col, d=8)}</g>')
        out.append(f'<text x="{40 + lw + mx * scale + 22:.0f}" y="{y + 23}" fill="{shade(col, -.25)}" font-size="18" font-weight="800">{v}</text>')
        out.append(f'<text x="{40 + lw + mx * scale + 62:.0f}" y="{y + 23}" fill="{SOFT}" font-size="14">{x(clip(ex, 34))}</text>')
    if spec.get("note"):
        out.append(f'<text x="40" y="{h - 34}" fill="{SOFT}" font-size="14">{x(spec["note"])}</text>')
    return frame(h, spec["caption"], spec["title"], spec.get("subtitle", ""), "\n".join(out), css)


def layers(spec):
    rows = spec["layers"]
    top = 134 if spec.get("subtitle") else 112
    lh, gap = 54, 16
    h = top + len(rows) * (lh + gap) + 48
    out = [f'<path id="drop" d="M{W - 90} {top - 6} L{W - 90} {top + len(rows) * (lh + gap) - gap + 6}" class="flow"/>']
    for i, (name, desc, code) in enumerate(rows):
        y = top + i * (lh + gap)
        inset = i * 18
        col = CYCLE[i % len(CYCLE)]
        w = W - 190 - 2 * inset
        out.append(f'<g class="rise" style="animation-delay:{i * 0.1:.2f}s">')
        out.append(block3d(40 + inset, y, w, lh, col, d=9, front=shade(col, .88)))
        out.append(f'<rect x="{40 + inset}" y="{y}" width="8" height="{lh}" fill="{col}"/>')
        out.append(f'<text x="{62 + inset}" y="{y + 23}" fill="{INK}" font-size="16" font-weight="700">{x(name)}</text>')
        out.append(f'<text x="{62 + inset}" y="{y + 43}" fill="{SOFT}" font-size="13.5">{x(clip(desc, 92))}</text>')
        if code:
            out.append(f'<text x="{40 + inset + w - 16}" y="{y + 33}" fill="{shade(col, -.3)}" font-size="13" text-anchor="end" class="mono">{x(code)}</text>')
        out.append("</g>")
    out.append(dot("drop", 0, 3.2))
    out.append(dot("drop", 1.6, 3.2))
    out.append(f'<text x="{W - 90}" y="{top - 14}" fill="{GOLDTXT}" font-size="12" text-anchor="middle">every call</text>')
    return frame(h, spec["caption"], spec["title"], spec.get("subtitle", ""), "\n".join(out))


def timeline(spec):
    vs = spec["versions"]
    top = 150 if spec.get("subtitle") else 128
    h = top + 244
    n = len(vs)
    step = (W - 120) / (n - 1)
    cur = next(i for i, v in enumerate(vs) if v[2] == "current")
    y = top + 40
    out = [f'<line x1="60" y1="{y}" x2="{W - 60}" y2="{y}" stroke="{RULE}" stroke-width="4"/>',
           f'<path id="tl" d="M60 {y} L{60 + cur * step:.0f} {y}" stroke="url(#gold)" stroke-width="4" fill="none"/>',
           dot("tl", 0, 3.0)]
    for i, (ver, theme, status) in enumerate(vs):
        cx = 60 + i * step
        col = {"done": C_AGENT, "current": C_HUMAN, "next": C_BACK}.get(status, C_GREY)
        if status == "current":
            out.append(f'<circle cx="{cx:.0f}" cy="{y}" r="22" fill="none" stroke="{C_HUMAN}" stroke-width="2" class="pulse"/>')
        s_ = 22 if status == "current" else 16
        out.append(block3d(cx - s_ / 2, y - s_ / 2, s_, s_, col, d=5))
        out.append(f'<text x="{cx:.0f}" y="{y - 26}" fill="{INK}" font-size="15" font-weight="800" text-anchor="middle">{x(ver)}</text>')
        ty = y + 44 + (i % 2) * 64
        out.append(f'<line x1="{cx:.0f}" y1="{y + 14}" x2="{cx:.0f}" y2="{ty - 16}" stroke="{col}" stroke-opacity=".5"/>')
        for j, line in enumerate(wrap(theme, 18, 3)):
            out.append(f'<text x="{cx:.0f}" y="{ty + j * 17}" fill="{SOFT if status != "current" else GOLDTXT}" '
                       f'font-size="13" font-weight="{700 if status == "current" else 400}" text-anchor="middle">{x(line)}</text>')
    out.append(legend_row([("released", C_AGENT), ("current", C_HUMAN), ("next", C_BACK), ("planned", C_GREY)], h - 40, 60))
    return frame(h, spec["caption"], spec["title"], spec.get("subtitle", ""), "\n".join(out))


# ───────────────────────────── application figures (from the programs) ─────────────────────────────
def program_meta(path: Path):
    head = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("//"):
            head.append(line[2:].strip())
        elif line.strip():
            break
    first = head[0] if head else path.stem.replace("_", " ").title()
    title, _, desc = first.partition(" — ")
    return title.strip(), desc.strip()


def find_agent(prog, label):
    name = label.replace(" × each", "")
    if name in prog.agents:
        return prog.agents[name]
    for k, a in prog.agents.items():
        if k.endswith("." + name) or k.split(".")[-1] == name.split(".")[-1]:
            return a
    return None


def reduce_edges(nodes, edges):
    """Drop a data edge a→b when b is reachable from a another way (transitive reduction). The figure keeps
    every dependency, but each one is drawn once, along its most specific path."""
    succ = {}
    for a, b, _ in edges:
        succ.setdefault(a, set()).add(b)

    def reachable(a, b, skip):
        stack, seen = [n for n in succ.get(a, ()) if (a, n) != skip], set()
        while stack:
            n = stack.pop()
            if n == b:
                return True
            if n not in seen:
                seen.add(n)
                stack.extend(succ.get(n, ()))
        return False

    out = []
    for a, b, dashed in edges:
        if not dashed and reachable(a, b, (a, b)):
            continue
        if (a, b, dashed) not in out:
            out.append((a, b, dashed))
    return out


def layout_flow(nodes, edges):
    ids = [n[0] for n in nodes]
    layer = {i: 0 for i in ids}
    for _ in range(len(ids)):
        changed = False
        for a, b, _ in edges:
            if layer[b] < layer[a] + 1:
                layer[b] = layer[a] + 1
                changed = True
        if not changed:
            break
    cols: dict[int, list] = {}
    for i in ids:
        cols.setdefault(layer[i], []).append(i)
    pos = {}
    for L in sorted(cols):
        col = cols[L]
        if L:
            preds = {i: [pos[a] for a, b, _ in edges if b == i and a in pos] for i in col}
            col.sort(key=lambda i: (sum(preds[i]) / len(preds[i])) if preds[i] else 1e9)
        for r, i in enumerate(col):
            pos[i] = r - (len(col) - 1) / 2
    return layer, pos, cols


def app_figure(app: str, prog_path: Path):
    import algolang as al
    import algoc
    title, desc = program_meta(prog_path)
    prog = al.load(str(prog_path))._prog
    nodes, edges = algoc.flow_graph(prog)
    edges = reduce_edges(nodes, edges)
    kinds = {n[0]: n for n in nodes}
    layer, pos, cols = layout_flow(nodes, edges)
    L = max(layer.values()) + 1
    maxrows = max(len(c) for c in cols.values())
    top = 150
    rowh = 92
    area = max(maxrows * rowh, 200)
    h = top + area + 132
    D = 8
    cw = (W - 100) / L
    bw = max(100, min(186, cw - 44))
    cx = {i: 50 + (layer[i] + 0.5) * cw for i in kinds}
    cy = {i: top + 20 + area / 2 + pos[i] * rowh for i in kinds}

    def port(i, side):
        k = kinds[i][2]
        half = {"cond": 24, "emit": 17}.get(k, bw / 2)
        extra = D if side == "out" and k not in ("cond",) else 0
        return cx[i] + (half + extra if side == "out" else -half - 3), cy[i]

    paths, dots, shapes = [], [], []
    data_i = 0
    for e, (a, b, dashed) in enumerate(edges):
        (x1, y1), (x2, y2) = port(a, "out"), port(b, "in")
        if x2 <= x1:
            x2 = x1 + 10
        mid = (x1 + x2) / 2
        pid = f"e{e}"
        paths.append(f'<path id="{pid}" d="M{x1:.1f} {y1:.1f} C {mid:.1f} {y1:.1f}, {mid:.1f} {y2:.1f}, {x2:.1f} {y2:.1f}" '
                     f'class="{"ctl" if dashed else "wire"}"/>')
        if not dashed and data_i < 14:
            dots.append(dot(pid, (data_i * 0.37) % 2.2, 1.7))
            data_i += 1

    n_agents = n_dec = 0
    tools, human, unc = set(), 0, 0
    lab_chars = int((bw - 18) / 8.3)
    for i, (nid, label, kind, sub) in enumerate(nodes):
        X, Y = cx[nid], cy[nid]
        d = f'style="animation-delay:{0.05 * i:.2f}s"'
        if kind == "input":
            stack = "".join(block3d(X - bw / 2 + k * 4, Y - 21 - k * 4, bw - 8, 42, C_GREY, d=6)
                            for k in (2, 1))
            shapes.append(f'<g class="rise" {d}>{stack}{block3d(X - bw / 2, Y - 21, bw - 8, 42, C_GREY, d=6, front="#F4F1EA")}'
                          f'<text x="{X - 4:.1f}" y="{Y - 2:.1f}" fill="{INK}" font-size="14.5" font-weight="700" text-anchor="middle">{x(clip(label, lab_chars))}</text>'
                          f'<text x="{X - 4:.1f}" y="{Y + 13:.1f}" fill="{SOFT}" font-size="11" text-anchor="middle">input</text></g>')
        elif kind == "cond":
            n_dec += 1
            ctext = clip(label[3:] if label.startswith("if ") else label, int(cw / 6.4))
            shapes.append(f'<g class="rise" {d}><polygon points="{X + 4},{Y - 20} {X + 28},{Y + 4} {X + 4},{Y + 28} {X - 20},{Y + 4}" fill="{shade(C_CHECK, -.3)}"/>'
                          f'<polygon points="{X},{Y - 24} {X + 24},{Y} {X},{Y + 24} {X - 24},{Y}" '
                          f'fill="{C_CHECK}" stroke="{shade(C_CHECK, -.35)}" stroke-width="1"/>'
                          f'<text x="{X:.1f}" y="{Y + 4:.1f}" fill="#fff" font-size="12" font-weight="800" text-anchor="middle">if</text>'
                          f'<rect x="{X - len(ctext) * 3.6 - 6:.1f}" y="{Y - 50:.1f}" width="{len(ctext) * 7.2 + 12:.1f}" height="19" rx="4" '
                          f'fill="#FFFFFF" stroke="{C_CHECK}" stroke-opacity=".55"/>'
                          f'<text x="{X:.1f}" y="{Y - 36:.1f}" fill="{shade(C_CHECK, -.35)}" font-size="11.5" text-anchor="middle" class="mono">{x(ctext)}</text></g>')
        elif kind == "emit":
            shapes.append(f'<g {d} class="pulse">{block3d(X - 17, Y - 15, 34, 30, C_CONF, d=6)}'
                          f'<text x="{X:.1f}" y="{Y + 4:.1f}" fill="#fff" font-size="10.5" font-weight="800" text-anchor="middle">emit</text></g>')
        else:
            n_agents += 1
            ag = find_agent(prog, label)
            uses = list(ag.uses) if ag else []
            tools.update(uses)
            pol = ag.policy if ag else {}
            is_h = bool(pol.get("human_below") or pol.get("require_human") or pol.get("human_always")
                        or pol.get("approvals"))
            is_u = bool(ag and str(ag.returns).startswith("uncertain"))
            human += is_h
            unc += is_u
            short = label.split(".")[-1]
            line2 = (f"uses {uses[0]}" + (f" +{len(uses) - 1}" if len(uses) > 1 else "")) if uses else \
                    (sub if sub and sub != "→ emit" else (ag.role if ag and ag.role else ""))
            col = C_BACK if kind == "branch" else C_AGENT
            shapes.append(f'<g class="rise" {d}>{block3d(X - bw / 2, Y - 25, bw, 50, col, d=D)}'
                          f'<text x="{X:.1f}" y="{Y - 4:.1f}" fill="#fff" font-size="14.5" font-weight="700" text-anchor="middle">{x(clip(short, lab_chars))}</text>'
                          f'<text x="{X:.1f}" y="{Y + 13:.1f}" fill="#fff" fill-opacity=".88" font-size="11" text-anchor="middle">{x(clip(line2, int((bw - 12) / 6.2)))}</text>')
            bx = X + bw / 2
            if kind == "par":
                shapes.append(f'<text x="{X - bw / 2:.1f}" y="{Y - 38:.1f}" fill="{shade(C_AGENT, -.3)}" font-size="11" font-weight="800">PAR</text>')
            if is_u:
                n = pol.get("samples", "")
                shapes.append(f'<rect x="{bx - 54:.1f}" y="{Y - 44:.1f}" width="50" height="17" rx="8.5" fill="{C_CIRC}"/>'
                              f'<text x="{bx - 29:.1f}" y="{Y - 32:.1f}" fill="#fff" font-size="10" font-weight="800" text-anchor="middle">~ ×{n or "N"}</text>')
            if is_h:
                shapes.append(f'<g class="pulse"><rect x="{bx - (112 if is_u else 58):.1f}" y="{Y - 44:.1f}" width="54" height="17" rx="8.5" fill="{C_HUMAN}"/>'
                              f'<text x="{bx - (85 if is_u else 31):.1f}" y="{Y - 32:.1f}" fill="#fff" font-size="10" font-weight="800" text-anchor="middle">⚑ human</text></g>')
            shapes.append("</g>")

    plural = (lambda n, w: f"{n} {w}{'' if n == 1 else 's'}")
    level = prog.risk[0] if getattr(prog, "risk", None) else None
    chips = ([f"{level} risk"] if level else []) + \
        [plural(n_agents, "agent call"), plural(len(tools), "tool"), plural(n_dec, "decision")]
    pols = [a.policy for a in prog.agents.values()]
    if unc:
        chips.append(f"{unc} uncertain")
    if human:
        chips.append(f"{human} human gate{'s' if human > 1 else ''}")
    for s in prog.streams:
        chips.append(f"stream · pulse/{s.bus}")
    if getattr(prog, "circuits", None):
        chips.append(f"{len(prog.circuits)} circuit{'s' if len(prog.circuits) > 1 else ''}")
    if any(pl.get("approvals", 0) >= 2 for pl in pols):
        chips.append("four-eyes")
    if pols and all(pl.get("redact_pii") for pl in pols):
        chips.append("PII masked")
    if any(pl.get("explain") == "evidence" for pl in pols):
        chips.append("explained")
    risk_color = {"high": RED, "limited": GOLD2, "minimal": GREEN}
    right, cx0 = [], 40
    for c in chips:
        w = 16 + len(c) * 7.3
        col = risk_color.get(c.split(" ")[0], GOLD) if c.endswith(" risk") else GOLD
        txt = shade(col, -.3) if c.endswith(" risk") else GOLDTXT
        right.append(f'<rect x="{cx0:.0f}" y="{108}" width="{w:.0f}" height="24" rx="12" fill="{col}" fill-opacity=".12" '
                     f'stroke="{col}" stroke-opacity=".8"/><text x="{cx0 + w / 2:.0f}" y="{125}" fill="{txt}" '
                     f'font-size="12.5" font-weight="{700 if c.endswith(" risk") else 500}" text-anchor="middle">{x(c)}</text>')
        cx0 += w + 10
    pnl = panel(30, top - 6, W - 60, area + 52, PANEL_B, "data flow: every agent call, decision and result, drawn from the program")
    ly = h - 66
    legend = [legend_row([("input", C_GREY), ("agent", C_AGENT), ("branch agent", C_BACK), ("decision", C_CHECK),
                          ("uncertain (sampled)", C_CIRC), ("human gate", C_HUMAN), ("emit", C_CONF)], ly)]
    lx = 40 + sum(34 + len(n) * 7.0 for n in ("input", "agent", "branch agent", "decision", "uncertain (sampled)", "human gate", "emit"))
    legend.append(f'<g transform="translate({lx:.0f},{ly - 3})"><path d="M0 0 L26 0" class="wire"/><text x="34" y="5" fill="{SOFT}" font-size="12.5">data</text>'
                  f'<path d="M84 0 L110 0" class="ctl"/><text x="118" y="5" fill="{SOFT}" font-size="12.5">control</text></g>')
    rel = prog_path.relative_to(ROOT).as_posix()
    legend.append(f'<text x="40" y="{h - 40}" fill="{MUTED}" font-size="12">Drawn automatically from '
                  f'{x(rel)} by tools/make_figures.py, so the figure always matches the code.</text>')
    body = "\n".join(right + [pnl] + paths + shapes + dots + legend)
    return frame(h, app.replace("-", " "), title, desc, body)


# ───────────────────────────── section specs ─────────────────────────────
SECTIONS = {
    "01-objective": (cards, dict(
        caption="1 · Objective", title="Ten objectives, one aim: trustworthy agent systems",
        subtitle="Every objective is enforced by the compiler or the runtime, not left to good intentions.", cols=5, lines=3,
        items=[dict(t="Agent-native", d="No functions: every task is an agent with role, goal, tools, model and policy."),
               dict(t="Readable flows", d="Call agents, run them in parallel, branch, emit. Nothing else."),
               dict(t="Safe before run", d="34 compile-time checks stop unsafe programs before any call."),
               dict(t="Governance", d="Budgets, retries, forbidden attributes and human review in the code."),
               dict(t="Accountability", d="Confidence, provenance and an Ed25519-signed, hash-chained audit log."),
               dict(t="Honest uncertainty", d="uncertain<T> agents are sampled; decisions must check confidence."),
               dict(t="Cost and energy", d="Every call priced in $, ₹, watt-hours and CO₂ before it runs."),
               dict(t="Reuse at scale", d="120 domain packs, modules, MCP, AlgoPulse streams, quantum tools."),
               dict(t="For everyone", d="CLI, Studio, Prompt UI, Python SDK and editor support."),
               dict(t="Trustworthy by evidence", d="Risk levels, fairness and robustness tests, system cards, trust reports.")])),
    "02-principles": (layers, dict(
        caption="2 · Design principles", title="Six principles that shape every program",
        subtitle="From the outside in: what is allowed, who decides, and how it is proved.",
        layers=[("Explicit, never ambient", "An agent has only the tools it declares. Nothing is available by default.", "uses kb.search"),
                ("The stricter rule wins", "Organisation policy and program policy are merged; the stricter value applies.", "algo.config.json"),
                ("Hard rules are deterministic", "Limits that must never break are checked in code, not by a model.", 'contains "BREACH"'),
                ("Scores carry their confidence", "Every branch has a visible, recordable reason.", "x.confidence >= 0.7"),
                ("People stay in the loop", "Low-confidence calls go to a human review queue instead of going out.", "require human"),
                ("One engine, many doors", "CLI, Studio, Prompt UI, SDK and language server run the same compiler.", "algo · studio · ui")])),
    "03-whats-new": (cards, dict(
        caption="3 · What's new in v1.0", title="AlgoLang 1.0: a platform teams can build on, share and deploy",
        subtitle="Every release planned since v0.1 has shipped; 1.0 adds the native runtime and the ecosystem around it.",
        cols=4, lines=3, card_h=128,
        items=[dict(t="Typed messages", d="type Claim { … }: fields checked by the compiler and every answer validated.", tag="E131 · E132"),
               dict(t="AlgoIR & AlgoVM", d="Signed, portable programs run on AlgoLang's own VM; no generated code.", tag="build --ir"),
               dict(t="Packages & registry", d="Signed .algopkg archives, semver, algo.lock, use \"pkg:…\".", tag="algo pkg"),
               dict(t="Studio SSO & roles", d="OpenID Connect sign-in; viewer, reviewer, author and admin roles.", tag="OIDC · RBAC")])),
    "04-get-started": (terminal, dict(
        caption="4 · Get started", title="From install to a governed multi-agent run in minutes",
        subtitle="Offline by default: no API key needed until you add --live.", window="algo — enterprise quick start",
        lines=[("pip install git+https://github.com/drssnaiml1-cell/algolang", "once"),
               ("algo init acme && cd acme", "config, tools, knowledge base, sample program"),
               ('algo domains "triage insurance claims"', "search 120 domain packs"),
               ('algo run pack:insurance.claims_triage --arg "claim=Rear-end collision"', ""),
               ("→ ok · 4 agents · confidence 0.86 · audit chain intact", ""),
               ("algo batch programs/claims_ops.algo --input data/claims.csv --workers 16", ""),
               ("algo review", "human review queue"),
               ("algo audit verify", "every hash chain checked"),
               ("algo studio", "graphical mode  ·  algo ui = prompt mode")])),
    "05-50-programs": (bars, dict(
        caption="5 · Learn by example", title="50 sample programs across 20 sectors, by pattern",
        subtitle="Every program in the PDF is runnable in examples/50-programs/ and runs in CI on every push.",
        bars=[("pipeline", 15, "P15 KYC Onboarding"), ("router", 13, "P17 Claims Triage"), ("fan-out", 9, "P12 Drug Interaction Check"),
              ("par for", 5, "P24 Literature Review"), ("single", 4, "P01 Hello Greeter"), ("committee", 4, "P14 Credit Committee")],
        note="AlgoLang: 50 Sample Programs (PDF, 106 pages): input, code and output in CLI, Studio and Prompt UI.")),
    "06-enterprise-apps": (cards, dict(
        caption="6 · Enterprise applications", title="Twenty-two governed applications, ready to run",
        subtitle="Each has its own org policy, company tools, knowledge base, programs, batch data, behaviour tests and system cards.",
        cols=5, lines=2, card_h=96,
        items=[dict(t="Claims Operations", d="Insurance · FNOL to payout or SIU"),
               dict(t="Hospital Care", d="Healthcare · ER triage, discharge"),
               dict(t="Bank Credit & KYC", d="Banking · committee, sanctions"),
               dict(t="Admissions & OBE", d="Education · fair panel, CO-PO"),
               dict(t="SOC Command", d="Cybersecurity · alerts, PQC, streams"),
               dict(t="Supply Chain Tower", d="Logistics · exceptions, routes"),
               dict(t="Citizen Services", d="Government · grievances, welfare"),
               dict(t="Legal Contract Desk", d="Legal · NDA triage, clause review"),
               dict(t="Algo Trading Desk", d="Markets · risk gate, VaR, streams"),
               dict(t="Quantum Lab", d="Quantum · QAOA verified, circuits"),
               dict(t="LLM & SLM Optimizer", d="AI platform · cascades, graph optimisation"),
               dict(t="ML Model Factory", d="ML & DL · train, compare, drift"),
               dict(t="RL Control Room", d="RL · shielded microgrid dispatch"),
               dict(t="Responsible XAI", d="Shapley, fairness audit, recourse"),
               dict(t="NLP Documents", d="NLP · triage, entities, summaries"),
               dict(t="Bhasha Desk", d="Indian languages · 8 scripts"),
               dict(t="Digital Health", d="NEWS2 · 5,000 patients · stream"),
               dict(t="Network Biology Lab", d="Targets, enrichment, sequences"),
               dict(t="Pump Maintenance", d="Engineering · 1,000 pumps"),
               dict(t="City Operations", d="Smart city · AQI, waste, power"),
               dict(t="Transport Network", d="Detours, signals, demand, buses"),
               dict(t="Quantum AI Lab", d="VQE, kernels, budgets, hardware")])),
    "09-language": (pipeline, dict(
        caption="9 · The language", title="From .algo source to a governed run",
        subtitle="One small grammar; the compiler proves the rules before the runtime executes them.",
        steps=[("Source", "model, tool, agent, flow, stream, circuit and eval declarations", ".algo"),
               ("Parse", "Lark grammar to an abstract syntax tree, with file and line for every node", "grammar.lark"),
               ("Check", "34 rules: agents only, declared tools, types, risk-level safeguards, locked packages", "E100–E133"),
               ("Generate", "Plain Python that calls the runtime; readable and testable", "algoc.py"),
               ("Run", "Policies, budgets, sampling, human gate and audit for every agent call", "algoruntime.py")])),
    "10-governance": (layers, dict(
        caption="10 · Governance", title="Defence in depth for every agent call",
        subtitle="Each layer can stop a call; every outcome, allowed or blocked, is written to the signed audit chain.",
        layers=[("Organisation policy", "forbidden attributes, allowed tools, caps, review threshold, pinned MCP servers", "algo.config.json"),
                ("Compile-time checks", "unsafe programs never start; high-risk programs must carry every safeguard", "E100–E133"),
                ("Privacy and fencing", "personal data masked, protected values withheld, untrusted tool output fenced", "redact pii"),
                ("Budgets and sampling", "tokens, $, ₹ and Wh priced before the call; uncertain agents sampled", "samples 5"),
                ("Explanation and people", "grounded reasons with evidence; review queue with four-eyes approval", "require approvals 2"),
                ("Signed audit", "Ed25519 signatures over a SHA-256 chain; retention keeps it verifiable", "algo audit verify")])),
    "11-sdk": (pipeline, dict(
        caption="11 · Python SDK", title="The same engine from Python",
        subtitle="import algolang — every mode (CLI, Studio, Prompt UI) is built on this API.",
        steps=[("Configure", "Org policy in code: forbidden attributes, review threshold", "al.configure(…)"),
               ("Find", "Search 120 domain packs by plain-English need", "al.domains.search"),
               ("Run", "Values, confidence, provenance, stats, audit path", "prog.run(…)"),
               ("Scale", "Thousands of records under one concurrency limit", "run_batch(workers=16)"),
               ("Oversee", "Approve or reject queued items, verify audit chains", "al.review · al.audit")])),
    "12-developers": (cards, dict(
        caption="12 · For developers", title="Three tracks, one test suite",
        subtitle="DEVELOPER_GUIDE.md walks each track; make check runs ruff, pytest and a lint of every .algo file.",
        cols=3, lines=3, card_h=128,
        items=[dict(t="Application developers", d="SDK, company tools as Python functions, *.algotest.json behaviour tests, algo dev ci.", tag="algo dev ci"),
               dict(t="Language contributors", d="Architecture, recipes for new syntax, error codes, tools and packs, the test suite.", tag="make check"),
               dict(t="Maintainers", d="CI on Linux, macOS and Windows, releases from a button, the website and the container.", tag="Actions → Release")])),
    "13-roadmap": (timeline, dict(
        caption="13 · Roadmap", title="Where AlgoLang has been, and where it is going",
        subtitle="Every planned release has shipped, one at a time, each with tests, CI, documentation and figures.",
        versions=[("v0.1", "agents, flows, policies", "done"), ("v0.2", "enterprise, 120 packs, SDK", "done"),
                  ("v0.3", "uncertainty, evals, MCP, LSP", "done"), ("v0.3.2–3", "quantum tools and circuits", "done"),
                  ("v0.3.4", "AlgoPulse™, live figures", "done"), ("v0.4", "Trustworthy AI, LLM & SLM graphs", "done"),
                  ("v0.5", "ten large-scale domain apps", "done"), ("v0.6", "Quantum AI on hardware", "done"),
                  ("v0.7", "Interoperability", "done"),
                  ("v1.0", "native runtime, ecosystem", "current")])),
    "14-layout": (cards, dict(
        caption="14 · Repository layout", title="What lives where",
        subtitle="Compiler and runtime at the root; libraries, applications and documentation in their own folders.",
        cols=3, lines=3, card_h=122,
        items=[dict(t="Compiler & runtime", d="grammar.lark, algoc.py, algoruntime.py, algoeval.py, algolsp.py", tag="core"),
               dict(t="Trust layer", d="algotrust.py (privacy, fencing, signing), algoassure.py (cards, reports, evidence)", tag="v0.4"),
               dict(t="Engines", d="algoir.py (AlgoVM), algopkg.py, algoauth.py, algoserve.py, algoqpu.py, algopulse.py", tag="engines"),
               dict(t="Modes", d="algoshell, algostudio, algoprompt.html, algoagent, the algo command", tag="doors"),
               dict(t="Libraries & docs", d="packs/ (120 domain packs), examples/, docs/, guides, tests/, tools/, CI", tag="reuse"),
               dict(t="Applications", d="enterprise-apps/: 22 governed apps with tools, data, tests and system cards", tag="apps")])),
    "15-author": (cards, dict(
        caption="15 · Author and licence", title="Designed in Hyderabad by AlgoProfessor AI R&D Solutions",
        cols=3, lines=3, card_h=118,
        items=[dict(t="Dr. S. Satyanarayana", d="Ph.D., PDF (AI) · Founder, CEO & Chief Agentic AI Scientist", n="✦"),
               dict(t="AlgoProfessor AI R&D", d="www.algoprofessor.com · ceo@algoprofessor.com", n="✦"),
               dict(t="Apache License 2.0", d="Open source. Contributions welcome: CONTRIBUTING.md and the Code of Conduct.", n="✦")])),
}


def realtime_figure():
    """§7: AlgoPulse™, drawn by hand-tuned coordinates, in the 3D-block style."""
    css = (".lane { animation: slide 3s linear infinite; } .lane2 { animation-duration: 2.4s; } .lane3 { animation-duration: 3.6s; } "
           "@keyframes slide { from { transform: translateX(-56px); } to { transform: none; } }")
    h = 500
    p = []
    p.append(panel(28, 108, 222, 292, PANEL_G, "producers"))
    p.append(panel(300, 108, 640, 292, PANEL_B, "AlgoPulse™ bus and the stream block"))
    p.append(panel(966, 108, 290, 292, "#FBF3E4", "result topics"))
    p.append('<defs><path id="i1" d="M220 188 C 268 188, 268 224, 316 224"/><path id="i2" d="M220 270 L 316 270"/>'
             '<path id="i3" d="M220 352 C 268 352, 268 316, 316 316"/><path id="m" d="M606 270 L 660 270"/>'
             '<path id="o1" d="M922 270 C 950 270, 950 180, 984 180"/><path id="o2" d="M922 270 L 984 270"/>'
             '<path id="o3" d="M922 270 C 950 270, 950 360, 984 360"/></defs>')
    p.append('<use href="#i1" class="wire"/><use href="#i2" class="wire"/><use href="#i3" class="wire"/><use href="#m" class="wire"/>'
             f'<use href="#o1" class="wire" style="stroke:{GREEN}"/><use href="#o2" class="wire"/><use href="#o3" class="wire" style="stroke:{RED}"/>')
    for i, ((t, s), col) in enumerate(zip([("Order system", "order intents"), ("SIEM / EDR", "security alerts"),
                                            ("Apps & sensors", "claims · tickets · IoT")], (C_GREY, C_GREY, C_GREY))):
        y = 162 + i * 82
        p.append(block3d(44, y, 168, 52, col, d=8, front="#F4F1EA") +
                 f'<text x="60" y="{y + 23}" fill="{INK}" font-size="15" font-weight="700">{x(t)}</text>'
                 f'<text x="60" y="{y + 41}" fill="{SOFT}" font-size="12">{x(s)}</text>')
    p.append(block3d(316, 152, 280, 232, C_BACK, d=10, front=shade(C_BACK, .88)) +
             f'<rect x="316" y="152" width="280" height="40" fill="{C_BACK}"/>'
             f'<text x="332" y="178" fill="#fff" font-size="17" font-weight="800">AlgoPulse™ bus</text>'
             f'<text x="332" y="210" fill="{SOFT}" font-size="12">append-only · durable · numbered offsets</text>')
    for j, cls in enumerate(["lane", "lane lane2", "lane lane3"]):
        y = 222 + j * 40
        p.append(f'<rect x="332" y="{y}" width="246" height="28" rx="4" fill="#fff" stroke="{shade(C_BACK, .4)}"/>')
        cells = "".join(f'<rect x="{344 + k * 56}" y="{y + 5}" width="44" height="18" rx="3" fill="{C_BACK}" fill-opacity="{0.95 - k * 0.17:.2f}"/>'
                        for k in range(5))
        p.append(f'<g><svg x="332" y="{y}" width="246" height="28" viewBox="332 {y} 246 28" overflow="hidden">'
                 f'<g class="{cls}">{cells}</g></svg></g>')
    p.append(f'<text x="332" y="358" fill="{SOFT}" font-size="12">orders.intent · soc.alerts · …</text>'
             f'<text x="332" y="374" fill="{SOFT}" font-size="12">local folder, or algo pulse serve (token)</text>')
    p.append(block3d(660, 152, 252, 232, C_AGENT, d=10, front=shade(C_AGENT, .88)) +
             f'<rect x="660" y="152" width="252" height="40" fill="{C_AGENT}"/>'
             f'<text x="676" y="178" fill="#fff" font-size="17" font-weight="800">stream block</text>'
             f'<text x="676" y="210" fill="{SOFT}" font-size="12">consumer group · max in flight 8</text>'
             f'<text x="676" y="232" fill="{INK}" font-size="12.5" class="mono">map order = event.order</text>'
             f'<text x="676" y="250" fill="{INK}" font-size="12.5" class="mono">key event.order_id</text>'
             f'<rect x="676" y="262" width="220" height="50" rx="6" fill="#fff" stroke="{C_AGENT}" stroke-opacity=".6"/>'
             f'<text x="688" y="283" fill="{INK}" font-size="13.5" font-weight="700">flow main → agents</text>'
             f'<text x="688" y="301" fill="{SOFT}" font-size="12">policies · budgets · human gate</text>'
             f'<text x="676" y="334" fill="{SOFT}" font-size="12">audit chain + trace per event</text>'
             f'<text x="676" y="352" fill="{SOFT}" font-size="12">dedupe by key · at-least-once</text>'
             f'<text x="676" y="370" fill="{SOFT}" font-size="12">offset committed after results</text>')
    for k, (t, s, c) in enumerate([("orders.decisions", "ok · completed decisions", C_CONF),
                                   ("orders.review", "escalated · a person decides", C_HUMAN),
                                   ("orders.dlq", "invalid · blocked · failed", C_CHECK)]):
        y = 152 + k * 90
        p.append(block3d(988, y, 244, 56, c, d=8) +
                 f'<text x="1004" y="{y + 24}" fill="#fff" font-size="15" font-weight="700">{x(t)}</text>'
                 f'<text x="1004" y="{y + 43}" fill="#fff" fill-opacity=".9" font-size="12">{x(s)}</text>')
    for pid, dl, col in [("i1", 0, None), ("i2", .5, None), ("i3", .9, None), ("m", .2, None),
                         ("o1", 0, C_CONF), ("o2", .45, None), ("o3", .9, C_CHECK)]:
        p.append(dot(pid, dl, 1.3, col))
    p.append(f'<text x="40" y="{h - 72}" fill="{SOFT}" font-size="13">Nothing to install beyond AlgoLang. The compiler checks every stream (E122): '
             f'the flow and its inputs exist, mappings read from the event,</text>'
             f'<text x="40" y="{h - 54}" fill="{SOFT}" font-size="13">and no result topic is the source topic. Every event ends in exactly one result topic.</text>')
    return frame(h, "7 · Real-time events", "AlgoPulse™: AlgoLang's built-in event engine",
                 "algo stream program.algo --pulse   ·   algo pulse serve   ·   algo pulse topics", "\n".join(p), css)


def quantum_figure():
    """§8: Quantum AI, in the style of the AlgoLang paper's figure: (a) budget, run, mitigate and verify;
    (b) provenance, post-quantum signing and replay."""
    h = 930
    p = []

    def blk(x0, y0, w, hh, col, title, sub="", n=1, tc="#fff"):
        out = "".join(block3d(x0 - k * 7, y0 + k * 7, w, hh, col, d=9) for k in range(n - 1, 0, -1))
        out += block3d(x0, y0, w, hh, col, d=9)
        out += f'<text x="{x0 + w / 2:.1f}" y="{y0 + hh / 2 + (0 if sub else 5):.1f}" fill="{tc}" font-size="13.5" font-weight="700" text-anchor="middle">{x(title)}</text>'
        if sub:
            out += f'<text x="{x0 + w / 2:.1f}" y="{y0 + hh / 2 + 16:.1f}" fill="{tc}" fill-opacity=".9" font-size="11" text-anchor="middle">{x(sub)}</text>'
        return out

    def note(x0, y0, lines, anchor="start", col=None, size=11.5):
        return "".join(f'<text x="{x0}" y="{y0 + i * 15}" fill="{col or SOFT}" font-size="{size}" text-anchor="{anchor}">{x(t)}</text>'
                       for i, t in enumerate(lines))

    # (a) outer panel and its two inner panels
    p.append(panel(24, 112, W - 48, 470, "#FFFFFF", ""))
    p.append(f'<text x="40" y="136" fill="{INK}" font-size="15" font-weight="700">(a) Quantum AI: a quantum answer is budgeted, mitigated and verified before an agent acts</text>')
    p.append(f'<rect x="222" y="150" width="1020" height="168" rx="10" fill="{PANEL_B}"/>'
             f'<text x="880" y="172" fill="{SOFT}" font-size="13" font-style="italic">before the run: budget, circuit, backend</text>')
    p.append(f'<rect x="222" y="336" width="1020" height="196" rx="10" fill="{PANEL_G}"/>'
             f'<text x="240" y="358" fill="{SOFT}" font-size="13" font-style="italic">after the run: verify and score</text>')
    # problem box
    p.append(f'<rect x="44" y="160" width="160" height="170" rx="8" fill="#F1E9D6" stroke="{RULE}"/>')
    for k, t in enumerate(("QUBO", "Hamiltonian", "search")):
        p.append(blk(62, 180 + k * 46, 100, 32, C_GREY, t, tc=INK if False else "#fff"))
    p.append(f'<text x="124" y="350" fill="{INK}" font-size="13" text-anchor="middle">problem</text>')
    # before the run
    p.append(blk(250, 200, 92, 70, C_AGENT, "uncertain", "agent"))
    p.append(blk(392, 200, 92, 70, C_CHECK, "preflight", "QPU budget"))
    p.append(note(438, 294, ["qubits ≤ limit"], "middle"))
    p.append(blk(548, 200, 100, 70, C_CIRC, "circuit", "QAOA · VQE · Grover", n=2))
    for k, (t, s) in enumerate([("exact state vector", ""), ("noisy simulator", "device profile"),
                                ("IBM · Braket · Azure", "OpenQASM 2.0, one config line")]):
        p.append(blk(820, 186 + k * 42, 196, 32, C_BACK, t))
        if s:
            p.append(f'<text x="1036" y="{186 + k * 42 + 21}" fill="{SOFT}" font-size="11">{x(s)}</text>')
    # after the run (right to left)
    p.append(blk(1110, 420, 96, 70, C_GREY, "shot", "counts"))
    p.append(blk(940, 420, 96, 70, C_MITI, "mitigation", "", n=3))
    p.append(note(968, 516, ["readout inverse,", "ZNE at λ = 1, 3, 5"], "middle"))
    p.append(blk(770, 420, 96, 70, C_CHECK, "verification", ""))
    p.append(note(818, 516, ["exact optimum", "or proven bound"], "middle"))
    p.append(f'<rect x="578" y="410" width="140" height="86" rx="10" fill="#fff" stroke="{C_AGENT}" stroke-width="1.6"/>' +
             "".join(f'<text x="648" y="{434 + i * 19}" fill="{shade(C_AGENT, -.35)}" font-size="13" font-weight="800" text-anchor="middle">{t}</text>'
                     for i, t in enumerate(("VERIFIED", "BOUNDED", "UNCHECKED", "GAP"))))
    p.append(blk(420, 420, 96, 70, C_CONF, "confidence", "c = b · F"))
    p.append(f'<circle cx="340" cy="455" r="20" fill="#fff" stroke="#2F3B52" stroke-width="1.4"/>'
             f'<text x="340" y="461" fill="{INK}" font-size="17" font-weight="700" text-anchor="middle">≥</text>')
    p.append(f'<rect x="232" y="390" width="62" height="28" rx="14" fill="{shade(C_CONF, .8)}" stroke="{C_CONF}" stroke-width="1.4"/>'
             f'<text x="263" y="409" fill="{shade(C_CONF, -.4)}" font-size="12.5" font-weight="700" text-anchor="middle">emit</text>'
             f'<rect x="232" y="490" width="62" height="28" rx="14" fill="{shade(C_HUMAN, .8)}" stroke="{C_HUMAN}" stroke-width="1.4"/>'
             f'<text x="263" y="509" fill="{shade(C_HUMAN, -.45)}" font-size="12.5" font-weight="700" text-anchor="middle">person</text>')
    # wires (paths with ids for the moving dots)
    wires = [("q0", "M204 245 L240 238"), ("q1", "M351 235 L383 235"), ("q2", "M493 235 L539 235"),
             ("q3", "M657 235 C 740 235, 740 202, 811 202"), ("q4", "M657 235 C 740 235, 740 244, 811 244"),
             ("q5", "M657 235 C 740 235, 740 286, 811 286"),
             ("q6", "M1010 304 C 1060 350, 1150 360, 1158 410"), ("q7", "M1101 455 L1045 455"),
             ("q8", "M931 455 L875 455"), ("q9", "M761 455 L727 455"), ("q10", "M578 455 L525 455"),
             ("q11", "M411 455 L364 455"), ("q12", "M322 445 L298 410"), ("q13", "M322 465 L298 494")]
    for pid, d_ in wires:
        p.append(f'<path id="{pid}" d="{d_}" class="wire"/>')
    p.append(f'<path d="M438 270 L438 280 M438 300 C 438 360, 760 360, 812 410" class="ctl"/>'
             f'<polygon points="438,312 446,320 438,328 430,320" fill="{C_CONF}"/>'
             f'<text x="560" y="382" fill="{shade(C_CIRC, -.2)}" font-size="11.5" font-style="italic">classical reference</text>')
    for i, pid in enumerate(["q0", "q1", "q2", "q4", "q6", "q7", "q8", "q9", "q10", "q11"]):
        p.append(dot(pid, i * 0.32, 1.2))
    p.append(legend_row([("Problem, counts", C_GREY), ("Agent", C_AGENT), ("Check", C_CHECK), ("Circuit", C_CIRC),
                         ("Backend", C_BACK), ("Error mitigation", C_MITI), ("Confidence", C_CONF), ("Human review", C_HUMAN)], 560, 44))
    # big arrow between the panels
    p.append(f'<path d="M610 590 L670 590 L670 604 L690 604 L640 628 L590 604 L610 604 Z" fill="{C_GREY}" class="pulse"/>'
             f'<text x="704" y="612" fill="{INK}" font-size="13">every run leaves a record</text>')
    # (b) provenance
    p.append(panel(24, 640, W - 48, 218, "#FFFFFF", ""))
    p.append(f'<text x="40" y="664" fill="{INK}" font-size="15" font-weight="700">(b) Provenance, post-quantum signing and replay</text>')
    p.append(blk(60, 712, 90, 64, C_GREY, "run", "record"))
    p.append(f'<rect x="196" y="686" width="380" height="110" rx="8" fill="#F1E9D6" stroke="{RULE}"/>' +
             note(386, 714, ["backend, device, calibration, depth, shots,", "job id, QPU seconds and cost, fidelity,",
                             "status, confidence"], "middle", INK, 13))
    p.append(blk(640, 712, 96, 64, C_BACK, "hash chain", "", n=2))
    p.append(f'<text x="684" y="808" fill="{INK}" font-size="13" text-anchor="middle" font-style="italic">h(i) = H( h(i−1) ‖ r(i) )</text>')
    p.append(blk(810, 712, 96, 64, C_CIRC, "signature", ""))
    p.append(f'<text x="858" y="808" fill="{INK}" font-size="12.5" text-anchor="middle">Ed25519 + ML-DSA-65</text>')
    p.append(blk(980, 712, 96, 64, C_CONF, "replay", ""))
    p.append(f'<text x="1028" y="808" fill="{INK}" font-size="12.5" text-anchor="middle">recorded counts, no QPU</text>')
    for pid, d_ in [("r0", "M159 744 L188 744"), ("r1", "M576 744 L631 744"), ("r2", "M745 744 L801 744"), ("r3", "M915 744 L971 744")]:
        p.append(f'<path id="{pid}" d="{d_}" class="wire"/>')
        p.append(dot(pid, int(pid[1]) * 0.4, 1.2))
    p.append(legend_row([("Record", C_GREY), ("Chaining", C_BACK), ("Signing", C_CIRC), ("Reuse", C_CONF)], 842, 44))
    return frame(h, "8 · Quantum AI", "Quantum answers are budgeted, mitigated and verified",
                 "Every run is checked before an agent acts, and every run is recorded, signed and replayable.", "\n".join(p))


def architecture_figure():
    """The README's overview: four layers, in the 3D-block style (replaces the Mermaid chart)."""
    h = 940
    p = []

    def blk(x0, y0, w, hh, col, title, sub="", front=None, tc="#fff"):
        out = block3d(x0, y0, w, hh, col, d=9, front=front)
        dy = -2 if sub else 5
        out += f'<text x="{x0 + w / 2:.1f}" y="{y0 + hh / 2 + dy:.1f}" fill="{tc}" font-size="14.5" font-weight="700" text-anchor="middle">{x(title)}</text>'
        if sub:
            out += f'<text x="{x0 + w / 2:.1f}" y="{y0 + hh / 2 + 15:.1f}" fill="{tc}" fill-opacity=".9" font-size="11.5" text-anchor="middle">{x(sub)}</text>'
        return out

    def wire(pid, d_, cls="wire", dly=0.0):
        p.append(f'<path id="{pid}" d="{d_}" class="{cls}"/>')
        if cls == "wire":
            p.append(dot(pid, dly, 1.3))

    # ① five ways in
    p.append(panel(30, 112, W - 60, 128, PANEL_B, "① Five ways in, one engine"))
    for i, (t, s) in enumerate([("algo CLI", "terminal"), ("Studio", "graphical mode"), ("Prompt UI", "plain-English mode"),
                                ("Python SDK", "import algolang"), ("VS Code · LSP", "editor support")]):
        p.append(blk(70 + i * 236, 150, 196, 58, C_BACK, t, s))
    # big arrows between layers
    for y0 in (244, 418):
        p.append(f'<path d="M624 {y0} L656 {y0} L656 {y0 + 12} L670 {y0 + 12} L640 {y0 + 30} L610 {y0 + 12} L624 {y0 + 12} Z" fill="{C_GREY}" class="pulse"/>')
    # ② compiler
    p.append(panel(30, 282, W - 60, 132, "#FBF3E4", "② Compiler · algoc.py: unsafe programs never run"))
    xs = [70, 290, 510, 730, 990]
    items = [(".algo source", "agents · flows · policies", C_GREY, "#F4F1EA", INK), ("Lark grammar", "grammar.lark", C_AGENT, None, "#fff"),
             ("AST", "file and line per node", C_AGENT, None, "#fff"), ("Checker", "E100–E137", C_CHECK, None, "#fff"),
             ("Python code", "calls the runtime", C_CONF, None, "#fff")]
    for i, (t, s, c, fr, tc) in enumerate(items):
        w = 196 if i < 4 else 210
        p.append(blk(xs[i], 322, w, 58, c, t, s, front=fr, tc=tc))
        if i < 4:
            wire(f"c{i}", f"M{xs[i] + 196 + 11} 351 L{xs[i + 1] - 6} 351", dly=i * 0.3)
    # ③ runtime
    p.append(panel(30, 456, W - 60, 224, PANEL_G, "③ Runtime · algoruntime.py: every call governed"))
    p.append(blk(70, 540, 200, 66, C_GREY, "policies · budgets", "$ · ₹ · Wh · CO₂", front="#F4F1EA", tc=INK))
    p.append(blk(350, 540, 170, 66, C_AGENT, "agent call", "tools · model · policy"))
    p.append(f'<polygon points="{684},{545} {734},{595} {684},{645} {634},{595}" fill="{shade(C_CHECK, -.3)}"/>'
             f'<polygon points="680,541 730,591 680,641 630,591" fill="{C_CHECK}" stroke="{shade(C_CHECK, -.35)}"/>'
             f'<text x="680" y="588" fill="#fff" font-size="12.5" font-weight="700" text-anchor="middle">confidence</text>'
             f'<text x="680" y="604" fill="#fff" font-size="12.5" font-weight="700" text-anchor="middle">≥ gate?</text>')
    p.append(blk(860, 494, 170, 54, C_CONF, "emit", "result goes out"))
    p.append(blk(860, 618, 170, 54, C_HUMAN, "review queue", "a person decides"))
    p.append(blk(1060, 556, 160, 70, C_BACK, "audit log", "hash-chained, signed"))
    wire("r0", "M279 573 L341 573", dly=0)
    wire("r1", "M529 573 L622 588", dly=.4)
    wire("r2", "M720 572 C 780 540, 800 521, 851 521", dly=.8)
    wire("r3", "M720 610 C 780 640, 800 645, 851 645", dly=1.1)
    p.append(f'<text x="790" y="528" fill="{shade(C_CONF, -.35)}" font-size="12" font-weight="700">yes</text>'
             f'<text x="790" y="662" fill="{shade(C_HUMAN, -.45)}" font-size="12" font-weight="700">no</text>')
    wire("r4", "M435 532 C 435 470, 1140 470, 1140 546", cls="ctl")
    p.append(f'<text x="790" y="482" fill="{shade(C_CIRC, -.2)}" font-size="11.5" font-style="italic">every call is recorded</text>')
    # ③ ⇄ ④
    p.append(f'<path d="M640 688 L640 720" stroke="#2F3B52" stroke-width="2.2" marker-start="url(#arr)" marker-end="url(#arr)"/>')
    # ④ connected systems
    p.append(panel(30, 726, W - 60, 124, "#F3EEF9", "④ Connected systems"))
    for i, (t, s, c) in enumerate([("Claude · mock · replay", "models", C_CIRC), ("MCP tool servers", "pinned and fenced", C_CIRC),
                                   ("AlgoPulse™", "real-time events", C_MITI), ("Quantum tools", "simulator · Qiskit", C_CIRC)]):
        p.append(blk(70 + i * 292, 764, 250, 58, c, t, s))
    p.append(legend_row([("source", C_GREY), ("doors", C_BACK), ("compile and run", C_AGENT), ("check", C_CHECK),
                         ("output", C_CONF), ("human review", C_HUMAN), ("connected systems", C_CIRC), ("events", C_MITI)], 878, 44))
    return frame(h, "AlgoLang at a glance", "Five ways in, one compiler, one governed runtime",
                 "Every program passes the same checks and every agent call the same policies, whatever door it came through.",
                 "\n".join(p))


def pulse_sequence_figure():
    """§7: how one event is handled, as lifelines with 3D headers (replaces the Mermaid sequence diagram)."""
    h = 760
    p = []
    parts = [("Order system", C_GREY), ("AlgoPulse bus", C_BACK), ("algo stream", C_AGENT), ("flow main", C_AGENT),
             ("Result topics", C_CONF), ("Audit log", C_BACK)]
    subs = ["producer", "orders.intent", "consumer group", "agents", "decisions · review · dlq", "hash-chained"]
    xs = [110 + i * 212 for i in range(6)]
    for i, ((t, c), s) in enumerate(zip(parts, subs)):
        X = xs[i]
        p.append(f'<line x1="{X}" y1="182" x2="{X}" y2="{h - 104}" stroke="{c}" stroke-width="2" stroke-dasharray="4 5" stroke-opacity=".7"/>')
        fr = "#F4F1EA" if c == C_GREY else None
        tc = INK if c == C_GREY else "#fff"
        p.append(block3d(X - 84, 120, 168, 56, c, d=8, front=fr) +
                 f'<text x="{X}" y="{144}" fill="{tc}" font-size="14.5" font-weight="700" text-anchor="middle">{x(t)}</text>'
                 f'<text x="{X}" y="{161}" fill="{tc}" fill-opacity=".9" font-size="11.5" text-anchor="middle">{x(s)}</text>')
    steps = [(0, 1, "JSON event ORD-1001 (SELL 2 lots NIFTY …)", "wire", None),
             (1, 2, "read from the group's committed offset", "wire", None),
             (2, 2, "decode JSON · map inputs · skip duplicate keys", "self", None),
             (2, 3, "run flow (policies, budgets, sampling)", "wire", None),
             (3, 5, "one hash-chained record per agent call", "wire", None),
             (3, 2, "outputs · confidence · escalations · cost", "ctl", None),
             (2, 4, "ok → orders.decisions", "wire", C_CONF),
             (2, 4, "escalated (human gate) → orders.review", "wire", C_HUMAN),
             (2, 4, "invalid, blocked or failed → orders.dlq", "wire", C_CHECK),
             (2, 1, "commit the group's offset (only after results are written)", "wire", None)]
    y = 214
    for n, (a, b, label, kind, col) in enumerate(steps, 1):
        X1, X2 = xs[a], xs[b]
        pid = f"s{n}"
        if kind == "self":
            p.append(f'<path id="{pid}" d="M{X1 + 4} {y - 6} C {X1 + 70} {y - 6}, {X1 + 70} {y + 22}, {X1 + 8} {y + 22}" class="wire"/>')
            tx, anchor = X1 + 78, "start"
            y += 14
        else:
            off = 4 if X2 > X1 else -4
            st = f' style="stroke:{col}"' if col else ""
            p.append(f'<path id="{pid}" d="M{X1 + off} {y} L{X2 - off * 2} {y}" class="{kind}"{st}/>')
            tx, anchor = (X1 + 16, "start") if X2 > X1 else (X1 - 16, "end")
        if kind != "ctl":
            p.append(dot(pid, (n * 0.33) % 3, 1.4, col))
        lab_y = y - 10
        bx = X1 - 8
        by = y - 8 if kind != "self" else y - 14
        p.append(block3d(bx, by, 16, 16, col or C_GREY, d=4) +
                 f'<text x="{bx + 8}" y="{by + 12}" fill="#fff" font-size="10" font-weight="800" text-anchor="middle">{n}</text>')
        p.append(f'<text x="{tx:.0f}" y="{lab_y}" fill="{INK}" font-size="12.5" text-anchor="{anchor}">{x(label)}</text>')
        if n == 7:
            alt_top = y - 34
        if n == 9:
            alt_bot = y + 30
        if n in (6, 9):
            y += 8
        y += 44
    p.append(f'<rect x="{xs[2] - 40}" y="{alt_top}" width="{xs[4] - xs[2] + 80}" height="{alt_bot - alt_top}" rx="8" fill="none" stroke="#8C8C8C" stroke-dasharray="6 4"/>'
             f'<text x="{xs[4] + 34}" y="{alt_bot - 8}" fill="{SOFT}" font-size="12" font-style="italic" text-anchor="end">alt: exactly one result topic per event</text>')
    p.append(legend_row([("producer", C_GREY), ("bus and audit", C_BACK), ("stream and flow", C_AGENT), ("ok", C_CONF),
                         ("escalated", C_HUMAN), ("dead letter", C_CHECK)], h - 70, 44))
    return frame(h, "7 · Real-time events", "How one event is handled",
                 "From the producer to exactly one result topic; the offset moves only after the results are written.", "\n".join(p))


def _blk(x0, y0, w, hh, col, title, sub="", front=None, tc="#fff", size=14):
    out = block3d(x0, y0, w, hh, col, d=9, front=front)
    lines = sub if isinstance(sub, list) else ([sub] if sub else [])
    dy = 5 - 8 * len(lines)
    out += f'<text x="{x0 + w / 2:.1f}" y="{y0 + hh / 2 + dy:.1f}" fill="{tc}" font-size="{size}" font-weight="700" text-anchor="middle">{x(title)}</text>'
    for i, s in enumerate(lines):
        out += (f'<text x="{x0 + w / 2:.1f}" y="{y0 + hh / 2 + dy + 17 + i * 14:.1f}" fill="{tc}" fill-opacity=".9" '
                f'font-size="11.5" text-anchor="middle">{x(s)}</text>')
    return out


def _diamond(cx, cy, r, col, lines):
    out = (f'<polygon points="{cx + 4},{cy - r + 4} {cx + r + 4},{cy + 4} {cx + 4},{cy + r + 4} {cx - r + 4},{cy + 4}" fill="{shade(col, -.3)}"/>'
           f'<polygon points="{cx},{cy - r} {cx + r},{cy} {cx},{cy + r} {cx - r},{cy}" fill="{col}" stroke="{shade(col, -.35)}"/>')
    y0 = cy - (len(lines) - 1) * 7 + 4
    for i, t in enumerate(lines):
        out += f'<text x="{cx}" y="{y0 + i * 14}" fill="#fff" font-size="11.5" font-weight="700" text-anchor="middle">{x(t)}</text>'
    return out


def quantum_apps_figure():
    """§8: the shape shared by the four quantum applications (replaces the Mermaid chart)."""
    h = 520
    p = [panel(30, 112, W - 60, 330, PANEL_B, "every quantum application follows the same governed path")]
    p.append(_blk(60, 250, 150, 66, C_GREY, "Business", ["problem"], front="#F4F1EA", tc=INK))
    p.append(_blk(250, 250, 170, 66, C_CIRC, "Quantum model", ["QUBO · circuit", "amplitude estimation"]))
    p.append(_blk(460, 250, 160, 66, C_BACK, "Quantum tool", ["shots · max qubits"]))
    p.append(_diamond(740, 283, 74, C_CHECK, ["Classical check", "exact optimum", "feasibility", "error bound"]))
    p.append(_blk(900, 160, 160, 62, C_AGENT, "Agent review", ["uncertain<score>"]))
    p.append(_blk(1090, 160, 140, 62, C_HUMAN, "person", ["approves"]))
    p.append(_blk(900, 340, 180, 62, C_MITI, "Classical fallback", ["or escalation"]))
    p.append(_blk(500, 360, 130, 52, C_GREY, "audit log", "", front="#F4F1EA", tc=INK))
    wires = [("a0", "M219 283 L241 283"), ("a1", "M429 283 L451 283"), ("a2", "M629 283 L660 283"),
             ("a3", "M790 240 C 830 200, 850 191, 891 191"), ("a4", "M1069 191 L1081 191"),
             ("a5", "M790 326 C 830 360, 850 371, 891 371"), ("a6", "M540 316 L555 351")]
    for i, (pid, d_) in enumerate(wires):
        p.append(f'<path id="{pid}" d="{d_}" class="wire"/>' + dot(pid, i * 0.3, 1.2))
    p.append(f'<text x="822" y="196" fill="{shade(C_CONF, -.35)}" font-size="12" font-weight="800">VERIFIED</text>'
             f'<text x="690" y="424" fill="{shade(C_CHECK, -.35)}" font-size="12" font-weight="800">GAP · INFEASIBLE · BREACH</text>')
    p.append(legend_row([("problem, record", C_GREY), ("quantum model", C_CIRC), ("quantum tool", C_BACK), ("classical check", C_CHECK),
                         ("agent", C_AGENT), ("human", C_HUMAN), ("fallback", C_MITI)], 464, 44))
    return frame(h, "8 · Quantum applications", "Four quantum applications, one governed path",
                 "No quantum answer reaches an agent until a classical check has verified it.", "\n".join(p))


def call_lifecycle_figure():
    """Governance: what happens on every agent call (replaces the Mermaid chart)."""
    h = 600
    p = [panel(30, 112, W - 60, 408, PANEL_G, "every agent call, in order; any check can stop it")]
    p.append(_blk(50, 246, 120, 56, C_AGENT, "call", ["Agent(x)"]))
    ys = 274
    checks = [(260, ["forbidden", "attribute?"], "yes"), (420, ["tool allowed", "and granted?"], "no"),
              (580, ["tokens · $ · Wh", "within budget?"], "no"), (740, ["cached?"], None)]
    for cx, lines, stop in checks:
        p.append(_diamond(cx, ys, 56, C_CHECK, lines))
    p.append(_blk(820, 170, 170, 64, C_CIRC, "model call", ["samples N for", "uncertain types"]))
    p.append(_blk(1030, 170, 170, 64, C_BACK, "confidence", ["model × agreement"]))
    p.append(_diamond(1110, 340, 58, C_HUMAN, ["confidence", "≥ human gate?"]))
    p.append(_blk(860, 430, 170, 56, C_CONF, "value", ["+ provenance"]))
    p.append(_blk(1060, 430, 150, 56, C_HUMAN, "review queue", ["a person decides"]))
    p.append(_blk(230, 410, 220, 56, C_CHECK, "blocked", ["policy violation"]))
    p.append(_blk(540, 410, 200, 64, C_GREY, "audit log", ["prev → hash"], front="#F4F1EA", tc=INK))
    wires = [("w0", "M179 274 L196 274", "wire"), ("w1", "M316 274 L356 274", "wire"), ("w2", "M476 274 L516 274", "wire"),
             ("w3", "M636 274 L676 274", "wire"), ("w4", "M780 240 C 790 210, 800 202, 811 202", "wire"),
             ("w5", "M999 202 L1021 202", "wire"), ("w6", "M1115 243 L1112 274", "wire"),
             ("w7", "M796 274 C 960 274, 1000 340, 1044 340", "wire"),
             ("w8", "M1080 386 C 1040 420, 1040 430, 1039 438", "wire"), ("w9", "M1124 398 L1130 421", "wire"),
             ("s1", "M260 330 L300 401", "wire"), ("s2", "M420 330 L370 401", "wire"), ("s3", "M580 330 C 560 380, 470 400, 459 420", "wire"),
             ("l1", "M459 440 L531 440", "wire"), ("l2", "M851 458 L749 446", "wire"),
             ("l3", "M1060 486 C 900 540, 700 520, 660 483", "wire")]
    for i, (pid, d_, c) in enumerate(wires):
        p.append(f'<path id="{pid}" d="{d_}" class="{c}"/>' + (dot(pid, (i * 0.27) % 2.4, 1.2) if i < 11 else ""))
    lab = [(326, 262, "no", C_CONF), (486, 262, "yes", C_CONF), (646, 262, "yes", C_CONF), (284, 372, "yes", C_CHECK),
           (400, 372, "no", C_CHECK), (520, 380, "no", C_CHECK), (790, 222, "no", C_CONF), (900, 296, "yes, skip the model", C_CONF),
           (1010, 410, "yes", C_CONF), (1140, 410, "no", C_HUMAN)]
    for x0, y0, t, c in lab:
        p.append(f'<text x="{x0}" y="{y0}" fill="{shade(c, -.4)}" font-size="12" font-weight="800">{x(t)}</text>')
    p.append(legend_row([("agent call", C_AGENT), ("policy check", C_CHECK), ("model", C_CIRC), ("confidence", C_BACK),
                         ("human gate", C_HUMAN), ("result", C_CONF), ("audit", C_GREY)], 544, 44))
    return frame(h, "10 · Governance", "The life of one agent call",
                 "Blocked, answered or escalated, every outcome is written to the hash-chained audit log.", "\n".join(p))


def main():
    (OUT / "sections").mkdir(parents=True, exist_ok=True)
    (OUT / "apps").mkdir(parents=True, exist_ok=True)
    written = []
    for name, (fn, spec) in SECTIONS.items():
        f = OUT / "sections" / f"{name}.svg"
        f.write_text(fn(spec), encoding="utf-8")
        written.append(f)
    for name, fn in (("algolang-architecture", architecture_figure), ("algopulse-sequence", pulse_sequence_figure),
                     ("quantum-apps", quantum_apps_figure), ("call-lifecycle", call_lifecycle_figure)):
        f = OUT / f"{name}.svg"
        f.write_text(fn(), encoding="utf-8")
        written.append(f)
    f = OUT / "algolang-quantum.svg"
    f.write_text(quantum_figure(), encoding="utf-8")
    written.append(f)
    f = OUT / "sections" / "07-realtime.svg"
    f.write_text(realtime_figure(), encoding="utf-8")
    written.append(f)
    for app in sorted((ROOT / "enterprise-apps").iterdir()):
        progs = sorted((app / "programs").glob("*.algo")) if (app / "programs").exists() else []
        for prog in progs:
            f = OUT / "apps" / f"{app.name}--{prog.stem}.svg"
            f.write_text(app_figure(app.name, prog), encoding="utf-8")
            written.append(f)
    for f in written:
        print(f"  {f.relative_to(ROOT)}")
    print(f"{len(written)} figures written")


if __name__ == "__main__":
    main()
