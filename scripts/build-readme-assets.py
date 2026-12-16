#!/usr/bin/env python3
"""Generate the PS1-style animated README SVGs into ../assets.

Look: 320-wide low-res canvas scaled up, crisp edges, dithered blue menu windows,
5x7 bitmap font emitted as paths (no installed fonts needed), stepped animation.
The section count is read from SKILL.md so the art cannot drift from the skill.

Usage: python scripts/build-readme-assets.py
"""
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
OUT.mkdir(exist_ok=True)

SCALE = 3  # intrinsic pixel size multiplier (README sets width=100%)

ORANGE, ORANGE_D = "#ff8a1f", "#4a1c00"
CYAN, RED, GREEN, YELLOW = "#34d8e8", "#ff3b4a", "#48e070", "#ffe04a"
WHITE, GREY, DGREY = "#f0f0ff", "#9aa0c0", "#50567a"
BLACK = "#05050f"

skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
SECTIONS = re.findall(r"^## (\d+)\. (.+)$", skill, re.M)
assert len(SECTIONS) == 13, len(SECTIONS)

# --------------------------------------------------------------------- font
FONT_SRC = """
A .###. #...# #...# ##### #...# #...# #...#
B ####. #...# #...# ####. #...# #...# ####.
C .###. #...# #.... #.... #.... #...# .###.
D ####. #...# #...# #...# #...# #...# ####.
E ##### #.... #.... ####. #.... #.... #####
F ##### #.... #.... ####. #.... #.... #....
G .###. #...# #.... #.### #...# #...# .###.
H #...# #...# #...# ##### #...# #...# #...#
I .###. ..#.. ..#.. ..#.. ..#.. ..#.. .###.
J ..### ...#. ...#. ...#. ...#. #..#. .##..
K #...# #..#. #.#.. ##... #.#.. #..#. #...#
L #.... #.... #.... #.... #.... #.... #####
M #...# ##.## #.#.# #.#.# #...# #...# #...#
N #...# ##..# #.#.# #..## #...# #...# #...#
O .###. #...# #...# #...# #...# #...# .###.
P ####. #...# #...# ####. #.... #.... #....
Q .###. #...# #...# #...# #.#.# #..#. .##.#
R ####. #...# #...# ####. #.#.. #..#. #...#
S .#### #.... #.... .###. ....# ....# ####.
T ##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..
U #...# #...# #...# #...# #...# #...# .###.
V #...# #...# #...# #...# #...# .#.#. ..#..
W #...# #...# #...# #.#.# #.#.# ##.## #...#
X #...# #...# .#.#. ..#.. .#.#. #...# #...#
Y #...# #...# .#.#. ..#.. ..#.. ..#.. ..#..
Z ##### ....# ...#. ..#.. .#... #.... #####
0 .###. #...# #..## #.#.# ##..# #...# .###.
1 ..#.. .##.. ..#.. ..#.. ..#.. ..#.. .###.
2 .###. #...# ....# ...#. ..#.. .#... #####
3 ####. ....# ....# .###. ....# ....# ####.
4 ...#. ..##. .#.#. #..#. ##### ...#. ...#.
5 ##### #.... ####. ....# ....# #...# .###.
6 .###. #.... #.... ####. #...# #...# .###.
7 ##### ....# ...#. ..#.. .#... .#... .#...
8 .###. #...# #...# .###. #...# #...# .###.
9 .###. #...# #...# .#### ....# ....# .###.
. ..... ..... ..... ..... ..... .##.. .##..
, ..... ..... ..... ..... .##.. .##.. .#...
: ..... .##.. .##.. ..... .##.. .##.. .....
- ..... ..... ..... .###. ..... ..... .....
/ ....# ....# ...#. ..#.. .#... #.... #....
( ..#.. .#... #.... #.... #.... .#... ..#..
) ..#.. ...#. ....# ....# ....# ...#. ..#..
% ##..# ##..# ...#. ..#.. .#... #..## #..##
! ..#.. ..#.. ..#.. ..#.. ..#.. ..... ..#..
+ ..... ..#.. ..#.. ##### ..#.. ..#.. .....
= ..... ..... ##### ..... ##### ..... .....
? .###. #...# ....# ...#. ..#.. ..... ..#..
_ ..... ..... ..... ..... ..... ..... #####
"""
FONT = {}
for ln in FONT_SRC.strip().splitlines():
    ch, *rows = ln.split()
    FONT[ch] = rows
    assert len(rows) == 7 and all(len(r) == 5 for r in rows), ch


