#!/usr/bin/env python3
"""Builds the profile: a plug-in card, cut into slices so every chip and contact is a link.

Run: python3 scripts/build.py
Reads the plugin list and links from the site's repo, kept next to this one (../taatzone-site).
"""
import base64
import importlib.util
import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT.parent / "taatzone-site"
OUT = ROOT / "assets"
spec = importlib.util.spec_from_file_location("site_build", SITE / "build.py")
site = importlib.util.module_from_spec(spec)
spec.loader.exec_module(site)
PLUGINS, SOCIALS, ICONS = site.PLUGINS, site.socials(), site.ICONS

W = 880
N = len(PLUGINS)
CW = W / N                                  # one chip slice
PADS = len(SOCIALS)
TAB, GAP = 46, 8                            # where the first contact starts, and the space between two
PW = (W - 2 * TAB - (PADS - 1) * GAP) / PADS
chip_x = [CW * (i + .5) for i in range(N)]
pad_x = [TAB + j * (PW + GAP) + PW / 2 for j in range(PADS)]
MASK, LOW, ETCH, INK = "#07301a", "#07301a", "#14663a", "#020a04"
GREEN, SILK, SOFT, GOLD, GOLD2 = "#3dff7a", "#e6fff0", "#9fe6b6", "#dcb75c", "#9c7426"
TURN = 3                                    # seconds each plugin is on the little screen
LOOP, START = N * TURN, 3.2

STYLE = f"""text{{font-family:ui-monospace,'JetBrains Mono',SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace}}
.w{{fill:none;stroke:{ETCH};stroke-width:2.2}}
.l{{fill:none;stroke:{GREEN};stroke-width:2.2;stroke-dasharray:1;stroke-dashoffset:0;animation:up .6s ease-in-out backwards}}
.d.l{{animation-name:down}}
@keyframes up{{from{{stroke-dashoffset:1}}}}@keyframes down{{from{{stroke-dashoffset:-1}}}}
@keyframes on{{from{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}"""


def svg(name, w, h, body, css="", label=""):
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w:.2f}" height="{h}" viewBox="0 0 {w:.2f} {h}" '
        f'role="img" aria-label="{escape(label)}"><style>{STYLE}{css}</style>{body}</svg>\n')


def route(x0, y0, x1, y1, lane):
    dx = x1 - x0
    c, s = min(9, abs(dx) / 2), (dx > 0) - (dx < 0)
    return f"M{x0:.1f} {y0}V{lane - c:.1f}L{x0 + s * c:.1f} {lane:.1f}H{x1 - s * c:.1f}L{x1:.1f} {lane + c:.1f}V{y1}"


def wire(d, delay, cls=""):
    return f'<path class="w" d="{d}"/><path class="l {cls}" pathLength="1" style="animation-delay:{delay:.2f}s" d="{d}"/>'


def top():
    h, core = 316, (48, 40, 176)
    x, y, s = core
    pic = base64.b64encode((ROOT / "src/avatar.jpg").read_bytes()).decode()
    pin = [x + s * (k + 1) / (N + 1) for k in range(N)]
    right = [k for k in range(N) if chip_x[k] >= pin[k]][::-1]
    left = [k for k in range(N) if chip_x[k] < pin[k]]
    wires = "".join(wire(route(pin[k], y + s, chip_x[k], h, 234 + 6.4 * (right.index(k) if k in right else left.index(k))), 1.5 + k * .04, "d")
                    for k in range(N))
    legs = "".join(f'<rect x="{lx}" y="{y + 14 + i * 16}" width="10" height="8" fill="{GOLD}"/>' for lx in (x - 10, x + s) for i in range(10))
    holes = "".join(f'<circle cx="{cx}" cy="22" r="7" fill="{INK}" stroke="{GOLD2}" stroke-width="4"/>' for cx in (22, W - 22))
    svg("top", W, h, f"""<path d="M0 {h}V18A18 18 0 0 1 18 0H{W - 18}A18 18 0 0 1 {W} 18V{h}z" fill="{MASK}"/>{holes}{wires}{legs}
<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="13" fill="{INK}"/>
<image x="{x + 10}" y="{y + 10}" width="{s - 20}" height="{s - 20}" xlink:href="data:image/jpeg;base64,{pic}"/>
<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="13" fill="none" stroke="{GREEN}" stroke-width="3" style="animation:on .4s 2.3s backwards"/>
<text x="258" y="104" font-size="66" font-weight="700" fill="{SILK}">taatzone</text>
<text x="260" y="143" font-size="22" fill="{GREEN}">building quiet tools for loud machines.</text>
<text x="260" y="182" font-size="18.5" fill="{SOFT}">I build small things that do one job, keep your</text>
<text x="260" y="209" font-size="18.5" fill="{SOFT}">data on your machine, and stay out of your way.</text>""",
        label="taatzone: building quiet tools for loud machines")


