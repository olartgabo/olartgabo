"""Draw the SVG header and project cards used by README.md.

GitHub shows README images without external files, so each SVG embeds the
few glyphs it needs. Run from the repository root:

    pip install fonttools brotli
    python tools/build.py path/to/node_modules

The fonts come from the @fontsource packages (SIL Open Font License).
"""
import base64, io, math, random, sys
from html import escape
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

MODULES = Path(sys.argv[1])
FONTS = {
    "S": (MODULES / "@fontsource-variable/schibsted-grotesk/files/schibsted-grotesk-latin-wght-normal.woff2", 600),
    "I": (MODULES / "@fontsource-variable/inter/files/inter-latin-wght-normal.woff2", 450),
    "F": (MODULES / "@fontsource/instrument-serif/files/instrument-serif-latin-400-italic.woff2", None),
    "M": (MODULES / "@fontsource/ibm-plex-mono/files/ibm-plex-mono-latin-400-normal.woff2", None),
}
OUT = Path("assets")
INK, DIM, LINE, HOT = "#f4f3ee", "#a9adb4", "#2a2d33", "#ff5c1e"


class Art:
    def __init__(self, w, h, title, desc):
        self.w, self.h, self.title, self.desc = w, h, title, desc
        self.body, self.css, self.used = [], [], {}

    def add(self, s):
        self.body.append(s)

    def text(self, x, y, s, size, font="I", fill=INK, extra=""):
        self.used.setdefault(font, set()).update(s)
        self.add(f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" fill="{fill}" {extra}>{escape(s)}</text>')

    def faces(self):
        for name, chars in self.used.items():
            path, weight = FONTS[name]
            font = TTFont(path)
            if weight:
                font = instantiateVariableFont(font, {"wght": weight})
            opt = subset.Options(flavor="woff2", layout_features=["kern", "liga", "calt"])
            sub = subset.Subsetter(opt)
            sub.populate(text="".join(chars))
            sub.subset(font)
            font.flavor = "woff2"
            buf = io.BytesIO()
            font.save(buf)
            data = base64.b64encode(buf.getvalue()).decode()
            yield f"@font-face{{font-family:{name};src:url(data:font/woff2;base64,{data})}}"

    def save(self, name):
        css = "".join(self.faces()) + "".join(self.css) + "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
        (OUT / name).write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" role="img" aria-labelledby="t d">'
            f'<title id="t">{escape(self.title)}</title><desc id="d">{escape(self.desc)}</desc><style>{css}</style>'
            f'<clipPath id="c"><rect width="{self.w}" height="{self.h}" rx="14"/></clipPath><g clip-path="url(#c)">'
            f'<rect width="{self.w}" height="{self.h}" fill="#08090b"/>' + "".join(self.body) + "</g></svg>\n")


def poly(points):
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in points)


def header():
    a = Art(1280, 520, "Gabriel Olarte", "Bolivia founding engineer and site lead at MCPJam. An orange core turns inside a set of rings.")
    a.css.append(
        "@keyframes r{to{transform:rotate(360deg)}}@keyframes l{to{transform:rotate(-360deg)}}"
        "@keyframes p{50%{opacity:.72;transform:scale(1.07)}}@keyframes e{0%{opacity:0;transform:translateY(0)}25%{opacity:.9}to{opacity:0;transform:translateY(-190px)}}"
        ".r{animation:r linear infinite}.l{animation:l linear infinite}.p{animation:p 5s ease-in-out infinite}.e{animation:e linear infinite}")
    a.add('<defs><radialGradient id="g"><stop stop-color="#fff0cf"/><stop offset=".2" stop-color="#ffb060"/><stop offset=".55" stop-color="#ff5c1e"/><stop offset="1" stop-color="#7d1f00"/></radialGradient>'
          '<radialGradient id="h"><stop stop-color="#ff5c1e" stop-opacity=".5"/><stop offset="1" stop-color="#ff5c1e" stop-opacity="0"/></radialGradient></defs>')
    a.add('<circle cx="960" cy="260" r="330" fill="url(#h)" opacity=".55"/><g transform="translate(960 260)">')
    a.add('<circle r="246" fill="none" stroke="#fff" stroke-opacity=".13"/>')
    ticks = "".join(f"M{math.cos(t)*228:.1f} {math.sin(t)*228:.1f}L{math.cos(t)*(236 if i%5 else 243):.1f} {math.sin(t)*(236 if i%5 else 243):.1f}" for i in range(120) for t in [i*math.tau/120])
    a.add(f'<path d="{ticks}" stroke="#fff" stroke-opacity=".3"/>')
    for radius, width, dash, color, secs, way, tilt in [
        (206, 13, "210 46 120 30", "#8e959f", 64, "r", (1, 1)),
        (206, 2, "60 500", HOT, 17, "l", (1, 1)),
        (170, 18, "250 60 90 40", "#c9ced6", 46, "l", (1, .46)),
        (170, 3, "90 300", "#ff8a4c", 13, "r", (1, .46)),
        (132, 11, "120 34 200 50", "#6c737d", 34, "r", (.44, 1)),
        (132, 2, "44 260", HOT, 9, "l", (.44, 1)),
        (98, 4, "3 9", "#ff9a5e", 40, "l", (1, 1)),
    ]:
        a.add(f'<g transform="rotate(-24) scale({tilt[0]} {tilt[1]})"><circle class="{way}" style="animation-duration:{secs}s" r="{radius}" fill="none" stroke="{color}" stroke-width="{width}" stroke-dasharray="{dash}"/></g>')
    a.add('<circle class="p" r="66" fill="url(#g)"/></g>')
    rng = random.Random(4)
    for _ in range(26):
        a.add(f'<circle class="e" cx="{rng.uniform(560,1260):.0f}" cy="{rng.uniform(220,530):.0f}" r="{rng.uniform(.9,2.3):.1f}" fill="#ff8a4c" style="animation-duration:{rng.uniform(6,13):.1f}s;animation-delay:-{rng.uniform(0,12):.1f}s"/>')
    a.add(f'<circle cx="69" cy="76" r="5" fill="{HOT}"/>')
    a.text(86, 82, "COCHABAMBA, BOLIVIA", 17, "M", DIM, 'letter-spacing="2"')
    a.text(56, 236, "Gabriel", 138, "S", INK, 'letter-spacing="-7.5"')
    a.text(56, 366, "Olarte", 150, "F", INK, 'letter-spacing="-3"')
    a.add(f'<circle cx="412" cy="357" r="10" fill="{HOT}"/>')
    a.text(62, 438, "Bolivia founding engineer & site lead at MCPJam", 24, "I", INK, 'letter-spacing="-.4"')
    a.text(62, 472, "I build developer tools for AI agents.", 24, "I", DIM, 'letter-spacing="-.4"')
    a.save("header.svg")