def text_path(s, x, y, scale=1):
    d = []
    cx = x
    for ch in s.upper():
        if ch == " ":
            cx += 6 * scale
            continue
        rows = FONT[ch]
        for r, row in enumerate(rows):
            c = 0
            while c < 5:
                if row[c] == "#":
                    e = c
                    while e < 5 and row[e] == "#":
                        e += 1
                    d.append(f"M{cx + c * scale} {y + r * scale}h{(e - c) * scale}v{scale}h-{(e - c) * scale}z")
                    c = e
                else:
                    c += 1
        cx += 6 * scale
    return "".join(d)


def twidth(s, scale=1):
    return len(s) * 6 * scale - scale


# ------------------------------------------------------------------- canvas
def mix(a, b, t):
    pa = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    pb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    q = [round((pa[i] + (pb[i] - pa[i]) * t) / 17) * 17 for i in range(3)]  # 16 levels
    return "#%02x%02x%02x" % tuple(min(255, v) for v in q)


class Canvas:
    def __init__(self, name, w, h, title):
        self.name, self.w, self.h, self.title = name, w, h, title
        self.defs = {}
        self.css = [
            "svg{shape-rendering:crispEdges}",
            ".blink{animation:bl 1s steps(1,end) infinite}"
            "@keyframes bl{0%{opacity:1}50%{opacity:0}}",
        ]
        self.body = []

    def dpat(self, a, b):
        pid = "d" + a[1:] + b[1:]
        if pid not in self.defs:
            self.defs[pid] = (
                f'<pattern id="{pid}" width="2" height="2" patternUnits="userSpaceOnUse">'
                f'<rect width="2" height="2" fill="{a}"/><rect width="1" height="1" fill="{b}"/>'
                f'<rect x="1" y="1" width="1" height="1" fill="{b}"/></pattern>'
            )
        return pid

    def gradient(self, x, y, w, h, c1, c2, band=6):
        n = max(1, h // band)
        out = []
        for i in range(n):
            ca = mix(c1, c2, i / max(1, n - 1))
            cb = mix(c1, c2, min(1, (i + 1) / max(1, n - 1)))
            by = y + i * band
            bh = band if i < n - 1 else (y + h - by)
            out.append(f'<rect x="{x}" y="{by}" width="{w}" height="{bh}" fill="{ca}"/>')
            if i < n - 1 and ca != cb:
                out.append(f'<rect x="{x}" y="{by + band - 2}" width="{w}" height="2" fill="url(#{self.dpat(ca, cb)})"/>')
        return "".join(out)

    def bg(self):
        self.body.append(self.gradient(0, 0, self.w, self.h, "#1a1f7a", "#000010", 8))

    def window(self, x, y, w, h, c1="#3a44cc", c2="#000030"):
        s = self.gradient(x, y, w, h, c1, c2, 6)
        s += f'<rect x="{x}" y="{y}" width="{w}" height="1" fill="#e8e8ff"/><rect x="{x}" y="{y}" width="1" height="{h}" fill="#e8e8ff"/>'
        s += f'<rect x="{x}" y="{y + h - 1}" width="{w}" height="1" fill="#383c70"/><rect x="{x + w - 1}" y="{y}" width="1" height="{h}" fill="#383c70"/>'
        s += f'<rect x="{x}" y="{y}" width="1" height="1" fill="#000"/><rect x="{x + w - 1}" y="{y + h - 1}" width="1" height="1" fill="#000"/>'
        self.body.append(s)

    def text(self, s, x, y, color=WHITE, scale=1, shadow="#000020", anchor="l", cls=None):
        if anchor == "m":
            x = x - twidth(s, scale) // 2
        elif anchor == "r":
            x = x - twidth(s, scale)
        d = text_path(s, x, y, scale)
        g = ""
        if shadow:
            o = max(1, scale // 2)
            g += f'<path d="{text_path(s, x + o, y + o, scale)}" fill="{shadow}"/>'
        g += f'<path d="{d}" fill="{color}"/>'
        self.body.append(f'<g class="{cls}">{g}</g>' if cls else g)

    def sprite(self, grid, pal, x, y, scale=1):
        d = {}
        for r, row in enumerate(grid):
            c = 0
            while c < len(row):
                ch = row[c]
                if ch in pal:
                    e = c
                    while e < len(row) and row[e] == ch:
                        e += 1
                    d.setdefault(pal[ch], []).append(
                        f"M{x + c * scale} {y + r * scale}h{(e - c) * scale}v{scale}h-{(e - c) * scale}z"
                    )
                    c = e
                else:
                    c += 1
        return "".join(f'<path d="{"".join(v)}" fill="{k}"/>' for k, v in d.items())

    def raw(self, s):
        self.body.append(s)

    def save(self):
        scan = (
            '<pattern id="scan" width="1" height="2" patternUnits="userSpaceOnUse">'
            '<rect y="1" width="1" height="1" fill="#000" opacity=".18"/></pattern>'
        )
        defs = "".join(self.defs.values()) + scan
        out = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w * SCALE}" height="{self.h * SCALE}" '
            f'viewBox="0 0 {self.w} {self.h}" shape-rendering="crispEdges">\n'
            f"<title>{self.title}</title>\n<defs>{defs}</defs>\n<style>{''.join(self.css)}</style>\n"
            + "\n".join(self.body)
            + f'\n<rect width="{self.w}" height="{self.h}" fill="url(#scan)"/>\n</svg>\n'
        )
        (OUT / self.name).write_text(out, encoding="utf-8", newline="\n")
        print("wrote", self.name)


