#!/usr/bin/env python3
"""Render the Funk You profile artwork with Python's standard library."""

import argparse
from html import escape
from math import cos, pi, sin
from pathlib import Path
from random import Random
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "workflow"
INK = "#eae7fd"
MUTED = "#b3a5d0"
ACID = "#eafa55"
HOT = "#ff549f"
CYAN = "#56ffe0"
WIRE = "#67428a"
MONO = "'SFMono-Regular', Consolas, 'Liberation Mono', monospace"
TAU = 2 * pi

# Custom angular, fixed-height letterforms keep the wordmark independent of fonts.
GLYPHS = {
    "F": "M0 0H86L73 23H25V42H67L55 64H25V100H0Z",
    "U": "M0 0H25V70L33 77H52L60 70V0H85V80L64 100H20L0 80Z",
    "N": "M0 0H24L61 59V0H85V100H60L24 43V100H0Z",
    "K": "M0 0H25V41L56 0H87L47 48L90 100H57L25 60V100H0Z",
    "Y": "M0 0H27L44 36L61 0H89L57 60V100H31V60Z",
    "O": "M19 0H66L85 19V81L66 100H19L0 81V19Z M31 23L25 30V70L31 77H54L60 70V30L54 23Z",
}


class Figure:
    def __init__(self, mobile, height, title, description):
        self.w = 640 if mobile else 1200
        self.h = height
        self.parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{height}" '
            f'viewBox="0 0 {self.w} {height}" role="img" aria-labelledby="title desc">',
            f"<title id=\"title\">{escape(title)}</title>",
            f"<desc id=\"desc\">{escape(description)}</desc>",
            """<defs>
  <radialGradient id="case" cx=".7" cy=".42" r=".75">
    <stop stop-color="#241036"/><stop offset=".7" stop-color="#0d0819"/><stop offset="1" stop-color="#05040a"/>
  </radialGradient>
  <pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse">
    <path d="M28 0H0V28" fill="none" stroke="#9253c6" stroke-opacity=".18"/>
    <path d="M0 7H28M0 14H28M0 21H28" stroke="#040208" stroke-opacity=".38"/>
  </pattern>
  <pattern id="warning" width="26" height="26" patternUnits="userSpaceOnUse" patternTransform="rotate(38)">
    <rect width="26" height="26" fill="#191125"/><path d="M0 0V26" stroke="#eafa55" stroke-width="15"/>
  </pattern>
  <marker id="arrow" viewBox="0 0 8 8" refX="7" refY="4"
      markerWidth="8" markerHeight="8" orient="auto-start-reverse" markerUnits="userSpaceOnUse">
    <path d="M0 0L8 4L0 8Z" fill="#ff549f"/>
  </marker>
</defs>""",
        ]
        self.rect(0, 0, self.w, height, "url(#case)")
        self.rect(12, 12, self.w - 24, height - 24, "url(#grid)")
        self.rect(12.5, 12.5, self.w - 25, height - 25, "none", stroke=WIRE)
        for x in (12, self.w - 22):
            for y in (12, height - 22):
                self.rect(x, y, 10, 10, HOT)

    def add(self, markup):
        self.parts.append(markup)

    def rect(self, x, y, w, h, fill, stroke="none"):
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}"/>')

    def text(self, x, y, value, size, color=INK, *, bold=False, anchor="start"):
        self.add(f'<text x="{x}" y="{y}" fill="{color}" font-family="{MONO}" '
                 f'font-size="{size}" font-weight="{700 if bold else 400}" '
                 f'text-anchor="{anchor}">{escape(value)}</text>')

    def path(self, d, color=WIRE, width=1, *, arrow=False, dash="", opacity=1):
        ending = ' marker-end="url(#arrow)"' if arrow else ""
        dashes = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" '
                 f'opacity="{opacity}"{ending}{dashes}/>')

    def dot(self, x, y, r, color=HOT):
        self.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>')

    def finish(self):
        return "\n".join(self.parts + ["</svg>", ""])


