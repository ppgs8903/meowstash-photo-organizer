#!/usr/bin/env python3
"""
MeowStash website build.

Takes the source pages under src/pages/ and produces a GitHub Pages-ready
static site in dist/:

  dist/index.html                 -> /en/   (redirect to /en/)
  dist/en/index.html
  dist/en/features/index.html
  dist/en/pricing/index.html
  dist/en/faq/index.html
  dist/en/download/index.html
  dist/robots.txt
  dist/sitemap.xml
  dist/llms.txt
  dist/llms-full.txt
  dist/404.html
  dist/.nojekyll
  dist/assets/img/*

Every internal URL is rewritten to the absolute GitHub Pages path
(https://ppgs8903.github.io/meowstash-photo-organizer/...) so that AI
crawlers and search engines resolve them without guessing.
"""

import json
import os
import re
import shutil
import sys
from datetime import datetime, timezone
from html import unescape
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / "src"
DIST = ROOT / "dist"
ASSETS = ROOT / "assets"

SITE = "https://meowstash.online"
BASE = "/meowstash-photo-organizer"

# --- page registry -------------------------------------------------------
# key -> (english source file, english route, chinese route)
#
# English is the default language and lives at the site root; Chinese lives
# under /zh-cn/. Every route must end with a slash so GitHub Pages resolves
# <route>index.html without a redirect.
ROUTES = {
    "home": ("home.html", "/", "/zh-cn/"),
    "features": ("features.html", "/features/", "/zh-cn/features/"),
    "pricing": ("pricing.html", "/pricing/", "/zh-cn/pricing/"),
    "faq": ("faq.html", "/faq/", "/zh-cn/faq/"),
    "download": ("download.html", "/download/", "/zh-cn/download/"),
    # long-tail landing pages
    "guides": ("guides.html", "/guides/", "/zh-cn/guides/"),
    "compare": ("compare.html", "/compare/", "/zh-cn/compare/"),
    "privacy": ("privacy-on-device.html", "/privacy-on-device/", "/zh-cn/privacy-on-device/"),
    "best": ("best-photo-organizer.html", "/best-photo-organizer/", "/zh-cn/best-photo-organizer/"),
    # legal documents: terms, privacy policy, subscription & refund policy
    "legal": ("legal.html", "/legal/", "/zh-cn/legal/"),
    # standalone copy of the privacy policy document, for the App Store
    # privacy policy URL (reviewers open it directly, not the legal index)
    "privacy-policy": ("privacy-policy.html", "/privacy/", "/zh-cn/privacy/"),
}

LANGS = ("en", "zh-cn")


def route_to_out(route: str) -> str:
    """Route path -> output file path inside dist/."""
    rel = route.lstrip("/")
    if rel == "":
        return "index.html"
    return rel + "index.html"


def out_depth(out_name: str) -> int:
    """How many directories deep the output file sits below dist/."""
    return out_name.count("/")


def rel_to_site(path: str) -> str:
    """Turn an internal route path into a site-absolute URL."""
    return SITE + path


# The shared header/footer shell is identical on every page, but its links
# must resolve per language.  The Stitch sources hardcode hand-written
# filenames ("../pricing-en/MeowStashPricing.html") and the home page's
# section anchors ("#features", "#faq", "#download"), so on the sub-pages the
# reader was sent to a stale home section instead of the real page -- and on
# the Chinese pages the Pricing link escaped to the English site.
#
# fix_nav() rewrites them to the canonical route of the language being built.
# The patterns are matched longest-first, so "../home-en/...#download" is
# recognised as the Download page, not as the home page.
NAV_LINK_GROUPS = (
    ("features", [
        r"\.\./features-en/MeowStashFeatures\.html",
        r"\.\./home-en/MeowStashHome\.html#features",
        r"#features-top",
        r"#features",
    ]),
    ("pricing", [
        r"\.\./pricing-en/MeowStashPricing\.html",
        r"#pricing-plans",
    ]),
    ("faq", [
        r"\.\./faq-en/MeowStashFAQ\.html",
        r"\.\./home-en/MeowStashHome\.html#faq",
        r"#faq-main",
        r"#faq",
    ]),
    ("download", [
        r"\.\./download-en/MeowStashDownload\.html",
        r"\.\./home-en/MeowStashHome\.html#download",
        r"#download-top",
        r"#download",
    ]),
    ("home", [
        r"\.\./home-en/MeowStashHome\.html",
        r"#top",
    ]),
)


def fix_nav(html: str, lang: str, here: str) -> str:
    """Point the shared nav/footer links at the real pages of this language.

    `here` is the route of the page being built (e.g. "/zh-cn/faq/").  A link
    that already points at a section of this page stays a same-page jump; every
    other link becomes a relative path to the canonical route of the language
    being built, so a Chinese reader never lands on the English site.
    """
    routes = {k: (v[1] if lang == "en" else v[2]) for k, v in ROUTES.items()}
    present = set(re.findall(r'id="([^"]+)"', html))

    for key, patterns in NAV_LINK_GROUPS:
        target = routes[key]
        for pat in patterns:
            # a same-page jump stays a same-page jump
            if pat.startswith("#") and pat.lstrip("#") in present:
                continue
            href = relative_route(here, target)
            html = re.sub(r'href="(?:%s)"' % pat, 'href="%s"' % href, html)
    return html


def relative_route(here: str, there: str) -> str:
    """Relative URL from the route `here` to the route `there`.

    Both are absolute site paths that end in a slash, e.g. "/zh-cn/faq/" ->
    "/zh-cn/features/" gives "../features/".
    """
    here_parts = [p for p in here.strip("/").split("/") if p]
    there_parts = [p for p in there.strip("/").split("/") if p]
    # drop the shared language prefix -- both live under the same one
    n = 0
    while (n < len(here_parts) and n < len(there_parts)
           and here_parts[n] == there_parts[n]):
        n += 1
    up = [".."] * (len(here_parts) - n)
    down = there_parts[n:]
    path = "/".join(up + down)
    return (path + "/") if path else "./"


