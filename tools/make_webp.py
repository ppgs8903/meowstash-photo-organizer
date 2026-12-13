#!/usr/bin/env python3
"""
Generate WebP siblings for the site's raster images.

Why: the largest assets on the site are PNGs of photographic content --
`screen-sort.png` alone is ~835 KB and it is the LCP candidate on the home
and features pages. WebP at the same visual quality is typically 5-10x
smaller, and every browser that can run the site understands WebP.

The PNGs stay in the repo as the source of truth; the .webp files are
generated build artifacts that `build.py` copies into dist/. The page markup
points at the .webp and keeps the .png as a `<picture>` fallback, so a
browser without WebP support still gets an image.

Usage:
    python3 tools/make_webp.py            # write assets/img/*.webp
    python3 tools/make_webp.py --stats    # just report the savings
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "assets" / "img"

# Images that are already tiny, or that benefit from lossless PNG semantics
# (flat-color line art with alpha), are left alone.
SKIP = {"qr-appstore.png"}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stats", action="store_true", help="report only, write nothing")
    ap.add_argument("--quality", type=int, default=82)
    args = ap.parse_args()

    total_png = 0
    total_webp = 0
    wrote = 0

    for png in sorted(IMG.glob("*.png")):
        if png.name in SKIP:
            continue
        src = png.stat().st_size
        with Image.open(png) as im:
            has_alpha = im.mode in ("RGBA", "LA") or "transparency" in im.info
            out = png.with_suffix(".webp")
            if not args.stats:
                # lossless for flat-color art with alpha; lossy for photos
                if has_alpha:
                    im.save(out, "WEBP", lossless=True, method=6)
                else:
                    im.save(out, "WEBP", quality=args.quality, method=6)
        if out.exists():
            dst = out.stat().st_size
            total_png += src
            total_webp += dst
            wrote += 1
            print(f"{png.name:26} {src/1024:6.0f} KB -> {out.name:26} {dst/1024:5.0f} KB "
                  f"({dst/src*100:.0f}%)")

    if total_png:
        print(f"\ntotal {total_png/1024:.0f} KB -> {total_webp/1024:.0f} KB "
              f"({total_webp/total_png*100:.0f}%) across {wrote} images")
    return 0


if __name__ == "__main__":
    sys.exit(main())
