#!/usr/bin/env python3
"""Builds the profile: a building where every plugin has a window.

One picture, drawn twice (night for GitHub's dark theme, day for light) and cut into
slices so every window, shop and train car is its own link.

Run: python3 scripts/build.py
Reads the plugins and links from the site's repo, kept next to this one (../taatzone-site).
The rooms are in src/rooms/<plugin id>.svg, each drawn on a 112 x 100 canvas.
"""
import base64
import importlib.util
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
spec = importlib.util.spec_from_file_location("site_build", ROOT.parent / "taatzone-site/build.py")
site = importlib.util.module_from_spec(spec)
spec.loader.exec_module(site)
PLUGINS, ICONS = site.PLUGINS, site.ICONS
LINKS = {s["key"]: s for s in site.socials()}
URL = site.SITE["url"]

W, L, R, COLS = 880, 65, 815, 5                 # the inside of the building runs from L to R
SLOT = (R - L) / COLS
ROWS = -(-len(PLUGINS) // COLS)
ROOF, FLOOR = 306, 154                          # where the roof is, and how tall a floor is
SHOPS = ROOF + 14 + ROWS * FLOOR
STREET, METRO = SHOPS + 176, SHOPS + 176 + 104
END = METRO + 128
FONT = "font-family=\"system-ui,-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif\""

NIGHT = dict(sky=("#15103c", "#4b2a78", "#e3707c"), far="#3f2468", mid="#2d1a52", wall="#37225f", wall2="#2a1a4e", trim="#4d3482", frame="#1a0f35",
             label="#ffe2ad", shop="#ffdf9e", ink="#2a1a4e", pave="#4a3a70", road="#1b1230", line="#8d7bb8", soil="#120b22", tunnel="#241a3d", lamp="#ffe28a")
DAY = dict(sky=("#3fa9ee", "#93d8fb", "#fdf0d0"), far="#a9d3e6", mid="#7fb8d3", wall="#c94f38", wall2="#ae3f2b", trim="#fff1dc", frame="#6d2a22",
           label="#fff6e6", shop="#fff3d4", ink="#4a1d18", pave="#d9d3c5", road="#6f7681", line="#fff", soil="#8a5a3c", tunnel="#4a3a36", lamp="#e8e4d8")

CSS = """.sw,.sp,.se,.bl,.ri,.dr,.b{transform-box:fill-box}
.sw{transform-origin:50% 100%;animation:sway 3.4s ease-in-out infinite}.sp{transform-origin:50% 100%;animation:spin 4s linear infinite}
.bl{animation:blink 1.2s steps(1) infinite}.ri{animation:rise 2.4s infinite}.dr{animation:drop 1.7s ease-in infinite}
.se{transform-origin:100% 50%;animation:sweep 4s ease-in-out infinite}
@keyframes sway{50%{transform:rotate(5deg)}}@keyframes spin{to{transform:rotate(1turn)}}@keyframes blink{50%{opacity:.1}}
@keyframes rise{from{opacity:0;transform:translate(0,8px)}40%{opacity:1}to{opacity:0;transform:translate(8px,-22px)}}
@keyframes drop{from{transform:translateY(-30px)}60%,to{transform:none}}@keyframes sweep{50%{transform:rotate(-24deg)}}
"""
CALM = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def rect(x, y, w, h, fill, more=""):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{fill}" {more}/>'


def text(x, y, size, fill, s, weight=700, anchor="middle", more=""):
    return f'<text x="{x:g}" y="{y:g}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" {FONT} {more}>{escape(s)}</text>'


def scene(c):
    """What every slice shares: sky, far houses and the walls. All slices use the same coordinates."""
    a, b, d = c["sky"]
    return (f'<defs><linearGradient id="sky" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="{STREET}"><stop stop-color="{a}"/><stop offset=".45" stop-color="{b}"/><stop offset="1" stop-color="{d}"/></linearGradient></defs>'
            + rect(0, 0, W, STREET, "url(#sky)")
            + f'<path fill="{c["far"]}" d="M0 {STREET}V300h38v-46h50v70h60V236h70v90h70v-60h60v60h230v-84h64v70h50v-96h66v60h50v-30h72V{STREET}z"/>'
            + f'<path fill="{c["mid"]}" d="M0 {STREET}V470h24v-60h40V{STREET}zM816 {STREET}V390h30v50h34V{STREET}z"/>'
            + rect(L - 15, ROOF, R - L + 30, STREET - ROOF, c["wall"]) + rect(R - 9, ROOF, 24, STREET - ROOF, c["wall2"]))


def save(name, mode, x, y, w, h, body, label, css=""):
    extra = CSS if "class=" in body else ""
    (OUT / f"{name}-{mode}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w:g}" height="{h:g}" viewBox="{x:g} {y:g} {w:g} {h:g}" role="img" aria-label="{escape(label)}">'
        f"<style>{extra}{css}{CALM}</style>{body}</svg>\n")


# ---- the sky, the sign and the roof ------------------------------------------------
TUBES = {  # each letter bent from glass tube: path and width
    "t": ("M15-86V-18Q15 0 32 0H38M0-58H36", 38), "a": ("M7-50Q14-60 28-60Q48-60 48-40V0M48-34H25Q4-34 4-17Q4 0 22 0Q40 0 48-14", 52),
    "z": ("M3-58H44L3 0H47", 48), "o": ("M28-60C13-60 4-48 4-30S13 0 28 0S52-12 52-30S43-60 28-60z", 56),
    "n": ("M4 0V-60M4-36Q7-60 27-60Q48-60 48-38V0", 52), "e": ("M5-32H51Q50-60 28-60Q4-60 4-30Q4 0 29 0Q43 0 50-11", 54)}


def sky(mode, c):
    night = mode == "night"
    out = scene(c)
    if night:
        out += "".join(f'<circle class="{"tw" if i % 3 == 0 else ""}" style="animation-delay:-{i * .37 % 4:.1f}s" cx="{i * 197.3 % W:.0f}" cy="{i * 83.7 % 210:.0f}" r="{1 + i % 3 * .5}" fill="#fff" opacity="{.35 + i * 37 % 10 / 16:.2f}"/>' for i in range(60))
        out += '<circle cx="764" cy="98" r="60" fill="#ffe9c9" opacity=".12"/><circle cx="764" cy="98" r="44" fill="#ffe9c9"/><g fill="#ecd0a4"><circle cx="750" cy="88" r="9"/><circle cx="777" cy="104" r="6"/><circle cx="757" cy="117" r="5"/></g>'
        out += '<path class="star" d="M0 0l70-26" stroke="#fff" stroke-width="2.5" stroke-linecap="round"/>'
    else:
        out += '<g class="sun"><circle cx="764" cy="98" r="62" fill="#fff3b0" opacity=".45"/><circle cx="764" cy="98" r="44" fill="#ffd94a"/></g>'
        cloud = '<path d="M20 40a20 20 0 0 1 4-39.6A30 30 0 0 1 80-6a24 24 0 0 1 34 14a16 16 0 0 1-2 32z" fill="#fff"/>'
        out += "".join(f'<g class="cl" style="animation-duration:{t}s;animation-delay:-{t * p:.0f}s"><g transform="translate({x} {y}) scale({s})">{cloud}</g></g>' for x, y, s, t, p in ((120, 40, .9, 90, .5), (420, 108, .6, 120, .5), (640, 30, .75, 105, .52)))
    # the plane and its banner; it starts half way so the line can be read at once
    line = site.SITE["tagline"]
    prop = '<path class="b" style="animation:prop .12s linear infinite" d="M688 40v36" stroke="#fff" stroke-width="4" stroke-linecap="round"/>'
    out += f"""<g class="fly"><g class="bob"><path d="M560 58h42" stroke="{'#fff' if night else '#4a1d18'}" stroke-width="2"/>
<path d="M118 36q55-9 110 0t110 0t110 0t112 0v44q-56 9-112 0t-110 0t-110 0t-110 0l16-22z" fill="#fffaf0"/>{text(346, 66, 23, "#2a1a4e", line, 700, more='textLength="404" lengthAdjust="spacingAndGlyphs"')}
<path d="M600 56q4-22 14-24l8 14q40-10 60 6q8 7 0 12q-36 16-66 6z" fill="#ff5c4a"/><path d="M640 46q4-14 18-12q10 2 12 14z" fill="#bfeaff"/><path d="M632 62l26-3-20 24h-14z" fill="#c93a30"/>{prop}</g></g>"""
    # me, looking over the edge
    face = base64.b64encode((ROOT / "src/avatar.jpg").read_bytes()).decode()
    out += (f'<clipPath id="edge"><path d="M0 0H{W}V{ROOF - 1}H0z"/></clipPath><clipPath id="head"><ellipse cx="124" cy="134" rx="67" ry="91"/></clipPath>'
            f'<g clip-path="url(#edge)"><g class="peek"><g transform="translate(690 {ROOF - 118}) scale(.6)"><image width="256" height="256" clip-path="url(#head)" xlink:href="data:image/jpeg;base64,{face}"/><ellipse cx="124" cy="134" rx="67" ry="91" fill="none" stroke="#fff" stroke-width="7"/></g></g></g>')
    # the sign on its scaffold
    x, tubes = 128, ""
    out += f'<g stroke="{c["frame"]}" stroke-width="5">' + "".join(f'<path d="M{sx} {ROOF}V{ROOF - 34}"/>' for sx in range(130, 640, 63)) + f'<path d="M112 {ROOF - 34}H650"/><path d="M130 {ROOF}l63-34M571 {ROOF}l63-34" stroke-width="3"/></g>'
    for i, ch in enumerate("taatzone"):
        d, w = TUBES[ch]
        at = f'transform="translate({x} {ROOF - 48})"'
        if night:
            tubes += (f'<g {at} fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="{d}" stroke="#5a3b86" stroke-width="9"/>'
                      f'<g class="on{" bad" if i == 5 else ""}" style="animation-delay:{.5 + i * .17:.2f}s{",4s" if i == 5 else ""}"><path d="{d}" stroke="#ff5fa2" stroke-width="26" opacity=".16"/><path d="{d}" stroke="#ff5fa2" stroke-width="15" opacity=".42"/><path d="{d}" stroke="#fff0f6" stroke-width="7"/></g></g>')
        else:
            tubes += f'<g {at} fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="{d}" transform="translate(4 5)" stroke="{c["frame"]}" stroke-width="15"/><path d="{d}" stroke="#fff" stroke-width="13"/></g>'
        x += w + 18
    out += tubes
    out += rect(L - 23, ROOF - 2, R - L + 46, 16, c["trim"])
    # a cat walks the edge, turns round and walks back
    cat = "#120b28" if night else "#33241f"
    out += (f'<g class="walk"><g class="turn b"><g transform="translate(80 {ROOF - 2})" fill="{cat}"><path class="sw" d="M3-16q-14-8-9-24" fill="none" stroke="{cat}" stroke-width="5" stroke-linecap="round"/>'
            '<rect x="0" y="-22" width="36" height="14" rx="7"/><circle cx="38" cy="-25" r="9"/><path d="M31-29l1-12 7 6zM39-33l7-7v11z"/>'
            + "".join(f'<path class="leg" style="animation-delay:-{k * .2}s" d="M{lx}-12V0" stroke="{cat}" stroke-width="4.5" stroke-linecap="round"/>' for k, lx in enumerate((5, 12, 26, 33)))
            + f'<circle cx="41" cy="-26" r="1.6" fill="{"#ffe14a" if night else "#fff"}"/></g></g></g>')
    css = f""".fly{{animation:fly 34s linear -17s infinite}}@keyframes fly{{from{{transform:translateX(-800px)}}to{{transform:translateX(800px)}}}}
.bob{{animation:bob 3s ease-in-out infinite}}@keyframes bob{{50%{{transform:translateY(7px)}}}}@keyframes prop{{50%{{transform:scaleY(.2)}}}}.b{{transform-origin:50% 50%}}
.tw{{animation:tw 4s ease-in-out infinite}}@keyframes tw{{50%{{opacity:.1}}}}.star{{opacity:0;animation:shoot 11s 3s linear infinite}}@keyframes shoot{{0%{{opacity:0;transform:translate(560px,20px)}}1%{{opacity:1}}6%{{opacity:0;transform:translate(180px,161px)}}100%{{opacity:0}}}}
.on{{animation:neon .8s steps(1) backwards}}.bad{{animation:neon .8s steps(1) backwards,bad 7s steps(1) infinite}}@keyframes neon{{0%{{opacity:0}}20%{{opacity:1}}35%{{opacity:.1}}55%{{opacity:1}}65%{{opacity:.3}}80%{{opacity:1}}}}@keyframes bad{{0%{{opacity:1}}90%{{opacity:.2}}92%{{opacity:1}}94%{{opacity:.1}}97%{{opacity:1}}}}
.peek{{animation:peek 16s ease-in-out infinite}}@keyframes peek{{0%,62%{{transform:none}}68%,80%{{transform:translateY(112px)}}86%,100%{{transform:none}}}}
.walk{{animation:walk 30s linear infinite}}@keyframes walk{{0%,100%{{transform:none}}48%,52%{{transform:translateX(560px)}}}}.turn{{animation:turn 30s steps(1) infinite}}@keyframes turn{{0%{{transform:none}}50%{{transform:scaleX(-1)}}}}
.leg{{animation:leg .8s ease-in-out infinite;transform-box:fill-box;transform-origin:50% 0}}@keyframes leg{{0%,100%{{transform:rotate(-20deg)}}50%{{transform:rotate(20deg)}}}}
.cl{{animation:cloud linear infinite}}@keyframes cloud{{from{{transform:translateX(-500px)}}to{{transform:translateX(500px)}}}}"""
    save("sky", mode, 0, 0, W, ROOF + 14, out, "taatzone: building quiet tools for loud machines", css)


# ---- a window for each plugin ---------------------------------------------------------
def cuts(n):
    """Slices for n things side by side. The outer two also take in the sky beside the building."""
    w = (R - L) / n
    return [(0 if i == 0 else L + i * w, W if i == n - 1 else L + (i + 1) * w, L + i * w, w) for i in range(n)]


def windows(mode, c):
    night, columns = mode == "night", cuts(COLS)
    for i in range(ROWS * COLS):
        x0, x1, x, w = columns[i % COLS]
        y = ROOF + 14 + i // COLS * FLOOR
        p = PLUGINS[i] if i < len(PLUGINS) else None
        wx, wy, ww, wh = x + 14, y + 16, w - 28, 96
        out = scene(c) + rect(wx - 6, wy - 6, ww + 12, wh + 12, c["frame"] if night else c["trim"])
        if p:
            out += f'<svg x="{wx:g}" y="{wy}" width="{ww:g}" height="{wh}" viewBox="0 0 112 100" preserveAspectRatio="xMidYMid slice">{(ROOT / "src/rooms" / (p["id"] + ".svg")).read_text().strip()}</svg>'
            if night:  # lights come on one after another, and now and then somebody turns theirs off
                order = i * 7 % 10
                out += rect(wx, wy, ww, wh, "#150c2e", f'class="dark" style="animation:lights .5s {1.2 + order * .22:.2f}s steps(3) backwards,nap 40s {8 + order * 4}s steps(1) infinite" opacity="0"')
            else:      # blinds roll up
                slats = "".join(rect(wx, wy + k * 12, ww, 11, "#fff6e0") + rect(wx, wy + k * 12 + 10, ww, 2, "#e3cfa6") for k in range(8))
                out += (f'<svg x="{wx:g}" y="{wy}" width="{ww:g}" height="{wh}" viewBox="{wx:g} {wy} {ww:g} {wh}"><g style="animation:blind 1.1s {.4 + i * .13:.2f}s cubic-bezier(.5,0,.2,1) both">{slats}</g>'
                        f'<path d="M{wx + 14:g} {wy + wh}l46-{wh}h16l-46 {wh}z" fill="#fff" opacity=".16"/></svg>')
        else:
            out += rect(wx, wy, ww, wh, "#150c2e" if night else "#8fb8c9") + text(wx + ww / 2, wy + 54, 15, c["label"], "to let", 600)
        out += rect(wx - 11, wy + wh + 4, ww + 22, 8, c["trim"])
        name = p["name"] if p else "Next plugin"
        out += text(wx + ww / 2, wy + wh + 31, 15.5, c["label"] if night else "#fff", name, 650)
        css = "@keyframes lights{from{opacity:.94}}@keyframes nap{0%{opacity:.8}7%,100%{opacity:0}}@keyframes blind{from{transform:none}to{transform:translateY(-88px)}}"
        save(f"window-{p['id'] if p else i}", mode, x0, y, x1 - x0, FLOOR, out, f"{name}: {p['line']}" if p else name, css)


# ---- the ground floor: what I do for other people --------------------------------------
def shops(mode, c):
    top, ink = SHOPS, c["ink"]
    goods = {
        "web": ("Web apps", "#ff5c7a", lambda x: f'<rect x="{x - 48}" y="{top + 66}" width="96" height="62" rx="5" fill="#fff"/><path d="M{x - 48} {top + 80}v-9q0-5 5-5h86q5 0 5 5v9z" fill="#5b6cff"/><g fill="#fff"><circle cx="{x - 40}" cy="{top + 73}" r="2.5"/><circle cx="{x - 32}" cy="{top + 73}" r="2.5"/></g><rect x="{x - 40}" y="{top + 88}" width="34" height="32" fill="#ffd21f"/><path d="M{x + 2} {top + 92}h38M{x + 2} {top + 102}h38M{x + 2} {top + 112}h24" stroke="#c3b9dd" stroke-width="5"/><path class="cur" d="M{x + 14} {top + 104}l16 7-7 2-3 7z" fill="{ink}" stroke="#fff" stroke-width="1.5"/>'),
        "auto": ("Automation", "#2fb7a5", lambda x: f'<g class="belt"><rect x="{x - 118}" y="{top + 88}" width="24" height="24" fill="#d28b54"/><rect x="{x - 58}" y="{top + 88}" width="24" height="24" fill="#d28b54"/><rect x="{x + 2}" y="{top + 88}" width="24" height="24" fill="#d28b54"/><rect x="{x + 62}" y="{top + 88}" width="24" height="24" fill="#d28b54"/><path d="M{x - 106} {top + 88}v24M{x - 46} {top + 88}v24M{x + 14} {top + 88}v24M{x + 74} {top + 88}v24" stroke="#ffe2ad" stroke-width="4"/></g><rect x="{x - 70}" y="{top + 112}" width="140" height="8" fill="#5b5470"/><g class="arm"><path d="M{x} {top + 60}v20" stroke="#ff6b4a" stroke-width="7"/><path d="M{x - 11} {top + 86}v-6h22v6" fill="none" stroke="#ff6b4a" stroke-width="5"/></g>'),
        "linux": ("Linux desktops", "#5b6cff", lambda x: f'<g class="sw"><ellipse cx="{x}" cy="{top + 98}" rx="25" ry="31" fill="#1b1a26"/><ellipse cx="{x}" cy="{top + 105}" rx="16" ry="22" fill="#fff"/><circle cx="{x - 7}" cy="{top + 80}" r="5.5" fill="#fff"/><circle cx="{x + 7}" cy="{top + 80}" r="5.5" fill="#fff"/><circle cx="{x - 5}" cy="{top + 81}" r="2.3"/><circle cx="{x + 5}" cy="{top + 81}" r="2.3"/><path d="M{x - 7} {top + 87}h14l-7 8z" fill="#ffb01f"/></g><path d="M{x - 22} {top + 129}q8-8 18 0zM{x + 4} {top + 129}q10-8 18 0z" fill="#ffb01f"/>')}
    css = ("@keyframes belt{to{transform:translateX(60px)}}.belt{animation:belt 3s linear infinite}@keyframes arm{50%{transform:translateY(7px)}}.arm{animation:arm 1.5s ease-in-out infinite}"
           "@keyframes cur{40%,60%{transform:translate(-34px,-10px)}}.cur{animation:cur 5s ease-in-out infinite}@keyframes tip{50%{transform:rotate(-4deg)}}.open{animation:tip 3s ease-in-out infinite;transform-box:fill-box;transform-origin:50% 0}")
    parts = cuts(4)
    for (key, (name, k, draw)), (x0, x1, x, w) in zip(goods.items(), parts):
        a, b = x + 8, w - 16
        cx = a + b / 2
        clip = f'<clipPath id="g"><rect x="{a:g}" y="{top + 44}" width="{b:g}" height="88"/></clipPath>'
        out = scene(c) + clip + rect(a, top + 34, b, 142, c["shop"]) + f'<g clip-path="url(#g)">{rect(a + 8, top + 44, b - 16, 86, "#bfe9f2" if mode == "day" else "#ffc46b")}{draw(round(cx, 1))}</g>'
        out += rect(a + 8, top + 130, b - 16, 6, k)
        n = 8
        out += "".join(f'<path d="M{a - 4 + j * (b + 8) / n:.1f} {top + 14}h{(b + 8) / n:.1f}v26a{(b + 8) / n / 2:.2f} 9 0 0 1-{(b + 8) / n:.1f} 0z" fill="{k if j % 2 == 0 else "#fff"}"/>' for j in range(n))
        out += text(cx, top + 161, 18, ink, name, 750)
        save(f"shop-{key}", mode, x0, top, x1 - x0, STREET - top, out, name, css)
    x0, x1, x, w = parts[3]
    cx = x + w / 2 - 4
    out = scene(c) + f'<path d="M{cx - 72} {STREET}V{top + 84}a72 66 0 0 1 144 0V{STREET}z" fill="{c["frame"]}"/><path d="M{cx - 62} {STREET}V{top + 86}a62 58 0 0 1 124 0V{STREET}z" fill="#ff6b4a"/><path d="M{cx - 50} {top + 80}a50 44 0 0 1 100 0z" fill="{"#ffe08a" if mode == "night" else "#bfe9f2"}"/><path d="M{cx} {top + 36}v44" stroke="#ff6b4a" stroke-width="6"/>'
    out += f'<g class="open"><path d="M{cx - 14} {top + 96}l14-10 14 10" fill="none" stroke="#fff" stroke-width="2"/><rect x="{cx - 46}" y="{top + 96}" width="92" height="30" rx="4" fill="#fffaf0"/>{text(cx, top + 117, 18, "#c93a30", "email me", 800)}</g><rect x="{cx - 26}" y="{top + 140}" width="52" height="9" rx="4" fill="#7a1f1a"/><circle cx="{cx + 48}" cy="{top + 136}" r="5" fill="#ffd21f"/>'
    save("shop-door", mode, x0, top, x1 - x0, STREET - top, out, "Email me", css)


# ---- the street, and the train under it -------------------------------------------------
def street(mode, c):
    y, night = STREET, mode == "night"
    def car(col, flip=False):
        beam = '<path d="M92-14l120-14v34z" fill="#fff3b0" opacity=".28"/>' if night else ""
        return (f'<g transform="{"scale(-1 1)" if flip else ""}">{beam}<path d="M0-6v-14q0-6 8-7l12-3 12-15q3-3 8-3h22q5 0 8 4l10 14 8 2q6 2 6 8v14z" fill="{col}"/><path d="M27-30l8-11h10v11zM50-30v-11h11l8 11z" fill="{"#ffe08a" if night else "#d8f3ff"}"/>'
                + "".join(f'<g transform="translate({wx} -6)"><circle r="9" fill="#17131f"/><path class="wheel" d="M-6 0h12M0-6v12" stroke="#a9a3b8" stroke-width="2.5"/></g>' for wx in (22, 73)) + '<circle cx="92" cy="-17" r="3" fill="#fff3b0"/></g>')
    out = rect(0, y, W, 24, c["pave"]) + rect(0, y + 22, W, 5, c["frame"], 'opacity=".5"') + rect(0, y + 26, W, METRO - y - 26, c["road"])
    out += f'<path d="M0 {y + 64}H{W}" stroke="{c["line"]}" stroke-width="4" stroke-dasharray="34 26"/>'
    out += f'<g class="go2"><g transform="translate(0 {y + 58})">{car("#ffd21f", True)}</g></g><g class="go1"><g transform="translate(0 {y + 98})">{car("#2fb7a5")}</g></g>'
    css = (".go1{transform:translateX(250px);animation:go1 11s linear -4s infinite}@keyframes go1{from{transform:translateX(-240px)}to{transform:translateX(1100px)}}"
           ".go2{transform:translateX(690px);animation:go2 14s linear -5s infinite}@keyframes go2{from{transform:translateX(1120px)}to{transform:translateX(-240px)}}"
           ".wheel{animation:spin 0.7s linear infinite}@keyframes spin{to{transform:rotate(1turn)}}")
    save("street", mode, 0, y, W, METRO - y, out, "The street outside", css)


CARS = [("site", "taatzone.com", URL), ("linkedin", "linkedin", None), ("x", "x", None), ("reddit", "reddit", None), ("kofi", "ko-fi", None)]


def train(mode, c):
    y = METRO
    n = len(CARS)
    globe = '<g fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2c-6 6-6 14 0 20M12 2c6 6 6 14 0 20"/></g>'
    # behind the train: tunnel lights rushing past
    lights = '<g class="rush">' + "".join(rect(k * 88 - 88, y + 22, 40, 5, c["lamp"]) for k in range(12)) + "</g>"
    for i, ((key, label, _), (x0, x1, x, w)) in enumerate(zip(CARS, cuts(n))):
        a, b = x + (0 if i else -44), w + (44 if i in (0, n - 1) else 0)
        out = rect(0, y, W, 128, c["soil"]) + rect(0, y + 12, W, 104, c["tunnel"]) + lights + rect(0, y + 106, W, 4, "#8b8398")
        body = "#f4f1ea"
        if i == 0:
            shape = f'M{a + 16:g} {y + 34}H{a + b - 3:g}V{y + 98}H{a + 16:g}q-12 0-12-14V{y + 46}q0-12 12-12z'
        elif i == n - 1:
            shape = f'M{a + 3:g} {y + 34}H{a + b - 34:g}q26 4 32 44v8q0 12-12 12H{a + 3:g}z'
        else:
            shape = f'M{a + 3:g} {y + 34}H{a + b - 3:g}V{y + 98}H{a + 3:g}z'
        out += f'<path d="{shape}" fill="{body}"/>' + f'<clipPath id="t"><path d="{shape}"/></clipPath><g clip-path="url(#t)">{rect(a, y + 84, b, 7, "#ff5c4a")}</g>'
        if i < n - 1:
            out += rect(a + b - 3, y + 78, 6, 8, "#3a3348")
        else:
            out += f'<path d="M{a + b - 32:g} {y + 44}q16 6 21 28h-21z" fill="#bfeaff"/><circle cx="{a + b - 12:g}" cy="{y + 86}" r="4" fill="#fff3b0"/><path d="M{a + b - 6:g} {y + 86}L{W} {y + 66}V{y + 106}z" fill="#fff3b0" opacity=".35"/>'
        out += "".join(f'<g transform="translate({wx:g} {y + 100})"><circle r="7" fill="#17131f"/><path class="wheel" d="M-4 0h8" stroke="#a9a3b8" stroke-width="2"/></g>' for wx in (x + 24, x + 38, x + w - 38, x + w - 24))
        cx = x + w / 2 - (6 if i == n - 1 else 0)
        icon = globe if key == "site" else ICONS[key]
        size = 15 if key == "site" else 16
        half = len(label) * size * .29 + 14
        out += f'<svg x="{cx - half:g}" y="{y + 48}" width="24" height="24" viewBox="0 0 24 24" fill="#2a1a4e" color="#2a1a4e">{icon}</svg>' + text(cx - half + 31, y + 66, size, "#2a1a4e", label, 750, "start")
        css = ".rush{animation:rush .8s linear infinite}@keyframes rush{to{transform:translateX(88px)}}.rush{animation-direction:reverse}.wheel{animation:spin .5s linear infinite}@keyframes spin{to{transform:rotate(1turn)}}"
        save(f"train-{key}", mode, x0, y, x1 - x0, 128, out, label, css)


# ---- the page ------------------------------------------------------------------------------
def readme():
    def pic(name, width, alt, href):
        return (f'<a href="{href}"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/{name}-night.svg"><img align="top" src="assets/{name}-day.svg" width="{width:g}%" alt="{escape(alt)}"></picture></a>')

    def share(cut):
        return int((cut[1] - cut[0]) / W * 10000) / 100
    # no spaces between the slices, or the building would come apart
    art = pic("sky", 100, f"taatzone: {site.SITE['tagline']}", f"{URL}/about/")
    col = cuts(COLS)
    for i in range(ROWS * COLS):
        p = PLUGINS[i] if i < len(PLUGINS) else None
        art += pic(f"window-{p['id'] if p else i}", share(col[i % COLS]), f"{p['name']}: {p['line']}" if p else "To let", p["repo"] if p else f"{URL}/projects/")
    four = cuts(4)
    for key, alt, cut in (("web", "Web apps", four[0]), ("auto", "Automation", four[1]), ("linux", "Linux desktops", four[2]), ("door", "Email me", four[3])):
        art += pic(f"shop-{key}", share(cut), alt, "mailto:hello@taatzone.com" if key == "door" else f"{URL}/about/#work")
    art += pic("street", 100, "", f"{URL}/projects/")
    for (key, label, url), cut in zip(CARS, cuts(len(CARS))):
        art += pic(f"train-{key}", share(cut), label, url or LINKS[key]["url"])
    rows = "\n".join(f"| [{p['name']}]({p['repo']}) | {p['line']} | {dict(listed='listed', review='in review', new='new')[p['status']]} |" for p in reversed(PLUGINS))
    (ROOT / "README.md").write_text(f"""<!-- Generated: python3 scripts/build.py -->
<p align="center">{art}</p>

<details>
<summary><b>Who lives in the {site.NUMBERS[len(PLUGINS)]} windows</b></summary>
<br>

| plugin | what it does | [marketplace](https://omarchyplugins.com) |
|:---|:---|:---|
{rows}

They're bar plugins for [Omarchy](https://omarchy.org). [See them all run](https://taatzone.com/projects/), or install one with:

```
omarchy plugin add https://github.com/taatzone/omarchy-<name> --enable
```

</details>
""")


if __name__ == "__main__":
    for old in OUT.glob("*.svg"):
        old.unlink()
    for mode, colours in (("night", NIGHT), ("day", DAY)):
        for part in (sky, windows, shops, street, train):
            part(mode, colours)
    readme()
    print(f"built the building: {len(PLUGINS)} windows, {len(list(OUT.glob('*.svg')))} pictures")