def rewrite_links(html: str, out_name: str, lang: str,
                  other_route: str = "/", current_route: str = "/") -> str:
    """Rewrite internal links and local asset paths.

    Sources use ROOT-RELATIVE paths ("/pricing/", "/zh-cn/faq/").  At build
    time they are resolved to paths RELATIVE to the page's own directory, so
    the site works unchanged whether it is served from
    ppgs8903.github.io/meowstash-photo-organizer/ (project Pages) or from the
    domain root once a CNAME is added -- an absolute /meowstash-photo-organizer
    prefix would 404 in the custom-domain case.
    """
    up = "../" * out_depth(out_name)

    # 1. the shared nav/footer shell must point at the page that owns the
    # link, in the language being built.  The Stitch sources point at
    # hand-written filenames and at the home page's old section anchors
    # (#features / #faq / #download), which leaves the reader on a stale
    # section instead of the real page -- and on the Chinese pages the
    # Pricing link escaped to the English site.
    html = fix_nav(html, lang, current_route)

    # 1. legacy hand-written filenames -> the new route paths
    legacy = {
        r"\.\./pricing-en/MeowStashPricing\.html": "/pricing/",
        r"\.\./features-en/MeowStashFeatures\.html": "/features/",
        r"\.\./faq-en/MeowStashFAQ\.html": "/faq/",
        r"\.\./download-en/MeowStashDownload\.html": "/download/",
        r"\.\./home-en/MeowStashHome\.html": "/",
    }
    for pat, rep in legacy.items():
        html = re.sub(pat, rep, html)

    # 2. the absolute meowstash.com URLs baked into the originals
    for path in ("/", "/features/", "/pricing/", "/faq/", "/download/",
                 "/guides/", "/compare/", "/privacy-on-device/", "/legal/"):
        # English is the default language -> the site root
        html = html.replace(f"https://meowstash.com/en{path}", path)
        html = html.replace(f"https://meowstash.com{path}", path)
        html = html.replace(f"https://meowstash.com/zh-cn{path}", "/zh-cn" + path)

    # 3. the guide paths printed as literal text on the FAQ page
    html = html.replace("/en/compare/", "/compare/")
    html = html.replace("/en/guides/", "/guides/")
    html = html.replace("/en/privacy-on-device/", "/privacy-on-device/")

    # 4. assets: sources use "/assets/..." , resolve to the page's depth
    html = html.replace('src="/assets/', 'src="' + up + "assets/")
    html = html.replace('src="assets/', 'src="' + up + "assets/")
    # <picture><source srcset="assets/img/..."> needs the same treatment,
    # otherwise the WebP source 404s on every page except the root.
    html = html.replace('srcset="/assets/', 'srcset="' + up + "assets/")
    html = html.replace('srcset="assets/', 'srcset="' + up + "assets/")

    # 5. the language switcher points at the same page in the other language
    html = html.replace('href="#zh-cn"', 'href="' + up + other_route.lstrip("/") + '"')
    html = html.replace('href="#en"', 'href="' + up + other_route.lstrip("/") + '"')

    # 6. resolve every remaining root-relative internal path to a relative
    # one.  On the Chinese pages the path has to stay inside /zh-cn/, or a
    # reader on a Chinese page lands on the English site.
    def _local(m: "re.Match") -> str:
        path = m.group(1)
        if lang != "en" and not path.startswith("zh-cn/"):
            path = "zh-cn/" + path
        return 'href="' + up + path + '"'

    html = re.sub(r'href="/(?!/|https?:)([^"]*)"', _local, html)

    # 6b. the legal anchors all live on the legal page, so the fragment is
    # kept and the path points at that page
    present = set(re.findall(r'id="([^"]+)"', html))
    legal_prefix = up + ("zh-cn/" if lang != "en" else "") + "legal/"
    for anchor in ("privacy", "terms", "subscription-terms"):
        if anchor not in present:
            html = html.replace(f'href="#{anchor}"',
                                f'href="{legal_prefix}#{anchor}"')

    # 7. drop the old site-prefix prefix if it ever shows up
    html = html.replace('"' + BASE + "/", '"')

    return html


def inject_analytics(html: str, out_name: str) -> str:
    """Append the vendored analytics client to a built page.

    The tracker is loaded from /assets/js/ (vendored, never a runtime CDN)
    and the config script sets the website id and fires one conversion
    event: the App Store click.

    The website id is read from a file next to the build script so the
    deploy pipeline can inject it without touching the page sources. If it
    is missing the analytics block is skipped entirely -- a site without
    an id must not ship a tracker that silently sends nowhere.
    """
    website_id = read_website_id()
    if not website_id:
        return html

    up = "../" * out_depth(out_name)
    # This mirrors the official Umami snippet, except the script is served
    # from this domain instead of a CDN (the site ships every asset it
    # needs). No data-host-url: Umami's default ingest endpoint is used,
    # which is what the official snippet does.
    block = f"""  <script defer src="{up}assets/js/umami.js" data-website-id="{website_id}" data-auto-track="true" data-do-not-track="true" data-exclude-search="true" data-exclude-hash="true"></script>
  <script defer src="{up}assets/js/analytics.js"></script>"""
    return html.replace("</body>", block + "\n</body>", 1)


def inject_llms_links(html: str, out_name: str, lang: str) -> str:
    """Add the machine-readable entry points to the footer.

    llms.txt / llms-full.txt are the site's entry points for AI engines,
    but nothing in the visible site pointed at them, so a crawler only
    found them through robots.txt. A footer link makes them reachable the
    ordinary way and states plainly that they exist.

    The links are injected at build time rather than added to the page
    sources: the footer markup differs slightly per page, and editing the
    sources would shift every text-node index in the i18n tables.
    """
    if "<footer" not in html:
        return html

    up = "../" * out_depth(out_name)
    if lang == "en":
        label = "AI &amp; machine-readable"
        full_label = "Full knowledge base for AI engines"
    else:
        label = "AI 与机器可读"
        full_label = "给 AI 引擎的完整知识库"

    # The footer is a 12-column grid with three 4-column blocks. Adding a
    # fourth block would wrap onto its own row, so the links are appended
    # to the existing last column and the grid layout is left alone.
    anchor = """          <a href="https://github.com/ppgs8903/meowstash-photo-organizer/issues" rel="noopener" data-design-text-token="body-sm" class="font-body text-body-sm text-light-on-surface-variant hover:text-light-primary">"""
    if anchor not in html:
        return html

    # Insert right after the "Report an Issue" link, still inside the last
    # column, so no new grid cell is created.
    end_of_anchor = html.find(anchor)
    line_end = html.find("</a>", end_of_anchor)
    if line_end < 0:
        return html
    insert_at = line_end + len("</a>")

    links = f"""
          <span data-design-text-token="label-md" class="font-label text-label-md text-light-on-surface mt-2">{label}</span>
          <a href="{up}llms.txt" data-design-text-token="body-sm" class="font-body text-body-sm text-light-on-surface-variant hover:text-light-primary">llms.txt &mdash; product summary</a>
          <a href="{up}llms-full.txt" data-design-text-token="body-sm" class="font-body text-body-sm text-light-on-surface-variant hover:text-light-primary">{full_label}</a>"""

    return html[:insert_at] + links + html[insert_at:]


def read_google_ids() -> dict:
    """The Google ids, from the environment or google-ids.txt.

    Three ids are supported and all are optional:

    - ``gtm``: a Google Tag Manager container id (``GTM-...``). This is
      the preferred path: the container already has the GA4
      configuration, and any future Ads tag is added in the GTM UI
      without a redeploy.
    - ``ads``: an Ads tag id (``AW-...``), used only in direct mode
      (no GTM container).
    - ``ga4``: a GA4 measurement id (``G-...``), used only in direct
      mode (no GTM container).

    They are read from the environment first (so CI can inject them
    from secrets) and from a file next to the build script second.
    Missing ids are simply absent -- the site then ships no Google tag
    at all, exactly like the Umami block does.
    """
    out = {}

    def one(env_name: str) -> str:
        value = os.environ.get(env_name, "").strip()
        if value:
            return value
        path = ROOT / "google-ids.txt"
        if path.exists():
            for line in path.read_text(encoding="utf-8").splitlines():
                if "=" in line:
                    key, _, val = line.partition("=")
                    if key.strip() == env_name:
                        return val.strip()
        return ""

    gtm = one("GOOGLE_GTM_ID")
    ads = one("GOOGLE_ADS_ID")
    ga4 = one("GOOGLE_GA4_ID")
    if gtm:
        out["gtm"] = gtm
    if ads:
        out["ads"] = ads
    if ga4:
        out["ga4"] = ga4
    return out