def wordmark(f, word, x, y, scale):
    key = word.lower()
    f.add(f'<defs><g id="{key}" transform="translate({x} {y}) scale({scale}) skewX(-11)" fill-rule="evenodd">')
    for i, letter in enumerate(word):
        f.add(f'<path d="{GLYPHS[letter]}" transform="translate({i * 95} 0)"/>')
    f.add("</g></defs>")
    f.add(f'<g class="mark"><use href="#{key}" fill="{HOT}" transform="translate(9 7)"/>'
          f'<use href="#{key}" fill="{ACID}"/></g>')
    for i, (offset, height, color) in enumerate(((21, 12, CYAN), (49, 15, HOT), (77, 7, CYAN))):
        mask = f"{key}-strip-{i}"
        f.add(f'<defs><clipPath id="{mask}"><rect x="0" y="{y + offset * scale}" '
              f'width="{f.w}" height="{height * scale}"/></clipPath></defs>')
        f.add(f'<g clip-path="url(#{mask})"><use class="tear tear-{i}" href="#{key}" '
              f'fill="{color}" opacity="0"/></g>')


def project(u, v):
    """Project the grooves of a warped torus onto the sleeve."""
    rim = 150 + 15 * cos(3 * u + .25) + 8 * sin(5 * u)
    groove = 53 + 12 * sin(3 * u + .4) + 7 * cos(2 * v + 2 * u)
    x = (rim + groove * cos(v)) * cos(u)
    y = (rim + groove * cos(v)) * sin(u)
    z = 1.38 * groove * sin(v) + 15 * sin(3 * u)
    y, z = .60 * y - .80 * z, .80 * y + .60 * z
    x, y = .88 * x + .475 * y, -.475 * x + .88 * y
    perspective = 565 / (565 - z)
    return x * perspective, y * perspective, z


def record(f, cx, cy, scale):
    f.add(f'<g transform="translate({cx} {cy}) scale({scale})"><g class="mesh">')
    f.add("""<defs>
  <radialGradient id="halo">
    <stop stop-color="#752eaf" stop-opacity=".62"/>
    <stop offset=".58" stop-color="#2a2174" stop-opacity=".44"/>
    <stop offset="1" stop-color="#2b103b" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="metal" x1="0" y1="0" x2="1" y2="1">
    <stop stop-color="#74ffed"/><stop offset=".33" stop-color="#50b3fc"/>
    <stop offset=".65" stop-color="#dc3de2"/><stop offset="1" stop-color="#ff74ae"/>
  </linearGradient>
</defs>
<ellipse rx="288" ry="215" fill="url(#halo)"/>
<ellipse rx="239" ry="149" transform="rotate(-21)" fill="none"
    stroke="#a25cff" stroke-opacity=".6" stroke-dasharray="2 6"/>
<ellipse rx="264" ry="174" transform="rotate(-21)" fill="none" stroke="#53358a"/>
<ellipse rx="238" ry="154" transform="rotate(25)" fill="none" stroke="#715fb2" stroke-dasharray="9 6"/>""")
    f.path("M-282 0H282 M0-173V173", "#9c79b1", dash="2 8", opacity=.65)

    # Gather each groove's front and back segments into separate paths.
    back, front = [], []
    grooves = [(208, lambda t, v=TAU * i / 20: (t, v)) for i in range(20)]
    grooves += [(48, lambda t, u=TAU * i / 61: (u, t)) for i in range(61)]
    for count, sample in grooves:
        previous = None
        last_bucket = None
        for step in range(count + 1):
            u, v = sample(TAU * step / count)
            x, y, z = project(u, v)
            point = f"{x:.1f},{y:.1f}"
            bucket = front if z >= -6 else back
            if previous is not None:
                if bucket is not last_bucket or step == 1:
                    bucket.append(f"M{previous}L{point}")
                else:
                    bucket.append(" " + point)
            previous, last_bucket = point, bucket

    f.path("".join(back), "#a85bf2", .68, opacity=.37)
    front_path = "".join(front)
    f.add(f'<defs><path id="front-grooves" d="{front_path}"/></defs>')
    f.add('<use href="#front-grooves" fill="none" stroke="#e539d9" stroke-width="3" opacity=".18"/>')
    f.add('<use href="#front-grooves" fill="none" stroke="url(#metal)" stroke-width=".94" opacity=".98"/>')
    f.add(f'<use class="mesh-ghost" href="#front-grooves" fill="none" stroke="{CYAN}" '
          'stroke-width="1.3" opacity="0"/>')
    f.path("M-24 0H24 M0-24V24", ACID, opacity=.62)
    f.add('<circle r="12" stroke="#eafa55" stroke-dasharray="3 4" fill="none"/>')
    f.dot(0, 0, 2.8, ACID)

    random = Random(61)
    for _ in range(135):
        x, y = random.randrange(-272, 273), random.randrange(-174, 175)
        if (x / 272) ** 2 + (y / 174) ** 2 < 1:
            f.dot(x, y, random.choice((.5, .7, 1.05)), random.choice(("#9767b2", "#452669", "#d283c7")))
    for x, y in ((-194, -92), (210, 81), (159, -109), (-214, 96)):
        f.path(f"M{x-6} {y}h12 M{x} {y-6}v12", ACID, opacity=.76)
    f.add("</g></g>")


