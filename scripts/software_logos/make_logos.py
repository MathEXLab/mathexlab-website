#!/usr/bin/env python3
"""Make the logo of each software package: its icon, its name, and the lab's name under it.

    python3 scripts/software_logos/make_logos.py                 # the files the Software page shows
    python3 scripts/software_logos/make_logos.py --repos OUT     # also a folder per code repository

Reads
    static/images/software/<id>.svg      the icon (48 x 48 units), drawn by hand
    static/fonts/libre-franklin.woff2    the site's font, for the package name
    scripts/software_logos/lab-logo.svg  the lab's logo as one path (made by trace_lab_logo.py);
                                         only its lettering, "MathEXLab", is used here
Writes
    static/images/software/<id>-logo.svg the logo, dark lines, for white pages
    OUT/<repository>/logo.svg, logo-dark.svg   (with --repos): the same logo, and a copy with
                                         light lines for dark pages, for the README of that repository

The letters are written as outlines, so the files look the same everywhere and need no font.
A logo is 48 units high; its width depends on the name. Needs fonttools, brotli and uharfbuzz:
    python3 -m pip install fonttools brotli uharfbuzz
"""
import argparse
import io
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

INK, BLUE = "#14181d", "#1c02c3"                 # on white
INK_DARK, BLUE_DARK = "#e6e8eb", "#aab3ff"       # on a dark page

ICON = 48            # the icon's box, and the height of a logo
GAP = 13             # between the icon and the letters
NAME_SIZE = 24.6     # font size of the package name
NAME_WEIGHT = 650    # as the package names on the Software page
NAME_BASE = 25.4     # baseline of the package name, from the top
LAB_CAP = 9.0        # height of the capitals of "MathEXLab"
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

    def outline(self, text, size, x, baseline):
        """SVG path data for `text`, starting at x, and the x where it ends."""
        buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
        hb.shape(self.hb, buf, {"kern": True, "liga": False})
        k = size / self.upm
        pen = SVGPathPen(self.glyphs, ntos=num)
        pos = 0
        for info, p in zip(buf.glyph_infos, buf.glyph_positions):
            t = TransformPen(pen, (k, 0, 0, -k, x + (pos + p.x_offset) * k, baseline - p.y_offset * k))
            self.glyphs[self.order[info.codepoint]].draw(t)
            pos += p.x_advance
        return pen.getCommands(), x + pos * k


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


def icon_parts(icon_id):
    """Root attributes and inner drawing of an icon file."""
    text = (ROOT / f"static/images/software/{icon_id}.svg").read_text()
    root = re.search(r"<svg\b([^>]*)>", text).group(1)
    inner = text[text.index(">", text.index("<svg")) + 1: text.rindex("</svg>")].strip()
    keep = " ".join(f'{a}="{v}"' for a, v in re.findall(r'([\w-]+)="([^"]*)"', root)
                    if a in ("fill", "stroke", "stroke-width", "stroke-linecap", "stroke-linejoin"))
    return keep, re.sub(r"\n\s*", "", inner)


def make_logo(icon_id, name, letters, lab):
    keep, drawing = icon_parts(icon_id)
    x = ICON + GAP
    name_d, name_end = letters.outline(name, NAME_SIZE, x, NAME_BASE)
    subs, left, cap_top, right, base = lab
    k = LAB_CAP / (base - cap_top)
    lab_d = "".join(place(s[0], k, x - left * k, LAB_BASE - base * k) for s in subs)
    width = max(name_end, x + (right - left) * k)
    width += 1
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {num(width)} {ICON}" '
            f'width="{num(width * 2)}" height="{ICON * 2}" role="img" '
            f'aria-label="{name}, a MathEXLab package">\n'
            f'  <g {keep}>{drawing}</g>\n'
            f'  <path fill="{INK}" d="{name_d}"/>\n'
            f'  <path fill="{BLUE}" fill-rule="evenodd" d="{lab_d}"/>\n'
            f'</svg>\n')


def dark(svg):
    return svg.replace(INK, INK_DARK).replace(BLUE, BLUE_DARK)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--repos", type=Path, help="also write a folder per code repository here")
    a = ap.parse_args()
    letters, lab = Lettering(NAME_WEIGHT), lab_lettering()
    for icon_id, name, repo in PACKAGES:
        logo = make_logo(icon_id, name, letters, lab)
        (ROOT / f"static/images/software/{icon_id}-logo.svg").write_text(logo)
        if a.repos:
            out = a.repos / repo; out.mkdir(parents=True, exist_ok=True)
            (out / "logo.svg").write_text(logo); (out / "logo-dark.svg").write_text(dark(logo))
        width = logo.split('viewBox="0 0 ')[1].split(" ")[0]
        print(f"{name:11s} {width:>7s} x {ICON}   {len(logo)} bytes")


if __name__ == "__main__":
    main()