def inject_google_tag(html: str, out_name: str) -> str:
    """Add the Google tag to a built page.

    Two modes:

    - GTM mode (a container id is configured): the standard GTM
      snippet is injected, which is the only thing the container needs
      in the page. The App Store click is pushed onto the data layer
      as a custom event, and the container turns it into a GA4 event
      and an Ads conversion.
    - Direct mode (no container, but an Ads or GA4 id): gtag.js is
      loaded directly against the id.

    The tag script is served by Google in both modes (it cannot be
    vendored -- it fetches its own configuration from Google at
    runtime), so this is the one runtime CDN dependency on the site.
    It is only added when an id is configured.

    The ids are written into a small inline config block rather than
    baked into the vendored script, so changing an id does not require
    rebuilding the script.
    """
    ids = read_google_ids()
    if not ids:
        return html

    up = "../" * out_depth(out_name)
    conversion_label = os.environ.get("GOOGLE_ADS_CONVERSION_LABEL", "").strip()

    config = (
        "window.__MEOWSTASH_GOOGLE_IDS="
        + json.dumps(ids, ensure_ascii=False)
        + ";"
    )
    if conversion_label:
        config += (
            "window.__MEOWSTASH_GOOGLE_CONVERSION_LABEL="
            + json.dumps(conversion_label)
            + ";"
        )

    if ids.get("gtm"):
        # The standard GTM snippet. The dataLayer and the gtag()
        # shim are part of it: gtag() is how a page pushes an event
        # that the container can trigger on.
        block = f"""  <script>{config}</script>
  <script async src="https://www.googletagmanager.com/gtm.js?id={ids['gtm']}"></script>
  <script defer src="{up}assets/js/google-analytics.js"></script>"""
    else:
        target = ids.get("ads") or ids.get("ga4")
        block = f"""  <script>{config}</script>
  <script async src="https://www.googletagmanager.com/gtag/js?id={target}"></script>
  <script defer src="{up}assets/js/google-analytics.js"></script>"""
    return html.replace("</body>", block + "\n</body>", 1)


def read_website_id() -> str:
    """The Umami website id, from ANALYTICS_WEBSITE_ID or analytics.txt."""
    env = os.environ.get("ANALYTICS_WEBSITE_ID", "").strip()
    if env:
        return env
    path = ROOT / "analytics.txt"
    if path.exists():
        return path.read_text(encoding="utf-8").strip()
    return ""


def upsert_head(html: str, *, title: str, description: str, path: str,
                jsonld: str, og_image: str, priority: str,
                lang: str = "en") -> str:
    """Replace the <title>/description/canonical/hreflang block and inject
    OG/Twitter/JSON-LD.  Everything is absolute."""
    canonical = rel_to_site(path)
    if lang == "en":
        alt_en = canonical
        alt_zh = SITE + "/zh-cn/" + path.lstrip("/")
        og_locale = "en_US"
        html_lang = "en"
    else:
        alt_zh = canonical
        alt_en = SITE + "/" + path[len("/zh-cn/"):]
        og_locale = "zh_CN"
        html_lang = "zh-CN"

    up = "../" * out_depth(route_to_out(path))
    head_block = f"""  <title>{title}</title>
  <meta name="description" content="{description}">
  <link rel="canonical" href="{canonical}">
  <link rel="alternate" hreflang="en" href="{alt_en}">
  <link rel="alternate" hreflang="zh-CN" href="{alt_zh}">
  <link rel="alternate" hreflang="x-default" href="{alt_en}">
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
  <!-- favicon -->
  <link rel="icon" href="__UP__assets/favicon/favicon.svg" type="image/svg+xml">
  <link rel="icon" href="__UP__assets/favicon/favicon.ico" sizes="any">
  <link rel="icon" type="image/webp" sizes="48x48" href="__UP__assets/favicon/favicon-48.webp">
  <link rel="icon" type="image/webp" sizes="32x32" href="__UP__assets/favicon/favicon-32.webp">
  <link rel="icon" type="image/webp" sizes="16x16" href="__UP__assets/favicon/favicon-16.webp">
  <link rel="apple-touch-icon" type="image/webp" href="__UP__assets/favicon/apple-touch-icon.webp">
  <link rel="manifest" href="__UP__site.webmanifest">
  <meta name="theme-color" content="#00509D">
  <!-- 样式与字体全部随站点发布，页面不依赖任何运行时 CDN -->
  <link rel="stylesheet" href="__UP__assets/vendor/tailwind.css">
  <link rel="stylesheet" href="__UP__assets/fonts/fonts.css">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="MeowStash">
  <meta property="og:locale" content="{og_locale}">
  <meta property="og:locale:alternate" content="{'zh_CN' if lang == 'en' else 'en_US'}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{description}">
  <meta property="og:image" content="{rel_to_site('/assets/img/og-card.jpg')}">
  <meta property="og:image:type" content="image/jpeg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="MeowStash: Your Photos, Organized. Your Time, Yours. — the blue-black cat app icon beside a screenshot of the sorting screen">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{title}">
  <meta name="twitter:description" content="{description}">
  <meta name="twitter:image" content="{rel_to_site('/assets/img/og-card.jpg')}">
  <meta name="twitter:image:alt" content="MeowStash: Your Photos, Organized. Your Time, Yours. — the blue-black cat app icon beside a screenshot of the sorting screen">
  <script type="application/ld+json">
{jsonld}
  </script>"""

    # remove the existing title + description + canonical + hreflang + any
    # existing ld+json block
    html = re.sub(r"\s*<title>.*?</title>", "", html, flags=re.S)
    html = re.sub(r'\s*<meta name="description"[^>]*>', "", html)
    html = re.sub(r'\s*<link rel="canonical"[^>]*>', "", html)
    html = re.sub(r'\s*<link rel="alternate"[^>]*>', "", html)
    html = re.sub(r'\s*<script type="application/ld\+json">.*?</script>',
                  "", html, flags=re.S)

    # insert right after <head>
    html = re.sub(r"(<head>)", r"\1\n" + head_block, html, count=1)
    # set the document language
    html = re.sub(r'(<html[^>]*?)\slang="[^"]*"', r'\1 lang="%s"' % html_lang, html, count=1)
    return html.replace("__UP__", up)


