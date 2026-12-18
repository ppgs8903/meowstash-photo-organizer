#!/usr/bin/env bash
# The exact "Verify output" block from .github/workflows/deploy.yml, run
# locally so a failing deploy is caught before pushing.
set -euo pipefail
cd "$(dirname "$0")/.."

for p in "" features pricing faq download guides compare privacy-on-device legal; do
  if [ -z "$p" ]; then
    test -f dist/index.html || { echo "missing dist/index.html"; exit 1; }
    test -f dist/zh-cn/index.html || { echo "missing dist/zh-cn/index.html"; exit 1; }
  else
    test -f "dist/$p/index.html" || { echo "missing dist/$p/index.html"; exit 1; }
    test -f "dist/zh-cn/$p/index.html" || { echo "missing dist/zh-cn/$p/index.html"; exit 1; }
  fi
done
test -f dist/robots.txt
test -f dist/sitemap.xml
test -f dist/llms.txt
test -f dist/llms-full.txt
# The Chinese knowledge base is published inside the Chinese site so a
# Chinese page never links out to the English root.
test -f dist/zh-cn/llms.txt
test -f dist/zh-cn/llms-full.txt
test -f dist/.nojekyll
test -f dist/site.webmanifest
test -f dist/assets/vendor/tailwind.css
test -f dist/assets/favicon/favicon.ico
test -f dist/assets/favicon/favicon.svg
test -f dist/assets/favicon/favicon-32.webp
test -f dist/assets/favicon/favicon-16.webp
test -f dist/assets/favicon/favicon-192.webp
test -f dist/assets/favicon/favicon-256.webp
test -f dist/assets/favicon/favicon-48.webp
test -f dist/assets/favicon/apple-touch-icon.webp
test -f dist/assets/fonts/fonts.css
test -f dist/assets/fonts/material-symbols-outlined-subset.woff2
! test -f dist/assets/fonts/material-symbols-material-symbols-outlined-100-700-fallback.woff2
! grep -rq "cdn.tailwindcss.com" dist/
! grep -rq "fonts.googleapis.com" dist/
! grep -rq "fonts.gstatic.com" dist/
! grep -rq "googleusercontent.com" dist/
for f in $(find dist -name '*.html' ! -name 'google*.html'); do
  grep -q 'application/ld+json' "$f" || { echo "no JSON-LD in $f"; exit 1; }
  test "$(grep -o '<h1' "$f" | wc -l | tr -d ' ')" = "1" || { echo "bad h1 count in $f"; exit 1; }
done
pages=$(python3 -c "import build; print(build.site_page_count())")
test "$(grep -c '<loc>' dist/sitemap.xml)" = "$pages" || { echo "wrong sitemap size"; exit 1; }
# every page must be reachable from the home page by internal links, and
# within three clicks -- an unreachable page is an orphan, and a deep one
# is effectively invisible to a crawler
python3 tools/check_crawl.py dist || exit 1;
# the shipped CSS/JS must be minified: every page loads the same assets,
# so an unminified file is flagged once per page
for f in dist/assets/js/analytics.js dist/assets/js/google-analytics.js dist/assets/fonts/fonts.css; do
  test -f "$f" || { echo "missing $f"; exit 1; }
  lines=$(grep -c '' "$f" || true)
  test "$lines" -le 2 || { echo "$f is not minified ($lines lines)"; exit 1; }
done
echo "dist/ is ready ($(find dist -type f | wc -l) files)"