CURSOR = ["#....", "##...", "###..", "####.", "###..", "##...", "#...."]
CURSOR_PAL = {"#": YELLOW}
XICON = ["##...##", "###.###", ".#####.", "..###..", ".#####.", "###.###", "##...##"]


def seq_css(cls, n, dur, extra_on="opacity:1", extra_off="opacity:0"):
    """n elements, each 'on' during its own slot of the cycle, instant switching."""
    css = ""
    for k in range(n):
        a, b = k / n * 100, (k + 1) / n * 100
        kf = f"@keyframes {cls}{k}{{"
        if k == 0:
            kf += f"0%{{{extra_on}}}{b - .01:.2f}%{{{extra_on}}}{b:.2f}%,100%{{{extra_off}}}}}"
        else:
            kf += f"0%{{{extra_off}}}{a - .01:.2f}%{{{extra_off}}}{a:.2f}%{{{extra_on}}}{b - .01:.2f}%{{{extra_on}}}{b:.2f}%,100%{{{extra_off}}}}}"
        css += f".{cls}{k}{{animation:{cls}{k} {dur}s steps(1,end) infinite}}{kf}"
    return css


# ------------------------------------------------------------------- banner
def banner():
    c = Canvas("banner.svg", 320, 124, "5Optify - FiveM resource optimization skill (PS1 style banner)")
    c.bg()
    c.text("DISC 1 OF 1  NTSC", 8, 5, GREY, shadow=None)
    c.text("0.05 MS IDLE BUDGET", 312, 5, CYAN, shadow=None, anchor="r")
    c.text("5OPTIFY", 14, 16, ORANGE, scale=4, shadow=ORANGE_D)
    c.text("FIVEM RESOURCE OPTIMIZATION SKILL", 16, 52, WHITE)
    c.text("FOR AI CODING AGENTS", 16, 62, CYAN)
    c.text("PRESS START", 16, 74, YELLOW, cls="blink")
    # spinning gem (octahedron) with stepped rotation
    gem = (
        '<g class="gemb"><g class="gem">'
        '<polygon points="0,-24 -16,0 0,5" fill="#ffd9a0"/>'
        '<polygon points="0,-24 16,0 0,5" fill="#ff9a30"/>'
        '<polygon points="-16,0 0,24 0,5" fill="#c85a10"/>'
        '<polygon points="16,0 0,24 0,5" fill="#7a2e08"/>'
        '<polygon points="0,-24 16,0 0,24 -16,0" fill="none" stroke="#000" stroke-width="1"/>'
        "</g></g>"
    )
    c.raw('<rect x="248" y="58" width="28" height="3" fill="#000020" opacity=".7"/>')
    c.raw(f'<g transform="translate(262,34)">{gem}</g>')
    frames = [1, .6, .15, -.4, -1, -.6, -.15, .4]
    kf = "".join(f"{i / 8 * 100:.1f}%{{transform:scaleX({v})}}" for i, v in enumerate(frames))
    c.css.append(
        f".gem{{transform-box:fill-box;transform-origin:center;animation:gm 1.6s steps(1,end) infinite}}@keyframes gm{{{kf}100%{{transform:scaleX(1)}}}}"
        ".gemb{animation:bob 1.6s steps(1,end) infinite}@keyframes bob{0%{transform:translateY(0)}25%{transform:translateY(-1px)}50%{transform:translateY(-2px)}75%{transform:translateY(-1px)}100%{transform:translateY(0)}}"
    )
    # resmon bars, scrolling in steps
    rnd = random.Random(5)
    hs = []
    for i in range(40):
        h = rnd.choice([3, 4, 4, 5, 6, 3, 5, 7, 4])
        if i in (6, 17, 29):
            h = rnd.choice([18, 24, 30])
        elif i in (12, 34):
            h = 13
        hs.append(h)
    base, bud = 120, 106
    bars = ""
    for k in range(3):
        d = {}
        for i, h in enumerate(hs):
            col = RED if h > 14 else (YELLOW if h > 12 else CYAN)
            d.setdefault(col, []).append(f"M{k * 160 + i * 4} {base - h}h3v{h}h-3z")
        bars += "".join(f'<path d="{"".join(v)}" fill="{kk}"/>' for kk, v in d.items())
    c.raw('<clipPath id="bc"><rect x="0" y="86" width="320" height="38"/></clipPath>')
    c.raw(f'<g clip-path="url(#bc)"><g class="sc">{bars}</g></g>')
    c.css.append(".sc{animation:sc 6s steps(40,end) infinite}@keyframes sc{from{transform:translateX(0)}to{transform:translateX(-160px)}}")
    dash = "".join(f"M{x} {bud}h2v1h-2z" for x in range(0, 320, 6))
    c.raw(f'<path d="{dash}" fill="{ORANGE}"/>')
    c.text("BUDGET", 312, bud - 9, ORANGE, shadow=None, anchor="r")
    c.save()