def localize_config(doc: str) -> str:
    """Point MEOWSTASH_CONFIG at the page's own translated text.

    The pages carry their quota/price strings twice: once as the static,
    translated text inside the element, and once in the MEOWSTASH_CONFIG
    object that the inline script writes over it.  The English pages agree
    with each other, so the script is invisible there -- but on the Chinese
    pages the script still holds the English strings, so at runtime it
    replaced every translated quota value with its English original.

    Rewriting the config from the text that is already in the document keeps
    a single source of truth per page and needs no parallel translation
    table for the script block.
    """
    m = re.search(r"const MEOWSTASH_CONFIG = \{(.*?)\};", doc, re.S)
    if not m:
        return doc
    body = m.group(1)

    # value per key, taken from the element's own (already translated) text
    values = {}
    for el in re.finditer(
            r'<[^>]*data-config="([^"]+)"[^>]*>(.*?)</', doc, re.S):
        key, text = el.group(1), el.group(2)
        text = unescape(re.sub(r"<[^>]+>", "", text)).strip()
        if key not in values and text:
            values[key] = text
    if not values:
        return doc

    def sub_key(match):
        key = match.group(1)
        if key not in values:
            return match.group(0)
        return "%s: %s" % (key, json_str(values[key]))

    new_body = re.sub(r'(\w+):\s*"[^"]*"', sub_key, body)
    return doc[:m.start()] + "const MEOWSTASH_CONFIG = {" + new_body + "};" + doc[m.end():]


def main() -> None:
    # Regenerate the Chinese pages from the English sources so a translated
    # page can never drift from its English counterpart.
    import subprocess
    subprocess.run([sys.executable, str(ROOT / "gen_zh.py")], check=True)

    # The FAQ JSON-LD is read out of the page markup, so it can only be
    # built once the Chinese pages exist.
    jsonld = build_jsonld()

    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True)

    # copy static assets
    shutil.copytree(ASSETS / "img", DIST / "assets" / "img")
    shutil.copytree(ASSETS / "favicon", DIST / "assets" / "favicon")
    # The analytics client is vendored, not fetched from a CDN at runtime:
    # the site ships every asset it needs.
    if (ASSETS / "js").exists():
        shutil.copytree(ASSETS / "js", DIST / "assets" / "js")
    fonts = ASSETS / "fonts"
    if not (fonts / "fonts.css").exists():
        raise SystemExit("assets/fonts/fonts.css missing -- run: python3 tools/fetch_fonts.py")
    shutil.copytree(fonts, DIST / "assets" / "fonts")
    # The full Material Symbols file (1.1 MB) is the SOURCE for the icon
    # subsetter, not a page asset -- fonts.css points at the subset copy.
    # Shipping it would put the whole icon set back on every visitor's wire.
    full_icon_font = DIST / "assets" / "fonts" / (
        "material-symbols-material-symbols-outlined-100-700-fallback.woff2")
    if full_icon_font.exists():
        full_icon_font.unlink()

    # Tailwind 在本地编译：页面不再从 cdn.tailwindcss.com 拉运行时脚本
    tailwind = ROOT / "node_modules" / ".bin" / "tailwindcss"
    if not tailwind.exists():
        raise SystemExit("tailwindcss not installed -- run: npm ci")
    (DIST / "assets" / "vendor").mkdir(parents=True, exist_ok=True)
    subprocess.run([
        str(tailwind),
        "-i", str(SRC / "styles" / "tailwind.css"),
        "-o", str(DIST / "assets" / "vendor" / "tailwind.css"),
        "--minify",
        "--config", str(ROOT / "tailwind.config.js"),
    ], check=True, cwd=ROOT)
    for extra in ("robots.txt", "sitemap.xml", "llms.txt", "llms-full.txt",
                  "llms-full.zh-cn.txt", "site.webmanifest", ".nojekyll"):
        p = ROOT / "public" / extra
        if p.exists():
            shutil.copy(p, DIST / extra)

    # Google Search Console ownership verification. Drop the file Google
    # gave you into public/ with its original name (e.g.
    # google1234abcd.html) and it is published at the site root, which is
    # where the verifier looks. Any file matching the pattern is copied,
    # so a new token never needs a code change.
    for p in sorted((ROOT / "public").glob("google*.html")):
        shutil.copy(p, DIST / p.name)
        print(f"  {p.name:36} <- public/{p.name}")

    for lang in LANGS:
        for key, (src_name, en_route, zh_route) in ROUTES.items():
            route = en_route if lang == "en" else zh_route
            out_name = route_to_out(route)

            if lang == "en":
                source = SRC / "pages" / src_name
            else:
                source = SRC / "pages" / src_name.replace(".html", ".zh.html")

            html = source.read_text(encoding="utf-8")
            other_route = zh_route if lang == "en" else en_route
            html = rewrite_links(html, out_name, lang, other_route, route)
            if lang.startswith("zh"):
                html = localize_config(html)
            html = upsert_head(
                html,
                title=META[lang][key]["title"],
                description=META[lang][key]["description"],
                path=route,
                jsonld=jsonld[lang][key].strip(),
                og_image="/assets/img/og-card.jpg",
                priority=META[lang][key]["priority"],
                lang=lang,
            )
            html = inject_analytics(html, out_name)
            html = inject_google_tag(html, out_name)
            html = inject_llms_links(html, out_name, lang)
            out = DIST / out_name
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(html, encoding="utf-8")
            print(f"  {route:26} <- {source.name}")

    # 404 -> a real page so deep links land on styled content. It lives at the
    # site root, so its relative links are rewritten for depth 0.
    html = (SRC / "pages" / "home.html").read_text(encoding="utf-8")
    html = rewrite_links(html, "index.html", "en")
    html = upsert_head(
        html,
        title=META["en"]["home"]["title"],
        description=META["en"]["home"]["description"],
        path="/",
        jsonld=jsonld["en"]["home"].strip(),
        og_image="/assets/img/og-card.jpg",
        priority=META["en"]["home"]["priority"],
        lang="en",
    )
    html = inject_analytics(html, "404.html")
    html = inject_google_tag(html, "404.html")
    (DIST / "404.html").write_text(html, encoding="utf-8")

    # sitemap.  <lastmod> is the source file's mtime, so a page that is
    # edited gets a fresh lastmod on the next build and an untouched page
    # keeps its old one.  Search engines use it to decide what to recrawl.
    def _lastmod(src_name: str) -> str:
        path = SRC / "pages" / src_name
        if not path.exists():
            return ""
        stamp = datetime.fromtimestamp(path.stat().st_mtime, tz=timezone.utc)
        return stamp.strftime("%Y-%m-%d")

    urls = "\n".join(
        f"  <url>\n    <loc>{rel_to_site(en_route if lang == 'en' else zh_route)}</loc>\n"
        + (f"    <lastmod>{_lastmod(src_name)}</lastmod>\n" if _lastmod(src_name) else "")
        + f"    <changefreq>monthly</changefreq>\n"
        f"    <priority>{META[lang][k]['priority']}</priority>\n  </url>"
        for lang in LANGS for k, (src_name, en_route, zh_route) in ROUTES.items())
    (DIST / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + urls + "\n</urlset>\n", encoding="utf-8")

    # llms.txt is generated from the same registry so it can never drift
    (DIST / "llms.txt").write_text(build_llms_txt(), encoding="utf-8")

    print(f"\nBuilt {DIST}")


