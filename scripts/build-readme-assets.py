#!/usr/bin/env python3
"""Generate the animated README SVGs into ../assets.

Titles and counts are read from SKILL.md so the art cannot drift from the skill.
Usage: python scripts/build-readme-assets.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
OUT.mkdir(exist_ok=True)

BG1, BG2 = "#0b0d12", "#151922"
ORANGE, CYAN, RED, GREEN = "#ff7a1a", "#2ee6c8", "#ff4d5e", "#7bdc6a"
TXT, DIM, LINE = "#e8ecf3", "#8a93a6", "#262c3a"
FONT = "'Segoe UI',system-ui,-apple-system,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,'Cascadia Code',Consolas,Menlo,monospace"

skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
SECTIONS = re.findall(r"^## (\d+)\. (.+)$", skill, re.M)  # numbered sections only
assert len(SECTIONS) == 13, len(SECTIONS)


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def svg(w, h, body, css="", defs=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'font-family="{FONT}">\n<defs>{defs}</defs>\n<style>{css}</style>\n{body}\n</svg>\n'
    )


def save(name, content):
    (OUT / name).write_text(content, encoding="utf-8", newline="\n")
    print("wrote", name)


BGDEF = (
    f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">'
    f'<stop offset="0" stop-color="{BG1}"/><stop offset="1" stop-color="{BG2}"/></linearGradient>'
    f'<linearGradient id="ac" x1="0" y1="0" x2="1" y2="0">'
    f'<stop offset="0" stop-color="{ORANGE}"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>'
)


def grid(w, h, step=30, op=0.5):
    s = ""
    for x in range(0, w + 1, step):
        s += f'<line x1="{x}" y1="0" x2="{x}" y2="{h}"/>'
    for y in range(0, h + 1, step):
        s += f'<line x1="0" y1="{y}" x2="{w}" y2="{y}"/>'
    return f'<g stroke="{LINE}" stroke-width="1" opacity="{op}">{s}</g>'


# ---------------------------------------------------------------- banner
def banner():
    W, H = 1000, 320
    # resmon-style trace: calm baseline with a few spikes, one period = 400px, tiled 4x
    pts, x = [], 0
    spikes = {3: -46, 7: -18, 10: -62, 14: -26, 17: -10}
    for i in range(21):
        pts.append((x, 262 + spikes.get(i, -4 if i % 2 else 2)))
        x += 20
    seg = " ".join(f"{px},{py}" for px, py in pts)
    period = 400
    trace = ""
    for k in range(4):
        trace += f'<polyline points="{seg}" transform="translate({k * period},0)"/>'
    css = f"""
.t{{font-weight:800;letter-spacing:6px}}
.sub{{fill:{DIM};font-size:17px;letter-spacing:1px}}
.chip{{font:12px {MONO};fill:{TXT}}}
.scroll{{animation:sc 5s linear infinite}}
@keyframes sc{{from{{transform:translateX(0)}}to{{transform:translateX(-{period}px)}}}}
.glow{{animation:gl 3s ease-in-out infinite}}
@keyframes gl{{0%,100%{{opacity:.55}}50%{{opacity:1}}}}
.budget{{stroke-dasharray:6 6;animation:bd 1.2s linear infinite}}
@keyframes bd{{to{{stroke-dashoffset:-12}}}}
.ms{{font:14px {MONO};fill:{CYAN};animation:blink 2.4s steps(1,end) infinite}}
@keyframes blink{{0%{{opacity:1}}50%{{opacity:.45}}100%{{opacity:1}}}}
.sweep{{animation:sw 5s linear infinite}}
@keyframes sw{{from{{transform:translateX(-120px)}}to{{transform:translateX(1000px)}}}}
"""
    body = f"""
<rect width="{W}" height="{H}" rx="18" fill="url(#bg)"/>
{grid(W, H)}
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="17" fill="none" stroke="{LINE}"/>
<g class="glow"><circle cx="150" cy="60" r="150" fill="{ORANGE}" opacity=".07"/><circle cx="880" cy="40" r="170" fill="{CYAN}" opacity=".06"/></g>
<text class="t" x="60" y="118" font-size="68" fill="url(#ac)">5OPTIFY</text>
<text class="sub" x="62" y="152">FiveM resource engineering and optimization skill for AI coding agents</text>
<g transform="translate(62,176)">
  <rect width="96" height="26" rx="13" fill="none" stroke="{ORANGE}"/><text class="chip" x="48" y="17" text-anchor="middle">Lua</text>
  <g transform="translate(106,0)"><rect width="96" height="26" rx="13" fill="none" stroke="{ORANGE}"/><text class="chip" x="48" y="17" text-anchor="middle">JS / C#</text></g>
  <g transform="translate(212,0)"><rect width="96" height="26" rx="13" fill="none" stroke="{CYAN}"/><text class="chip" x="48" y="17" text-anchor="middle">NUI</text></g>
  <g transform="translate(318,0)"><rect width="96" height="26" rx="13" fill="none" stroke="{CYAN}"/><text class="chip" x="48" y="17" text-anchor="middle">OneSync</text></g>
  <g transform="translate(424,0)"><rect width="96" height="26" rx="13" fill="none" stroke="{CYAN}"/><text class="chip" x="48" y="17" text-anchor="middle">SQL</text></g>
