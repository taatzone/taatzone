#!/usr/bin/env python3
"""Builds the profile: one blueprint sheet that draws itself, with a figure for every plugin.

Drawn once per theme (blueprint for GitHub's dark theme, ink on white paper for light), then
cut into slices so every figure and every box in the title block is its own link.

Run: python3 scripts/build.py
Reads the plugins and links from the site's repo, kept next to this one (../taatzone-site).
src/mono.woff2 is JetBrains Mono (SIL Open Font License), cut down to the letters used here.
"""
import base64
import importlib.util
import math
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
spec = importlib.util.spec_from_file_location("site_build", ROOT.parent / "taatzone-site/build.py")
site = importlib.util.module_from_spec(spec)
spec.loader.exec_module(site)
PLUGINS = site.PLUGINS
LINKS = {s["key"]: s["url"] for s in site.socials()}
URL = site.SITE["url"]
LINE = "Building quiet tools for loud machines."

W, L, R = 880, 30, 850                          # the sheet, and the drawing area inside its frame
COLS, ROWS = 4, 3                               # room for twelve figures; an empty last place asks what's next
FIGS, ROW = 372, 156
WORK = FIGS + ROWS * ROW
TITLE, END = WORK + 138, WORK + 222

NIGHT = dict(paper="#0c3158", edge="#0a2a4c", ink="#f2f8ff", thin="#8fbbe6", grid="#ffffff", g1=".045", g2=".10", red="#ffb38a", plate="#f2f8ff", plateink="#0c3158")
DAY = dict(paper="#fbfcfd", edge="#fbfcfd", ink="#123f7a", thin="#5b86bb", grid="#1d5aa6", g1=".07", g2=".15", red="#c8452b", plate="#123f7a", plateink="#ffffff")

CSS = """text{font-family:mono,ui-monospace,monospace;font-weight:500}
.d{stroke-dasharray:100;animation:d .9s cubic-bezier(.5,0,.3,1) backwards}@keyframes d{from{stroke-dashoffset:100}}
.f{animation:f .5s ease-out backwards}@keyframes f{from{opacity:0}}
.i,.t{fill:none;stroke-linejoin:round;stroke-linecap:round}.i{stroke:INK;stroke-width:1.7}.t{stroke:THIN;stroke-width:.9}
.c{stroke-dasharray:9 3 2 3}.h{stroke-dasharray:4 3}
@media (prefers-reduced-motion:reduce){*{animation:none!important}.pen{opacity:0}}"""


def grid(c):
    return (f'<defs><pattern id="g" width="10" height="10" patternUnits="userSpaceOnUse"><path d="M10 0H0V10" fill="none" stroke="{c["grid"]}" stroke-opacity="{c["g1"]}"/></pattern>'
            f'<pattern id="G" width="50" height="50" patternUnits="userSpaceOnUse"><path d="M50 0H0V50" fill="none" stroke="{c["grid"]}" stroke-opacity="{c["g2"]}"/></pattern>'
            f'<pattern id="hatch" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0V5" stroke="{c["thin"]}" stroke-width="1.5"/></pattern></defs>')


def frame(c):
    """The sheet itself: paper, squares, and the ruled border with its zone marks."""
    out = f'<rect x=".75" y=".75" width="{W - 1.5}" height="{END - 1.5}" rx="4" fill="{c["paper"]}" stroke="{c["thin"]}" stroke-opacity=".6"/><rect x="{L - 20}" y="10" width="{W - 20}" height="{END - 20}" fill="url(#g)"/><rect x="10" y="10" width="{W - 20}" height="{END - 20}" fill="url(#G)"/>'
    out += f'<rect class="t" x="10" y="10" width="{W - 20}" height="{END - 20}"/><rect class="i" x="{L}" y="30" width="{R - L}" height="{END - 60}"/>'
    for i in range(8):
        x = L + (R - L) / 8 * (i + .5)
        tick = "".join(f'<path class="t" d="M{L + (R - L) / 8 * i:.1f} {a}v20"/>' for a in (10, END - 30)) if i else ""
        out += tick + "".join(f'<text x="{x:.1f}" y="{y}" font-size="10" text-anchor="middle" fill="{c["thin"]}">{i + 1}</text>' for y in (24, END - 16))
    for i in range(7):
        y = 30 + (END - 60) / 7 * (i + .5)
        tick = "".join(f'<path class="t" d="M{a} {30 + (END - 60) / 7 * i:.1f}h20"/>' for a in (10, R)) if i else ""
        out += tick + "".join(f'<text x="{x}" y="{y + 4:.1f}" font-size="10" text-anchor="middle" fill="{c["thin"]}">{"ABCDEFG"[i]}</text>' for x in (20, W - 20))
    # ruled lines between the figures
    for y in (*range(FIGS, WORK + 1, ROW), TITLE):
        out += f'<path class="{"i" if y in (FIGS, TITLE) else "t"}" d="M{L} {y}H{R}"/>'
    for i in range(1, 5):
        out += f'<path class="i" d="M{L + (R - L) / 5 * i:.1f} {TITLE}V{END - 30}"/>'
    for i in range(1, 4):
        out += f'<path class="t" d="M{L + (R - L) / 4 * i:.1f} {FIGS}V{TITLE}"/>'
    return out


