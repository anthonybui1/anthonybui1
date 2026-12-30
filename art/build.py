"""Draws the profile's animated pictures. GitHub strips scripts, styles and web fonts from a
README, so everything is CSS inside an SVG and every letter is an outline.

    pip install fonttools brotli
    python art/build.py <bowlby-one .woff2> <archivo-black .woff2>

Both fonts are on npm, as @fontsource/bowlby-one and @fontsource/archivo-black.
"""
import math
import random
import sys
from pathlib import Path

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

OUT = Path(__file__).parent
NAVY = "#12304a"
RED, CREAM, YELLOW = "#e53e2f", "#fff7ea", "#ffd24d"


class Font:
    def __init__(self, path):
        font = TTFont(path)
        self.glyphs, self.cmap = font.getGlyphSet(), font.getBestCmap()
        bounds = BoundsPen(self.glyphs)
        self.glyphs[self.cmap[ord("H")]].draw(bounds)
        self.cap = bounds.bounds[3]

    def text(self, s, x, y, cap, fill="currentColor", anchor="start", gap=0.0, extra=""):
        """Outline `s` with its baseline at y and capitals `cap` tall. `gap` is extra spacing."""
        k = cap / self.cap
        names = [self.cmap[ord(c)] for c in s]
        width = sum(self.glyphs[n].width * k + gap for n in names) - gap
        x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
        pen = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for n in names:
            self.glyphs[n].draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
            x += self.glyphs[n].width * k + gap
        return f'<path fill="{fill}" {extra} d="{pen.getCommands()}"/>'


def svg(w, h, title, css, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img">'
        f"<title>{title}</title><style>{css}"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
        f"</style>{body}</svg>"
    )


# ---------------------------------------------------------------- the squat

W, H, SEA = 1200, 640, 478
THEMES = {
    "light": dict(sky=("#8fd3f0", "#fdf0d2"), name=NAVY, hills="#9cc9c4", hills2="#6fb0ae",
                  sea=("#4fa3c8", "#20709a", "#14506f"), pier="#3b6078", wheel="#3b6078", post=NAVY),
    "dark": dict(sky=("#0a1330", "#3b2a63"), name=CREAM, hills="#241f4d", hills2="#1a1a40",
                 sea=("#1f4d78", "#143a60", "#0c2543"), pier="#0d1230", wheel="#7f78c9", post="#6f88b3"),
}