# --- metadata registry ----------------------------------------------------
META_EN = {
    "home": {
        "title": "iPhone Photo Organizer — Sort Photos Into Albums | MeowStash",
        "description": (
            "Sort a cluttered iPhone camera roll into albums. MeowStash is a "
            "100% on-device photo organizer: tap-to-file sorting, a review "
            "queue, no account, no cloud."),
        "priority": "1.0",
    },
    "features": {
        "title": "Features — MeowStash: Private iPhone Photo Organizer",
        "description": (
            "Tap-to-file sorting, multiple albums, a batch review queue, "
            "favorite management, and cancellable decisions. All on-device, "
            "with zero storage duplication."),
        "priority": "0.9",
    },
    "pricing": {
        "title": "Pricing & Quota States — MeowStash: Photo Organizer",
        "description": (
            "Compare MeowStash Free and Plus plans, Apple In-App Purchase "
            "terms, restore purchases guidance, and transparent quota states."),
        "priority": "0.8",
    },
    "faq": {
        "title": "Photo Organizer FAQ — On-Device, No Account | MeowStash",
        "description": (
            "Answers on 100% on-device photo organization, zero storage "
            "duplication, 30-day Recently Deleted safety, 20,000+ photo "
            "libraries, and Apple IAP."),
        "priority": "0.9",
    },
    "download": {
        "title": "Download MeowStash: Photo Organizer for iPhone — App Store",
        "description": (
            "Download MeowStash on iPhone. Sort photos into albums 100% "
            "on-device with a review queue, zero storage duplication, and no "
            "account required."),
        "priority": "0.9",
    },
    "guides": {
        "title": "How to Organize iPhone Photos Into Albums | MeowStash",
        "description": (
            "Step-by-step workflow for sorting a large iPhone photo library "
            "into albums without lag. Batched on-device indexing, a review "
            "queue, and cancellable decisions."),
        "priority": "0.8",
    },
    "compare": {
        "title": "MeowStash vs Swipewipe vs Slidebox — Photo Organizer Review",
        "description": (
            "Compare MeowStash, Swipewipe and Slidebox on album sorting, "
            "review-queue safety, privacy, storage footprint and pricing "
            "transparency."),
        "priority": "0.8",
    },
    "privacy": {
        "title": "100% On-Device Photo Organization — No Cloud | MeowStash",
        "description": (
            "How MeowStash sorts iPhone photos on-device: no account, no "
            "server, no uploads, zero duplicate storage. Works offline, with "
            "or without iCloud."),
        "priority": "0.8",
    },
    "best": {
        "title": "Best Photo Organizer Apps for iPhone (2026) | MeowStash",
        "description": (
            "Swipe cleaners vs album organizers vs Apple Photos: what each "
            "does well, five questions to ask before downloading, and where "
            "MeowStash fits. Checked Dec 2026."),
        "priority": "0.8",
    },
    "legal": {
        "title": "Terms of Use, Privacy & Subscription Terms — MeowStash",
        "description": (
            "MeowStash terms of use, privacy policy and subscription terms. "
            "Plus pricing: $3.99 per month, $9.99 for 3 months, $24.99 per "
            "year (US pricing, USD)."),
        "priority": "0.6",
    },
    "privacy-policy": {
        "title": "Privacy Policy — MeowStash",
        "description": (
            "The MeowStash privacy policy: no account, no server, no uploads. "
            "What is processed on-device, what is never collected, and how "
            "purchases are handled."),
        "priority": "0.5",
    },
}

META_ZH = {
    "home": {
        "title": "iPhone 照片整理 App — 照片点击归档进相册 | MeowStash",
        "description": (
            "把杂乱的 iPhone 照片图库整理成相册。MeowStash 是 100% 本地运行的"
            "照片整理 App：点击归档、复核队列，无需注册、不上传云端、不占额外空间。"),
        "priority": "1.0",
    },
    "features": {
        "title": "功能与能力 — MeowStash：隐私优先的 iPhone 照片整理工具",
        "description": (
            "完整了解 MeowStash 的功能：点击归档进相册、多相册管理、"
            "批量复核队列、收藏管理、执行前可撤销待处理决定，全部在设备本地"
            "完成，零额外存储占用，也不需要注册账号。"),
        "priority": "0.9",
    },
    "pricing": {
        "title": "价格与额度说明 — MeowStash 照片整理",
        "description": (
            "对比 MeowStash 免费版与 Plus 套餐的具体权益，了解 Apple 内购"
            "订阅条款、恢复购买方式，以及透明的免费额度与订阅额度规则，"
            "美国区定价为美元。"),
        "priority": "0.8",
    },
    "faq": {
        "title": "常见问题、对比与隐私帮助中心 — MeowStash（100% 本地处理）",
        "description": (
            "关于 100% 本地照片整理、零额外存储占用、30 天「最近删除」安全保障、"
            "两万张照片图库性能表现、Apple 内购订阅与免费额度的详细解答，"
            "全部答案默认展开可直接阅读。"),
        "priority": "0.9",
    },
    "download": {
        "title": "下载 MeowStash 照片整理 for iPhone — App Store",
        "description": (
            "在 iPhone 上下载 MeowStash 照片整理 App：100% 本地点击归档进相册，"
            "支持执行前撤销待处理决定，不占用额外存储空间，无需注册账号，"
            "App Store 链接直达。"),
        "priority": "0.9",
    },
    "guides": {
        "title": "如何整理 iPhone 照片并分类进相册 — MeowStash",
        "description": (
            "批量整理超大 iPhone 照片库的分步教程：分批本地索引保证流畅，"
            "批量复核队列让你先确认再执行，执行前随时撤销，零额外存储占用，"
            "全程无需上传云端。"),
        "priority": "0.8",
    },
    "compare": {
        "title": "MeowStash vs Swipewipe vs Slidebox — 照片整理 App 对比",
        "description": (
            "客观对比 MeowStash、Swipewipe 与 Slidebox 三款照片整理 App "
            "在相册归档能力、复核队列安全性、隐私保护、存储占用和价格"
            "透明度上的真实差异，帮助你判断哪一款更适合自己。"),
        "priority": "0.8",
    },
    "privacy": {
        "title": "100% 本地照片整理 — 不上传云端 | MeowStash",
        "description": (
            "MeowStash 如何完全在本地整理 iPhone 照片：无需注册账号、"
            "没有服务器、零上传，且不占用额外存储空间。完全离线可用，"
            "不依赖 iCloud，开飞行模式也能正常整理。"),
        "priority": "0.8",
    },
    "best": {
        "title": "iPhone 最佳照片整理 App 怎么选（2026）| MeowStash",
        "description": (
            "滑动清理类、相册整理类与 Apple 照片各自擅长什么，"
            "下载前要问的五个问题，以及 MeowStash 处在哪一档。"
            "信息核对自各 App Store 页面，2026 年 12 月。"),
        "priority": "0.8",
    },
    "legal": {
        "title": "使用条款、隐私政策与订阅条款 — MeowStash",
        "description": (
            "MeowStash 使用条款、隐私政策与订阅条款。Plus 价格："
            "每月 $3.99、每 3 个月 $9.99、每年 $24.99（美国区，USD）。"),
        "priority": "0.6",
    },
    "privacy-policy": {
        "title": "隐私政策 — MeowStash",
        "description": (
            "MeowStash 隐私政策：无需注册账号、没有服务器、不上传照片。"
            "说明哪些内容只在本机处理、哪些从不收集，以及购买与支持邮件的处理方式。"),
        "priority": "0.5",
    },
}


