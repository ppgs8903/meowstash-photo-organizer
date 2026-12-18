#!/usr/bin/env python3
"""Fetch the real App Store rating for MeowStash.

Google's "Software App" rich result requires `aggregateRating` (or a
`review`).  Those values have to come from real ratings - inventing them
would be fake structured data.  This script reads the live rating from the
public App Store lookup API and caches it for a day, so the build can add
`aggregateRating` the moment the first review lands - and stay silent
before that.

Usage:
    python3 tools/appstore_rating.py          # refresh the cache and print
    python3 tools/appstore_rating.py --print  # print the cache only
"""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.request

APP_ID = "6844024603"
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".appstore_rating.json")
TTL_SECONDS = 24 * 3600


def _fetch() -> dict | None:
    url = f"https://itunes.apple.com/lookup?id={APP_ID}&country=us"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "meowstash-site-build/1.0"})
        with urllib.request.urlopen(req, timeout=20) as fh:
            data = json.load(fh)
    except Exception as exc:  # offline build must not fail the site
        print(f"appstore_rating: lookup failed ({exc})", file=sys.stderr)
        return None
    results = data.get("results") or []
    if not results:
        return None
    r = results[0]
    count = int(r.get("userRatingCount") or 0)
    value = r.get("averageUserRating")
    if count <= 0 or not value:
        return None
    return {
        "ratingValue": round(float(value), 2),
        "ratingCount": count,
        "version": r.get("version"),
        "fetchedAt": int(time.time()),
    }


def load(refresh: bool = True) -> dict | None:
    """Return the cached rating, refreshing it when stale."""
    if not refresh:
        if os.path.exists(CACHE):
            try:
                with open(CACHE, encoding="utf-8") as fh:
                    return json.load(fh)
            except (OSError, ValueError):
                return None
        return None
    if os.path.exists(CACHE) and time.time() - os.path.getmtime(CACHE) < TTL_SECONDS:
        try:
            with open(CACHE, encoding="utf-8") as fh:
                return json.load(fh)
        except (OSError, ValueError):
            pass
    fresh = _fetch()
    if fresh is None:
        # No real rating yet: drop any stale cache so we never publish a
        # rating that no longer matches the store.
        if os.path.exists(CACHE):
            try:
                os.remove(CACHE)
            except OSError:
                pass
        return None
    try:
        with open(CACHE, "w", encoding="utf-8") as fh:
            json.dump(fresh, fh)
    except OSError:
        pass
    return fresh


def main() -> int:
    if "--print" in sys.argv:
        rating = load(refresh=False)
    else:
        rating = load(refresh=True)
    print(json.dumps(rating, ensure_ascii=False) if rating else "null")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
