#!/usr/bin/env python3
"""Make the logo of each software package.

A logo is the package's drawing in white on a blue hexagon with rounded corners (the shape of the
lab's emblem), then the name of the package, and the lab's name, "MathEXLab", under it.

    python3 scripts/software_logos/make_logos.py                 # the files the Software page shows
    python3 scripts/software_logos/make_logos.py --repos OUT     # also a folder per code repository

Reads
    static/images/software/<id>.svg      the drawing (48 x 48 units), by hand: dark lines, one element
                                         in the lab blue and one in the lab orange
    static/fonts/libre-franklin.woff2    the site's font, for the package name
    scripts/software_logos/lab-logo.svg  the lab's logo as one path (made by trace_lab_logo.py);
                                         only its lettering, "MathEXLab", is used here
Writes
    static/images/software/<id>-logo.svg the logo, for white pages
    OUT/<repository>/logo.svg, logo-dark.svg   (with --repos): the same logo, and a copy for dark
                                         pages (light letters, a brighter blue), for the README of
                                         that repository

The letters are written as outlines, so the files look the same everywhere and need no font.
A logo is 48 units high; its width depends on the name. Needs fonttools, brotli and uharfbuzz:
    python3 -m pip install fonttools brotli uharfbuzz
"""
import argparse
import io
import math
import re
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent

# id of the icon file, name as written, repository under github.com/MathEXLab
PACKAGES = [
    ("pcnn-gcm", "PCNN-GCM", "PCNN-GCM"),
    ("daw", "DAW", "DAW"),
    ("pyspod", "PySPOD", "PySPOD"),
    ("tlr", "TLR", "TLR"),
    ("dyem", "DyEM", "DyEM"),
    ("atempo", "ATEMPO", "ATEMPO"),
    ("mmtt-bench", "MMTT-Bench", "MMTT-Bench"),
]

# The colours a drawing is made with, as they stand in the icon files.
INK, BLUE, ORANGE = "#14181d", "#1c02c3", "#f06c21"
# On the hexagon the same three become white, a light blue and a lighter orange.
ON_GROUND = {INK: "#ffffff", BLUE: "#aeb6ff", ORANGE: "#ff9d5c"}

# name of the package, the hexagon, the lab's name
LIGHT = {"name": INK, "ground": BLUE, "lab": BLUE}                 # on white
DARK = {"name": "#e6e8eb", "ground": "#2b1fd8", "lab": "#aab3ff"}   # on a dark page

HEIGHT = 48          # height of a logo, and of the hexagon (corner to corner)
CORNER = 5.5         # rounding of the hexagon's corners
ICON_SCALE = 0.61    # the drawing inside the hexagon, against its 48-unit box
ICON_WEIGHT = 1.2    # its lines, against the widths in the icon file
GAP = 12             # between the hexagon and the letters
NAME_SIZE = 25       # font size of the package name
NAME_WEIGHT = 700
NAME_TRACK = -0.008  # letter spacing of the name, in ems
NAME_BASE = 25.6     # baseline of the package name, from the top
LAB_CAP = 8.8        # height of the capitals of "MathEXLab"
LAB_BASE = 43.4      # its baseline


