#!/usr/bin/env python3
"""
Generate the Simplified Chinese pages from the English sources.

The English HTML in src/pages/*.html is the single structural source of
truth. This script walks each file, finds its visible text nodes in document
order, and substitutes the matching string from the translation table in
i18n/zh/*.json. Everything else -- markup, classes, ids, script blocks,
attributes -- is copied through untouched, so the two languages can never
drift structurally.

Run:  python gen_zh.py
"""

import json
import re
from pathlib import Path

ROOT = Path(__file__).parent
PAGES = ROOT / "src" / "pages"
I18N = ROOT / "i18n" / "zh"

FILES = ["home.html", "features.html", "pricing.html", "faq.html", "download.html",
         "guides.html", "compare.html", "privacy-on-device.html",
         "best-photo-organizer.html", "legal.html", "privacy-policy.html"]

# Text nodes that must never be translated: Material Symbols ligature names.
ICON_RE = re.compile(r"^[a-z_]+$")

TAG_RE = re.compile(
    r"<!--.*?-->"
    r"|<(/?)([a-zA-Z][\w:-]*)((?:\"[^\"]*\"|'[^']*'|[^>\"'])*)>",
    re.S,
)


def normalize(s: str) -> str:
    """Whitespace-normalized form used to match the source list."""
    return " ".join(s.split())


def _translatable(text: str) -> bool:
    norm = normalize(text)
    return bool(norm) and not ICON_RE.match(norm)


def main() -> None:
    for name in FILES:
        src = (PAGES / name).read_text(encoding="utf-8")
        translations = json.loads(
            (I18N / (name.replace(".html", ".json"))).read_text(encoding="utf-8"))

        b0 = src.find("<body")
        if b0 == -1:
            raise SystemExit(f"{name}: no <body> found")

        # Walk the markup once, collecting the text between tags and
        # splicing in the translation for each translatable chunk.
        # Everything before <body> (doctype, <head>, meta, title, JSON-LD)
        # is copied through verbatim.
        out = [src[:b0]]
        depth_skip = 0        # >0 while inside <script>/<style>
        pos = b0
        idx = 0
        for m in TAG_RE.finditer(src, b0):
            text = src[pos:m.start()]
            if depth_skip == 0 and _translatable(text):
                zh = translations[idx]
                idx += 1
                lead = text[:len(text) - len(text.lstrip())]
                trail = text[len(text.rstrip()):]
                text = lead + zh + trail
            out.append(text)
            out.append(m.group(0))
            pos = m.end()

            if m.group(1) is None and m.group(2) is None:
                continue    # a comment, not a tag

            closing, tag = m.group(1), m.group(2).lower()
            if tag in ("script", "style"):
                if not closing:
                    depth_skip += 1
                elif depth_skip:
                    depth_skip -= 1

        tail = src[pos:]
        if depth_skip == 0 and _translatable(tail):
            zh = translations[idx]
            idx += 1
            lead = tail[:len(tail) - len(tail.lstrip())]
            trail = tail[len(tail.rstrip()):]
            tail = lead + zh + trail
        out.append(tail)

        if idx != len(translations):
            raise SystemExit(
                f"{name}: consumed {idx} of {len(translations)} translations "
                f"-- refusing to guess")

        dst = PAGES / name.replace(".html", ".zh.html")
        dst.write_text("".join(out), encoding="utf-8")
        print(f"  {name:16} -> {dst.name:16} ({idx} strings)")


if __name__ == "__main__":
    main()