BOOT_STYLE = """<style>
  @keyframes lock-mark {
    0% { transform:translate(-18px,10px) skewX(-31deg) scale(.87,1.12); opacity:.68 }
    18% { transform:translate(22px,-4px) skewX(17deg) scale(1.04,.92); opacity:.82 }
    39% { transform:translate(-9px,5px) skewX(-9deg) scale(.98,1.03) }
    57% { transform:translate(13px,0) skewX(7deg) scale(1.02,.97) }
    78%, 100% { transform:none; opacity:1 }
  }
  @keyframes lock-mesh {
    0% { transform:perspective(540px) rotateY(68deg) rotate(-23deg) scale(1.13,.72) }
    18% { transform:perspective(540px) rotateY(-34deg) rotate(12deg) scale(.94,1.18) }
    39% { transform:perspective(540px) rotateY(22deg) rotate(-9deg) scale(1,.9) }
    57% { transform:perspective(540px) rotateY(-12deg) rotate(4deg) scale(1.02,1.05) }
    78%, 100% { transform:none }
  }
  @keyframes tear {
    0% { transform:translateX(var(--split)); opacity:.87 }
    18% { transform:translateX(calc(var(--split) * -.8)); opacity:.64 }
    39% { transform:translateX(calc(var(--split) * .38)); opacity:.62 }
    57% { transform:translateX(calc(var(--split) * -.24)); opacity:.50 }
    78%, 100% { transform:none; opacity:0 }
  }
  @keyframes drop-panel {
    0% { transform:translate(-36px,-32px) scale(.8); opacity:.9 }
    30% { transform:translate(18px,6px) scale(1.04); opacity:.94 }
    48% { transform:none; opacity:.96 }
    80%, 100% { transform:translate(12px,18px) scale(.95); opacity:0 }
  }
  @keyframes beam {
    0% { transform:translateY(0); opacity:0 }
    12%, 55% { opacity:.72 }
    76%, 100% { transform:translateY(var(--travel)); opacity:0 }
  }
  @keyframes searching {
    0%, 57% { opacity:1 }
    72%, 100% { opacity:0 }
  }
  @keyframes locked {
    0%, 72% { opacity:0 }
    83%, 100% { opacity:1 }
  }
  @media (prefers-reduced-motion:no-preference) {
    .searching { animation:searching 3.2s linear both }
    .locked { animation:locked 3.2s linear both }
    .mark, .mesh, .boot-popup { transform-box:fill-box; transform-origin:center }
    .mark { animation:lock-mark 3.2s ease-out both }
    .mesh { animation:lock-mesh 3.2s ease-out both }
    .tear, .mesh-ghost { animation:tear 3.2s ease-out both }
    .tear-0 { --split:48px }
    .tear-1 { --split:-42px }
    .tear-2 { --split:28px }
    .mesh-ghost { --split:-23px }
    .boot-popup { animation:drop-panel 3.2s ease-out both }
    .beam { animation:beam 3.2s linear both }
  }
</style>"""


