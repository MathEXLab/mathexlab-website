#!/usr/bin/env python3
"""Trace the lab's logo (emblem and lettering) from its picture file into one SVG path.

Run once; the result, lab-logo.svg, is kept beside the logo script. Needs Pillow, numpy, potracer.
"""
import sys
import numpy as np
import potrace
from PIL import Image

src = sys.argv[1]          # static/logo_colored.001.png of the lab site: blue on black, 1920 x 1080
out = sys.argv[2]
SCALE = 1                  # 1 keeps the file small (about 6 KB) and is exact enough at logo size

im = Image.open(src).convert("RGB")
blue = im.getchannel("B")
x0, y0, x1, y1 = 92 - 8, 243 - 8, 1802 + 9, 836 + 9
blue = blue.crop((x0, y0, x1, y1))
big = blue.resize((blue.width * SCALE, blue.height * SCALE), Image.BICUBIC)
level = int(np.asarray(blue).max()) // 2
mask = np.asarray(big) <= level          # the tracer takes False as the shape

# potracer 0.0.4 stops with a math error where the C program would only give up on joining two
# curves; make it give up there too.
_penalty = potrace.potrace.opti_penalty
def _safe_penalty(*a):
    try:
        return _penalty(*a)
    except ValueError:
        return 1
potrace.potrace.opti_penalty = _safe_penalty

path = potrace.Bitmap(mask).trace(turdsize=20, alphamax=1.0, opticurve=True, opttolerance=0.4)
d = []
f = lambda p: f"{p.x / SCALE:.1f},{p.y / SCALE:.1f}"
for curve in path:
    d.append("M" + f(curve.start_point))
    for seg in curve.segments:
        if seg.is_corner:
            d.append("L" + f(seg.c) + "L" + f(seg.end_point))
        else:
            d.append("C" + f(seg.c1) + " " + f(seg.c2) + " " + f(seg.end_point))
    d.append("Z")
w, h = blue.width, blue.height
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="MathEXLab">'
       f'<path fill="#1c02c3" fill-rule="evenodd" d="{"".join(d)}"/></svg>\n')
open(out, "w").write(svg)
print(out, f"{w} x {h}", len(svg), "bytes;", len(path), "outlines")