# ------------------------------------------------------------------ divider
def divider():
    c = Canvas("divider.svg", 320, 8, "divider")
    c.raw('<rect x="0" y="2" width="320" height="4" fill="url(#%s)"/>' % c.dpat("#1a2480", "#05051a"))
    c.raw('<rect x="0" y="2" width="320" height="1" fill="#383c70"/><rect x="0" y="5" width="320" height="1" fill="#000"/>')
    c.raw(f'<g class="mv"><rect x="0" y="1" width="10" height="6" fill="{ORANGE}"/><rect x="0" y="1" width="10" height="2" fill="#ffd9a0"/></g>')
    c.css.append(".mv{animation:mv 4s steps(31,end) infinite alternate}@keyframes mv{from{transform:translateX(0)}to{transform:translateX(310px)}}")
    c.save()


# ----------------------------------------------------------------- workflow
def workflow():
    steps = [
        ("INSPECT", "RUNTIME + DEPS"),
        ("MAP", "HOT PATHS"),
        ("BASELINE", "OR TAG STATIC"),
        ("PRIORITIZE", "BIG WINS FIRST"),
        ("IMPLEMENT", "SMALL + TESTED"),
        ("REPROFILE", "SAME SETUP"),
    ]
    c = Canvas("workflow.svg", 320, 142, "Six step workflow: inspect, map, baseline, prioritize, implement, reprofile")
    c.bg()
    c.text("REQUIRED WORKFLOW", 160, 6, WHITE, anchor="m")
    c.css.append(seq_css("ws", 6, 6))
    for i, (h, s) in enumerate(steps):
        col, row = i % 3, i // 3
        x, y = 8 + col * 104, 18 + row * 46
        c.window(x, y, 96, 40)
        c.text(str(i + 1), x + 6, y + 6, ORANGE, scale=2, shadow=ORANGE_D)
        c.text(h, x + 22, y + 8, WHITE)
        c.text(s, x + 6, y + 26, GREY, shadow=None)
        c.raw(
            f'<g class="ws{i}" opacity="0"><rect x="{x}" y="{y}" width="96" height="1" fill="{YELLOW}"/><rect x="{x}" y="{y + 39}" width="96" height="1" fill="{YELLOW}"/>'
            f'<rect x="{x}" y="{y}" width="1" height="40" fill="{YELLOW}"/><rect x="{x + 95}" y="{y}" width="1" height="40" fill="{YELLOW}"/>'
            f'{c.sprite(CURSOR, CURSOR_PAL, x + 84, y + 6)}</g>'
        )
    c.text("NOW LOADING", 160, 112, WHITE, anchor="m")
    c.raw('<rect x="8" y="124" width="304" height="10" fill="#000020"/><rect x="8" y="124" width="304" height="1" fill="#e8e8ff"/><rect x="8" y="133" width="304" height="1" fill="#383c70"/>')
    segs = "".join(f"M{10 + i * 15} 126h13v6h-13z" for i in range(20))
    hi = "".join(f"M{10 + i * 15} 126h13v2h-13z" for i in range(20))
    c.raw(f'<clipPath id="lc"><rect x="8" y="124" width="304" height="10"/></clipPath><g clip-path="url(#lc)"><g class="fill"><path d="{segs}" fill="{CYAN}"/><path d="{hi}" fill="#b8f4ff"/></g></g>')
    c.css.append(".fill{transform-box:view-box;transform-origin:8px 0;animation:fl 6s steps(20,end) infinite}@keyframes fl{from{transform:scaleX(.05)}to{transform:scaleX(1)}}")
    c.save()


