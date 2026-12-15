"""Insert a new HTML block into an English page and its Chinese translation.

Usage:
    python3 tools/insert_i18n.py <page.html> <marker> <block-file> <zh-json-file>

The block is inserted directly after the first occurrence of <marker>. The
block's visible text nodes are the new translatable strings; the Chinese
strings are read from <zh-json-file> (a JSON array of strings, in the same
order the block presents them).

gen_zh.py consumes the translation table by POSITION, so inserting text into
the English page shifts every later index. This tool recomputes the new
indices with the same walking rules gen_zh.py uses, then rebuilds the
translation table with the new Chinese strings spliced in at the right
place -- so the two languages cannot drift.

Only the English .html source is edited here. Run gen_zh.py afterwards to
regenerate the .zh.html pages.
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


def entries(src: str):
    """Yield (index, text) for every translatable node, in document order.

    Works on a whole page (which has a <body>) and on a bare fragment
    (which does not) -- a fragment simply starts at offset 0.
    """
    b0 = src.find("<body")
    if b0 == -1:
        b0 = 0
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


def detect_indent(raw: str) -> int:
    """Recover the JSON file's existing indent so edits don't reflow it."""
    data = json.loads(raw)
    for indent in (1, 2, 4):
        if json.dumps(data, ensure_ascii=False, indent=indent) + "\n" == raw:
            return indent
    return 1


def main() -> int:
    page, marker, block_file, zh_file = sys.argv[1:5]
    src_path = PAGES / page
    src = src_path.read_text(encoding="utf-8")

    block = Path(block_file).read_text(encoding="utf-8")
    zh_new = json.loads(Path(zh_file).read_text(encoding="utf-8"))

    if src.count(marker) != 1:
        raise SystemExit(f"marker {marker!r} appears {src.count(marker)} times")

    at = src.index(marker) + len(marker)
    new_src = src[:at] + block + src[at:]

    # The new English strings, in the order the block presents them.
    new_en = [normalize(t) for _, t in entries(block) if translatable(t)]
    if len(new_en) != len(zh_new):
        raise SystemExit(
            f"block has {len(new_en)} translatable strings but {len(zh_new)} "
            f"Chinese strings were given")

    # Recompute the new indices of those strings in the edited page.
    indices = []
    seen = {}
    for idx, text in entries(new_src):
        norm = normalize(text)
        if norm in new_en and norm not in seen:
            seen[norm] = idx
    missing = [s for s in new_en if s not in seen]
    if missing:
        raise SystemExit(f"could not locate in page: {missing}")
    indices = [seen[s] for s in new_en]
    if indices != sorted(indices) or len(set(indices)) != len(indices):
        raise SystemExit(f"new strings are not in document order: {indices}")

    # Rebuild the translation table: the Chinese strings go in at the new
    # indices, and every later old string shifts up by len(zh_new).
    json_path = I18N / page.replace(".html", ".json")
    raw = json_path.read_text(encoding="utf-8")
    indent = detect_indent(raw)
    old = json.loads(raw)

    first = indices[0]
    new_table = old[:first] + list(zh_new) + old[first:]
    if len(new_table) != len(old) + len(zh_new):
        raise SystemExit("table length mismatch")

    src_path.write_text(new_src, encoding="utf-8")
    json_path.write_text(
        json.dumps(new_table, ensure_ascii=False, indent=indent) + "\n",
        encoding="utf-8")

    print(f"{page}: inserted {len(zh_new)} strings at index {first} "
          f"(-> {indices})")
    for i, (en, zh) in enumerate(zip(new_en, zh_new)):
        print(f"  [{indices[i]}] {en[:110]}")
        print(f"        {zh[:110]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