def save(name, mode, c, x, y, w, h, body, label, css=""):
    font = base64.b64encode((ROOT / "src/mono.woff2").read_bytes()).decode()
    style = (CSS + css).replace("INK", c["ink"]).replace("THIN", c["thin"])
    (OUT / f"{name}-{mode}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{x} {y} {w} {h}" role="img" aria-label="{escape(label)}">'
        f"<style>@font-face{{font-family:mono;src:url(data:font/woff2;base64,{font}) format('woff2')}}{style}</style>{grid(c)}{frame(c)}{body}</svg>\n")


def text(x, y, s, size, fill, anchor="middle", more=""):
    return f'<text x="{x:g}" y="{y:g}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" {more}>{escape(s)}</text>'


def line(d, cls="i", at=None, more=""):
    """A line that is drawn at the given second."""
    if at is None:
        return f'<path class="{cls}" d="{d}" {more}/>'
    if "c" in cls.split() or "h" in cls.split():     # dashed lines can only fade in
        return f'<path class="{cls} f" style="animation-delay:{at:.2f}s" d="{d}" {more}/>'
    return f'<path class="{cls} d" pathLength="100" style="animation-delay:{at:.2f}s" d="{d}" {more}/>'


def measure(x0, y0, x1, y1, label, c, at, side=0):
    """A dimension line with arrow heads. side: which way a vertical one puts its number."""
    if y0 == y1:
        heads = f"M{x0 + 8} {y0 - 3}L{x0} {y0}L{x0 + 8} {y0 + 3}M{x1 - 8} {y0 - 3}L{x1} {y0}L{x1 - 8} {y0 + 3}"
        w = len(label) * 6.6 + 10
        mid = (x0 + x1) / 2
        shaft, note = f"M{x0} {y0}H{mid - w / 2:.1f}M{mid + w / 2:.1f} {y0}H{x1}", text(mid, y0 + 4, label, 11, c["ink"])
    else:
        heads = f"M{x0 - 3} {y0 + 8}L{x0} {y0}L{x0 + 3} {y0 + 8}M{x0 - 3} {y1 - 8}L{x0} {y1}L{x0 + 3} {y1 - 8}"
        shaft, note = f"M{x0} {y0}V{y1}", text(x0 + side * 6, (y0 + y1) / 2 + 4, label, 11, c["ink"], "start" if side > 0 else "end")
    return f'<g class="f" style="animation-delay:{at:.2f}s"><path class="t" d="{shaft}{heads}"/>{note}</g>'


# ---- the name, built from straight lines and arcs ------------------------------------------
LETTERS = {  # centre line, width, the circles it is built on
    "t": ("M15-86V-18Q15 0 32 0H38M0-60H36", 38, [(32, -17, 17, 17)]),
    "a": ("M7-50Q14-60 27-60Q48-60 48-40V0M48-35H26Q4-35 4-17.500Q4 0 24 0Q40 0 48-14", 52, [(26, -17.5, 22, 17.5), (27, -39, 21, 21)]),
    "z": ("M3-60H44L3 0H47", 48, []), "o": ("M28-60A24 30 0 0 0 28 0A24 30 0 0 0 28-60z", 56, [(28, -30, 24, 30)]),
    "n": ("M4 0V-60M4-36A22 24 0 0 1 48-36V0", 52, [(26, -36, 22, 24)]), "e": ("M5-31H51A23.500 29 0 1 0 47-11", 54, [(28, -30, 23.5, 30)])}