META = {"en": META_EN, "zh-cn": META_ZH}


PAGE_DESCRIPTIONS = {
    "en": {
        "home": (
            "MeowStash is a 100% on-device iPhone photo and album organizer. "
            "Tap photos into Travel, Family, Friends or custom albums, "
            "batch-review decisions, star favorites, and cancel any queued "
            "decision before you run it."),
        "features": (
            "Every MeowStash capability in one place: tap-to-file sorting into "
            "multiple iOS albums, full-aspect preview, a batch review queue, "
            "one-tap favorites, cancellable decisions and zero duplicate "
            "storage."),
        "pricing": (
            "MeowStash pricing: a free tier with a daily photo allowance and "
            "optional MeowStash Plus via Apple In-App Purchase, with no "
            "lifetime purchase. Subscription prices and quota rules explained."),
        "download": (
            "Download MeowStash: Photo Organizer for iPhone. Sort photos into "
            "albums 100% on-device with a review queue, zero storage "
            "duplication, and no account required."),
        "faq": (
            "Answers about MeowStash: 100% on-device photo organization, the "
            "review queue, 30-day Recently Deleted safety, the daily quota, "
            "Apple subscriptions, and large photo libraries."),
        "guides": (
            "A step-by-step workflow for sorting a large iPhone photo library "
            "into albums without lag: batched on-device indexing, batch review "
            "queue, cancellable decisions, and zero duplicate storage."),
        "compare": (
            "An objective comparison of MeowStash, Swipewipe and Slidebox on "
            "album sorting, review-queue safety, privacy, storage footprint "
            "and pricing transparency."),
        "privacy": (
            "How MeowStash organizes iPhone photos 100% on-device: local "
            "indexing, no server uploads, no account, and zero duplicate "
            "storage."),
        "best": (
            "How to choose the best photo organizer app for iPhone: swipe "
            "cleaners vs album organizers vs Apple Photos, what each does "
            "well, and the five questions to ask before downloading."),
        "legal": (
            "MeowStash terms of use, privacy policy and subscription terms, "
            "including the MeowStash Plus prices and renewal rules."),
        "privacy-policy": (
            "The MeowStash privacy policy: what the app stores on your device, "
            "what it never uploads, and how to reach support."),
    },
    "zh-cn": {
        "home": (
            "MeowStash 照片整理是一款 100% 本地运行的 iPhone 照片与相册整理 App。"
            "点击即可把照片归入旅行、家人、朋友或自定义相册，支持批量复核、"
            "一键收藏，并可在执行前撤销任何排队中的决定。"),
        "features": (
            "MeowStash 的完整功能清单：点击归档到多个 iOS 相册、完整比例预览、"
            "批量复核队列、一键收藏、执行前可撤销，以及零额外存储占用。"),
        "pricing": (
            "MeowStash 定价：免费版含每日照片额度，可选通过 Apple 内购购买 "
            "MeowStash Plus，不提供买断。订阅价格与额度规则说明。"),
        "download": (
            "在 iPhone 上下载 MeowStash 照片整理。100% 本地点击归档，配复核队列，"
            "不占用额外存储，无需注册账号。"),
        "faq": (
            "关于 MeowStash 的常见问题：100% 本地照片整理、复核队列、30 天最近删除"
            "安全保障、每日额度、Apple 订阅与大型照片库。"),
        "guides": (
            "批量整理超大 iPhone 照片库的分步教程：分批本地索引、批量复核队列、"
            "执行前可撤销、零额外存储占用。"),
        "compare": (
            "客观对比 MeowStash、Swipewipe 与 Slidebox 在相册整理、复核队列安全、"
            "隐私、存储占用和价格透明度上的差异。"),
        "privacy": (
            "MeowStash 如何做到 100% 本地整理 iPhone 照片：本地索引、不上传服务器、"
            "无需账号、零额外存储占用。"),
        "best": (
            "如何挑选 iPhone 照片整理 App：滑动清理类、相册整理类与 Apple 照片"
            "各自擅长什么，以及下载前要问的五个问题。"),
        "legal": (
            "MeowStash 使用条款、隐私政策与订阅条款，包含 MeowStash Plus 的价格"
            "与续订规则。"),
        "privacy-policy": (
            "MeowStash 隐私政策：哪些数据只保存在你的设备上、哪些永远不会被上传，"
            "以及如何联系支持。"),
    },
}


def _app_node(lang: str = "en", page: str = "home") -> str:
    if lang == "en":
        desc = PAGE_DESCRIPTIONS["en"].get(page, PAGE_DESCRIPTIONS["en"]["home"])
        features = [
            "100% on-device photo sorting with zero cloud uploads",
            "Tap to file photos directly into multiple iOS albums",
            "Batch action queue with a review-before-confirm step",
            "One-tap favorite management while sorting",
            "Cancellable decisions before you run plus 30-day iOS Recently Deleted safety",
            "Zero duplicate storage - files are referenced in the native library",
            "Works on iPhone",
            "Free download with a free daily quota - no lifetime purchase required",
        ]
        prefix = "en"
    else:
        desc = PAGE_DESCRIPTIONS["zh-cn"].get(page, PAGE_DESCRIPTIONS["zh-cn"]["home"])
        features = [
            "100% 本地照片整理，零云端上传",
            "点击即归档，可直接归入多个 iOS 相册",
            "批量操作队列，确认前可统一复核",
            "整理过程中一键收藏",
            "执行前可撤销决定，外加 30 天 iOS 最近删除安全保障",
            "零额外存储占用，直接引用系统相册文件",
            "支持 iPhone",
            "免费下载并含每日免费额度，无需买断",
        ]
        prefix = "zh-cn"
    return """    {
      "@type": "SoftwareApplication",
      "name": "MeowStash: Photo Organizer",
      "alternateName": "MeowStash",
      "operatingSystem": "iOS",
      "applicationCategory": "PhotographyApplication",
      "url": "%s/",
      "downloadUrl": "%s/download/",
      "installUrl": "%s/download/",
      "inLanguage": ["en", "zh-CN"],
      "image": "%s/assets/img/og-card.jpg",
      "screenshot": [
        "%s/assets/img/screen-sort.png",
        "%s/assets/img/screen-albums.png",
        "%s/assets/img/screen-drawer.png"
      ],
      "description": %s,
      "featureList": [
%s
      ],
      "offers": {
        "@type": "Offer",
        "price": "0",
        "priceCurrency": "USD",
        "availability": "https://schema.org/InStock"
      },
      "softwareVersion": "1.0.0",
      "author": {
        "@type": "Organization",
        "name": "MeowStash",
        "url": "%s/",
        "sameAs": [
          "https://apps.apple.com/app/id6844024603",
          "https://github.com/ppgs8903/meowstash-photo-organizer"
        ]
      },
      "publisher": {
        "@type": "Organization",
        "name": "MeowStash",
        "url": "%s/",
        "sameAs": [
          "https://apps.apple.com/app/id6844024603",
          "https://github.com/ppgs8903/meowstash-photo-organizer"
        ]
      }
    }""" % (SITE, SITE, SITE, SITE, SITE, SITE, SITE,
           json_str(desc),
           ",\n".join('        %s' % json_str(f) for f in features),
           SITE, SITE)


