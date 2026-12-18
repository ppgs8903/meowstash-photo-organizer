#!/usr/bin/env python3
"""Check that every built page is reachable from the home page.

Two failure modes, both invisible to a reader but visible to a crawler:

- an orphan: a page in the sitemap that no other page links to.  A
  crawler that starts at the home page never sees it.  The privacy
  policy is the one document that legally has to be reachable, so an
  orphan privacy policy is the worst version of this bug.
- a deep page: one that needs more than three clicks to reach.  It is
  in the sitemap, so it can be indexed, but it is effectively buried.

The check walks the built HTML, resolves every internal href the way a
browser would (relative to the page that contains it), and does a
breadth-first search from the home page.

Usage: python3 tools/check_crawl.py dist
"""
import collections
import glob
import os
import re
import sys
import urllib.parse

MAX_CLICKS = 3


def page_url(path: str, root: str) -> str:
    """The site-absolute path of a built page, e.g. /zh-cn/faq/."""
    rel = os.path.relpath(path, root)
    if rel == "index.html":
        return "/"
    return "/" + rel.replace("index.html", "")


def main() -> int:
    root = sys.argv[1] if len(sys.argv) > 1 else "dist"
    pages = sorted(glob.glob(os.path.join(root, "**", "index.html"), recursive=True))
    if not pages:
        print("no pages found in %s" % root, file=sys.stderr)
        return 1

    adjacency = collections.defaultdict(set)
    for path in pages:
        html = open(path, encoding="utf-8").read()
        base = page_url(path, root)
        for href in re.findall(r'href="([^"]+)"', html):
            if href.startswith(("http", "mailto:", "tel:", "data:")):
                continue
            target = urllib.parse.urljoin(base, href).split("#")[0]
            if target.startswith("/"):
                adjacency[base].add(target)

    depth = {"/": 0}
    queue = ["/"]
    while queue:
        current = queue.pop(0)
        for nxt in sorted(adjacency.get(current, ())):
            if nxt not in depth:
                depth[nxt] = depth[current] + 1
                queue.append(nxt)

    unreachable = [page_url(p, root) for p in pages if page_url(p, root) not in depth]
    too_deep = {u: d for u, d in depth.items() if d > MAX_CLICKS}

    failed = False
    if unreachable:
        failed = True
        print("orphaned pages (no inbound link from the home page):")
        for u in unreachable:
            print("   ", u)
    if too_deep:
        failed = True
        print("pages more than %d clicks from the home page:" % MAX_CLICKS)
        for u, d in sorted(too_deep.items(), key=lambda kv: -kv[1]):
            print("    %s (depth %d)" % (u, d))
    if failed:
        return 1

    print("crawl ok: %d pages, max depth %d" % (len(pages), max(depth.values())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