# One loop is one rep: stand, sink below depth, grind back up, three white lights.
SQUAT_CSS = """
.a{animation:7s infinite}
.squat{animation-name:squat;animation-timing-function:cubic-bezier(.45,0,.4,1)}
@keyframes squat{0%,9%{transform:translateY(0)}30%,35%{transform:translateY(112px)}
46%{transform:translateY(58px)}52%{transform:translateY(52px)}60%{transform:translateY(-10px)}64%,100%{transform:translateY(0)}}
.sway{animation:sway 3.5s ease-in-out infinite;transform-origin:0 0}
@keyframes sway{0%,100%{transform:rotate(-1.6deg)}50%{transform:rotate(1.6deg)}}
.bl{animation-name:bl}.br{animation-name:br}
@keyframes bl{0%,9%,68%,100%{transform:rotate(0)}22%{transform:rotate(1.5deg)}33%,48%{transform:rotate(-5deg)}60%{transform:rotate(2.5deg)}}
@keyframes br{0%,9%,68%,100%{transform:rotate(0)}22%{transform:rotate(-1.5deg)}33%,48%{transform:rotate(5deg)}60%{transform:rotate(-2.5deg)}}
.strain{opacity:0;animation-name:strain}.happy{animation-name:happy}
@keyframes strain{0%,8%{opacity:0}9%,60%{opacity:1}61%,100%{opacity:0}}
@keyframes happy{0%,8%{opacity:1}9%,60%{opacity:0}61%,100%{opacity:1}}
.sweat{opacity:0;animation-name:sweat}
@keyframes sweat{0%,36%{opacity:0;transform:translate(0,0)}40%{opacity:1}52%{opacity:1}58%,100%{opacity:0;transform:translate(var(--dx),-46px)}}
.l1{animation-name:l1}.l2{animation-name:l2}.l3{animation-name:l3}
@keyframes l1{0%,65%{opacity:0}66%,97%{opacity:1}100%{opacity:0}}
@keyframes l2{0%,69%{opacity:0}70%,97%{opacity:1}100%{opacity:0}}
@keyframes l3{0%,73%{opacity:0}74%,97%{opacity:1}100%{opacity:0}}
.good{transform-origin:center;transform-box:fill-box;animation-name:good}
@keyframes good{0%,74%{opacity:0;transform:scale(.4) rotate(-14deg)}78%{opacity:1;transform:scale(1.12) rotate(-4deg)}81%,96%{opacity:1;transform:scale(1) rotate(-6deg)}99%,100%{opacity:0;transform:scale(1) rotate(-6deg)}}
.hop{animation-name:hop}
@keyframes hop{0%,74%,86%,100%{transform:translateY(0)}77%,83%{transform:translateY(-13px)}80%{transform:translateY(0)}}
.ring{transform-origin:center;transform-box:fill-box;opacity:0;animation-name:ring}
@keyframes ring{0%,14%{opacity:0;transform:scale(.7)}22%{opacity:.8}38%{opacity:0;transform:scale(1.5)}50%{opacity:0;transform:scale(.7)}57%{opacity:.8}72%,100%{opacity:0;transform:scale(1.6)}}
.w1{animation:drift 9s linear infinite}.w2{animation:drift 6s linear infinite reverse}.w3{animation:drift 4.5s linear infinite}
@keyframes drift{to{transform:translateX(-200px)}}
.spin{animation:spin 40s linear infinite}@keyframes spin{to{transform:rotate(360deg)}}
.tw{animation:tw 3s ease-in-out infinite}@keyframes tw{50%{opacity:.25}}
.fly{animation:fly 28s linear infinite}@keyframes fly{to{transform:translateX(-1500px)}}
"""


def wave(y, amp, cls, fill):
    d = f"M-20 {y}" + "".join(f"q50 {-amp * 2} 100 0t100 0" for _ in range(8)) + f"V{H}H-20Z"
    return f'<path class="{cls}" fill="{fill}" d="{d}"/>'


