#!/usr/bin/env python3
"""
Map each heading in an English page to its index in the translation table.

Uses the same walker as gen_zh.py so the indices are guaranteed to match
what gen_zh.py will consume.

Run:  python heading_index.py <page> [...]
"""

import json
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

HEADING_RE = re.compile(r"^<h([1-3])\b", re.I)


def walk(src: str):
    """Yield (index, text, heading_level) for each visible text node."""
    b0 = src.find("<body")
    depth_skip = 0
    pos = b0
    idx = 0
    # remember the most recent heading tag we opened
    heading_stack = []

    for m in TAG_RE.finditer(src, b0):
        text = src[pos:m.start()]
        if depth_skip == 0 and text.strip() and not ICON_RE.match(" ".join(text.split())):
            yield (idx, " ".join(text.split()),
                   heading_stack[-1] if heading_stack else None)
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

        if re.fullmatch(r"h[1-3]", tag):
            if not closing:
                heading_stack.append(int(tag[1]))
            elif heading_stack:
                heading_stack.pop()

    tail = src[pos:]
    if depth_skip == 0 and tail.strip():
        yield (idx, " ".join(tail.split()),
               heading_stack[-1] if heading_stack else None)


def main() -> None:
    for page in sys.argv[1:]:
        src = (PAGES / f"{page}.html").read_text(encoding="utf-8")
        print(f"===== {page}")
        for idx, text, level in walk(src):
            if level:
                print(f"  h{level}  idx={idx:3}  {text[:88]}")


if __name__ == "__main__":
    main()
