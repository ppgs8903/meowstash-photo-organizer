#!/usr/bin/env python3
"""
Extract the visible text nodes of a page into the tab-separated list format
used for translation.

Run:  python extract_text.py <page> [<page> ...]
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent
PAGES = ROOT / "src" / "pages"

TAG_RE = re.compile(
    r"<!--.*?-->"
    r"|<(/?)([a-zA-Z][\w:-]*)((?:\"[^\"]*\"|'[^']*'|[^>\"'])*)>",
    re.S,
)
ICON_RE = re.compile(r"^[a-z_]+$")


def text_nodes(src: str):
    b0 = src.find("<body")
    depth_skip = 0
    pos = b0
    idx = 0
    for m in TAG_RE.finditer(src, b0):
        text = src[pos:m.start()]
        if depth_skip == 0 and text.strip() and not ICON_RE.match(" ".join(text.split())):
            yield idx, " ".join(text.split())
            idx += 1
        pos = m.end()
        if m.group(1) is None and m.group(2) is None:
            continue
        closing, tag = m.group(1), m.group(2).lower()
        if tag in ("script", "style"):
            if not closing:
                depth_skip += 1
            elif depth_skip:
                depth_skip -= 1
    tail = src[pos:]
    if depth_skip == 0 and tail.strip():
        yield idx, " ".join(tail.split())


def main() -> None:
    for page in sys.argv[1:]:
        src = (PAGES / f"{page}.html").read_text(encoding="utf-8")
        rows = list(text_nodes(src))
        out = ROOT / "tmp" / "lists" / f"list_{page}.html.txt"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text("".join(f"{i}\t{t}\n" for i, t in rows), encoding="utf-8")
        print(f"  {page}: {len(rows)} strings -> {out}")


if __name__ == "__main__":
    main()
