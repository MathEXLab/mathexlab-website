#!/usr/bin/env python3
"""Make smaller WebP copies of one picture, keeping its colour profile.

The site makes smaller copies of its pictures by itself when it is built (layouts/partials/webp.html).
That step drops a picture's colour profile. Most pictures have none, and nothing is lost. A picture
exported from Keynote, or taken with a recent phone, can carry the "Display P3" profile, and without
it its colours look duller. For such a picture, make the copies with this script instead: the site
uses copies it finds beside a picture and makes none of its own.

Usage:
    python3 scripts/webp_copies.py static/main.001/main_colored_bw.001.png 960 1440 1920
    python3 scripts/webp_copies.py --photo static/images/people/group_1.jpg 640 960 1280 1920

Each width gives a file beside the picture, named <picture name>-<width>.webp. Widths above the
picture's own are left out, since a copy is never enlarged. Give the same widths as the page asks
for (the `widths` where the template calls picture.html). Run it again when the picture changes.

Without --photo every pixel is kept (for drawings, logos, lines on a flat ground). With --photo the
copies are compressed as photographs (quality 80, or --quality N).

Needs Pillow:  python3 -m pip install Pillow
"""
import argparse
import sys
from pathlib import Path

from PIL import Image, ImageOps


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("picture", type=Path)
    ap.add_argument("widths", type=int, nargs="+")
    ap.add_argument("--photo", action="store_true", help="compress as a photograph")
    ap.add_argument("--quality", type=int, default=80, help="with --photo: 1 to 100 (80)")
    a = ap.parse_args()

    im = Image.open(a.picture)
    profile = im.info.get("icc_profile")
    im = ImageOps.exif_transpose(im)                      # turn it the way the camera marked it
    if im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGBA" if "A" in im.getbands() or "transparency" in im.info else "RGB")
    print(f"{a.picture}: {im.width} x {im.height}, colour profile: {'kept' if profile else 'none'}")

    for w in sorted(set(a.widths)):
        if w > im.width:
            print(f"  {w}: left out, wider than the picture")
            continue
        copy = im if w == im.width else im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        out = a.picture.with_name(f"{a.picture.stem}-{w}.webp")
        options = dict(quality=a.quality, method=6) if a.photo else dict(lossless=True, quality=100, method=6)
        if profile:
            options["icc_profile"] = profile
        copy.save(out, "WEBP", **options)
        print(f"  {out}  {out.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    sys.exit(main())