def masthead(f, label, mobile, accent):
    f.rect(12, 12, f.w - 24, 53, accent)
    f.rect(25, 24, 28, 28, "#0b0714")
    f.path("M31 33l5 5 -5 5 M39 44h8", accent, 2)
    f.text(67, 47, label, 24 if mobile else 23, "#0b0714", bold=True)
    f.path(f"M{f.w-115} 37h13 M{f.w-89} 29h16v15h-16Z M{f.w-57} 29l16 16 m0-16-16 16",
           "#0b0714", 2)
    f.path(f"M21 69H{f.w-21}", accent, opacity=.42)


def system_window(f, x, y, width, title, detail, *, transient=False):
    f.add(f'<g transform="translate({x} {y})">')
    if transient:
        f.add('<g class="boot-popup" opacity="0">')
    f.rect(7, 7, width, 72, "#161128", stroke=CYAN)
    f.rect(0, 0, width, 72, "#100819", stroke=HOT)
    f.rect(0, 0, width, 28, HOT)
    f.text(12, 20, title, 17, "#140818", bold=True)
    f.path(f"M{width-24} 9l11 11m0-11-11 11", "#140818", 2)
    f.text(12, 55, detail, 17, CYAN)
    if transient:
        f.add("</g>")
    f.add("</g>")


def signal_strip(f, mobile):
    x, y, width = 30, f.h - 110, f.w - 60
    f.rect(x, y, width, 75, "#080513", stroke=HOT)
    f.rect(x, y + 75, width, 13, "url(#warning)")
    stages = ("INTENT", "CONTEXT", "AGENT", "EVIDENCE")
    column = width / len(stages)
    for i, label in enumerate(stages):
        start = x + i * column
        f.text(start + 12, y + 24, f"/0{i+1}", 16 if mobile else 18, HOT)
        f.text(start + 12, y + 55, label, 20 if mobile else 25, ACID if i == 3 else CYAN, bold=True)
        if i:
            f.path(f"M{start:.1f} {y}v75", WIRE)
        if not mobile:
            f.path(f"M{start+163:.1f} {y+25}h24l8 -11 8 21 10 -15 10 5h34",
                   CYAN, 1.5, opacity=.67)


