#!/usr/bin/env python3
"""Check that every Markdown content page is linked from its home page.

A content page that only appears in the sitemap is, to a crawler, a
page that does not exist: the sitemap is a list, not a link, and a
crawler that starts at the home page follows links.  check_crawl.py
already proves every page is reachable within three clicks; this check
proves the stronger thing for content pages specifically, that the
home page of the right language points at them directly.

Run against the built site:  python3 tools/check_content_links.py dist
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def content_routes() -> list:
    """The routes of every content page, per language."""
    sys.path.insert(0, str(ROOT))
    import build  # noqa: E402
    routes = []
    for page in build._content_pages():
        routes.append((page["lang"], page["route"], page["path"]))
    return routes


def main() -> int:
    dist = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
    if not dist.exists():
        print(f"{dist} does not exist")
        return 1

    routes = content_routes()
    if not routes:
        print("content links ok: no content pages")
        return 0

    homes = {}
    for lang, home in (("en", "index.html"), ("zh-cn", "zh-cn/index.html")):
        path = dist / home
        if path.exists():
            homes[lang] = path.read_text(encoding="utf-8")

    problems = []
    for lang, route, src in routes:
        if lang not in homes:
            problems.append(f"no {lang} home page in {dist}")
            continue
        # The home page links with a relative path, and the same target can
        # be written more than one way (from /zh-cn/, both "guides/x/" and
        # "../zh-cn/guides/x/" reach the same file), so the links are
        # resolved against the page's own directory instead of being
        # compared as strings.
        home_dir = (dist / ("index.html" if lang == "en"
                            else "zh-cn/index.html")).parent
        hrefs = re.findall(r'href="([^"#?]+)"', homes[lang])
        # the route is an absolute site path; the target is the file it
        # maps to inside dist/
        target = (dist / route.lstrip("/")).resolve()
        reachable = False
        for href in hrefs:
            if not href or href.startswith(("http://", "https://", "#",
                                            "mailto:")):
                continue
            if (home_dir / href).resolve() == target:
                reachable = True
                break
        if not reachable:
            problems.append(
                f"{src.relative_to(ROOT)}: the {lang} home page does not "
                f"link to {route}")

    if problems:
        print(f"{len(problems)} content link problem(s):")
        for p in problems:
            print(f"  - {p}")
        return 1

    print(f"content links ok: {len(routes)} content pages linked from "
          f"their home page")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
