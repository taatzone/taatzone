#!/usr/bin/env python3
"""Builds the profile's SVG art into assets/. Run: python3 scripts/build.py"""
import random
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"
OUT.mkdir(exist_ok=True)

BLACK = "#020a04"
DEEP = "#003b14"
DIM = "#0b7a32"
GREEN = "#00ff41"
PALE = "#b8ffc9"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'DejaVu Sans Mono', 'Liberation Mono', monospace"
GLYPHS = "01010101<>/\\|=+*:;#$%&{}[]?ZXQ7342598"

STILL = "@media (prefers-reduced-motion: reduce) { * { animation: none !important; } .late { opacity: 1 !important; } }"


def rain(rng, width, height, cols, size, rows, opacity=1.0, slow=1.0):
    """Columns of glyphs falling forever; each column its own speed and phase."""
    step = width / cols
    parts = []
    for c in range(cols):
        x = round(c * step + step / 2, 1)
        dur = round(rng.uniform(5.5, 11.0) * slow, 2)
        delay = round(-rng.uniform(0, dur), 2)
        chars = [rng.choice(GLYPHS) for _ in range(rows)]
        spans = []
        for r, ch in enumerate(chars):
            # The head of the column is bright; the tail fades into the dark.
            fade = r / max(rows - 1, 1)
            col = PALE if r == rows - 1 else GREEN if fade > 0.75 else DIM if fade > 0.35 else DEEP
            spans.append(f'<tspan x="{x}" dy="{size}" fill="{col}">{escape(ch)}</tspan>')
        parts.append(
            f'<text class="col" style="animation-duration:{dur}s;animation-delay:{delay}s" '
            f'font-size="{size}" opacity="{opacity}">{"".join(spans)}</text>'
        )
    fall = rows * size + height
    css = (f"@keyframes fall {{ from {{ transform: translateY(-{rows * size}px); }} to {{ transform: translateY({height}px); }} }}"
           f" .col {{ animation: fall linear infinite; font-family: {MONO}; }}")
    return css, "\n".join(parts)


def header():
    w, h = 880, 250
    rng = random.Random(7)
    css, cols = rain(rng, w, h, 60, 13, 18, opacity=0.55)
    name = "TAATZONE"
    letters = []
    for i, ch in enumerate(name):
        x = 440 - (len(name) - 1) * 31 + i * 62
        letters.append(f'<text class="late glow" x="{x}" y="128" text-anchor="middle" '
                       f'style="animation-delay:{0.25 + i * 0.12:.2f}s">{ch}</text>')
    sub = "&gt; building quiet tools for loud machines_"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">
<title id="t">taatzone</title>
<desc id="d">Green digital rain falling behind the name TAATZONE, with the line: building quiet tools for loud machines.</desc>
<defs>
  <radialGradient id="vig" cx="50%" cy="50%" r="70%"><stop offset="55%" stop-color="{BLACK}" stop-opacity="0"/><stop offset="100%" stop-color="{BLACK}" stop-opacity="0.95"/></radialGradient>
  <linearGradient id="band" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BLACK}" stop-opacity="0"/><stop offset="0.28" stop-color="{BLACK}" stop-opacity="0.93"/><stop offset="0.72" stop-color="{BLACK}" stop-opacity="0.93"/><stop offset="1" stop-color="{BLACK}" stop-opacity="0"/></linearGradient>
  <filter id="g" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="3.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="2" fill="#000" opacity="0.22"/></pattern>
  <clipPath id="frame"><rect width="{w}" height="{h}" rx="14"/></clipPath>