def chips():
    share = 100 / N
    for i, p in enumerate(PLUGINS):
        c = CW / 2
        legs = "".join(f'<rect x="{c - 22 + k * 10:.1f}" y="{y}" width="5" height="6" fill="{GOLD2}"/>' for y in (4, 66) for k in range(5))
        css = (f".g{{animation:on .3s {1.1 + i * .05:.2f}s backwards}}"
               f"@keyframes hot{{0%,{share - .01:.2f}%{{opacity:1}}{share:.2f}%,100%{{opacity:0}}}}"
               f".h{{opacity:0;animation:hot {LOOP}s {START + i * TURN}s infinite}}")
        svg(f"chip-{p['id']}", CW, 76, f"""<rect width="{CW}" height="76" fill="{MASK}"/>
<path d="M{c} 0V8M{c} 68V76" stroke="{GREEN}" stroke-width="2.2" class="g"/>{legs}
<rect x="{c - 32}" y="9" width="64" height="58" rx="8" fill="{INK}"/>
<g class="h"><rect x="{c - 31}" y="10" width="62" height="56" rx="7" fill="#0d4a26" stroke="{GREEN}" stroke-width="2"/></g>
<text class="g" x="{c}" y="45" text-anchor="middle" font-size="20" font-weight="700" fill="{GREEN}">{escape(p['glyph'])}</text>""",
            css, f"{p['name']}: {p['line']}")


def screen():
    h = 128
    wires = ""
    for j, x in enumerate(pad_x):
        k = round(j * (N - 1) / (PADS - 1))
        # power runs from the contact up to the chip
        wires += wire(route(chip_x[k], 0, x, h, 16), .7 + j * .05, "d")
    share = 100 / N
    lines = "".join(
        f'<text class="s" style="animation-delay:{START + i * TURN}s" x="50" y="75" font-size="21" fill="{GREEN}">'
        f'<tspan font-weight="700" fill="{SILK}">{escape(p["name"].lower())}:</tspan> {escape(p["line"])}{"" if p["status"] == "listed" else " (in review)" if p["status"] == "review" else " (new)"}</text>'
        for i, p in enumerate(PLUGINS))
    listed = sum(p["status"] == "listed" for p in PLUGINS)
    hello = f"{N} plugins running, {listed} listed in the marketplace"
    css = (f"@keyframes s{{0%,{share - .01:.2f}%{{opacity:1}}{share:.2f}%,100%{{opacity:0}}}}.s{{opacity:0;animation:s {LOOP}s infinite}}"
           f"@keyframes bye{{to{{opacity:0}}}}.hi{{animation:bye .01s {START}s forwards}}")
    svg("screen", W, h, f"""<path d="M0 0H{W}V{h - 18}A18 18 0 0 1 {W - 18} {h}H18A18 18 0 0 1 0 {h - 18}z" fill="{MASK}"/>{wires}
<rect x="28" y="36" width="{W - 56}" height="64" rx="9" fill="#010603" stroke="{ETCH}" stroke-width="2"/>
<text class="hi" x="50" y="75" font-size="21" fill="{GREEN}">{hello}</text>{lines}""", css, hello)


def pads():
    """The contacts. Slices are cut in the gaps between them, so the outer two are wider."""
    h, widths = 92, []
    for j, s in enumerate(SOCIALS):
        x0 = 0 if j == 0 else TAB + j * (PW + GAP) - GAP / 2
        x1 = W if j == PADS - 1 else TAB + (j + 1) * (PW + GAP) - GAP / 2
        w, px = x1 - x0, TAB + j * (PW + GAP) - x0
        tab0, tab1 = (32 if j == 0 else 0), (w - 32 if j == PADS - 1 else w)
        svg(f"pad-{s['key']}", w, h, f"""<defs><linearGradient id="g" x2="0" y2="1"><stop stop-color="{GOLD}"/><stop offset=".6" stop-color="#c79c40"/><stop offset="1" stop-color="{GOLD2}"/></linearGradient></defs>
<rect x="{tab0}" width="{tab1 - tab0:.2f}" height="{h}" fill="#052413"/>
<path d="M{px:.2f} {h}V7a7 7 0 0 1 7 -7h{PW - 14:.2f}a7 7 0 0 1 7 7V{h}z" fill="url(#g)"/>
<svg x="{px + PW / 2 - 16:.2f}" y="14" width="32" height="32" viewBox="0 0 24 24" fill="#1d1502" color="#1d1502">{ICONS[s['key']]}</svg>
<text x="{px + PW / 2:.2f}" y="70" text-anchor="middle" font-size="17" font-weight="700" fill="#1d1502">{s['label']}</text>""",
            label=f"{s['label']}: {s['short']}")
        widths.append(int(w / W * 10000) / 100)
    return widths