</g>
<text class="ms" x="{W-60}" y="40" text-anchor="end">resmon  0.05 ms idle budget</text>
<line class="budget" x1="40" y1="246" x2="{W-40}" y2="246" stroke="{ORANGE}" stroke-width="1.2" opacity=".8"/>
<text x="{W-42}" y="240" text-anchor="end" font-size="11" fill="{ORANGE}" font-family="{MONO}">budget (illustrative)</text>
<clipPath id="cp"><rect x="40" y="200" width="{W-80}" height="100"/></clipPath>
<g clip-path="url(#cp)">
  <g class="scroll" fill="none" stroke="{CYAN}" stroke-width="2.2" stroke-linejoin="round" transform-origin="0 0">{trace}</g>
  <rect class="sweep" x="0" y="200" width="120" height="100" fill="{CYAN}" opacity=".07"/>
</g>
"""
    return svg(W, H, body, css, BGDEF)


# ---------------------------------------------------------------- divider
def divider():
    W, H = 1000, 40
    css = f"""
.d{{animation:mv 4s ease-in-out infinite}}
@keyframes mv{{0%,100%{{transform:translateX(-300px)}}50%{{transform:translateX(300px)}}}}
"""
    body = f"""
<line x1="40" y1="20" x2="{W-40}" y2="20" stroke="{LINE}" stroke-width="2"/>
<g class="d"><rect x="440" y="18" width="120" height="4" rx="2" fill="url(#ac)"/></g>
<circle cx="{W//2}" cy="20" r="5" fill="{BG1}" stroke="{ORANGE}" stroke-width="2"/>
"""
    return svg(W, H, body, css, BGDEF)


# ---------------------------------------------------------------- workflow
def workflow():
    steps = [
        ("1", "Inspect", "runtime, manifests"),
        ("2", "Map", "hot paths, fan-out"),
        ("3", "Baseline", "or label STATIC"),
        ("4", "Prioritize", "algo, net, SQL first"),
        ("5", "Implement", "small + tested"),
        ("6", "Reprofile", "same conditions"),
    ]
    W, H = 1000, 220
    n = len(steps)
    M = 90
    gap = (W - 2 * M) / (n - 1)
    dur = 9
    css = f"""