def card(name, title, line, number, draw):
    a = Art(620, 380, title, line)
    a.css.append("@keyframes d{to{stroke-dashoffset:-1000}}.d{stroke-dasharray:70 930;animation:d linear infinite}"
                 "@keyframes b{50%{opacity:.25}}.b{animation:b 3s ease-in-out infinite}")
    draw(a)
    a.add('<linearGradient id="v" x2="0" y2="1"><stop offset=".45" stop-color="#08090b" stop-opacity="0"/><stop offset=".78" stop-color="#08090b"/></linearGradient><rect width="620" height="380" fill="url(#v)"/>')
    a.text(32, 48, number, 18, "M", HOT, 'letter-spacing="1"')
    a.text(30, 316, title, 50, "S", INK, 'letter-spacing="-2.4"')
    a.text(32, 350, line, 22, "I", DIM, 'letter-spacing="-.4"')
    a.add(f'<path d="M566 40H588V62M588 40L562 66" fill="none" stroke="{INK}" stroke-width="2.4"/>')
    a.save(name + ".svg")


def flow(a, d, secs, delay=0, w=2.6):
    a.add(f'<path class="d" pathLength="1000" d="{d}" fill="none" stroke="{HOT}" stroke-width="{w}" stroke-linecap="round" style="animation-duration:{secs}s;animation-delay:-{delay}s"/>')


def inspector(a):
    for k, end in enumerate([72, 145, 218]):
        for i in range(9):
            o = (i - 4) * 5.5
            d = f"M60 {145+o*.5:.1f}C250 {145+o*.5:.1f} 300 {end+o:.1f} 520 {end+o:.1f}"
            a.add(f'<path d="{d}" fill="none" stroke="#7d858f" stroke-opacity=".5"/>')
            if i == 4:
                flow(a, d, 4 + k * .7, k)
        a.add(f'<circle cx="520" cy="{end}" r="6" fill="{HOT}"/>')
    a.add(f'<circle cx="60" cy="145" r="8" fill="{INK}"/>')