def slot():
    import math
    import random
    rnd = random.Random(7)
    # one stretch of noise, drawn twice so it can slide along without a seam
    half = [((math.sin(i * .9) + rnd.uniform(-1, 1)) * (.35 + .65 * abs(math.sin(i * math.pi / 55)))) * 15 for i in range(220)]
    pts = " ".join(f"{i * 4},{v:.1f}" for i, v in enumerate(half + half + [half[0]]))
    css = ("@keyframes slide{to{transform:translateX(-880px)}}@keyframes hush{to{transform:scaleY(0)}}@keyframes gone{to{opacity:0}}"
           ".n{animation:slide 2.4s linear 2}.q{animation:hush 1.5s .5s cubic-bezier(.3,0,.2,1) forwards}"
           ".loud{animation:gone .2s 1.5s forwards}.quiet{animation:on .4s 1.7s backwards}"
           "@media (prefers-reduced-motion:reduce){.q{transform:scaleY(0)}.loud{opacity:0}}")
    svg("slot", W, 128, f"""<defs><linearGradient id="g" x2="0" y2="1"><stop stop-color="#123a22"/><stop offset=".45" stop-color="#06170c"/></linearGradient></defs>
<rect x="1" y="1" width="{W - 2}" height="36" rx="9" fill="url(#g)" stroke="#1a5631" stroke-width="2"/>
<path d="M28 1H{W - 28}V5a4 4 0 0 1 -4 4H32a4 4 0 0 1 -4 -4z" fill="#010301"/>
<circle cx="{W - 20}" cy="24" r="5" fill="#173d25"/><circle cx="{W - 20}" cy="24" r="5" fill="{GREEN}" style="animation:on .2s .7s backwards"/>
<g transform="translate(0 70)"><path d="M0 0H{W}" stroke="#23a052" stroke-width="2"/><g class="q"><polyline class="n" points="{pts}" fill="none" stroke="#23a052" stroke-width="2"/></g></g>
<text class="loud" x="{W / 2}" y="116" text-anchor="middle" font-size="16" fill="#23a052">the machine is loud.</text>
<text class="quiet" x="{W / 2}" y="116" text-anchor="middle" font-size="16" fill="#23a052">the machine is quiet.</text>""", css, "The machine is quiet.")


def readme(widths):
    def img(name, width, alt, href=None):
        tag = f'<img align="top" src="assets/{name}.svg" width="{width}%" alt="{escape(alt)}">'
        return f'<a href="{href}">{tag}</a>' if href else tag
    # no spaces between the slices, or the card would come apart
    card = img("top", 100, "taatzone: building quiet tools for loud machines. I build small things that do one job, keep your data on your machine, and stay out of your way.", "https://taatzone.com/about/")
    card += "".join(img(f"chip-{p['id']}", int(10000 / N) / 100, p["name"], p["repo"]) for p in PLUGINS)
    card += img("screen", 100, f"{N} plugins for the Omarchy bar", "https://taatzone.com/projects/")
    card += "".join(img(f"pad-{s['key']}", w, s["label"], f"{site.SITE['url']}/about/#work" if s["key"] == "email" else s["url"]) for s, w in zip(SOCIALS, widths))
    card += img("slot", 100, "The machine is quiet.", "https://taatzone.com/about/")
    rows = "\n".join(f"| `{p['glyph']}` | [{p['name']}]({p['repo']}) | {p['line']} | {dict(listed='listed', review='in review', new='new')[p['status']]} |" for p in reversed(PLUGINS))
    (ROOT / "README.md").write_text(f"""<!-- Generated: python3 scripts/build.py -->
<p align="center">{card}</p>

<p align="center"><b><a href="https://taatzone.com/about/#work">Turn the card over</a></b> · <a href="https://taatzone.com/projects/">see every plugin run</a></p>

<details>
<summary><b>What the {site.NUMBERS[N]} chips do</b></summary>
<br>

| | plugin | what it does | [marketplace](https://omarchyplugins.com) |
|:---:|:---|:---|:---|
{rows}

They're bar plugins for [Omarchy](https://omarchy.org). Install any of them with:

```
omarchy plugin add https://github.com/taatzone/omarchy-<name> --enable
```

</details>
""")


if __name__ == "__main__":
    top(); chips(); screen(); slot()
    readme(pads())
    print(f"built the card with {N} chips and {PADS} contacts")