def buoy():
    def half_width(y):
        return 44 + (y + 235) / 185 * 34

    def band(top, bottom, fill):
        a, b = half_width(top), half_width(bottom)
        return f'<path fill="{fill}" d="M{-a:.1f} {top}H{a:.1f}L{b:.1f} {bottom}H{-b:.1f}Z"/>'

    line = f'stroke="{NAVY}" stroke-width="10" stroke-linejoin="round" stroke-linecap="round"'

    def bar(side):
        plates = ""
        for x, w, h, fill in ((166, 26, 156, RED), (192, 26, 156, RED), (218, 22, 132, "#2f7fd1"), (240, 16, 92, YELLOW)):
            left = x if side > 0 else -x - w
            plates += f'<rect x="{left}" y="{-216 - h / 2:.0f}" width="{w}" height="{h}" rx="7" fill="{fill}" stroke="{NAVY}" stroke-width="7"/>'
        cls = "br" if side > 0 else "bl"
        return (f'<g class="a {cls}" style="transform-origin:0 -216px">'
                f'<path d="M0-216H{side * 288}" stroke="{NAVY}" stroke-width="19" stroke-linecap="round"/>'
                f'<path d="M0-216H{side * 286}" stroke="#c9d6de" stroke-width="8" stroke-linecap="round"/>{plates}</g>')

    def arm(s):
        d = f"M{s * 60}-158Q{s * 112}-120 {s * 112}-212"
        return (f'<path d="{d}" fill="none" stroke="{NAVY}" stroke-width="30" stroke-linecap="round"/>'
                f'<path d="{d}" fill="none" stroke="{YELLOW}" stroke-width="13" stroke-linecap="round"/>'
                f'<circle cx="{s * 112}" cy="-216" r="18" fill="{YELLOW}" stroke="{NAVY}" stroke-width="8"/>')

    ink = f'fill="none" stroke="{NAVY}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"'
    happy = (f'<g class="a happy"><circle cx="-23" cy="-163" r="7.5" fill="{NAVY}"/><circle cx="23" cy="-163" r="7.5" fill="{NAVY}"/>'
             f'<path {ink} d="M-15-141Q0-120 15-141"/></g>')
    strain = (f'<g class="a strain"><path {ink} d="M-33-172L-17-163L-33-154M33-172L17-163L33-154"/>'
              f'<rect x="-19" y="-143" width="38" height="17" rx="6" fill="#fff" stroke="{NAVY}" stroke-width="6"/>'
              f'<path d="M-6-143V-126M6-143V-126" stroke="{NAVY}" stroke-width="4"/></g>')
    sweat = "".join(f'<path class="a sweat" style="--dx:{dx}px" fill="#eafaff" stroke="{NAVY}" stroke-width="4" d="M{x} {y}q-9 14 0 18q9-4 0-18Z"/>'
                    for x, y, dx in ((-78, -262, -34), (80, -266, 36), (-62, -292, -18)))
    arcs = "".join(f'<path class="a l3" fill="none" stroke="#f5a623" stroke-width="10" stroke-linecap="round" d="{d}"/>'
                   for d in ("M-52-338Q-72-314-56-288", "M52-338Q72-314 56-288", "M-82-354Q-116-316-88-276", "M82-354Q116-316 88-276"))
    return (
        f'<g class="a squat"><g class="sway">{bar(-1)}{bar(1)}'
        f'<path d="M-22-272V-302a22 22 0 0 1 44 0V-272Z" fill="{YELLOW}" {line}/>'
        + band(-235, -192, RED) + band(-192, -112, CREAM) + band(-112, -48, RED)
        + f'<path d="M-44-235L-78-48H78L44-235Z" fill="none" {line}/>'
        f'<rect x="-60" y="-276" width="120" height="46" rx="14" fill="{NAVY}"/>'
        f'<rect x="-122" y="-54" width="244" height="84" rx="42" fill="{YELLOW}" {line}/>'
        f"{arm(-1)}{arm(1)}{happy}{strain}{sweat}{arcs}</g></g>"
    )


def judge(n, x, post):
    """A gull in a red tie on a mooring post, with the lamp it answers with."""
    line = f'stroke="{NAVY}" stroke-width="6" stroke-linejoin="round" stroke-linecap="round"'
    return (
        f'<g transform="translate({x} 474)">'
        f'<path d="M-46 0V-128" stroke="{post}" stroke-width="9"/><circle cx="-46" cy="-146" r="25" fill="{post}"/>'
        f'<circle cx="-46" cy="-146" r="15" fill="#1d3f5a"/>'
        f'<g class="a l{n}"><circle cx="-46" cy="-146" r="42" fill="#fff" opacity=".35"/><circle cx="-46" cy="-146" r="19" fill="#fff"/></g>'
        f'<path d="M-60 0H34V170H-60Z" fill="#8a5a3c" {line}/><path d="M-60 0H34" stroke="#c98d5f" stroke-width="9"/>'
        f'<g class="a hop"><path d="M-14-20V-3M2-20V-3" stroke="#f08a24" stroke-width="6" stroke-linecap="round"/>'
        f'<path d="M-50-36C-34-34-28-50-22-66C-20-92 22-94 24-68C26-40 14-16-10-16C-28-16-42-24-50-36Z" fill="#fff" {line}/>'
        f'<path d="M-46-36C-30-52-6-54 0-42C-6-26-28-24-46-36Z" fill="#9fb3c1" {line}/>'
        f'<path d="M23-72L45-64L23-58Z" fill="#f5a623" {line}/><circle cx="9" cy="-70" r="4.5" fill="{NAVY}"/>'
        f'<path d="M14-48L22-46L20-26L13-22L10-29Z" fill="{RED}"/></g></g>'
    )