# ------------------------------------------------------------------ pillars
LABELS = {
    1: "REQUIRED WORKFLOW", 2: "ENGINEERING RULES", 3: "CLIENT SCHEDULING", 4: "ALGORITHMS, ALLOC",
    5: "SERVER + CONCURRENCY", 6: "NET + REPLICATION", 7: "ONESYNC + ENTITIES", 8: "DATABASE, PERSIST",
    9: "NUI / BROWSER", 10: "ASSETS + STARTUP", 11: "SECURITY", 12: "AGENT ARCHITECTURE", 13: "RELEASE GATES",
}


def pillars():
    assert set(LABELS) == {int(n) for n, _ in SECTIONS}
    c = Canvas("pillars.svg", 320, 130, "13 sections of the 5Optify standard (PS1 menu)")
    c.bg()
    c.text("13 SECTIONS", 160, 6, WHITE, anchor="m")
    c.window(8, 18, 304, 106)
    c.css.append(seq_css("pl", 13, 13 * 0.6))
    for i in range(13):
        col, row = divmod(i, 7)
        x, y = 14 + col * 152, 26 + row * 13
        c.raw(f'<g class="pl{i}" opacity="0"><rect x="{x - 2}" y="{y - 3}" width="146" height="11" fill="#5a66ff" opacity=".55"/>{c.sprite(CURSOR, CURSOR_PAL, x - 1, y - 1)}</g>')
        c.text("%02d" % (i + 1), x + 8, y, ORANGE)
        c.text(LABELS[i + 1], x + 26, y, WHITE)
    c.save()


# -------------------------------------------------------------------- lanes
def lanes():
    c = Canvas("lanes.svg", 320, 128, "Scheduling lanes: polling every frame vs adaptive vs event driven")
    c.bg()
    c.text("WHERE CPU TIME GOES", 160, 6, WHITE, anchor="m")
    c.window(8, 18, 304, 96)
    x0, x1 = 16, 304
    ys = [27, 51, 75]
    labs = [("POLL EVERY FRAME - WAIT(0)", RED), ("ADAPTIVE + HYSTERESIS", ORANGE), ("EVENT / STATE DRIVEN", GREEN)]
    zone = (120, 210)
    c.raw(f'<rect class="zn" x="{zone[0]}" y="22" width="{zone[1] - zone[0]}" height="88" fill="{ORANGE}" opacity=".18"/>')
    c.css.append(".zn{animation:zn 2s steps(1,end) infinite}@keyframes zn{0%{opacity:.08}50%{opacity:.22}}")
    for k, ((lab, col), y) in enumerate(zip(labs, ys)):
        c.text(lab, x0, y, col, shadow=None)
        c.raw(f'<rect x="{x0}" y="{y + 18}" width="{x1 - x0}" height="1" fill="{DGREY}"/>')
        d = ""
        if k == 0:
            for x in range(x0, x1, 3):
                d += f"M{x} {y + 11}h1v8h-1z"
        elif k == 1:
            x = x0
            while x < x1:
                d += f"M{x} {y + 11}h1v8h-1z"
                x += 3 if zone[0] <= x <= zone[1] else 24
        else:
            for x in (46, 140, 176, 250):
                d += f"M{x} {y + 9}h3v10h-3z"
        c.raw(f'<path d="{d}" fill="{col}"/>')
    c.raw(f'<g class="scn"><rect x="{x0}" y="22" width="1" height="88" fill="{CYAN}"/><rect x="{x0 - 5}" y="22" width="5" height="88" fill="{CYAN}" opacity=".12"/></g>')
    c.css.append(".scn{animation:sn 5s steps(48,end) infinite}@keyframes sn{from{transform:translateX(0)}to{transform:translateX(288px)}}")
    c.text("PLAYER NEAR ZONE", 165, 102, ORANGE, shadow=None, anchor="m")
    c.text("SCHEDULING MODEL, NOT A BENCHMARK", 160, 118, GREY, shadow=None, anchor="m")
    c.save()