def sheet(mode, c):
    k, gap, half = 1.3, 24, 7.6                 # scale, space between letters, half a stroke
    total = sum(LETTERS[ch][1] for ch in "taatzone") + gap * 7
    x0, base = (W - total * k) / 2, 236
    left, right, xh, asc = x0 - half * k, x0 + total * k + half * k, base - (60 + half) * k, base - (86 + half) * k
    low = base + half * k
    out = text(L + 16, 54, "TAATZONE", 11, c["thin"], "start") + text(R - 16, 54, "SCALE 1:1", 11, c["thin"], "end")
    # guide lines
    for n, y in enumerate((asc, xh, low)):
        out += line(f"M{L} {y:.1f}H{R}", "t", .15 + n * .18)
    for n, y in enumerate((base, base - 60 * k)):
        out += line(f"M{L + 40} {y:.1f}H{R - 40}", "t c", .5 + n * .1, 'opacity=".6"')
    circles = skeleton = edge = hatch = loud = ""
    x, stops = 0, []
    for i, ch in enumerate("taatzone"):
        d, w, rounds = LETTERS[ch]
        at = 1 + i * .3
        g = f'<g transform="translate({x0 + x * k:.1f} {base}) scale({k})">'
        stops.append(x0 + (x + w / 2) * k)
        circles += g + "".join(f'<g class="f" style="animation-delay:{at - .2:.2f}s"><ellipse class="t" style="stroke-width:.75" cx="{a}" cy="{b}" rx="{p}" ry="{q}"/><path class="t c" style="stroke-width:.6" d="M{a - p - 9} {b}h{2 * p + 18}M{a} {b - q - 9}v{2 * q + 18}"/></g>' for a, b, p, q in rounds) + "</g>"
        edge += g + f'<g class="f" style="animation-delay:{3.5 + i * .07:.2f}s"><path d="{d}" fill="none" stroke="{c["ink"]}" stroke-width="{2 * half}" stroke-linejoin="round" stroke-linecap="round"/><path d="{d}" fill="none" stroke="{c["paper"]}" stroke-width="{2 * half - 2.7}" stroke-linejoin="round" stroke-linecap="round"/></g></g>'
        hatch += g + f'<path class="f" style="animation-delay:{4 + i * .1:.2f}s" d="{d}" fill="none" stroke="url(#hatch)" stroke-width="{2 * half - 2.7}" stroke-linejoin="round" stroke-linecap="round"/></g>'
        skeleton += g + f'<path class="d" pathLength="100" style="animation-delay:{at:.2f}s;animation-duration:.5s" d="{d}" fill="none" stroke="{c["ink"]}" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round"/></g>'
        loud += g + f'<path class="loud" style="animation-delay:{6 + i * .14:.2f}s" d="{d}" fill="none" stroke="{c["ink"]}" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round" opacity="0"/></g>'
        # its own width, marked above
        if i:
            out += line(f"M{x0 + (x - gap / 2) * k:.1f} {asc - 26:.1f}V{low + 14:.1f}", "t h", .7 + i * .06, 'opacity=".55"')
        out += f'<g class="f" style="animation-delay:{4.4 + i * .06:.2f}s">{text(x0 + (x + w / 2) * k, asc - 14, f"{(w + 0) * k:.0f}", 10, c["thin"])}</g>'
        x += w + gap
    out += circles + edge + hatch + skeleton + loud
    out += line(f"M{left:.1f} {low + 6:.1f}V{low + 38:.1f}M{right:.1f} {low + 6:.1f}V{low + 38:.1f}", "t", 4.3)
    out += measure(round(left, 1), low + 30, round(right, 1), low + 30, f"{right - left:.0f}", c, 4.5)
    out += measure(L + 28, round(xh, 1), L + 28, round(low, 1), f"{low - xh:.0f}", c, 4.6, -1)
    out += measure(R - 31, round(asc, 1), R - 31, round(low, 1), f"{low - asc:.0f}", c, 4.7, 1)
    out += f'<g class="f" style="animation-delay:4.9s">{text(W / 2, 330, LINE, 20, c["ink"])}</g>'
    # the pen: a cross hair that follows the drawing
    frames = "".join(f"{(1 + i * .3 + .1) / 4 * 100:.1f}%{{transform:translate({sx - stops[0]:.1f}px,{(-34, 6, -28, 10, -22, 4, -30, 8)[i]}px)}}" for i, sx in enumerate(stops))
    out += (f'<g class="pen" opacity="0"><path d="M{stops[0]:.1f} 30V{FIGS}M{L - 900} {base - 38}H{R + 900}" stroke="{c["red"]}" stroke-width=".8" opacity=".75"/><circle cx="{stops[0]:.1f}" cy="{base - 38}" r="7" fill="none" stroke="{c["red"]}" stroke-width="1.4"/><circle cx="{stops[0]:.1f}" cy="{base - 38}" r="1.8" fill="{c["red"]}"/></g>')
    css = (f".pen{{animation:pen 4s ease-in-out}}@keyframes pen{{0%{{opacity:0;transform:translate(-120px,-60px)}}12%{{opacity:1}}{frames}90%{{opacity:1}}100%{{opacity:0;transform:translate({stops[-1] - stops[0] + 60:.1f}px,-70px)}}}}"
           f".loud{{animation:loud 10s ease-in-out infinite}}@keyframes loud{{0%{{opacity:1;stroke-width:1.7}}7%,13%{{opacity:1;stroke-width:{2 * half - .6}}}24%{{opacity:1;stroke-width:1.7}}25%,100%{{opacity:0;stroke-width:1.7}}}}")
    save("sheet", mode, c, 0, 0, W, FIGS, out, f"taatzone. {LINE}", css)


