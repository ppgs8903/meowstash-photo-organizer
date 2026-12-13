#!/usr/bin/env python3
"""Generate the favicon set from the app icon.

The app icon (assets/img/app-icon-1024.png) is the single source of truth for
the brand mark. Browsers ask for a lot of different favicon shapes, so this
writes one file per size the site actually references:

  favicon.svg              modern browsers, scaled by the browser
  favicon.ico              legacy fallback, multi-size
  favicon-16/32/48.webp    the sizes browsers still request explicitly
  favicon-192/256.webp     PWA / Android home screen
  apple-touch-icon.webp    iOS home screen, 180x180

The icon artwork is photographic, so the PNG favicons were the heaviest
bytes on the site (a 116 KB favicon.ico and a 75 KB favicon-256.png for
icons the browser renders at 16-32 px).  They are written as WebP, which
every current browser accepts for favicons, and the SVG embeds a WebP
instead of a PNG.  The files keep a .webp EXTENSION as well: serving WebP
bytes under a .png name makes the host send `Content-Type: image/png`,
and Safari and iOS refuse to decode that even though Chrome sniffs it.

Run:  python3 tools/make_favicon.py
"""

import base64
import io
from pathlib import Path

from PIL import Image

RESAMPLE = Image.Resampling.LANCZOS

ROOT = Path(__file__).parent.parent
SRC = ROOT / "assets" / "img" / "app-icon-1024.png"
OUT = ROOT / "assets" / "favicon"

PNG_SIZES = (16, 32, 48, 192, 256)
ICO_SIZES = (16, 32, 48, 64, 128, 256)
APPLE_TOUCH = 180
SVG_EMBED = 128


def main() -> None:
    if not SRC.exists():
        raise SystemExit(f"{SRC} missing")
    OUT.mkdir(parents=True, exist_ok=True)
    src = Image.open(SRC).convert("RGB")

    for size in PNG_SIZES:
        src.resize((size, size), RESAMPLE).save(
            OUT / f"favicon-{size}.webp", format="WEBP", quality=90, method=6)

    # The ICO has to stay a real ICO; a 64px artwork is all any browser
    # actually renders from it, so the multi-size payload stays small.
    src.resize((64, 64), RESAMPLE).save(
        OUT / "favicon.ico", format="ICO",
        sizes=[(s, s) for s in ICO_SIZES])

    # iOS rounds the home screen icon itself, but a square source avoids the
    # black corners iOS draws around a transparent PNG.
    src.resize((APPLE_TOUCH, APPLE_TOUCH), RESAMPLE).save(
        OUT / "apple-touch-icon.webp", format="WEBP", quality=90, method=6)

    # The SVG embeds a downscaled image: an SVG that references the
    # full-size PNG instead would be ~1 MB, which is absurd for a favicon.
    buf = io.BytesIO()
    src.resize((SVG_EMBED, SVG_EMBED), RESAMPLE).save(
        buf, format="WEBP", quality=90, method=6)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    radius = round(SVG_EMBED * 0.2265)  # iOS squircle corner ratio
    (OUT / "favicon.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" '
        'xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'viewBox="0 0 {SVG_EMBED} {SVG_EMBED}" '
        f'width="{SVG_EMBED}" height="{SVG_EMBED}">\n'
        f'  <defs><clipPath id="c"><rect width="{SVG_EMBED}" '
        f'height="{SVG_EMBED}" rx="{radius}" ry="{radius}"/></clipPath></defs>\n'
        f'  <image clip-path="url(#c)" xlink:href="data:image/webp;base64,{b64}" '
        f'width="{SVG_EMBED}" height="{SVG_EMBED}"/>\n'
        '</svg>\n', encoding="utf-8")

    # drop the old PNG-named WebP files from an earlier run
    for stale in ("apple-touch-icon.png", "favicon-16.png", "favicon-32.png",
                  "favicon-48.png", "favicon-192.png", "favicon-256.png"):
        (OUT / stale).unlink(missing_ok=True)

    for p in sorted(OUT.iterdir()):
        print(f"  {p.name:26} {p.stat().st_size:>8}")


if __name__ == "__main__":
    main()