</defs>
<style>
{css}
@keyframes on {{ 0% {{ opacity: 0; }} 30% {{ opacity: 1; }} 38% {{ opacity: 0.35; }} 46% {{ opacity: 1; }} 100% {{ opacity: 1; }} }}
@keyframes type {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
@keyframes blink {{ 50% {{ opacity: 0; }} }}
.late {{ opacity: 0; animation: on 0.9s ease-out forwards; }}
.glow {{ font-family: {MONO}; font-size: 66px; font-weight: 700; fill: {PALE}; filter: url(#g); letter-spacing: 2px; }}
.sub {{ font-family: {MONO}; font-size: 19px; fill: {GREEN}; }}
#typer {{ transform-box: fill-box; transform-origin: left center; animation: type 2.6s steps(42, end) 1.4s both; }}
.cursor {{ animation: blink 1s step-end infinite; }}
{STILL}
@media (prefers-reduced-motion: reduce) {{ #typer {{ transform: none; }} }}
</style>
<g clip-path="url(#frame)">
<rect width="{w}" height="{h}" fill="{BLACK}"/>
{cols}
<rect y="62" width="{w}" height="140" fill="url(#band)"/>
{"".join(letters)}
<clipPath id="typed"><rect id="typer" x="160" y="150" width="560" height="40"/></clipPath>
<text class="sub" x="440" y="176" text-anchor="middle" clip-path="url(#typed)">{sub}</text>
<rect width="{w}" height="{h}" fill="url(#vig)"/>
<rect width="{w}" height="{h}" fill="url(#scan)"/>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="13" fill="none" stroke="{DIM}" stroke-opacity="0.6"/>
</g>
</svg>
'''


UNITS = [
    ("OK", "quicknotes", "jot a note from the bar, press enter"),
    ("OK", "boottime", "how long you booted, and what slowed it"),
    ("OK", "subscriptions", "what you pay, before you pay it"),
    ("OK", "plantcare", "real plants, watered on time"),
    ("OK", "noisemeter", "room loudness in dB, never records"),
    ("OK", "secondlook", "scam checker that explains every warning"),
    ("WAIT", "iqra-school", "online school system, in development"),
]


def boot():
    w = 880
    line = 25
    top = 66
    h = top + line * (len(UNITS) + 2) + 14
    rows = []
    t = 0.5
    for status, unit, what in UNITS:
        y = top + len(rows) * line
        mark = f'<tspan fill="{GREEN}" font-weight="700">  OK  </tspan>' if status == "OK" \
            else f'<tspan fill="#f2d14b" font-weight="700"> WAIT </tspan>'
        verb = "Started" if status == "OK" else "Starting"
        rows.append(
            f'<text class="late" x="28" y="{y}" style="animation-delay:{t:.2f}s">'
            f'<tspan fill="{DIM}">[</tspan>{mark}<tspan fill="{DIM}">]</tspan>'
            f'<tspan fill="{PALE}"> {verb} </tspan><tspan fill="{GREEN}" font-weight="700">{unit}.service</tspan>'
            f'<tspan x="470" fill="{DIM}">{escape(what)}</tspan></text>')
        t += 0.42
    y = top + len(rows) * line + 12
    rows.append(f'<text class="late" x="28" y="{y}" style="animation-delay:{t + 0.2:.2f}s" fill="{PALE}">'
                f'Startup finished in <tspan fill="{GREEN}" font-weight="700">21.7s</tspan>. '
                f'{len(UNITS) - 1} units running, more loading.</text>')
    rows.append(f'<text class="late" x="28" y="{y + line + 4}" style="animation-delay:{t + 0.6:.2f}s" fill="{GREEN}">'
                f'taatzone@zion:~$ <tspan class="cursor">█</tspan></text>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">
<title id="t">boot log</title>
<desc id="d">A terminal boot log. Each project starts like a service: {", ".join(u for _, u, _ in UNITS)}.</desc>
<style>
@keyframes on {{ from {{ opacity: 0; transform: translateX(-6px); }} to {{ opacity: 1; transform: none; }} }}
@keyframes blink {{ 50% {{ opacity: 0; }} }}
text {{ font-family: {MONO}; font-size: 15px; white-space: pre; }}
.late {{ opacity: 0; animation: on 0.25s ease-out forwards; }}
.cursor {{ animation: blink 1s step-end infinite; }}
{STILL}
</style>
<defs><pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="2" fill="#000" opacity="0.2"/></pattern></defs>
<rect width="{w}" height="{h}" rx="14" fill="{BLACK}"/>
<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="13.5" fill="none" stroke="{DIM}" stroke-opacity="0.7"/>
<circle cx="26" cy="24" r="6" fill="{DEEP}" stroke="{DIM}"/><circle cx="46" cy="24" r="6" fill="{DEEP}" stroke="{DIM}"/><circle cx="66" cy="24" r="6" fill="{GREEN}" opacity="0.85"/>
<text x="{w // 2}" y="29" text-anchor="middle" fill="{DIM}" font-size="13">taatzone@zion: journalctl -b --user-unit=projects</text>
<line x1="0" y1="42" x2="{w}" y2="42" stroke="{DIM}" stroke-opacity="0.5"/>
{"".join(rows)}
<rect width="{w}" height="{h}" rx="14" fill="url(#scan)"/>
</svg>
'''


CARDS = [
    ("quicknotes", "Quick Notes", "QML", "Jot a note from the bar, press Enter, done.", "omarchy plugin", "[=]"),
    ("boottime", "Boot Time", "QML · systemd", "Boot time in the bar: every phase, a 10-boot chart, the slowest services.", "omarchy plugin", "[^]"),
    ("subscriptions", "Subscriptions", "QML", "Monthly and yearly totals, and a heads-up three days before each charge.", "omarchy plugin", "[$]"),
    ("plantcare", "Plant Care", "QML", "A watering interval per plant; the bar counts what needs water today.", "omarchy plugin", "[*]"),
    ("noisemeter", "Noise Meter", "QML · ffmpeg", "Room loudness in dB with a one-minute chart. Off until clicked, never records.", "omarchy plugin", "[~]"),
    ("secondlook", "Second Look", "Python", "Offline scam checker for texts and emails that explains every warning.", "cli tool", "[?]"),
    ("iqra-school", "Iqra School", "React · Express · Postgres", "Arabic, right-to-left online school: students, teachers, classes, payments.", "web app · wip", "[@]"),
]


def wrap(text, width):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        if len(cur) + len(wd) + (1 if cur else 0) > width:
            lines.append(cur); cur = wd
        else:
            cur = f"{cur} {wd}" if cur else wd
    if cur:
        lines.append(cur)
    return lines


def card(slug, name, stack, desc, kind, glyph, pid):
    w, h = 430, 176
    lines = wrap(desc, 38)
    body = "".join(f'<text x="22" y="{92 + i * 20}" fill="{PALE}" font-size="14">{escape(l)}</text>' for i, l in enumerate(lines[:3]))
    rng = random.Random(slug)
    css, cols = rain(rng, 84, h, 5, 11, 9, opacity=0.3, slow=1.4)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t">
<title id="t">{escape(name)}: {escape(desc)}</title>
<style>
{css}
text {{ font-family: {MONO}; white-space: pre; }}
@keyframes pulse {{ 50% {{ opacity: 0.35; }} }}
.live {{ animation: pulse 2.2s ease-in-out infinite; }}
{STILL}
</style>
<defs><clipPath id="c"><rect width="{w}" height="{h}" rx="12"/></clipPath><pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="2" fill="#000" opacity="0.2"/></pattern></defs>
<g clip-path="url(#c)">
<rect width="{w}" height="{h}" fill="{BLACK}"/>
<g transform="translate({w - 84},0)">{cols}</g>
<rect x="{w - 110}" width="110" height="{h}" fill="url(#fadeR)"/>
<text x="22" y="38" fill="{GREEN}" font-size="20" font-weight="700">{escape(glyph)} {escape(name)}</text>
<text x="22" y="60" fill="{DIM}" font-size="12">{escape(kind)}  ·  {escape(stack)}</text>
{body}
<circle class="live" cx="27" cy="{h - 19}" r="4" fill="{GREEN}"/>
<text x="38" y="{h - 15}" fill="{DIM}" font-size="12">pid {pid}  running  →  github.com/taatzone</text>
<rect width="{w}" height="{h}" fill="url(#scan)"/>
</g>
<defs><linearGradient id="fadeR" x1="0" x2="1"><stop offset="0" stop-color="{BLACK}" stop-opacity="1"/><stop offset="0.6" stop-color="{BLACK}" stop-opacity="0"/></linearGradient></defs>
<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="11.5" fill="none" stroke="{DIM}" stroke-opacity="0.75"/>
</svg>
'''


def divider(label):
    w, h = 880, 44
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">
<style>text {{ font-family: {MONO}; font-size: 16px; }} @keyframes blink {{ 50% {{ opacity: 0; }} }} .c {{ animation: blink 1s step-end infinite; }} {STILL}</style>
<line x1="0" y1="22" x2="{w}" y2="22" stroke="{DIM}" stroke-opacity="0.55" stroke-dasharray="2 6"/>
<rect x="{w // 2 - len(label) * 5 - 30}" y="8" width="{len(label) * 10 + 60}" height="28" rx="6" fill="{BLACK}" stroke="{DIM}"/>
<text x="{w // 2}" y="27" text-anchor="middle" fill="{GREEN}">&gt; {escape(label)}<tspan class="c">_</tspan></text>
</svg>
'''


def main():
    (OUT / "header.svg").write_text(header())
    (OUT / "boot.svg").write_text(boot())
    for i, c in enumerate(CARDS):
        (OUT / f"card-{c[0]}.svg").write_text(card(*c, pid=1337 + i * 42))
    for slug, label in [("plugins", "ls ~/omarchy-plugins"), ("builds", "ls ~/builds"), ("demos", "./demo --all")]:
        (OUT / f"div-{slug}.svg").write_text(divider(label))


if __name__ == "__main__":
    main()