# ---- one figure per plugin, each drawn on 130 x 88 ---------------------------------------------
def figures(c, at):
    I, T, A = (lambda d, m="": line(d, "i", at, m)), (lambda d, m="": line(d, "t", at + .4, m)), (lambda d: line(d, "t c", at + .7))
    P = c["paper"]
    fill = f'style="fill:{P}"'
    solid = lambda d: f'<path d="{d}" fill="{P}"/>'
    move = lambda name, secs, origin, body, more="": f'<g class="f" style="animation-delay:{at + .7:.2f}s"><g style="transform-origin:{origin};animation:{name} {secs}s {at + 1.2:.2f}s ease-in-out infinite {more}">{body}</g></g>'
    circle = lambda x, y, r: f"M{x - r} {y}a{r} {r} 0 1 1 {2 * r} 0a{r} {r} 0 1 1-{2 * r} 0"
    ticks = "".join(f'<path class="t" d="M65 21v{6 if i % 3 == 0 else 3}" transform="rotate({i * 30} 65 50)"/>' for i in range(12))
    return {
        "quicknotes": I("M30 74L46 16H96L80 74z") + T("M26 78L30 74H80L84 78M80 74L96 16L100 20L84 78H26") + T("M50 28h34M47 39h34M44 50h20") + "".join(f'<path class="i" d="M{51 + i * 9} 13v7"/>' for i in range(5))
                      + move("write", 3.2, "0 0", solid("M62 60l28-28 6 6-28 28-9 3z") + '<path class="i" d="M62 60l28-28 6 6-28 28-9 3zM62 60l6 6M86 36l6 6"/>'),
        "boottime": I(circle(65, 50, 32)) + T(circle(65, 50, 36)) + I("M60 14V7h10v7M58 7h14M90 23l5-5M92 15l6 6") + f'<g class="f" style="animation-delay:{at + .5:.2f}s">{ticks}</g>' + A("M65 4V90M22 50H108")
                    + f'<g class="f" style="animation-delay:{at + .7:.2f}s"><g style="transform-origin:65px 50px;animation:turn 6s {at + 1.2:.2f}s linear infinite"><path class="i" d="M65 58V25M61 31l4-7 4 7"/></g></g><circle cx="65" cy="50" r="3" fill="{c["ink"]}"/>',
        "subscriptions": I("M32 18H98V78H32zM32 32H98") + "".join(f'<path class="i" d="M{x} 12v11"/>' for x in (45, 65, 85)) + T("M45 32V78M58 32V78M72 32V78M85 32V78M32 47H98M32 63H98")
                         + "".join(f'<path d="M{x} {y}h{w}v{h}h-{w}z" fill="{c["ink"]}" style="animation:due 6s {at + 1.2 + i * .8:.2f}s steps(1) infinite" opacity="0"/>' for i, (x, y, w, h) in enumerate(((47, 34, 9, 11), (74, 49.5, 9, 11), (34, 65.5, 9, 10), (87, 34, 9, 11)))),
        "plantcare": I("M42 54H88L82 82H48zM39 48H91V54H39z") + T("M44 60H86M45 66H85M47 72H83", 'stroke-dasharray="3 3"').replace('class="t d" pathLength="100"', 'class="t h f"') + A("M65 2V88")
                     + move("sway", 5, "65px 48px", '<path class="i" d="M65 48V16M65 40C50 40 43 32 42 22c12 0 22 6 23 18M65 32c1-12 10-19 23-19c0 12-9 19-23 19M65 20c-5-4-6-10-2-16c5 4 6 10 2 16"/><path class="t" d="M65 40L48 27M65 32L82 18"/>')
                     + f'<path style="animation:drip 2.6s {at + 1.2:.2f}s ease-in infinite" opacity="0" d="M103 24q5 7 5 10a5 5 0 0 1-10 0q0-3 5-10z" fill="{c["ink"]}"/>',
        "noisemeter": I("M22 14H108V78H22z") + T("M27 19H103V62H27z") + I("M36 54A34 34 0 0 1 94 54") + "".join(f'<path class="t" d="M65 24v5" transform="rotate({a} 65 62)"/>' for a in range(-48, 49, 12)) + I(circle(65, 70, 4))
                      + f'<g class="f" style="animation-delay:{at + .7:.2f}s"><g style="transform-origin:65px 66px;animation:needle 3.1s {at + 1.2:.2f}s ease-in-out infinite"><path class="i" d="M65 66V29"/></g></g>',
        "hardwarewatch": I("M38 22H88V72H38z") + T("M46 30H80V64H46z") + "".join(f'<path class="i" d="M{44 + i * 9.5:.1f} 22v-7M{44 + i * 9.5:.1f} 72v7M38 {28 + i * 9.5:.1f}h-7M88 {28 + i * 9.5:.1f}h7"/>' for i in range(5)) + f'<path d="M50 56l5 5M55 56l-5 5" stroke="{c["red"]}" stroke-width="2"/>'
                         + move("look", 7, "0 0", f'<circle class="i" cx="78" cy="38" r="15" {fill} fill-opacity=".75"/><path class="t" d="M69 38h18M78 29v18"/><path class="i" style="stroke-width:3" d="M89 49l14 14"/>'),
        "sleepreport": I("M24 70H92L98 76H18z") + T("M34 70v3M44 70v3M54 70v3M64 70v3M74 70v3") + T("M50 28A44 44 0 0 1 95 48", "") + I(circle(90, 69, 2.6))
                       + move("lid", 7, "90px 69px", '<path class="i" d="M90 67L104 12L108 13L94 68"/>') + f'<g class="f" style="animation-delay:{at + .9:.2f}s"><path class="t h" d="M90 69L104 12M90 69L36 50"/></g>',
        "shutdownreport": I("M42 10H88V80H42z") + T("M47 15H83V75H47z") + I("M56 24H74V66H56z") + "".join(f'<path class="t" d="{circle(65, y, 2)}"/>' for y in (19.5, 70.500)) + A("M65 3V87M30 45H100")
                          + f'<g class="f" style="animation-delay:{at + .7:.2f}s"><g style="transform-origin:65px 45px;animation:flip 6s {at + 1.2:.2f}s ease-in-out infinite"><path class="i" {fill} d="M59 45V29h12v16z"/><path class="t" d="M62 33h6M62 37h6"/></g></g>',
        "foothold": I("M38 40H92V80H38z") + T("M43 45H87V75H43z") + I(circle(65, 57, 5) + "M62.500 61L61 70H69L67.500 61") + A("M65 2V88M30 60H100")
                    + move("shackle", 6, "0 0", f'<path class="i" d="M47 40V26A18 18 0 0 1 83 26V40H76V26A11 11 0 0 0 54 26V40z"/>'),
        "scopewatch": I("M62 50L44 84M66 50L66 84M70 50L88 84M53 67H79") + A("M22 48H112") + T("M100 48A36 36 0 0 0 96 31")
                      + move("aim", 7, "66px 48px", f'<path class="i" {fill} d="M36 50L88 28L93 40L41 62zM88 25L104 18L111 35L95 42zM36 52L29 55L32 62L39 59"/><path class="t" d="M50 44l5 12M74 34l5 12"/>'),
        "events": I("M12 24H76V66H12zM6 66H82L88 73H0zM99 32a4 4 0 0 1 4-4h20a4 4 0 0 1 4 4v37a4 4 0 0 1-4 4h-20a4 4 0 0 1-4-4z") + T("M16 28H72V62H16zM102 33H124V66H102zM109 69.5h8") + f'<path class="t h f" style="animation-delay:{at + .7:.2f}s" d="M44 45C54 4 100 2 113 48"/>'
                  + f'<g style="animation:ring 6s {at + 1.2:.2f}s linear infinite" opacity="0"><path d="M94 42q-4 8 0 16M132 42q4 8 0 16M90 39q-6 11 0 22M136 39q6 11 0 22" fill="none" stroke="{c["red"]}" stroke-width="1.4" stroke-linecap="round"/></g>'
                  + f'<g class="f" style="animation-delay:{at + .9:.2f}s"><g style="animation:send 6s {at + 1.2:.2f}s ease-in-out infinite"><path class="i" {fill} d="M35 40H53V54H35zM35 44.500H53M40 37.500v4M48 37.500v4"/><path d="M42 47.500h4v4h-4z" fill="{c["red"]}"/></g></g>',
        "next": f'<g class="f" style="animation-delay:{at + .2:.2f}s"><path class="t" style="stroke-width:.75" d="{circle(65, 30, 19)}{circle(65, 72, 5)}"/></g>' + A("M65 2V88M36 30H94M50 72H80")
                + f'<path class="f" style="animation-delay:{at + .8:.2f}s" d="M46 30A19 19 0 1 1 71 48Q65 50 65 59" fill="none" stroke="{c["red"]}" stroke-width="2" stroke-dasharray="5 4" stroke-linecap="round"/><circle class="f" style="animation-delay:{at + 1:.2f}s" cx="65" cy="72" r="2.6" fill="{c["red"]}"/>'}


