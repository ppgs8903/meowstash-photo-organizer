"""Check which icon names exist in the source Material Symbols font.

Usage: python3 tools/check_icon_names.py touch_app pan_tool ...
Prints one line per candidate: NAME available / MISSING.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "fonts" / "material-symbols-material-symbols-outlined-100-700-fallback.woff2"


def font_icon_names(path: Path) -> set[str]:
    from fontTools.ttLib import TTFont

    font = TTFont(str(path))
    gsub = font["GSUB"].table
    lookup = gsub.LookupList.Lookup[0]
    names: set[str] = set()
    for subtable in lookup.SubTable:
        inner = subtable.ExtSubTable if hasattr(subtable, "ExtSubTable") else subtable
        ligatures = getattr(inner, "ligatures", None)
        if not ligatures:
            continue
        for first, entries in ligatures.items():
            for lig in entries:
                name = first + "".join(lig.Component).replace("underscore", "_")
                names.add(name)
    return names


def main() -> int:
    names = font_icon_names(SRC)
    missing = 0
    for candidate in sys.argv[1:]:
        ok = candidate in names
        if not ok:
            missing += 1
        print(f"{candidate:32s} {'available' if ok else 'MISSING'}")
    return 1 if missing else 0


if __name__ == "__main__":
    raise SystemExit(main())