.card{{fill:{BG2};stroke:{LINE}}}
.n{{font:700 15px {MONO};fill:{BG1}}}
.h{{font-weight:700;font-size:17px;fill:{TXT}}}
.s{{font-size:12px;fill:{DIM}}}
.pkt{{animation:run {dur}s linear infinite}}
@keyframes run{{from{{transform:translateX(0)}}to{{transform:translateX({W-2*M}px)}}}}
.loop{{stroke-dasharray:5 6;animation:lp 1.5s linear infinite}}
@keyframes lp{{to{{stroke-dashoffset:-11}}}}
"""
    for i in range(n):
        a = i / (n - 1) * 100
        css += (
            f".c{i}{{animation:c{i} {dur}s linear infinite}}"
            f"@keyframes c{i}{{0%,{max(a-6,0):.1f}%{{stroke:{LINE}}}{a:.1f}%{{stroke:{ORANGE}}}{min(a+14,100):.1f}%,100%{{stroke:{LINE}}}}}\n"
        )
    body = f'<rect width="{W}" height="{H}" rx="16" fill="url(#bg)"/>{grid(W,H,40,.35)}'
    body += f'<line x1="{M}" y1="84" x2="{W-M}" y2="84" stroke="{LINE}" stroke-width="3"/>'
    for i, (num, head, sub) in enumerate(steps):
        cx = M + i * gap
        body += (
            f'<rect class="card c{i}" x="{cx-70:.1f}" y="112" width="140" height="78" rx="12" stroke-width="2"/>'
            f'<circle cx="{cx:.1f}" cy="84" r="17" fill="url(#ac)"/>'
            f'<text class="n" x="{cx:.1f}" y="89.5" text-anchor="middle">{num}</text>'
            f'<text class="h" x="{cx:.1f}" y="145" text-anchor="middle">{head}</text>'
            f'<text class="s" x="{cx:.1f}" y="168" text-anchor="middle">{esc(sub)}</text>'
        )
    body += f'<g class="pkt"><circle cx="{M}" cy="84" r="7" fill="{TXT}"/><circle cx="{M}" cy="84" r="13" fill="none" stroke="{CYAN}" opacity=".7"/></g>'
    body += (
        f'<path class="loop" d="M {W-M} 200 Q {W/2} 232 {M} 200" fill="none" stroke="{CYAN}" stroke-width="1.6" opacity=".7"/>'
        f'<text x="{W/2}" y="40" text-anchor="middle" font-size="14" fill="{DIM}" letter-spacing="3">REQUIRED WORKFLOW</text>'
    )
    return svg(W, H + 24, body, css, BGDEF)


# ---------------------------------------------------------------- pillars (13 sections)
ICON = {
    "Required workflow": "M4 6h16M4 12h10M4 18h6",
    "Non-negotiable engineering rules": "M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z",
    "Client scheduling and native calls": "M12 4a8 8 0 100 16 8 8 0 000-16zM12 8v4l3 2",
    "Algorithms and runtime allocation": "M4 18l5-8 4 5 3-6 4 9",
    "Server scheduling, concurrency and resilience": "M5 6h14M5 12h14M5 18h14M9 4v4M15 10v4M8 16v4",
    "Network and replication": "M5 12a7 7 0 0114 0M8 12a4 4 0 018 0M12 12v.1M12 16v4",
    "OneSync and entity lifecycle": "M12 3l8 5v8l-8 5-8-5V8zM12 12l8-4M12 12v9M12 12L4 8",
    "Database and persistence": "M5 6c0-2 14-2 14 0v12c0 2-14 2-14 0zM5 12c0 2 14 2 14 0M5 6c0 2 14 2 14 0",
    "NUI / browser runtime": "M3 5h18v14H3zM3 9h18M7 7v.1",
    "Streamed assets and startup": "M4 8l8-4 8 4-8 4zM4 12l8 4 8-4M4 16l8 4 8-4",
    "Security as performance engineering": "M7 11V8a5 5 0 0110 0v3M5 11h14v9H5zM12 15v2",
    "Architecture standards for AI coding agents": "M4 4h7v7H4zM13 4h7v7h-7zM8.5 13v3M4 16h7v4H4zM13 16h7v4h-7z",
    "Verification and release gates": "M5 12l4 4 10-10",
}


def pillars():
    cols, cw, ch, gx, gy = 4, 228, 112, 14, 14
    rows = (len(SECTIONS) + cols - 1) // cols
    W = cols * cw + (cols - 1) * gx + 60
    H = rows * ch + (rows - 1) * gy + 90
    dur = 7.8
    css = f"""
.cd{{fill:{BG2};stroke:{LINE};stroke-width:1.5}}
.nm{{font:700 12px {MONO};fill:{ORANGE}}}
.tt{{font-weight:600;font-size:13.5px;fill:{TXT}}}
.ic{{fill:none;stroke:{CYAN};stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}}
"""
    body = f'<rect width="{W}" height="{H}" rx="16" fill="url(#bg)"/>{grid(W,H,40,.3)}'
    body += f'<text x="{W/2}" y="40" text-anchor="middle" font-size="14" fill="{DIM}" letter-spacing="3">13 SECTIONS OF THE STANDARD</text>'
    for i, (num, title) in enumerate(SECTIONS):
        r, c = divmod(i, cols)
        # last row centered
        in_row = min(cols, len(SECTIONS) - r * cols)
        off = (cols - in_row) * (cw + gx) / 2
        x = 30 + off + c * (cw + gx)
        y = 62 + r * (ch + gy)
        a = i / len(SECTIONS) * 85
        css += (
            f".p{i}{{animation:p{i} {dur}s ease-in-out infinite}}"
            f"@keyframes p{i}{{0%,{a:.1f}%{{stroke:{LINE}}}{a+4:.1f}%{{stroke:{ORANGE}}}{a+10:.1f}%,100%{{stroke:{LINE}}}}}\n"
        )
        words, lines, cur = title.split(), [], ""
        for wd in words:
            if len(cur) + len(wd) + 1 > 24 and cur:
                lines.append(cur)
                cur = wd
            else:
                cur = (cur + " " + wd).strip()
        lines.append(cur)
        lines = lines[:3]
        tl = "".join(
            f'<text class="tt" x="{x+16:.1f}" y="{y+66+j*17:.1f}">{esc(t)}</text>' for j, t in enumerate(lines)
        )
        icon = ICON.get(title, "M5 12h14")
        body += (
            f'<rect class="cd p{i}" x="{x:.1f}" y="{y}" width="{cw}" height="{ch}" rx="12"/>'
            f'<text class="nm" x="{x+16:.1f}" y="{y+30}">{int(num):02d}</text>'
            f'<g transform="translate({x+cw-46:.1f},{y+12}) scale(1.2)"><path class="ic" d="{icon}"/></g>'
            f"{tl}"
        )
    return svg(W, H, body, css, BGDEF)


# ---------------------------------------------------------------- hot path lanes
def lanes():
    W, H = 1000, 300
    lane_y = [96, 166, 236]
    labels = [
        ("Polling everything at Wait(0)", RED, "work every frame, needed or not"),
        ("Adaptive polling with hysteresis", ORANGE, "dense only near the target"),
        ("Event / state-change driven", GREEN, "work only when something happens"),
    ]
    css = f"""
