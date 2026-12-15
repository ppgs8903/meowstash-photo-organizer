"""Patch an English source text node and its Chinese i18n entry together.

Usage:
    python3 tools/patch_copy.py <file.html> <index> "<new English>" "<new 中文>"

The index is the position gen_zh.py consumes, so editing the English text
node and the Chinese translation at the same index keeps the two languages
structurally identical. Run gen_zh.py afterwards to regenerate the .zh.html
pages from the updated i18n JSON.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = ROOT / "src" / "pages"
I18N = ROOT / "i18n" / "zh"


def patch(name: str, index: int, new_en: str, new_zh: str) -> None:
    src_path = PAGES / name
    src = src_path.read_text(encoding="utf-8")

    # Locate the Nth translatable text node in the body and replace it.
    from map_i18n import TAG_RE, translatable

    b0 = src.find("<body")
    if b0 == -1:
        raise SystemExit(f"{name}: no <body> found")

    # Everything before <body> (doctype, <head>, meta, title, JSON-LD) is
    # copied through verbatim. Losing it silently drops the page's entire
    # <head>, which takes the title, description and canonical with it.
    out = [src[:b0]]
    depth_skip = 0
    pos = b0
    idx = 0
    for m in TAG_RE.finditer(src, b0):
        text = src[pos:m.start()]
        if depth_skip == 0 and translatable(text):
            if idx == index:
                lead = text[:len(text) - len(text.lstrip())]
                trail = text[len(text.rstrip()):]
                text = lead + new_en + trail
            idx += 1
        out.append(text)
        out.append(m.group(0))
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
        if idx == index:
            lead = tail[:len(tail) - len(tail.lstrip())]
            trail = tail[len(tail.rstrip()):]
            tail = lead + new_en + trail
    out.append(tail)

    src_path.write_text("".join(out), encoding="utf-8")

    json_path = I18N / name.replace(".html", ".json")
    raw = json_path.read_text(encoding="utf-8")
    tr = json.loads(raw)
    tr[index] = new_zh
    # Preserve the file's existing indent so a one-string edit does not
    # reflow the whole table into an unrelated diff.
    indent = 1
    for candidate in (1, 2, 4):
        if json.dumps(tr, ensure_ascii=False, indent=candidate) + "\n" == raw:
            indent = candidate
            break
    json_path.write_text(
        json.dumps(tr, ensure_ascii=False, indent=indent) + "\n", encoding="utf-8")
    print(f"patched {name}[{index}]")
    print(f"  EN: {new_en}")
    print(f"  ZH: {new_zh}")


if __name__ == "__main__":
    patch(sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4])
