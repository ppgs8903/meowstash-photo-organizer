#!/usr/bin/env python3
"""
Build the social-share card (og:image / twitter:image).

Why: the site's og:image was the 1024x1024 app icon at ~940 KB. Facebook
and X render a summary_large_image card at 1200x630; a square 940 KB PNG is
both the wrong crop and far too heavy to download on every share.

What this does: composes a 1200x630 card from the assets the site already
ships -- the app icon, a mascot, and a real app screenshot -- on the brand
background, with the real tagline as the headline. No new artwork, no
invented claims: the headline is the site's own tagline and the sub-line is
the site's own one-line description.

Usage:
    python3 tools/make_og_image.py
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "assets" / "img"
OUT = IMG / "og-card.jpg"

W, H = 1200, 630

# Brand palette, from the site's own CSS tokens.
BG_TOP = (11, 15, 23)        # #0B0F17 Midnight Cat Ink
BG_BOTTOM = (9, 22, 44)      # deep cobalt
COBALT = (22, 104, 196)     # #1668C4
SAPPHIRE = (0, 80, 157)     # #00509D
SKY = (76, 181, 255)        # #4CB5FF
GOLD = (245, 184, 46)       # #F5B82E
WHITE = (244, 246, 250)
MUTED = (168, 178, 194)

HEADLINE = "Your Photos, Organized."
HEADLINE_2 = "Your Time, Yours."
SUBLINE = "Sort iPhone photos into albums — 100% on-device."


def gradient(w: int, h: int) -> Image.Image:
    """Vertical gradient from midnight ink to deep cobalt."""
    base = Image.new("RGB", (1, h))
    draw = ImageDraw.Draw(base)
    for y in range(h):
        t = y / max(h - 1, 1)
        draw.point(
            (0, y),
            fill=(
                round(BG_TOP[0] + (BG_BOTTOM[0] - BG_TOP[0]) * t),
                round(BG_TOP[1] + (BG_BOTTOM[1] - BG_TOP[1]) * t),
                round(BG_TOP[2] + (BG_BOTTOM[2] - BG_TOP[2]) * t),
            ),
        )
    return base.resize((w, h), Image.BICUBIC)


FONTS = ROOT / "assets" / "fonts"


def _ttf(woff2_name: str) -> str:
    """PIL cannot read woff2; convert the repo's own font file to TTF.

    The conversion happens in memory each run so the script needs no
    checked-in intermediate and no network access.
    """
    from fontTools.ttLib import TTFont

    src = FONTS / woff2_name
    if not src.exists():
        sys.exit(f"missing font: {src}")
    font = TTFont(str(src))
    font.flavor = None
    out = Path(tempfile.gettempdir()) / (src.stem + ".ttf")
    font.save(str(out))
    return str(out)


def font(woff2_name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(_ttf(woff2_name), size)


def rounded_mask(img: Image.Image, radius: int) -> Image.Image:
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, img.size[0], img.size[1]), radius=radius, fill=255)
    out = img.convert("RGBA")
    out.putalpha(mask)
    return out


def main() -> int:
    head = font("text-red-hat-text-600-latin.woff2", 58)
    sub = font("text-instrument-sans-500-latin.woff2", 26)
    brand = font("text-instrument-sans-700-latin.woff2", 30)
    foot = font("text-instrument-sans-400-latin.woff2", 23)

    card = gradient(W, H).convert("RGBA")
    draw = ImageDraw.Draw(card)

    # Soft cobalt glow behind the icon, so the card is not a flat rectangle.
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    gdraw.ellipse((760, 120, 1300, 660), fill=COBALT + (70,))
    card = Image.alpha_composite(card, glow)
    draw = ImageDraw.Draw(card)

    # ---- app icon, rounded, on the right ----
    icon = Image.open(IMG / "app-icon-1024.png").convert("RGBA")
    icon = rounded_mask(icon.resize((282, 282), Image.LANCZOS), 62)
    icon_pos = (884, 186)
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(
        (icon_pos[0] + 6, icon_pos[1] + 14, icon_pos[0] + 288, icon_pos[1] + 296),
        radius=62, fill=(0, 0, 0, 130),
    )
    card = Image.alpha_composite(card, shadow)
    card.alpha_composite(icon, icon_pos)
    draw = ImageDraw.Draw(card)

    # ---- a real app screenshot, tilted, to the LEFT of the icon ----
    # It sits in the right-hand column only, so it never crosses the copy.
    shot = Image.open(IMG / "screen-sort.png").convert("RGBA")
    shot = rounded_mask(shot.resize((180, 388), Image.LANCZOS), 22)
    shot = shot.rotate(-8, expand=True, resample=Image.BICUBIC)
    shot_pos = (700, 150)
    card.alpha_composite(shot, shot_pos)

    # ---- wordmark ----
    draw.text((84, 88), "MeowStash", font=brand, fill=WHITE)
    draw.text((84 + draw.textlength("MeowStash", font=brand) + 16, 96),
              "Photo Organizer", font=font("text-instrument-sans-400-latin.woff2", 24), fill=MUTED)

    # ---- headline ----
    draw.text((84, 236), HEADLINE, font=head, fill=WHITE)
    draw.text((84, 306), HEADLINE_2, font=head, fill=SKY)

    # ---- sub-line ----
    draw.text((86, 402), SUBLINE, font=sub, fill=MUTED)

    # ---- gold rule + footer ----
    draw.rounded_rectangle((86, 458, 226, 464), radius=3, fill=GOLD)
    draw.text((86, 490), "No account  ·  No cloud  ·  No duplicate storage",
              font=foot, fill=(120, 132, 150))

    # Flatten and save as JPEG: a 1200x630 gradient compresses far better as
    # JPEG than as PNG, and every crawler that reads og:image accepts JPEG.
    out = card.convert("RGB")
    out.save(OUT, "JPEG", quality=88, optimize=True, progressive=True)

    size = OUT.stat().st_size
    print(f"wrote {OUT.relative_to(ROOT)} {out.size[0]}x{out.size[1]} ({size/1024:.0f} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