def overview(mobile):
    f = Figure(mobile, 900 if mobile else 670, "Funk You · Boot sequence",
               "A warped 3D record and a split wordmark stabilize as an agent takes an intent, "
               "loads context, runs connected tools and returns a change with evidence.")
    f.add(BOOT_STYLE)
    masthead(f, "KUBBOT://BOOT", mobile, ACID)
    f.rect(30, 90, 12, f.h - 239, "url(#warning)")
    f.text(56, 112, ">> SIGNAL ACQUIRED", 20 if mobile else 21, CYAN, bold=True)

    if mobile:
        record(f, 342, 505, 1.03)
        wordmark(f, "FUNK", 86, 149, 1.35)
        wordmark(f, "YOU", 101, 289, 1.29)
        system_window(f, 335, 645, 258, "! TRACE / RECOVERED", "CHANNEL://EVIDENCE")
        system_window(f, 300, 419, 272, "!! SIGNAL COLLISION", "REBUILDING FRAME...", transient=True)
        status_x, status_y = 54, 750
    else:
        record(f, 842, 308, 1.24)
        wordmark(f, "FUNK", 109, 154, 1.55)
        wordmark(f, "YOU", 132, 316, 1.52)
        system_window(f, 878, 427, 269, "! TRACE / RECOVERED", "CHANNEL://EVIDENCE")
        system_window(f, 478, 260, 285, "!! SIGNAL COLLISION", "REBUILDING FRAME...", transient=True)
        status_x, status_y = 60, 515

    f.add('<g class="searching" opacity="0">')
    f.text(status_x, status_y, "BOOT SEQUENCE / SYNCING", 24, HOT, bold=True)
    f.add('</g><g class="locked">')
    f.text(status_x, status_y, "BOOT SEQUENCE / LOCKED", 24, ACID, bold=True)
    f.add("</g>")

    f.add(f'<g class="beam" style="--travel:{f.h-239}px" opacity="0">')
    f.rect(31, 104, f.w - 62, 3, CYAN)
    f.path(f"M32 111H{f.w-32}", HOT, 3, dash="11 7 4 8")
    f.add("</g>")
    signal_strip(f, mobile)
    return f.finish()


STAGES = (
    ("SCOPE", "ACCEPTANCE CRITERIA"),
    ("BUILD", "ISOLATED BRANCH"),
    ("VERIFY", "TESTS + REVIEW"),
    ("DELIVER", "PR + EVIDENCE"),
)


def terminal_footer(f, label, detail, y, mobile):
    f.rect(31, y, f.w - 62, 63, "#10091f", stroke=WIRE)
    f.rect(31, y, 13, 63, "url(#warning)")
    f.text(61, y + 25, label, 20 if mobile else 19, ACID, bold=True)
    f.text(61, y + 49, detail, 18 if mobile else 19, MUTED)


def execution(mobile):
    f = Figure(mobile, 770 if mobile else 423, "Execution trace",
               "Scope, build, verify and deliver. Failed checks go back to build. "
               "Release and real-world acceptance are separate checks.")
    masthead(f, "01://EXEC_TRACE", mobile, HOT)
    if mobile:
        f.path("M91 120V568", HOT, 2, arrow=True)
        for i, (title, subtitle) in enumerate(STAGES):
            y = 104 + i * 121
            f.path(f"M94 {y+42}H140", HOT, 2)
            f.dot(91, y + 42, 9, ACID if i == 2 else HOT)
            f.rect(140, y, 430, 92, "#110a20", stroke=WIRE)
            f.text(156, y + 41, f"0{i+1}> {title}", 37, ACID if i == 2 else CYAN, bold=True)
            f.text(156, y + 73, subtitle, 23, MUTED)
        f.path("M84 388H51V267H80", HOT, 2, arrow=True, dash="6 5")
        f.text(46, 615, "!! CHECK FAILED ↶ REBUILD", 24, HOT, bold=True)
        terminal_footer(f, ">> RELEASE / LIVE CHECK", "TWO SEPARATE GATES", 669, mobile)
    else:
        f.path("M60 244H1141", HOT, 2, arrow=True)
        for i, (title, subtitle) in enumerate(STAGES):
            x = 47 + i * 278
            f.rect(x, 110, 250, 103, "#110a20", stroke=WIRE)
            f.rect(x, 110, 250, 6, CYAN if i != 2 else ACID)
            f.text(x + 12, 160, f"0{i+1}> {title}", 31, ACID if i == 2 else CYAN, bold=True)
            f.text(x + 13, 191, subtitle, 18, MUTED)
            f.path(f"M{x+125} 214V244", HOT, 2)
            f.dot(x + 125, 244, 7, ACID if i == 2 else HOT)
        f.path("M728 247V281H450V247", HOT, 2, arrow=True, dash="6 5")
        f.text(589, 310, "!! CHECK FAILED ↶ REBUILD", 21, HOT, bold=True, anchor="middle")
        terminal_footer(f, ">> RELEASE / LIVE CHECK", "TWO SEPARATE GATES", 337, mobile)
    return f.finish()