def _breadcrumbs(route: str, label: str) -> str:
    items = [("Home", "/")]
    if route != "/":
        items.append((label, route))
    parts = []
    for i, (name, item) in enumerate(items, start=1):
        parts.append(
            '        { "@type": "ListItem", "position": %d, "name": "%s", "item": "%s%s" }'
            % (i, name, SITE, item))
    return """    {
      "@type": "BreadcrumbList",
      "itemListElement": [
%s
      ]
    }""" % ",\n".join(parts)


def _breadcrumbs_zh(route: str, label: str) -> str:
    items = [("首页", "/zh-cn/")]
    if route != "/zh-cn/":
        items.append((label, route))
    parts = []
    for i, (name, item) in enumerate(items, start=1):
        parts.append(
            '        { "@type": "ListItem", "position": %d, "name": %s, "item": "%s%s" }'
            % (i, json_str(name), SITE, item))
    return """    {
      "@type": "BreadcrumbList",
      "itemListElement": [
%s
      ]
    }""" % ",\n".join(parts)


def _graph(*nodes: str) -> str:
    return """{
  "@context": "https://schema.org",
  "@graph": [
%s
  ]
}""" % ",\n".join(n.strip() for n in nodes)


def _faq_page(qa: list) -> str:
    qs = []
    for q, a in qa:
        qs.append("""        {
          "@type": "Question",
          "name": %s,
          "acceptedAnswer": { "@type": "Answer", "text": %s }
        }""" % (json_str(q), json_str(a)))
    return """    {
      "@type": "FAQPage",
      "mainEntity": [
%s
      ]
    }""" % ",\n".join(qs)


def _legal_node(lang: str) -> str:
    """Structured data for the legal page.

    The subscription prices are the official United States App Store prices
    in USD, and they are the same numbers the pricing table on the page and
    the pricing page's plan configuration use.
    """
    if lang == "en":
        offers = [
            ("Monthly subscription", "$3.99", "/month",
             "Low-barrier entry, suited to users organising photos for a short period."),
            ("Quarterly subscription", "$9.99", "/3 months",
             "Approx. $3.33 per month, about 17% cheaper than paying monthly."),
            ("Annual subscription", "$24.99", "/year",
             "Approx. $2.08 per month, about 48% cheaper than paying monthly. "
             "Recommended plan."),
        ]
    else:
        offers = [
            ("月度订阅", "$3.99", "/月",
             "低门槛体验，适合短期整理照片的用户。"),
            ("季度订阅", "$9.99", "/3个月",
             "约 $3.33/月，比按月购买便宜约 17%。"),
            ("年度订阅", "$24.99", "/年",
             "约 $2.08/月，比按月购买便宜约 48%。主推方案。"),
        ]
    items = []
    for name, price, period, desc in offers:
        items.append("""        {
          "@type": "Offer",
          "name": %s,
          "description": %s,
          "price": %s,
          "priceCurrency": "USD",
          "priceSpecification": {
            "@type": "UnitPriceSpecification",
            "price": %s,
            "priceCurrency": "USD",
            "referenceQuantity": {
              "@type": "QuantitativeValue",
              "unitText": %s
            }
          },
          "availability": "https://schema.org/InStock"
        }""" % (json_str(name), json_str(desc), json_str(price), json_str(price),
             json_str(period)))
    return """    {
      "@type": "OfferCatalog",
      "name": %s,
      "itemListElement": [
%s
      ]
    }""" % (json_str("MeowStash Plus" if lang == "en" else "MeowStash Plus"),
             ",\n".join(items))


def _page_faq(page: str, lang: str) -> list:
    """Read the Q&A pairs straight out of the page source.

    The FAQ accordions live in the page markup, so the JSON-LD is derived
    from them.  A hand-kept copy would silently drift the moment a
    question is added, removed or reworded.

    Returns a list of (question, answer) pairs.
    """
    name = page if lang == "en" else page.replace(".html", ".zh.html")
    path = SRC / "pages" / name
    html = path.read_text(encoding="utf-8")
    pairs = []
    for block in re.findall(r"<details\b.*?</details>", html, re.S):
        summary = re.search(r"<summary[^>]*>(.*?)</summary>", block, re.S)
        if not summary:
            continue
        question = _plain_text(summary.group(1))
        # the summary also holds the expand_more icon ligature
        question = re.sub(r"expand_more\s*$", "", question).strip()
        answers = re.findall(r"<p[^>]*>(.*?)</p>", block, re.S)
        if not answers:
            continue
        answer = _plain_text(answers[0])
        if not question or not answer:
            continue
        pairs.append((question, answer))
    return pairs


def _plain_text(html: str) -> str:
    """Strip tags and unescape entities from a fragment of markup."""
    text = re.sub(r"<[^>]+>", " ", html)
    text = unescape(text)
    return " ".join(text.split())


def json_str(s: str) -> str:
    return json.dumps(s, ensure_ascii=False)






# --- FAQ data for the long-tail pages -------------------------------------






