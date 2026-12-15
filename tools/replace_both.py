"""Replace a literal string in the English pages and the Chinese i18n JSON at
the same time, so both languages stay in sync.

Usage:
    python3 tools/replace_both.py <old> <new> <zh_old> <zh_new> [files...]

Only the English .html sources are edited here; run gen_zh.py afterwards to
regenerate the .zh.html pages from the updated i18n JSON.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = ROOT / "src" / "pages"
I18N = ROOT / "i18n" / "zh"


def main() -> int:
    old, new, zh_old, zh_new = sys.argv[1:5]
    files = sys.argv[5:]

    en_hits = 0
    for f in files:
        p = PAGES / f
        s = p.read_text(encoding="utf-8")
        n = s.count(old)
        if n:
            p.write_text(s.replace(old, new), encoding="utf-8")
            en_hits += n
            print(f"{f}: {n} x {old!r}")

    zh_hits = 0
    for f in files:
        jp = I18N / f.replace(".html", ".json")
        if not jp.exists():
            continue
        tr = json.loads(jp.read_text(encoding="utf-8"))
        n = sum(1 for t in tr if zh_old in t)
        if n:
            tr = [t.replace(zh_old, zh_new) for t in tr]
            jp.write_text(
                json.dumps(tr, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            zh_hits += n
            print(f"{jp.name}: {n} x {zh_old!r}")

    print(f"total: EN {en_hits}, ZH {zh_hits}")
    return 0 if en_hits and zh_hits else 1


if __name__ == "__main__":
    raise SystemExit(main())
