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
INK = "#f9edda"
MUTED = "#c5b8ac"
ACID = "#e6fb52"
HOT = "#ff6a49"
WIRE = "#63473f"
MONO = "'SFMono-Regular', Consolas, 'Liberation Mono', monospace"
SANS = "Arial, Helvetica, sans-serif"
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
  <linearGradient id="case" x2="1" y2="1" gradientUnits="objectBoundingBox">
    <stop stop-color="#131014"/><stop offset="1" stop-color="#100a0b"/>
  </linearGradient>
  <pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse">
    <path d="M24 0H0V24" fill="none" stroke="#523933" stroke-opacity=".38"/>
  </pattern>
  <pattern id="hatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(35)">
    <path d="M0 0V7" stroke="#261212" stroke-width="3" opacity=".44"/>
  </pattern>
  <marker id="arrow" viewBox="0 0 8 8" refX="7" refY="4"
      markerWidth="8" markerHeight="8" orient="auto-start-reverse" markerUnits="userSpaceOnUse">
    <path d="M0 0L8 4L0 8Z" fill="#ff6a49"/>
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

    def text(self, x, y, value, size, color=INK, *, bold=False, mono=False, anchor="start"):
        font = MONO if mono else SANS
        self.add(f'<text x="{x}" y="{y}" fill="{color}" font-family="{font}" '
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
    f.add(f'<g transform="translate({x} {y}) scale({scale}) skewX(-9)" fill-rule="evenodd">')
    for i, letter in enumerate(word):
        d = GLYPHS[letter]
        offset = i * 95
        f.add(f'<path d="{d}" transform="translate({offset + 7} 6)" fill="#a42d5f"/>')
        f.add(f'<path d="{d}" transform="translate({offset} 0)" fill="{ACID}"/>')
    f.add("</g>")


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
    f.add(f'<g transform="translate({cx} {cy}) scale({scale})">')
    f.add("""<defs>
  <radialGradient id="halo">
    <stop stop-color="#8b2438" stop-opacity=".62"/>
    <stop offset=".58" stop-color="#4d1242" stop-opacity=".44"/>
    <stop offset="1" stop-color="#2b103b" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="metal" x1="0" y1="0" x2="1" y2="1">
    <stop stop-color="#ffab82"/><stop offset=".33" stop-color="#ff634c"/>
    <stop offset=".65" stop-color="#a4459f"/><stop offset="1" stop-color="#ff7e4b"/>
  </linearGradient>
</defs>
<ellipse rx="288" ry="215" fill="url(#halo)"/>
<ellipse rx="239" ry="149" transform="rotate(-21)" fill="none"
    stroke="#f97455" stroke-opacity=".6" stroke-dasharray="2 6"/>
<ellipse rx="264" ry="174" transform="rotate(-21)" fill="none" stroke="#624156"/>
<ellipse rx="238" ry="154" transform="rotate(25)" fill="none" stroke="#51374d" stroke-dasharray="9 6"/>""")
    f.path("M-282 0H282 M0-173V173", "#885755", dash="2 8", opacity=.65)

    # Gather each groove's front and back segments into separate paths.
    back, front = [], []
    grooves = [(360, lambda t, v=TAU * i / 20: (t, v)) for i in range(20)]
    grooves += [(64, lambda t, u=TAU * i / 61: (u, t)) for i in range(61)]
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

    f.path("".join(back), "#b95372", .68, opacity=.37)
    front_path = "".join(front)
    f.add(f'<defs><path id="front-grooves" d="{front_path}"/></defs>')
    f.add('<use href="#front-grooves" fill="none" stroke="#ff5b59" stroke-width="3" opacity=".18"/>')
    f.add('<use href="#front-grooves" fill="none" stroke="url(#metal)" stroke-width=".94" opacity=".88"/>')
    f.path("M-24 0H24 M0-24V24", ACID, opacity=.62)
    f.add('<circle r="12" stroke="#e6fb52" stroke-dasharray="3 4" fill="none"/>')
    f.dot(0, 0, 2.8, ACID)

    random = Random(61)
    for _ in range(135):
        x, y = random.randrange(-272, 273), random.randrange(-174, 175)
        if (x / 272) ** 2 + (y / 174) ** 2 < 1:
            f.dot(x, y, random.choice((.5, .7, 1.05)), random.choice(("#945d58", "#512635", "#cd7657")))
    for x, y in ((-194, -92), (210, 81), (159, -109), (-214, 96)):
        f.path(f"M{x-6} {y}h12 M{x} {y-6}v12", ACID, opacity=.76)
    f.add("</g>")


def masthead(f, label, mobile):
    left = 40
    f.rect(left, 32, 13, 13, HOT)
    f.text(left + 25, 45, label, 21 if mobile else 19, color=INK, mono=True, bold=True)
    f.text(f.w - left, 45, "@kubbot", 21 if mobile else 19, color=MUTED, mono=True, anchor="end")
    f.path(f"M{left} 60H{f.w-left}", WIRE)


def signal_strip(f, mobile):
    """Draw a stage strip whose labels follow the signal through the workflow."""
    x, y, width = 39, f.h - 120, f.w - 78
    f.rect(x, y, width, 82, HOT)
    stages = ("INTENT", "CONTEXT", "AGENT", "EVIDENCE")
    column = width / len(stages)
    for i, label in enumerate(stages):
        start = x + i * column
        f.text(start + column / 2, y + 65, label, 20 if mobile else 23, "#180b0b",
               mono=True, bold=True, anchor="middle")
        mid = start + column / 2
        f.path(f"M{start+9:.1f} {y+23}H{mid-17:.1f}l7 -8 6 16 8 -21 7 13H{start+column-9:.1f}",
               "#241012", 1.5)
        if i:
            f.path(f"M{start:.1f} {y+12}v58", "#782818")


def overview(mobile):
    f = Figure(mobile, 848 if mobile else 612, "Funk You · Kubbot",
               "An agent workflow takes intent and context, runs a task with connected tools, "
               "and delivers a concrete change with evidence.")
    f.add("""<style>
      @keyframes scan { from {transform:translateY(0)} to {transform:translateY(290px)} }
      @keyframes reveal { 0%,100% {opacity:0} 20%,72% {opacity:.6} }
      @media (prefers-reduced-motion:no-preference) {
        .scan { animation:scan 2.6s ease-out both, reveal 2.6s ease-out both }
      }
    </style>""")
    masthead(f, "AI WORKFLOW", mobile)
    if mobile:
        record(f, 344, 470, .94)
        wordmark(f, "FUNK", 64, 91, 1.42)
        wordmark(f, "YOU", 85, 247, 1.22)
        f.text(40, 690, "FROM INTENT TO EVIDENCE", 26, ACID, mono=True, bold=True)
        scan_start = 328
    else:
        record(f, 833, 270, 1.16)
        wordmark(f, "FUNK", 71, 96, 1.38)
        wordmark(f, "YOU", 92, 248, 1.43)
        f.text(47, 452, "FROM INTENT TO EVIDENCE", 25, ACID, mono=True, bold=True)
        scan_start = 94
    scan_left = 114 if mobile else 551
    f.add(f'<path class="scan" d="M{scan_left} {scan_start}H{f.w-40}" '
          'stroke="#ffcbb0" stroke-width="2" stroke-dasharray="1 4" opacity="0"/>')
    signal_strip(f, mobile)
    return f.finish()


STAGES = (
    ("Scope", "Acceptance criteria"),
    ("Build", "Isolated branch"),
    ("Verify", "Tests + review"),
    ("Deliver", "PR + evidence"),
)


def execution(mobile):
    f = Figure(mobile, 716 if mobile else 400, "One task, end to end",
               "Scope, build, verify and deliver. Failed checks go back to build. "
               "Release and real-world acceptance are separate checks.")
    masthead(f, "ONE TASK, END TO END", mobile)
    if mobile:
        f.path("M82 111V508", HOT, 2, arrow=True)
        for i, (title, subtitle) in enumerate(STAGES):
            y = 132 + i * 119
            f.dot(82, y, 10, ACID if i == 2 else HOT)
            f.text(118, y + 5, title, 43, bold=True)
            f.text(120, y + 47, subtitle, 29, MUTED)
        f.path("M82 370H51V251H69", HOT, 1.5, arrow=True, dash="4 4")
        f.text(40, 620, "Failed checks → build", 26, HOT, mono=True)
        f.text(40, 663, "Release + real-world acceptance", 27, INK)
    else:
        f.path("M76 184H1128", HOT, 2, arrow=True)
        for i, (title, subtitle) in enumerate(STAGES):
            x = 95 + i * 270
            f.dot(x, 184, 8, ACID if i == 2 else HOT)
            f.text(x, 150, title, 42, bold=True)
            f.text(x, 231, subtitle, 24, MUTED)
        f.path("M625 184V275H349V184", HOT, 1.5, arrow=True, dash="4 5")
        f.text(487, 300, "FAILED CHECKS", 17, HOT, mono=True, anchor="middle")
        f.path("M40 319H1160", WIRE)
        f.text(40, 362, "Release and real-world acceptance are separate checks.", 27)
    return f.finish()


def port(f, label, x, y, width, *, active=False, mobile=False):
    height = 56 if mobile else 53
    f.rect(x, y, width, height, ACID if active else "#191014", stroke=ACID if active else WIRE)
    f.text(x + width / 2, y + 36, label, 25 if mobile else 24,
           "#140f0d" if active else INK, bold=active, anchor="middle")
    f.dot(x, y + height / 2, 4)
    f.dot(x + width, y + height / 2, 4)


def context(mobile):
    f = Figure(mobile, 750 if mobile else 450, "Context that compounds",
               "Sources, skills and reviewed memory feed the agent. MCP connects tools. "
               "Reviewed outcomes update memory for the next task.")
    masthead(f, "CONTEXT THAT COMPOUNDS", mobile)
    if mobile:
        for i, label in enumerate(("Sources", "Skills", "Memory")):
            x = 41 + i * 190
            port(f, label, x, 105, 171, mobile=True)
            f.path(f"M{x+85.5} 161V195", HOT, 1.5)
        f.path("M126.5 195H506.5", HOT, 1.5)
        for d in ("M230 195V239", "M453 267H375", "M230 296V385"):
            f.path(d, HOT, 2, arrow=True)
        port(f, "Agent", 91, 240, 278, active=True, mobile=True)
        port(f, "MCP", 458, 240, 132, mobile=True)
        port(f, "Verified work", 91, 386, 278, mobile=True)
        f.path("M369 413H430V478H602V134H595", HOT, 1.5, arrow=True, dash="4 5")
        f.text(92, 512, "Reviewed outcomes feed memory", 26, HOT, mono=True)
        f.path("M40 572H600", WIRE)
        f.text(40, 623, "Sources give facts. Skills give methods.", 28)
        f.text(40, 666, "MCP connects the tools.", 28, MUTED)
    else:
        for i, label in enumerate(("Sources", "Skills", "Memory")):
            y = 93 + i * 77
            port(f, label, 53, y, 232)
            f.path(f"M285 {y+26.5}H339", HOT, 1.5)
        f.path("M339 119.5V273.5", HOT, 1.5)
        for d in ("M339 196H441", "M656 196H825", "M553 119V168"):
            f.path(d, HOT, 2, arrow=True)
        port(f, "MCP tools", 459, 66, 188)
        port(f, "Agent", 447, 170, 209, active=True)
        port(f, "Verified work", 830, 170, 280)
        f.path("M970 223V320H166V304", HOT, 1.7, arrow=True, dash="5 5")
        f.rect(385, 304, 434, 30, "#130e10")
        f.text(602, 326, "REVIEWED OUTCOMES FEED MEMORY", 19, HOT, mono=True, anchor="middle")
        f.path("M40 362H1160", WIRE)
        f.text(40, 408, "Sources give facts. Skills give methods. MCP connects the tools.", 25)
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