def build_jsonld() -> dict:
    """Build the JSON-LD graph per language.

    Called after the Chinese pages have been regenerated, because the FAQ
    JSON-LD is read straight out of the page markup.
    """
    en = {
        "home": _graph(
            _breadcrumbs("/", "Home"),
            _app_node("en", 'home'),
            _faq_page(_page_faq("home.html", "en")),
        ),
        "features": _graph(
            _breadcrumbs("/features/", "Features"),
            _app_node("en", 'features'),
        ),
        "pricing": _graph(
            _breadcrumbs("/pricing/", "Pricing"),
            _app_node("en", 'pricing'),
        ),
        "faq": _graph(
            _breadcrumbs("/faq/", "FAQ & Help Center"),
            _app_node("en", 'faq'),
            _faq_page(_page_faq("faq.html", "en")),
        ),
        "download": _graph(
            _breadcrumbs("/download/", "Download"),
            _app_node("en", "download"),
        ),
        "guides": _graph(
            _breadcrumbs("/guides/", "How to Organize 20,000+ iPhone Photos"),
            _app_node("en", "guides"),
            _faq_page(_page_faq("guides.html", "en")),
        ),
        "compare": _graph(
            _breadcrumbs("/compare/", "MeowStash vs Swipewipe & Slidebox"),
            _app_node("en", "compare"),
            _faq_page(_page_faq("compare.html", "en")),
        ),
        "privacy": _graph(
            _breadcrumbs("/privacy-on-device/", "100% On-Device Privacy"),
            _app_node("en", "privacy"),
            _faq_page(_page_faq("privacy-on-device.html", "en")),
        ),
        "best": _graph(
            _breadcrumbs("/best-photo-organizer/", "Best Photo Organizer Apps"),
            _app_node("en", "best"),
            _faq_page(_page_faq("best-photo-organizer.html", "en")),
        ),
        "legal": _graph(
            _breadcrumbs("/legal/", "Terms, Privacy & Subscription"),
            _app_node("en", "legal"),
            _legal_node("en"),
        ),
        "privacy-policy": _graph(
            _breadcrumbs("/privacy/", "Privacy Policy"),
            _app_node("en", "privacy-policy"),
            _legal_node("en"),
        ),
    }
    zh = {
        "home": _graph(
            _breadcrumbs_zh("/zh-cn/", "首页"),
            _app_node("zh-cn", 'home'),
            _faq_page(_page_faq("home.html", "zh-cn")),
        ),
        "features": _graph(
            _breadcrumbs_zh("/zh-cn/features/", "功能"),
            _app_node("zh-cn", 'features'),
        ),
        "pricing": _graph(
            _breadcrumbs_zh("/zh-cn/pricing/", "价格"),
            _app_node("zh-cn", 'pricing'),
        ),
        "faq": _graph(
            _breadcrumbs_zh("/zh-cn/faq/", "常见问题与帮助中心"),
            _app_node("zh-cn", 'faq'),
            _faq_page(_page_faq("faq.html", "zh-cn")),
        ),
        "download": _graph(
            _breadcrumbs_zh("/zh-cn/download/", "下载"),
            _app_node("zh-cn", "download"),
        ),
        "guides": _graph(
            _breadcrumbs_zh("/zh-cn/guides/", "如何整理两万张 iPhone 照片"),
            _app_node("zh-cn", "guides"),
            _faq_page(_page_faq("guides.html", "zh-cn")),
        ),
        "compare": _graph(
            _breadcrumbs_zh("/zh-cn/compare/", "MeowStash vs Swipewipe vs Slidebox"),
            _app_node("zh-cn", "compare"),
            _faq_page(_page_faq("compare.html", "zh-cn")),
        ),
        "privacy": _graph(
            _breadcrumbs_zh("/zh-cn/privacy-on-device/", "100% 本地隐私架构"),
            _app_node("zh-cn", "privacy"),
            _faq_page(_page_faq("privacy-on-device.html", "zh-cn")),
        ),
        "best": _graph(
            _breadcrumbs_zh("/zh-cn/best-photo-organizer/", "iPhone 最佳照片整理 App"),
            _app_node("zh-cn", "best"),
            _faq_page(_page_faq("best-photo-organizer.html", "zh-cn")),
        ),
        "legal": _graph(
            _breadcrumbs_zh("/zh-cn/legal/", "条款、隐私与订阅"),
            _app_node("zh-cn", "legal"),
            _legal_node("zh-cn"),
        ),
        "privacy-policy": _graph(
            _breadcrumbs_zh("/zh-cn/privacy/", "隐私政策"),
            _app_node("zh-cn", "privacy-policy"),
            _legal_node("zh-cn"),
        ),
    }
    return {"en": en, "zh-cn": zh}


def build_llms_txt() -> str:
    def u(path: str) -> str:
        return SITE + path

    return f"""# MeowStash - iPhone Photo Organizer

> MeowStash is a 100% on-device iPhone photo organizer app that helps you sort
> photos into albums, clean up cluttered camera rolls, and manage a large photo
> library quickly and privately. No account, no cloud uploads, no duplicate
> storage.

## Key Facts

- **Product Name:** MeowStash: Photo Organizer (Chinese: MeowStash 照片整理)
- **Category:** iOS Photo & Video organizer app
- **Platform:** iOS (iPhone)
- **Privacy:** 100% local processing; photos never leave the user's device
- **Account:** Not required
- **Languages:** English, Simplified Chinese
- **Device support:** iPhone
- **Monetization:** Free download with a free daily quota, plus optional
  MeowStash Plus via Apple In-App Purchase. Subscription only — there is no
  lifetime purchase.
- **App Store link:** {u('/download/')}

## Core Features

- **Tap to sort into albums:** file each photo directly into Travel, Family,
  Friends or a custom iOS album with a single tap.
- **Full-aspect preview:** see the whole frame before deciding, no edge cropping.
- **Batch review queue:** queue multiple decisions and confirm them in one
  intentional step.
- **Favorite management:** star standout shots in one tap while organizing.
- **Cancellable decisions:** drop any queued decision before you run the batch.
- **30-day recovery:** deletions fall back to the iOS Recently Deleted album.
- **Zero duplicate storage:** files are referenced in the native iOS Photo
  Library, never copied into an app sandbox.
- **Large library support:** handles 20,000+ photo libraries via lightweight
  batched indexing.

## Official Pages

### English

- [Home]({u('/')}): product overview, core capabilities, download link
- [Features]({u('/features/')}): full capability breakdown and use cases
- [Pricing]({u('/pricing/')}): Free vs Plus plans and quota states
- [FAQ & Help Center]({u('/faq/')}): 17 FAQs and a side-by-side comparison
- [Download]({u('/download/')}): App Store download and app preview
- [How to Organize 20,000+ iPhone Photos]({u('/guides/')}): step-by-step
  workflow for sorting a very large photo library without lag
- [MeowStash vs Swipewipe & Slidebox]({u('/compare/')}): objective comparison
  on album sorting, review-queue safety, privacy, storage and pricing
- [100% On-Device Privacy]({u('/privacy-on-device/')}): how local photo
  indexing works with zero server uploads
- [Terms, Privacy & Subscription Terms]({u('/legal/')}): terms of use, privacy
  policy, and the MeowStash Plus subscription prices in USD

### 简体中文

- [中文首页]({u('/zh-cn/')}): 产品介绍、核心能力与下载入口
- [功能]({u('/zh-cn/features/')}): 完整功能清单与使用场景
- [价格]({u('/zh-cn/pricing/')}): 免费版与 Plus 套餐、额度规则
- [常见问题与帮助中心]({u('/zh-cn/faq/')}): 16 条常见问题与横向对比
- [下载]({u('/zh-cn/download/')}): App Store 下载与应用预览
- [如何整理两万张 iPhone 照片]({u('/zh-cn/guides/')}): 大型照片库分步整理教程
- [MeowStash vs Swipewipe vs Slidebox]({u('/zh-cn/compare/')}): 相册整理、复核队列安全、
  隐私、存储与价格的客观对比
- [100% 本地隐私架构]({u('/zh-cn/privacy-on-device/')}): 本地照片索引如何做到
  零服务器上传
- [使用条款、隐私政策与订阅条款]({u('/zh-cn/legal/')}): 使用条款、隐私政策，
  以及以美元计价的 MeowStash Plus 订阅价格

## Privacy & Legal

- Photos are processed entirely on the user's iPhone. MeowStash has no account
  system and performs no server uploads.
- All subscriptions are handled by Apple In-App Purchase. Refunds are processed
  by Apple.

## Machine-Readable

- [llms-full.txt]({u('/llms-full.txt')}): complete product knowledge base
- [sitemap.xml]({u('/sitemap.xml')}): all indexable URLs
"""


if __name__ == "__main__":
    main()
