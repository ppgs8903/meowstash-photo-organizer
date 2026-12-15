"""Map English source text nodes in a page to their i18n translation index.

Mirrors gen_zh.py's walking rules exactly so an index here is the index
gen_zh.py consumes. Used to edit English copy and the matching Chinese
string together, so the two languages cannot drift.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = ROOT / "src" / "pages"
I18N = ROOT / "i18n" / "zh"

ICON_RE = re.compile(r"^[a-z_]+$")

TAG_RE = re.compile(
    r"<!--.*?-->"
    r"|<(/?)([a-zA-Z][\w:-]*)((?:\"[^\"]*\"|'[^']*'|[^>\"'])*)>",
    re.S,
)


def normalize(s: str) -> str:
    return " ".join(s.split())


def translatable(text: str) -> bool:
    norm = normalize(text)
    return bool(norm) and not ICON_RE.match(norm)


def entries(name: str):
    """Yield (index, english_text) for every translatable node, in order."""
    src = (PAGES / name).read_text(encoding="utf-8")
    b0 = src.find("<body")
    depth_skip = 0
    pos = b0
    idx = 0
    for m in TAG_RE.finditer(src, b0):
        text = src[pos:m.start()]
        if depth_skip == 0 and translatable(text):
            yield idx, text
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
    if depth_skip == 0 and translatable(tail):
        yield idx, tail
        idx += 1


def main():
    name = sys.argv[1]
    needle = sys.argv[2] if len(sys.argv) > 2 else ""
    tr = json.loads((I18N / name.replace(".html", ".json")).read_text(encoding="utf-8"))
    for i, text in entries(name):
        if needle and needle.lower() not in text.lower():
            continue
        print(f"[{i}] EN: {text.strip()[:200]}")
        print(f"      ZH: {tr[i][:200]}")
        print()


if __name__ == "__main__":
    main()