MOVES = """@keyframes send{0%,18%{transform:none;opacity:1}27%{transform:translate(20px,-27px)}38%{transform:translate(48px,-24px)}48%,88%{transform:translate(69px,4px);opacity:1}93%{transform:translate(69px,4px);opacity:0}94%{transform:none;opacity:0}100%{transform:none;opacity:1}}@keyframes ring{0%,48%{opacity:0}50%{opacity:1}54%{opacity:.2}58%{opacity:1}62%{opacity:.2}66%{opacity:1}74%,100%{opacity:0}}
@keyframes write{0%,100%{transform:translate(-14px,-6px)}25%{transform:translate(4px,-6px)}30%{transform:translate(-16px,4px)}60%{transform:translate(2px,4px)}}@keyframes turn{to{transform:rotate(1turn)}}
@keyframes due{0%{opacity:1}55%,100%{opacity:0}}@keyframes sway{50%{transform:rotate(3.5deg)}}@keyframes drip{0%{opacity:0;transform:translateY(-10px)}20%{opacity:1}80%{opacity:1}100%{opacity:0;transform:translateY(36px)}}
@keyframes needle{0%,100%{transform:rotate(-38deg)}18%{transform:rotate(22deg)}30%{transform:rotate(-4deg)}52%{transform:rotate(40deg)}70%{transform:rotate(6deg)}84%{transform:rotate(18deg)}}
@keyframes look{0%,100%{transform:none}35%,60%{transform:translate(-25px,20px)}80%{transform:translate(-30px,-8px)}}@keyframes lid{0%,15%,90%,100%{transform:none}45%,65%{transform:rotate(-84deg)}}
@keyframes flip{0%,40%,100%{transform:none}46%,92%{transform:scaleY(-1)}}@keyframes shackle{0%,30%,100%{transform:none}42%,75%{transform:translateY(-9px)}}@keyframes aim{0%,100%{transform:rotate(8deg)}50%{transform:rotate(-14deg)}}
@keyframes back{to{transform:rotate(-1turn)}}@keyframes tile{0%,30%,100%{transform:none}45%,85%{transform:translateX(-14px)}}@keyframes scroll{0%,20%,100%{transform:none}50%,75%{transform:translateY(-9px)}}"""