def num(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


class Lettering:
    """Outlines of a word in the site's font at one weight."""

    def __init__(self, weight):
        font = instancer.instantiateVariableFont(TTFont(ROOT / "static/fonts/libre-franklin.woff2"), {"wght": weight})
        font.flavor = None
        raw = io.BytesIO(); font.save(raw)
        self.font = TTFont(io.BytesIO(raw.getvalue()))
        self.glyphs = self.font.getGlyphSet()
        self.order = self.font.getGlyphOrder()
        self.upm = self.font["head"].unitsPerEm
        self.hb = hb.Font(hb.Face(raw.getvalue()))

    def outline(self, text, size, x, baseline, track=0.0):
        """SVG path data for `text`, starting at x, and the x where it ends."""
        buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
        hb.shape(self.hb, buf, {"kern": True, "liga": False})
        k = size / self.upm
        pen = SVGPathPen(self.glyphs, ntos=num)
        pos = 0
        for info, p in zip(buf.glyph_infos, buf.glyph_positions):
            t = TransformPen(pen, (k, 0, 0, -k, x + (pos + p.x_offset) * k, baseline - p.y_offset * k))
            self.glyphs[self.order[info.codepoint]].draw(t)
            pos += p.x_advance + track * self.upm
        return pen.getCommands(), x + (pos - track * self.upm) * k


def lab_lettering():
    """The outlines of "MathEXLab" in the lab's logo: (subpaths, left, top, right, bottom)."""
    d = re.search(r' d="([^"]+)"', (HERE / "lab-logo.svg").read_text()).group(1)
    out = []
    for sub in re.findall(r"M[^M]+", d):
        pts = [(float(a), float(b)) for a, b in re.findall(r"(-?[\d.]+),(-?[\d.]+)", sub)]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        if min(xs) > 560:                         # the emblem ends at about 540, the letters start at 577
            out.append((sub, min(xs), min(ys), max(xs), max(ys)))
    # capitals: the "M" is the first letter; its top and bottom give cap height and baseline
    m = min(out, key=lambda s: s[1])
    return out, m[1], m[2], max(s[3] for s in out), m[4]


def place(sub, k, dx, dy):
    """Scale and move one subpath of the lab's lettering."""
    def f(mo):
        return f"{num(float(mo.group(1)) * k + dx)},{num(float(mo.group(2)) * k + dy)}"
    return re.sub(r"(-?[\d.]+),(-?[\d.]+)", f, sub)


def hexagon(cx, cy, radius, corner, fill):
    """A hexagon standing on a corner, its corners rounded."""
    pts = [(cx + radius * math.sin(math.radians(a)), cy - radius * math.cos(math.radians(a))) for a in range(0, 360, 60)]
    d = ""
    for i, p in enumerate(pts):
        ends = []
        for q in (pts[i - 1], pts[(i + 1) % 6]):
            length = math.hypot(q[0] - p[0], q[1] - p[1])
            ends.append((p[0] + (q[0] - p[0]) * corner / length, p[1] + (q[1] - p[1]) * corner / length))
        d += ("M" if i == 0 else "L") + f"{num(ends[0][0])},{num(ends[0][1])}Q{num(p[0])},{num(p[1])} {num(ends[1][0])},{num(ends[1][1])}"
    return f'<path fill="{fill}" d="{d}Z"/>'


def drawing(icon_id, cx, cy):
    """The icon's drawing as one group, in the colours for the hexagon, centred on (cx, cy)."""
    text = (ROOT / f"static/images/software/{icon_id}.svg").read_text()
    root = dict(re.findall(r'([\w-]+)="([^"]*)"', re.search(r"<svg\b([^>]*)>", text).group(1)))
    inner = re.sub(r"\n\s*", "", text[text.index(">", text.index("<svg")) + 1: text.rindex("</svg>")].strip())
    keep = {a: root[a] for a in ("fill", "stroke", "stroke-width", "stroke-linecap", "stroke-linejoin") if a in root}
    f = ICON_WEIGHT / ICON_SCALE                  # the group is scaled down, so the widths are scaled up
    keep["stroke-width"] = num(float(keep["stroke-width"]) * f)
    inner = re.sub(r'stroke-width="([\d.]+)"', lambda m: f'stroke-width="{num(float(m.group(1)) * f)}"', inner)
    inner = re.sub(r'stroke-dasharray="([\d. ]+)"',
                   lambda m: 'stroke-dasharray="' + " ".join(num(float(v) * f) for v in m.group(1).split()) + '"', inner)
    g = ("<g " + " ".join(f'{a}="{v}"' for a, v in keep.items())
         + f' transform="translate({num(cx)} {num(cy)}) scale({num(ICON_SCALE)}) translate(-24 -24)">' + inner + "</g>")
    for a, b in ON_GROUND.items():
        g = g.replace(a, b)
    return g


def make_logo(icon_id, name, letters, lab, colours):
    radius = HEIGHT / 2
    hex_width = 2 * radius * math.sin(math.radians(60))
    x = hex_width + GAP
    name_d, name_end = letters.outline(name, NAME_SIZE, x, NAME_BASE, NAME_TRACK)
    subs, left, cap_top, right, base = lab
    k = LAB_CAP / (base - cap_top)
    lab_d = "".join(place(s[0], k, x - left * k, LAB_BASE - base * k) for s in subs)
    width = max(name_end, x + (right - left) * k) + 1
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {num(width)} {HEIGHT}" '
            f'width="{num(width * 2)}" height="{HEIGHT * 2}" role="img" '
            f'aria-label="{name}, a MathEXLab package">\n'
            f'  {hexagon(hex_width / 2, radius, radius, CORNER, colours["ground"])}\n'
            f'  {drawing(icon_id, hex_width / 2, radius)}\n'
            f'  <path fill="{colours["name"]}" d="{name_d}"/>\n'
            f'  <path fill="{colours["lab"]}" fill-rule="evenodd" d="{lab_d}"/>\n'
            f'</svg>\n')


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--repos", type=Path, help="also write a folder per code repository here")
    a = ap.parse_args()
    letters, lab = Lettering(NAME_WEIGHT), lab_lettering()
    for icon_id, name, repo in PACKAGES:
        logo = make_logo(icon_id, name, letters, lab, LIGHT)
        (ROOT / f"static/images/software/{icon_id}-logo.svg").write_text(logo)
        if a.repos:
            out = a.repos / repo; out.mkdir(parents=True, exist_ok=True)
            (out / "logo.svg").write_text(logo)
            (out / "logo-dark.svg").write_text(make_logo(icon_id, name, letters, lab, DARK))
        width = logo.split('viewBox="0 0 ')[1].split(" ")[0]
        print(f"{name:11s} {width:>7s} x {HEIGHT}   {len(logo)} bytes")


if __name__ == "__main__":
    main()