# ------------------------------------------------------------------- labels
def labels():
    items = [("MEASURED", GREEN, "RAN A TOOL"), ("STATIC", ORANGE, "READ CODE"), ("INFERRED", CYAN, "FROM DOCS"), ("NOT TESTED", RED, "HOW TO RUN")]
    c = Canvas("labels.svg", 320, 66, "Evidence labels: measured, static, inferred, not tested")
    c.bg()
    c.text("EVERY FINDING GETS A LABEL", 160, 6, WHITE, anchor="m")
    c.css.append(seq_css("lb", 4, 4))
    for i, (t, col, d) in enumerate(items):
        x, y = 8 + i * 77, 20
        c.window(x, y, 72, 38, "#2a2e9a", "#000028")
        c.text(t, x + 36, y + 8, col, anchor="m")
        c.text(d, x + 36, y + 24, GREY, shadow=None, anchor="m")
        c.raw(f'<rect class="lb{i}" x="{x}" y="{y + 36}" width="72" height="2" fill="{col}" opacity="0"/>')
    c.save()


# -------------------------------------------------------------------- gates
def gates():
    items = ["SECURITY BYPASS", "DATA CORRUPTION", "UNBOUNDED WORK", "UNCANCELLABLE RETRIES", "OWNED ENTITY LEAKS", "BUDGET REGRESSION"]
    c = Canvas("gates.svg", 320, 118, "Release blockers (PS1 style warning window)")
    c.bg()
    c.text("STOP RELEASE IF ANY APPLIES", 160, 6, RED, anchor="m", cls="blink")
    c.window(8, 18, 304, 70, "#9a1428", "#1a0008")
    for i, t in enumerate(items):
        col, row = divmod(i, 3)
        x, y = 18 + col * 150, 28 + row * 19
        c.raw(f'<g class="xb{i % 2}">{c.sprite(XICON, {"#": RED}, x, y)}</g>')
        c.text(t, x + 12, y, WHITE)
    c.css.append(".xb0{animation:x0 1s steps(1,end) infinite}.xb1{animation:x0 1s steps(1,end) infinite reverse}@keyframes x0{0%{opacity:1}50%{opacity:.25}}")
    c.text("NEVER FAKE PROFILER DATA", 160, 95, GREY, shadow=None, anchor="m")
    c.text("UNRUN TESTS ARE MARKED NOT TESTED", 160, 104, GREY, shadow=None, anchor="m")
    c.save()


# ------------------------------------------------------------------- footer
def footer():
    c = Canvas("footer.svg", 320, 40, "Measure first. Optimize the bottleneck. Prove it.")
    c.bg()
    c.text("MEASURE FIRST. OPTIMIZE. PROVE IT.", 160, 8, WHITE, anchor="m")
    c.text("PRESS START", 160, 24, YELLOW, anchor="m", cls="blink")
    c.raw(f'<rect x="0" y="36" width="320" height="4" fill="url(#{c.dpat("#1a2480", "#05051a")})"/>')
    c.save()


if __name__ == "__main__":
    banner()
    divider()
    workflow()
    pillars()
    lanes()
    labels()
    gates()
    footer()