def cuts(n):
    w = (R - L) / n
    return [(0 if i == 0 else round(L + i * w), W if i == n - 1 else round(L + (i + 1) * w), L + (i + .5) * w) for i in range(n)]


def gear(x, y, r, teeth):
    pts = []
    for i in range(teeth):
        for off, rr in ((-.30, r), (-.17, r + 6), (.17, r + 6), (.30, r)):
            a = (i + off) / teeth * math.tau
            pts.append(f"{x + rr * math.cos(a):.1f} {y + rr * math.sin(a):.1f}")
    return "M" + "L".join(pts) + "z"


NEXT = "What next? Tell me"
WORKS = [("web", "Web apps"), ("auto", "Automation"), ("linux", "Linux desktops"), ("email", "email me")]
TITLES = [("site", "WEBSITE", "taatzone.com", URL), ("linkedin", "LINKEDIN", "in/taatzone", None), ("x", "X", "taatzone", None), ("reddit", "REDDIT", "u/taatzone", None), ("kofi", "KO-FI", "taatzone", None)]


def drawings(mode, c):
    for i, p in enumerate(PLUGINS):
        x0, x1, mid = cuts(COLS)[i % COLS]
        y = FIGS + i // COLS * ROW
        at = 1.4 + i * .22
        out = text(mid - 74, y + 17, f"FIG. {i + 1}", 10, c["thin"], "start")
        if p["status"] != "listed":
            out += text(mid + 74, y + 17, "IN REVIEW" if p["status"] == "review" else "NEW", 10, c["red"], "end")
        out += f'<svg x="{mid - 68:g}" y="{y + 24}" width="136" height="92" viewBox="0 0 130 88" overflow="visible">{figures(c, at)[p["id"]]}</svg>'
        out += text(mid, y + 140, p["name"], 14.5, c["ink"])
        save(f"fig-{p['id']}", mode, c, x0, y, x1 - x0, ROW, out, f"{p['name']}: {p['line']}", MOVES)
    if len(PLUGINS) < COLS * ROWS:                  # the empty place on the sheet
        i = len(PLUGINS)
        x0, x1, mid = cuts(COLS)[i % COLS]
        y, at = FIGS + i // COLS * ROW, 1.4 + i * .22
        out = text(mid - 74, y + 17, f"FIG. {i + 1}", 10, c["thin"], "start") + f'<svg x="{mid - 68:g}" y="{y + 24}" width="136" height="92" viewBox="0 0 130 88" overflow="visible">{figures(c, at)["next"]}</svg>' + text(mid, y + 140, NEXT, 14.5, c["red"])
        save("fig-next", mode, c, x0, y, x1 - x0, ROW, out, NEXT, MOVES)
    for i, ((key, label), (x0, x1, mid)) in enumerate(zip(WORKS, cuts(4))):
        y, at = WORK, 3.4 + i * .25
        if key == "email":
            out = f'<rect x="{mid - 86:g}" y="{y + 16}" width="172" height="{TITLE - WORK - 32}" fill="{c["plate"]}"/><rect x="{mid - 81:g}" y="{y + 21}" width="162" height="{TITLE - WORK - 42}" fill="none" stroke="{c["plateink"]}" stroke-width=".9"/>'
            out += f'<path class="d" pathLength="100" style="animation-delay:{at}s" d="M{mid - 27:g} {y + 38}h54v35h-54zl27 20 27-20" fill="none" stroke="{c["plateink"]}" stroke-width="2" stroke-linejoin="round"/>' + text(mid, y + 101, label, 18, c["plateink"])
        else:
            if key == "web":
                art = line("M16 6H124V74H16zM16 18H124", "i", at) + '<path class="i" d="M22 12h.1M28 12h.1M34 12h.1" style="stroke-width:3"/><clipPath id="w"><path d="M17 19H123V73H17z"/></clipPath><g clip-path="url(#w)"><g style="animation:scroll 7s 5s ease-in-out infinite"><path class="i" d="M24 26H70V52H24z"/><path class="t" d="M24 26L70 52M70 26L24 52M78 28h38M78 36h38M78 44h26M24 60h28v18h-28zM58 60h28v18h-28zM92 60h24v18h-24z"/></g></g>'
            elif key == "auto":
                art = (f'<g style="transform-origin:50px 43px;animation:turn 14s linear infinite">{line(gear(50, 43, 26, 14), "i", at)}<path class="t" d="M50 25v36M32 43h36"/><circle class="t" cx="50" cy="43" r="18"/></g><g style="transform-origin:100px 43px;animation:back 9s linear infinite">{line(gear(100, 43, 15.5, 9), "i", at + .3)}<circle class="t" cx="100" cy="43" r="9"/></g>'
                       f'<circle class="i" cx="50" cy="43" r="5"/><circle class="i" cx="100" cy="43" r="4"/>' + line("M8 43H132M50 2V84M100 12V74", "t c", at + .5))
            else:
                art = line("M20 4H120V64H20zM60 64L56 76H84L80 64M46 76H94", "i", at) + line("M25 9H115V59H25z", "t", at + .3) + '<path class="t" d="M25 15H115"/><path class="i" d="M29 19H67V55H29z"/><g style="animation:tile 6s 5s ease-in-out infinite"><path class="i" d="M86 19H111V35H86zM86 39H111V55H86z"/></g><path class="t" d="M33 25h18M33 31h26M33 37h14M33 43h22"/>'
            out = f'<g class="f" style="animation-delay:{at:.2f}s"><svg x="{mid - 70:g}" y="{y + 14}" width="140" height="86" viewBox="0 0 140 86">{art}</svg></g>' + text(mid, y + 122, label, 17, c["ink"])
        save(f"work-{key}", mode, c, x0, y, x1 - x0, TITLE - WORK, out, label, MOVES)
    for (key, label, value, _), (x0, x1, mid) in zip(TITLES, cuts(5)):
        out = text(mid - 72, TITLE + 18, label, 10, c["thin"], "start") + text(mid - 72, TITLE + 41, value, 16, c["ink"], "start")
        save(f"title-{key}", mode, c, x0, TITLE, x1 - x0, END - TITLE, out, f"{label.capitalize()}: {value}")