def scenery(name, t):
    rnd = random.Random(74)
    out = ""
    if name == "dark":
        for i in range(46):
            twinkle = f' class="tw" style="animation-delay:-{rnd.random() * 3:.1f}s"' if i % 3 == 0 else ""
            out += f'<circle{twinkle} cx="{rnd.randint(10, W - 10)}" cy="{rnd.randint(10, 330)}" r="{rnd.choice((1.5, 2, 3))}" fill="#fff"/>'
        out += '<path d="M1096 52a52 52 0 1 0 42 84a44 44 0 0 1-42-84Z" fill="#fff3c9"/>'
    else:
        out += '<circle cx="1080" cy="112" r="92" fill="#fff" opacity=".35"/><circle cx="1080" cy="112" r="60" fill="#ffd24d"/>'
    out += f'<path fill="{t["hills"]}" d="M0 430Q120 372 250 402T520 384T800 410T1200 372V520H0Z"/>'
    out += f'<path fill="{t["hills2"]}" d="M0 446Q160 412 330 438T700 432T1200 424V520H0Z"/>'
    if name == "dark":
        for _ in range(70):
            x = rnd.randint(0, W)
            out += f'<rect x="{x}" y="{rnd.randint(446, 464)}" width="4" height="4" fill="{rnd.choice(("#ffd98a", "#ffb35c", "#fff1c9"))}"/>'
    spokes = cabins = ""
    for i in range(10):
        a = i * math.pi / 5
        x, y = 62 * math.cos(a), 62 * math.sin(a)
        spokes += f"M0 0L{x:.0f} {y:.0f}"
        cabins += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="8" fill="{(RED, YELLOW, CREAM)[i % 3]}"/>'
    out += (f'<g transform="translate(1108 366)"><path d="M0 0L-34 96M0 0L34 96" stroke="{t["wheel"]}" stroke-width="7"/>'
            f'<g class="spin"><circle r="62" fill="none" stroke="{t["wheel"]}" stroke-width="6"/>'
            f'<path d="{spokes}" stroke="{t["wheel"]}" stroke-width="3"/>{cabins}</g></g>'
            f'<path fill="{t["pier"]}" d="M1010 446H1200V460H1010ZM1030 460h9v60h-9ZM1080 460h9v60h-9ZM1130 460h9v60h-9ZM1180 460h9v60h-9Z"/>')
    return out


def squat(name, display):
    t = THEMES[name]
    rings = "".join(f'<ellipse class="a ring" cx="770" cy="{SEA + 14}" rx="{rx}" ry="15" fill="none" stroke="#fff" stroke-width="6"/>' for rx in (170, 225))
    birds = "" if name == "dark" else f'<g class="fly" fill="none" stroke="{NAVY}" stroke-width="5" stroke-linecap="round"><path d="M1240 214q14-16 26 0q12-16 26 0M1310 250q11-13 21 0q10-13 21 0"/></g>'
    glow = "" if name == "light" else '<g class="a squat"><circle cx="770" cy="176" r="150" fill="url(#glow)"/></g>'
    body = (
        f'<defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="{t["sky"][0]}"/><stop offset=".75" stop-color="{t["sky"][1]}"/></linearGradient>'
        f'<radialGradient id="glow"><stop stop-color="{YELLOW}" stop-opacity=".55"/><stop offset="1" stop-color="{YELLOW}" stop-opacity="0"/></radialGradient>'
        f'<clipPath id="card"><rect width="{W}" height="{H}" rx="28"/></clipPath></defs><g clip-path="url(#card)">'
        f'<rect width="{W}" height="{H}" fill="url(#sky)"/>{scenery(name, t)}{birds}'
        + display.text("ANTHONY", 52, 136, 77, t["name"]) + display.text("BUI", 52, 238, 77, t["name"])
        + wave(SEA - 14, 11, "w1", t["sea"][0]) + glow
        + f'<g transform="translate(770 {SEA})">{buoy()}</g>{rings}'
        + wave(SEA + 34, 14, "w2", t["sea"][1])
        + "".join(judge(n, x, t["post"]) for n, x in ((1, 96), (2, 226), (3, 356)))
        + wave(SEA + 98, 14, "w3", t["sea"][2])
        + f'<g class="a good">{display.text("GOOD LIFT!", 640, 600, 46, YELLOW, extra=f"""stroke="{NAVY}" stroke-width="12" stroke-linejoin="round" paint-order="stroke" """)}</g></g>'
    )
    return svg(W, H, "A buoy squats a loaded barbell at sea while three seagull judges watch", SQUAT_CSS, body)


# ------------------------------------------------------------ the eye chart

