#!/usr/bin/env python3
"""
Check every internal link in dist/ resolves to a real file AND a real
fragment on the target page.

Run:  python check_links.py [dist_dir]
"""

import glob
import os
import re
import sys
from pathlib import Path

DIST = Path(sys.argv[1] if len(sys.argv) > 1 else "dist").resolve()

# id="..." per output file
ids_cache: dict = {}


def page_ids(path: Path) -> set:
    if path not in ids_cache:
        try:
            s = path.read_text(encoding="utf-8")
        except OSError:
            ids_cache[path] = set()
        else:
            ids_cache[path] = set(re.findall(r'id="([^"]+)"', s))
    return ids_cache[path]


def main() -> None:
    broken = []
    checked = 0
    for f in sorted(glob.glob(str(DIST / "**" / "*.html"), recursive=True)):
        here = Path(f)
        s = here.read_text(encoding="utf-8")
        for m in re.finditer(r'(?:href|src)="([^"]+)"', s):
            u = m.group(1)
            if u.startswith(("http", "#", "mailto:", "data:", "//")):
                continue
            checked += 1
            path, _, frag = u.partition("#")
            if path.startswith("/"):
                # root-absolute (used by the error pages so that a 404
                # served at any URL depth still links back into the site)
                target = (DIST / path.lstrip("/")).resolve()
            else:
                target = (here.parent / path).resolve() if path else here
            if target.is_dir():
                target = target / "index.html"
            if not target.exists():
                broken.append((str(here.relative_to(DIST)), u, "missing file"))
                continue
            if frag and frag not in page_ids(target):
                broken.append((str(here.relative_to(DIST)), u, f"missing #{frag}"))

    print(f"checked {checked} internal links")
    print(f"broken: {len(broken)}")
    for b in broken:
        print(f"  {b[0]:34} {b[1]:40} {b[2]}")
    sys.exit(1 if broken else 0)


if __name__ == "__main__":
    main()