def readme():
    def pic(name, cut, alt, href):
        return (f'<a href="{href}"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/{name}-night.svg"><img align="top" src="assets/{name}-day.svg" width="{int((cut[1] - cut[0]) / W * 100000) / 1000:g}%" alt="{escape(alt)}"></picture></a>')
    # no spaces between the slices, or the sheet would come apart
    art = pic("sheet", (0, W), f"taatzone. {LINE}", f"{URL}/about/")
    for i, p in enumerate(PLUGINS):
        art += pic(f"fig-{p['id']}", cuts(COLS)[i % COLS], f"{p['name']}: {p['line']}", p["repo"])
    if len(PLUGINS) < COLS * ROWS:
        art += pic("fig-next", cuts(COLS)[len(PLUGINS) % COLS], NEXT, f"{URL}/about/#work")
    for (key, label), cut in zip(WORKS, cuts(4)):
        art += pic(f"work-{key}", cut, label, "mailto:hello@taatzone.com" if key == "email" else f"{URL}/about/#work")
    for (key, label, value, url), cut in zip(TITLES, cuts(5)):
        art += pic(f"title-{key}", cut, f"{label.capitalize()}: {value}", url or LINKS[key])
    status = dict(listed="Listed", review="In review", new="New")
    rows = "\n".join(f"| {i + 1} | **[{p['name']}]({p['repo']})** | {p['line'][0].upper() + p['line'][1:]} | {status[p['status']]} |" for i, p in enumerate(PLUGINS))
    (ROOT / "README.md").write_text(f"""<!-- Generated: python3 scripts/build.py -->
<p align="center">{art}</p>

<details>
<summary><b>Key to the figures</b></summary>
<br>

{site.NUMBERS[len(PLUGINS)].capitalize()} plugins for the [Omarchy](https://omarchy.org) desktop. [See them all running]({URL}/projects/).

| Fig. | Plugin | What it does | [Marketplace](https://omarchyplugins.com) |
|---:|:---|:---|:---|
{rows}

</details>
""")


if __name__ == "__main__":
    known = figures(NIGHT, 0)
    if len(PLUGINS) not in (COLS * ROWS - 1, COLS * ROWS) or any(p["id"] not in known for p in PLUGINS):
        raise SystemExit("The sheet has room for eleven or twelve figures. A new plugin needs a drawing in figures() and a place in the layout.")
    for old in OUT.glob("*.svg"):
        old.unlink()
    for mode, colours in (("night", NIGHT), ("day", DAY)):
        sheet(mode, colours)
        drawings(mode, colours)
    readme()