def port(f, label, x, y, width, *, active=False, mobile=False):
    height = 56 if mobile else 53
    f.rect(x, y, width, height, ACID if active else "#150b23", stroke=ACID if active else WIRE)
    f.rect(x + 7, y + 9, 4, height - 18, "#37254f" if active else CYAN)
    f.text(x + width / 2, y + 35, label, 23 if mobile else 24,
           "#150b23" if active else CYAN, bold=True, anchor="middle")
    f.dot(x, y + height / 2, 4)
    f.dot(x + width, y + height / 2, 4)


def context(mobile):
    f = Figure(mobile, 680 if mobile else 470, "Context bus",
               "Sources, skills and reviewed memory feed the agent. MCP connects tools. "
               "Reviewed outcomes update memory for the next task.")
    masthead(f, "02://CONTEXT_BUS", mobile, CYAN)
    if mobile:
        for i, label in enumerate(("SOURCES", "SKILLS", "MEMORY")):
            x = 41 + i * 190
            port(f, label, x, 116, 171, mobile=True)
            f.path(f"M{x+85.5} 172V206", HOT, 1.5)
        f.path("M126.5 206H506.5", HOT, 1.5)
        for d in ("M230 206V250", "M453 278H375", "M230 307V396"):
            f.path(d, HOT, 2, arrow=True)
        port(f, "> AGENT", 91, 251, 278, active=True, mobile=True)
        port(f, "MCP", 458, 251, 132, mobile=True)
        port(f, "VERIFIED WORK", 91, 397, 278, mobile=True)
        f.path("M369 424H430V489H602V145H595", HOT, 2, arrow=True, dash="6 5")
        f.text(61, 551, "↶ REVIEWED OUTCOMES → MEMORY", 25, HOT, bold=True)
        terminal_footer(f, ">> CONTEXT BUS", "FACTS / METHODS / CONNECTED TOOLS", 593, mobile)
    else:
        for i, label in enumerate(("SOURCES", "SKILLS", "MEMORY")):
            y = 106 + i * 77
            port(f, label, 53, y, 232)
            f.path(f"M285 {y+26.5}H339", HOT, 1.5)
        f.path("M339 132.5V286.5", HOT, 1.5)
        for d in ("M339 209H441", "M656 209H825", "M553 132V181"):
            f.path(d, HOT, 2, arrow=True)
        port(f, "MCP TOOLS", 459, 79, 188)
        port(f, "> AGENT", 447, 183, 209, active=True)
        port(f, "VERIFIED WORK", 830, 183, 280)
        f.path("M970 236V333H166V317", HOT, 2, arrow=True, dash="6 5")
        f.rect(388, 318, 424, 30, "#10091f")
        f.text(600, 340, "↶ REVIEWED OUTCOMES → MEMORY", 21, HOT, bold=True, anchor="middle")
        terminal_footer(f, ">> CONTEXT BUS", "FACTS / METHODS / CONNECTED TOOLS", 383, mobile)
    return f.finish()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify committed assets without writing")
    args = parser.parse_args()
    assets = {}
    for render in (overview, execution, context):
        for mobile in (False, True):
            path = OUT / f"{render.__name__}{'-mobile' if mobile else ''}.svg"
            svg = render(mobile)
            ET.fromstring(svg)
            assets[path] = svg
    if args.check:
        stale = [str(path.relative_to(ROOT)) for path, svg in assets.items()
                 if not path.exists() or path.read_text(encoding="utf-8") != svg]
        if stale:
            parser.exit(1, "Out-of-date assets:\n" + "\n".join(stale) + "\n")
    else:
        OUT.mkdir(parents=True, exist_ok=True)
        for path, svg in assets.items():
            path.write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
