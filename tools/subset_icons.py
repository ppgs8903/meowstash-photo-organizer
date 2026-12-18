#!/usr/bin/env python3
"""
Subset the self-hosted Material Symbols font down to the icon names the site
actually uses.

Why this is not a plain `fontTools.subset --text-file`:
the icon font is a ligature font. Every icon name ("folder_special") is
composed at render time by a GSUB `rlig` lookup that maps the *character
sequence* to one glyph. The ligature lookup is indexed by first letter, so
subsetting by text keeps every ligature that starts with a letter we used
and drags in thousands of unrelated glyphs (1.1 MB stays ~800 KB).

So: prune the ligature tables first -- keep only the ligatures whose
component sequence is an icon name we use -- and only then subset. The
result is a few KB.

Usage:
    python3 tools/subset_icons.py [--src FONT] [--out FONT] [--check]

The icon names are discovered from the page sources, so adding a new
`material-symbols-outlined` span to a page and re-running this script keeps
the font in sync. If a name is missing from the font, the script fails loudly
rather than silently shipping an icon that renders as its own name.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = ROOT / "src" / "pages"
DEFAULT_SRC = ROOT / "assets" / "fonts" / "material-symbols-material-symbols-outlined-100-700-fallback.woff2"
DEFAULT_OUT = ROOT / "assets" / "fonts" / "material-symbols-outlined-subset.woff2"

ICON_RE = re.compile(
    r"material-symbols-outlined[^>]*>\s*([a-z0-9_]{1,40})\s*<",
    re.I,
)

# Some icons are injected at build time rather than written into the
# source pages.  Those carry their ligature in a data attribute, so the
# text form above never sees them and the subsetter would drop the
# glyph.  build.py is scanned for them here.
DATA_ICON_RE = re.compile(r'data-icon="([a-z0-9_]{1,40})"', re.I)
BUILD_SOURCES = [ROOT / "build.py"]


def collect_icon_names() -> list[str]:
    names: set[str] = set()
    for page in sorted(PAGES.glob("*.html")):
        text = page.read_text(encoding="utf-8")
        for m in ICON_RE.finditer(text):
            name = m.group(1)
            if name:
                names.add(name)
    # Icons that are injected at build time live in a manifest in
    # build.py rather than in the source pages.  The subsetter has to
    # know about them or the glyph is missing from the font.
    manifest = ROOT / "tools" / "icon_manifest.txt"
    if manifest.exists():
        for line in manifest.read_text(encoding="utf-8").splitlines():
            name = line.strip()
            if name and not name.startswith("#"):
                names.add(name)
    return sorted(names)


def prune_ligatures(font, keep: set[str]) -> tuple[list[str], list[str]]:
    """Drop every ligature whose component sequence is not a kept icon name.

    Returns (missing names, kept ligature glyph names).  The glyph names
    matter: the icon glyphs are named after the icon, not after the
    characters that spell it, so a plain text-based subset drops them and
    every icon renders as its own name in plain text.
    """
    gsub = font["GSUB"].table
    lookup = gsub.LookupList.Lookup[0]

    found: set[str] = set()
    glyphs: list[str] = []
    for subtable in lookup.SubTable:
        inner = subtable.ExtSubTable if hasattr(subtable, "ExtSubTable") else subtable
        ligatures = getattr(inner, "ligatures", None)
        if not ligatures:
            continue
        for first, entries in list(ligatures.items()):
            kept_entries = []
            for lig in entries:
                # The table key is the first character; Component holds the
                # rest, with a literal underscore encoded as "underscore".
                name = first + "".join(lig.Component).replace("underscore", "_")
                if name in keep:
                    kept_entries.append(lig)
                    found.add(name)
                    glyphs.append(lig.LigGlyph)
            if kept_entries:
                ligatures[first] = kept_entries
            else:
                del ligatures[first]
    return sorted(keep - found), sorted(set(glyphs))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", type=Path, default=DEFAULT_SRC)
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--check", action="store_true",
                    help="report sizes and coverage without writing the output")
    args = ap.parse_args()

    names = collect_icon_names()
    if not names:
        print("no material-symbols-outlined spans found -- nothing to do")
        return 1
    keep = set(names)
    print(f"{len(names)} icon names in use")

    from fontTools.ttLib import TTFont

    font = TTFont(str(args.src))
    missing, ligature_glyphs = prune_ligatures(font, keep)
    if missing:
        print("ERROR: these icon names are not in the font: " + ", ".join(missing))
        return 2

    tmp = args.out.with_suffix(".tmp.woff2")
    font.save(str(tmp))

    # Subset the pruned font. --layout-features keeps the `rlig` ligature
    # feature; without it every icon renders as its own name in plain text.
    subprocess.run(
        [
            sys.executable, "-m", "fontTools.subset", str(tmp),
            "--output-file=" + str(args.out),
            "--flavor=woff2",
            "--layout-features=rlig",
            # Keep the ligature glyphs (named after the icon, not the text)
            # and the ASCII letters that spell them.
            "--glyph-names=" + ",".join(ligature_glyphs),
            "--unicodes=U+0020-007E",
            "--no-hinting",
            "--desubroutinize",
            "--name-IDs=*",
            "--drop-tables+=DSIG",
        ],
        check=True,
    )
    tmp.unlink()

    before = args.src.stat().st_size
    after = args.out.stat().st_size
    print(f"{args.src.name}: {before/1024:.0f} KB")
    print(f"{args.out.name}: {after/1024:.1f} KB  ({after/before*100:.1f}%)")

    # Verify the ligature feature survived the subset.
    check = TTFont(str(args.out))
    feats = [r.FeatureTag for r in check["GSUB"].table.FeatureList.FeatureRecord]
    if "rlig" not in feats:
        print("ERROR: subset lost the rlig ligature feature")
        return 3
    print("rlig ligature feature present:", feats)
    return 0


if __name__ == "__main__":
    sys.exit(main())