def vela(a):
    rng = random.Random(7)
    iso = lambda x, y, z: (310 + (x - y) * 1.35, 60 + (x + y) * .42 + z)
    last = None
    for layer, count in enumerate([5, 10, 22]):
        z = layer * 58
        a.add(f'<path d="{poly([iso(0,0,z),iso(150,0,z),iso(150,150,z),iso(0,150,z)])}Z" fill="#0d1015" fill-opacity=".75" stroke="#59616c"/>')
        pts = [(rng.uniform(12, 138), rng.uniform(12, 138)) for _ in range(count)]
        for x, y in pts:
            near = sorted(pts, key=lambda q: (q[0]-x)**2 + (q[1]-y)**2)[1:3]
            for q in near:
                a.add(f'<path d="{poly([iso(x,y,z),iso(*q,z)])}" stroke="#7d858f" stroke-opacity=".55"/>')
        for x, y in pts:
            px, py = iso(x, y, z)
            a.add(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3" fill="#cfd4db"/>')
        route = sorted(pts, key=lambda q: abs(q[0]-75) + abs(q[1]-75))[:3]
        path = [iso(*q, z) for q in route]
        last = (last or []) + path
    flow(a, poly(last), 5, 0, 3.4)
    a.add(f'<circle class="b" cx="{last[-1][0]:.1f}" cy="{last[-1][1]:.1f}" r="8" fill="{HOT}"/>')


def forma(a):
    # A stack of sheets, each folded upward at the cut line.
    for i in range(15):
        y, o = 222 - i * 5, .25 + i * .035
        a.add(f'<path d="M110 {y}H350L454 {y-88}" fill="none" stroke="#7d858f" stroke-opacity="{o:.2f}" stroke-linejoin="round"/>')
    flow(a, "M110 152H350L454 64", 4.2, 0, 3.2)
    a.add(f'<path class="b" d="M350 118V244" stroke="{HOT}" stroke-width="2" stroke-dasharray="4 6"/>')


def sendsei(a):
    rng = random.Random(12)
    for _ in range(34):
        x, y, r = rng.uniform(40, 580), rng.uniform(78, 250), rng.uniform(6, 15)
        pts = [(x + math.cos(k*math.tau/7)*r*rng.uniform(.7, 1.2), y + math.sin(k*math.tau/7)*r*rng.uniform(.6, 1)) for k in range(7)]
        a.add(f'<path d="{poly(pts)}Z" fill="none" stroke="#7d858f" stroke-opacity=".5"/>')
    bones = [[(238, 78), (268, 122), (304, 112), (338, 114), (376, 76), (398, 34)], [(304, 112), (300, 172), (336, 174), (338, 114)], [(300, 172), (252, 196), (262, 244)], [(336, 174), (392, 184), (398, 236)]]
    for b in bones:
        a.add(f'<path d="{poly(b)}" fill="none" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>')
    a.add(f'<circle cx="322" cy="84" r="15" fill="none" stroke="{INK}" stroke-width="3"/>')
    for i, (x, y) in enumerate({p for b in bones for p in b}):
        a.add(f'<circle class="b" cx="{x}" cy="{y}" r="5.5" fill="{HOT}" style="animation-delay:-{i*.3:.1f}s"/>')


def once(a):
    for k in range(5):
        o = k * 13
        a.add(f'<rect x="{190+o}" y="{38+o}" width="290" height="172" rx="8" fill="#0b0d11" stroke="#7d858f" stroke-opacity="{.25+k*.15:.2f}"/>')
    a.add('<path d="M242 118H532" stroke="#7d858f" stroke-opacity=".7"/>')
    for i in range(3):
        a.add(f'<circle cx="{258+i*15}" cy="104" r="4" fill="#7d858f"/>')
    pts = [(272, 154), (350, 154), (350, 198), (440, 198), (440, 146), (498, 146)]
    a.add(f'<path d="{poly(pts)}" fill="none" stroke="#7d858f" stroke-dasharray="3 6"/>')
    flow(a, poly(pts), 4.5, 0, 3.2)
    for x, y in pts[::2] + pts[-1:]:
        a.add(f'<rect x="{x-6}" y="{y-6}" width="12" height="12" rx="3" fill="#0b0d11" stroke="{HOT}" stroke-width="2"/>')


def dna(a):
    for side in (0, math.pi):
        pts = [(40 + i * 5.4, 140 + math.sin(i / 11 + side) * 74) for i in range(101)]
        a.add(f'<path d="{poly(pts)}" fill="none" stroke="#cfd4db" stroke-width="2"/>')
        flow(a, poly(pts), 7, side * 2, 4)
    for i in range(2, 100, 4):
        x, y = 40 + i * 5.4, math.sin(i / 11) * 74
        a.add(f'<path d="M{x:.1f} {140+y:.1f}V{140-y:.1f}" stroke="#7d858f" stroke-opacity=".55"/>')
        a.add(f'<rect x="{x-4:.1f}" y="{136+y*.35:.1f}" width="8" height="8" fill="{HOT if i%12==2 else "#59616c"}"/>')


OUT.mkdir(exist_ok=True)
header()
card("inspector", "MCPJam Inspector", "One MCP app, tested across AI clients", "TYPESCRIPT", inspector)
card("vela", "VELA", "Vector search from scratch, in Rust", "RUST", vela)
card("forma", "FORMA", "AI designs checked against real parts", "PYTHON", forma)
card("sendsei", "Sendsei", "Climbing video review, frame by frame", "JAVASCRIPT", sendsei)
card("once", "Once", "Record a browser task once, then replay it", "TYPESCRIPT", once)
card("design-dna", "Design DNA", "Any website as a searchable UI library", "TYPESCRIPT", dna)