.lb{{font-weight:700;font-size:14px;fill:{TXT}}}
.ls{{font-size:12px;fill:{DIM}}}
.zone{{animation:zn 6s ease-in-out infinite}}
@keyframes zn{{0%,100%{{opacity:.05}}50%{{opacity:.16}}}}
.scan{{animation:scn 6s linear infinite}}
@keyframes scn{{from{{transform:translateX(0)}}to{{transform:translateX(560px)}}}}
"""
    x0, x1 = 360, 940
    body = f'<rect width="{W}" height="{H}" rx="16" fill="url(#bg)"/>{grid(W,H,40,.3)}'
    body += f'<text x="{W/2}" y="38" text-anchor="middle" font-size="14" fill="{DIM}" letter-spacing="3">WHERE THE CPU TIME GOES (SCHEDULING MODEL, NOT A BENCHMARK)</text>'
    for k, ((lab, col, sub), y) in enumerate(zip(labels, lane_y)):
        body += f'<text class="lb" x="40" y="{y-2}">{esc(lab)}</text><text class="ls" x="40" y="{y+18}">{esc(sub)}</text>'
        body += f'<line x1="{x0}" y1="{y+6}" x2="{x1}" y2="{y+6}" stroke="{LINE}" stroke-width="2"/>'
        if k == 0:
            xs = [x0 + i * 7 for i in range(int((x1 - x0) / 7) + 1)]
        elif k == 1:
            xs = []
            for i in range(0, 580, 1):
                dense = 200 <= i <= 400
                step = 7 if dense else 46
                if not xs or i - (xs[-1] - x0) >= step:
                    xs.append(x0 + i)
        else:
            xs = [x0 + 90, x0 + 250, x0 + 330, x0 + 500]
        ticks = "".join(f'<rect x="{x}" y="{y-8}" width="2.5" height="28" fill="{col}" opacity=".9"/>' for x in xs)
        body += ticks
    # proximity zone marker for lane 2 and scan head across all lanes
    body += f'<rect class="zone" x="{x0+200}" y="64" width="200" height="190" fill="{ORANGE}"/>'
    body += f'<text x="{x0+300}" y="{H-20}" text-anchor="middle" font-size="11" fill="{ORANGE}" font-family="{MONO}">player near zone</text>'
    body += (
        f'<g class="scan"><rect x="{x0}" y="62" width="2" height="196" fill="{CYAN}"/>'
        f'<rect x="{x0-30}" y="62" width="30" height="196" fill="{CYAN}" opacity=".08"/></g>'
    )
    return svg(W, H, body, css, BGDEF)


# ---------------------------------------------------------------- release gates
def gates():
    W, H = 1000, 275
    items = [
        "Security bypass",
        "Data corruption",
        "Unbounded work or queues",
        "Uncancellable retries",
        "Owned entity leaks",
        "Measured regression over budget",
    ]
    dur = 6
    css = f"""