CHART = [("GO", 124), ("AWS VUE", 70), ("RUST BASH", 53), ("REACT PYTHON", 39),
         ("NODE.JS MONGODB", 30), ("JAVASCRIPT TYPESCRIPT", 22), ("POSTGRESQL", 17),
         ("IF YOU CAN READ THIS YOU MAY REVIEW MY CODE", 9)]
ROOMS = {"light": dict(wall="#dcefe9", ink=NAVY, off="#b5d3cb"), "dark": dict(wall="#10202f", ink=CREAM, off="#2a4358")}

# "Better one, or two?" The lenses take turns, and the last one leaves the chart sharp.
CHART_CSS = """
.a{animation:16s infinite step-end}
.b2,.b1{opacity:0}
.b2{animation-name:b2}@keyframes b2{0%{opacity:1}9%{opacity:0}18%{opacity:1}26%,100%{opacity:0}}
.b1{animation-name:b1}@keyframes b1{0%{opacity:0}9%{opacity:1}18%,100%{opacity:0}}
.s{animation-name:s}@keyframes s{0%{opacity:0}26%,100%{opacity:1}}
.one{opacity:0;animation-name:one}@keyframes one{0%{opacity:1}9%{opacity:0}18%{opacity:1}26%,100%{opacity:0}}
.two{animation-name:two}@keyframes two{0%{opacity:0}9%{opacity:1}18%{opacity:0}26%,100%{opacity:1}}
"""


def chart(name, display, sloan):
    r = ROOMS[name]
    rows, y, scores = "", 48, (200, 100, 70, 50, 40, 30, 20, 10)
    marks = ""
    for i, ((words, cap), score) in enumerate(zip(CHART, scores)):
        y += cap
        rows += sloan.text(words, 404, y, cap, NAVY, "middle", cap * (0.16 if i else 0.3))
        marks += sloan.text(f"20/{score}", 806, y - cap / 2 + 7, 14, "#7d8f9b", "end")
        y += {3: 46, 5: 46}.get(i, 30)
        if i in (3, 5):
            marks += f'<rect x="74" y="{y - 27}" width="732" height="7" rx="3" fill="{"#2e9d62" if i == 3 else RED}"/>'
    height = y + 44

    def lens(cls, n, cy):
        def dial(ring, glass, ink):
            return (f'<circle cx="1010" cy="{cy}" r="98" fill="{glass}" stroke="{ring}" stroke-width="20"/>'
                    + display.text(n, 1010, cy + 40, 80, ink, "middle"))
        return dial(r["off"], r["wall"], r["off"]) + f'<g class="a {cls}">{dial(NAVY if name == "light" else YELLOW, YELLOW if name == "light" else "#24405a", NAVY if name == "light" else YELLOW)}</g>'

    mid = height / 2
    body = (
        f'<defs><filter id="f1"><feGaussianBlur stdDeviation="5"/></filter><filter id="f2"><feGaussianBlur stdDeviation="13"/></filter>'
        f'<g id="rows">{rows}</g></defs><rect width="1200" height="{height:.0f}" rx="28" fill="{r["wall"]}"/>'
        f'<rect x="36" y="22" width="800" height="{height - 44:.0f}" rx="12" fill="#fffdf6"/>{marks}'
        '<g class="a s"><use href="#rows"/></g><g class="a b1"><use href="#rows" filter="url(#f1)"/></g><g class="a b2"><use href="#rows" filter="url(#f2)"/></g>'
        + display.text("BETTER ONE", 1010, mid - 268, 27, r["ink"], "middle") + lens("one", "1", mid - 128)
        + lens("two", "2", mid + 128) + display.text("OR TWO?", 1010, mid + 292, 27, r["ink"], "middle")
    )
    return svg(1200, round(height), "An eye chart whose letters spell the tools Anthony likes", CHART_CSS, body)


if __name__ == "__main__":
    display, sloan = Font(sys.argv[1]), Font(sys.argv[2])
    for theme in ("light", "dark"):
        (OUT / f"squat-{theme}.svg").write_text(squat(theme, display))
        (OUT / f"eye-chart-{theme}.svg").write_text(chart(theme, display, sloan))