.gl{{font-weight:600;font-size:14px;fill:{TXT}}}
.st{{font:700 11px {MONO};fill:{RED};letter-spacing:1px}}
.beam{{animation:bm {dur}s linear infinite}}
@keyframes bm{{from{{transform:translateY(0)}}to{{transform:translateY(150px)}}}}
.pulse{{animation:pl 1.6s ease-in-out infinite;transform-box:fill-box;transform-origin:center}}
@keyframes pl{{0%,100%{{transform:scale(1)}}50%{{transform:scale(1.18)}}}}
"""
    body = f'<rect width="{W}" height="{H}" rx="16" fill="url(#bg)"/>{grid(W,H,40,.3)}'
    body += f'<text x="{W/2}" y="38" text-anchor="middle" font-size="14" fill="{DIM}" letter-spacing="3">STOP THE RELEASE IF ANY OF THESE IS TRUE</text>'
    for i, t in enumerate(items):
        col, row = divmod(i, 3)
        x = 60 + col * 460
        y = 76 + row * 50
        body += (
            f'<rect x="{x}" y="{y}" width="420" height="38" rx="10" fill="{BG2}" stroke="{LINE}"/>'
            f'<g class="pulse"><circle cx="{x+24}" cy="{y+19}" r="9" fill="none" stroke="{RED}" stroke-width="2"/>'
            f'<path d="M{x+19} {y+14}l10 10M{x+29} {y+14}l-10 10" stroke="{RED}" stroke-width="2" stroke-linecap="round"/></g>'
            f'<text class="gl" x="{x+46}" y="{y+24}">{esc(t)}</text>'
            f'<text class="st" x="{x+404}" y="{y+23}" text-anchor="end">BLOCK</text>'
        )
    body += f'<g class="beam"><rect x="40" y="70" width="920" height="2" fill="{CYAN}" opacity=".7"/><rect x="40" y="52" width="920" height="18" fill="{CYAN}" opacity=".06"/></g>'
    body += f'<text x="{W/2}" y="{H-22}" text-anchor="middle" font-size="12" fill="{DIM}" font-family="{MONO}">Never fabricate profiler data, player counts or FPS gains. Unrun tests are marked NOT TESTED.</text>'
    return svg(W, H, body, css, BGDEF)


# ---------------------------------------------------------------- evidence labels
def labels():
    W, H = 1000, 150
    items = [("MEASURED", GREEN, "reproduced with a tool"), ("STATIC", ORANGE, "read from code or config"), ("INFERRED", CYAN, "from documented behavior"), ("NOT TESTED", RED, "procedure provided")]
    css = f".lbl{{font:700 15px {MONO}}} .ds{{font-size:12px;fill:{DIM}}}"
    body = f'<rect width="{W}" height="{H}" rx="16" fill="url(#bg)"/>'
    body += f'<text x="{W/2}" y="34" text-anchor="middle" font-size="14" fill="{DIM}" letter-spacing="3">EVERY FINDING CARRIES AN EVIDENCE LABEL</text>'
    for i, (t, c, d) in enumerate(items):
        x = 40 + i * 235
        css += f".e{i}{{animation:e{i} 6s ease-in-out infinite;transform-box:fill-box;transform-origin:center}}@keyframes e{i}{{0%,{i*22}%{{transform:scale(1)}}{i*22+5}%{{transform:scale(1.06)}}{i*22+12}%,100%{{transform:scale(1)}}}}\n"
        body += (
            f'<g class="e{i}"><rect x="{x}" y="58" width="215" height="70" rx="12" fill="{BG2}" stroke="{c}" stroke-width="1.6"/>'
            f'<text class="lbl" x="{x+107.5}" y="88" text-anchor="middle" fill="{c}">{t}</text>'
            f'<text class="ds" x="{x+107.5}" y="110" text-anchor="middle">{d}</text></g>'
        )
    return svg(W, H, body, css, BGDEF)


# ---------------------------------------------------------------- footer
def footer():
    W, H = 1000, 90
    css = f"""
.w{{animation:wv 3s linear infinite}}
@keyframes wv{{from{{transform:translateX(0)}}to{{transform:translateX(-200px)}}}}
"""
    pts = " ".join(f"{x},{58 + (-10 if (x // 20) % 5 == 2 else 2)}" for x in range(0, 1201, 20))
    body = f"""
<rect width="{W}" height="{H}" rx="14" fill="url(#bg)"/>
<clipPath id="fc"><rect x="20" y="40" width="{W-40}" height="40"/></clipPath>
<g clip-path="url(#fc)"><polyline class="w" points="{pts}" fill="none" stroke="{CYAN}" stroke-width="2" opacity=".8"/></g>
<text x="{W/2}" y="30" text-anchor="middle" font-size="15" fill="{TXT}" font-weight="700" letter-spacing="2">MEASURE FIRST. OPTIMIZE THE BOTTLENECK. PROVE IT.</text>
"""
    return svg(W, H, body, css, BGDEF)


if __name__ == "__main__":
    save("banner.svg", banner())
    save("divider.svg", divider())
    save("workflow.svg", workflow())
    save("pillars.svg", pillars())
    save("lanes.svg", lanes())
    save("labels.svg", labels())
    save("gates.svg", gates())
    save("footer.svg", footer())
