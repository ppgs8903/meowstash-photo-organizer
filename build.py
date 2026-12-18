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
import subprocess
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
    "blog": ("blog.html", "/blog/", "/zh-cn/blog/"),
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
                 "/blog/", "/compare/", "/privacy-on-device/", "/legal/"):
        # English is the default language -> the site root
        html = html.replace(f"https://meowstash.com/en{path}", path)
        html = html.replace(f"https://meowstash.com{path}", path)
        html = html.replace(f"https://meowstash.com/zh-cn{path}", "/zh-cn" + path)

    # 3. the guide paths printed as literal text on the FAQ page
    html = html.replace("/en/compare/", "/compare/")
    html = html.replace("/en/blog/", "/blog/")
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
    #
    # The path may already carry the language prefix: fix_nav() and the
    # legal-anchor rewrite both write "/zh-cn/legal/#..." style paths, and
    # prefixing those again produced "/zh-cn/zh-cn/legal/" -- a 404 on every
    # Chinese subpage.  A path that already starts with the prefix keeps it.
    def _local(m: "re.Match") -> str:
        path = m.group(1)
        base = up
        if lang != "en":
            prefix = "zh-cn/"
            if not path.startswith(prefix):
                path = prefix + path
            else:
                # already prefixed: the prefix is part of the path, so it
                # must not be counted as a directory level when the path is
                # made relative to the current page.
                #
                # Stripping "zh-cn/" moves the path's base up one level:
                # a link to /zh-cn/blog/ that is written as a relative
                # path has to climb one directory less than the page's own
                # depth.  Without this a Chinese content page one level
                # deeper than /zh-cn/<page>/ linked straight out of the
                # Chinese site and back into the English one.
                path = path[len(prefix):]
                base = up[:-3] if up.endswith("../") else up
        return 'href="' + base + path + '"'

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
        summary_label = "llms.txt — product summary"
        # The Chinese pages get the Chinese knowledge base; a reader on a
        # Chinese page must not be sent to an English-only file, and an
        # auditor reads a link out of /zh-cn/ as a language bleed.
        summary_file = "llms.txt"
        full_file = "llms-full.txt"
    else:
        label = "AI 与机器可读"
        full_label = "给 AI 引擎的完整知识库"
        summary_label = "llms.txt — 中文产品摘要"
        summary_file = "llms.txt"
        full_file = "llms-full.txt"
        # The Chinese knowledge base is published inside the Chinese site
        # (/zh-cn/llms.txt), so the relative prefix has to stay inside
        # /zh-cn/ instead of climbing to the site root.
        up = "../" * max(0, out_depth(out_name) - 1)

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
          <a href="{up}{summary_file}" data-design-text-token="body-sm" class="font-body text-body-sm text-light-on-surface-variant hover:text-light-primary">{summary_label}</a>
          <a href="{up}{full_file}" data-design-text-token="body-sm" class="font-body text-body-sm text-light-on-surface-variant hover:text-light-primary">{full_label}</a>"""

    return html[:insert_at] + links + html[insert_at:]


def inject_legal_links(html: str, out_name: str, lang: str) -> str:
    """Give the standalone Privacy Policy page an inbound link.

    /privacy/ and /zh-cn/privacy/ are the pages the App Store and ASC
    privacy-URL field point at, but nothing in the visible site linked to
    them: the footer's "Privacy Policy" link goes to the legal page's
    #privacy anchor instead.  A crawler that starts at the home page
    therefore never reaches the privacy policy -- it is an orphan in the
    sitemap, and the privacy policy that legally has to be reachable is
    the one document that is hardest to reach.

    The link is injected at build time for the same reason the llms links
    are: the footer markup differs slightly per page, and editing the
    sources would shift every text-node index in the i18n tables.
    """
    if "<footer" not in html:
        return html

    up = "../" * out_depth(out_name)
    prefix = "" if lang == "en" else "zh-cn/"
    if lang == "en":
        label = "Privacy Policy (full)"
    else:
        label = "隐私政策（完整版）"

    # The long-tail landing pages are only reachable from the FAQ and from
    # each other, so a crawler needs four clicks to reach them.  Every
    # footer carries a link to all of them, which drops them to one click
    # from the home page and makes them reachable at all in a crawl that
    # does not happen to visit the FAQ.
    if lang == "en":
        more_label = "More"
        more_links = [
            ("guides/", "How to organize 20,000+ iPhone photos"),
            ("compare/", "MeowStash vs. other photo cleaners"),
            ("privacy-on-device/", "100% on-device privacy"),
            ("best-photo-organizer/", "Best photo organizer apps"),
        ]
    else:
        more_label = "更多"
        more_links = [
            ("guides/", "如何整理 2 万张以上的 iPhone 照片"),
            ("compare/", "MeowStash 与其他清理 App 对比"),
            ("privacy-on-device/", "100% 本地处理的隐私说明"),
            ("best-photo-organizer/", "最好的照片整理 App 推荐"),
        ]

    anchor = """          <a href="https://github.com/ppgs8903/meowstash-photo-organizer/issues" rel="noopener" data-design-text-token="body-sm" class="font-body text-body-sm text-light-on-surface-variant hover:text-light-primary">"""
    if anchor not in html:
        return html

    end_of_anchor = html.find(anchor)
    line_end = html.find("</a>", end_of_anchor)
    if line_end < 0:
        return html
    insert_at = line_end + len("</a>")

    extra = f"""
          <span data-design-text-token="label-md" class="font-label text-label-md text-light-on-surface mt-2">{more_label}</span>"""
    for path, text in more_links:
        extra += f"""
          <a href="{up}{prefix}{path}" data-design-text-token="body-sm" class="font-body text-body-sm text-light-on-surface-variant hover:text-light-primary">{text}</a>"""
    extra += f"""
          <a href="{up}{prefix}privacy/" data-design-text-token="body-sm" class="font-body text-body-sm text-light-on-surface-variant hover:text-light-primary">{label}</a>"""

    return html[:insert_at] + extra + html[insert_at:]


def inject_app_store_footer(html: str, lang: str) -> str:
    """Put an App Store link in the footer of every page.

    The App Store badge only lived on the download page and the header CTA;
    a reader who scrolled to the bottom of a guide had no direct link to the
    store listing.  Injected at build time so the positional i18n tables are
    not shifted by editing the page sources.
    """
    if "apps.apple.com/app/id6844024603" in html and "data-footer-appstore" in html:
        return html
    if "<footer" not in html:
        return html
    label = "App Store" if lang == "en" else "App Store 下载"
    link = (
        '\n          <a href="https://apps.apple.com/app/id6844024603" rel="noopener" '
        'data-footer-appstore data-design-text-token="body-sm" '
        'class="font-body text-body-sm text-light-on-surface-variant hover:text-light-primary">'
        + label + '</a>'
    )
    footer_start = html.find("<footer")
    footer = html[footer_start:]
    anchor = re.search(
        r'<p data-design-text-token="body-sm" class="font-body text-body-sm[^"]*">'
        r'(?!Content last updated|内容最后更新)[^<]*</p>', footer)
    if not anchor:
        return html
    at = footer_start + anchor.end()
    return html[:at] + link + html[at:]


def inject_skip_link(html: str, lang: str) -> str:
    """Add a keyboard-only "skip to content" link before the header.

    WordPress.org and Shopify both ship one.  It is the first thing a
    keyboard or screen-reader user hits, and without it the site header
    (nine links plus a CTA) has to be tabbed through on every single
    page before any content is reachable.

    The target is the <main> element's own id, which differs per page
    ("top", "faq-main", "features-top", "download-top", and none at all
    on pricing), so it is read from the markup instead of hardcoded.
    """
    if "Skip to content" in html or "跳到正文" in html:
        return html
    m = re.search(r"<main\b([^>]*)>", html)
    if not m:
        return html
    idm = re.search(r'\bid="([^"]+)"', m.group(1))
    if not idm:
        # No id to point at: give the main element one, then use it.
        target = "main-content"
        new_main = m.group(0)[:-1] + f' id="{target}">'
        html = html[:m.start()] + new_main + html[m.end():]
    else:
        target = idm.group(1)

    label = ("跳到正文" if lang == "zh-cn"
             else "Skip to content")
    link = (
        '<a href="#%s" class="sr-only focus:not-sr-only focus:absolute '
        'focus:top-3 focus:left-3 focus:z-50 focus:rounded-md '
        'focus:bg-light-primary focus:px-4 focus:py-2 '
        'focus:text-light-on-primary">%s</a>' % (target, label)
    )

    hm = re.search(r"<header\b", html)
    if not hm:
        return html
    return html[:hm.start()] + link + html[hm.start():]


def inject_build9_cards(html: str, out_name: str, lang: str) -> str:
    """Add the capability cards that arrived with build 9.

    The older pages carry their Chinese text in a JSON table indexed by
    the order of the text nodes in the English markup, so inserting a
    card into the source page would renumber every translation after
    it.  These cards are therefore injected here instead, where the
    English and the Chinese wording sit next to each other and cannot
    drift apart.

    Everything described below runs on the device: the labels come from
    Apple's Vision framework, the duplicate and similar groups come from
    a local feature index, and no image ever leaves the phone.
    """
    if "features" not in out_name:
        return html

    en = [
        ("label", "Smart Labels",
         "Photos get labelled on your iPhone: year, place, screenshot, "
         "and what Vision can recognise in the frame. Rename a label or "
         "add your own."),
        ("auto_awesome", "Similar & Duplicate Review",
         "Find photos that look alike and exact copies, then keep the "
         "best one and clear the rest from a single review screen."),
        ("blur_on", "Blurry Photo Review",
         "Photos that came out soft are grouped so you can check them "
         "once instead of finding them by accident."),
        ("group", "People & Places",
         "Group photos by the people in them, or by where they were "
         "taken, and jump straight to one person or one trip."),
    ]
    zh = [
        ("label", "智能标签",
         "照片在你的 iPhone 上自动打标签：年份、地点、截图，以及 Vision "
         "能识别出的画面内容。标签可以重命名，也可以自己添加。"),
        ("auto_awesome", "相似与重复照片复核",
         "找出看起来相近的照片和完全相同的副本，在同一个复核界面里"
         "保留最好的一张，清掉其余的。"),
        ("blur_on", "模糊照片复核",
         "拍糊了的照片会被归到一起，集中检查一次，不用再在图库里"
         "意外碰到才发现。"),
        ("group", "人物与地点",
         "按画面里的人或者拍摄地点分组照片，一眼跳到某个人、某次旅行。"),
    ]

    rows = en if lang == "en" else zh
    cards = []
    for icon, title, body in rows:
        cards.append(
            '            <article class="p-gutter-lg rounded-xl bg-light-surface-container-lowest border border-light-outline-variant flex flex-col gap-gutter-sm">\n'
            '              <span class="material-symbols-outlined text-light-primary text-[24px]" aria-hidden="true" data-icon="%s"></span>\n'
            '              <h3 data-design-text-token="title-lg" class="font-title text-title-lg text-light-on-surface">%s</h3>\n'
            '              <p data-design-text-token="body-sm" class="font-body text-body-sm text-light-on-surface-variant">%s</p>\n'
            '            </article>\n' % (icon, title, body))

    # The privacy card is the last one in the grid in both languages, and
    # it is the one carrying the shield icon.  Anchoring on the icon
    # rather than on the wording keeps this working for the Chinese
    # page too, where the sentence itself is translated.  There is an
    # earlier shield icon in the page header, so the last one is used.
    # The ligature has already been moved into a data attribute by the
    # time this runs, so the attribute form is the one to look for.
    shield = 'data-icon="shield_lock"'
    if shield not in html:
        return html

    idx = html.rindex(shield)
    # insert before the privacy card so it stays last
    start = html.rindex("            <article", 0, idx)
    return html[:start] + "".join(cards) + html[start:]


def inject_content_links(html: str, out_name: str, lang: str) -> str:
    """Link the content pages into the site's navigation.

    Without this the Markdown pages would be reachable only from the
    sitemap, which is a list, not a link: a crawler that starts at the
    home page would never find them, and neither would a reader.  The
    links go into the footer, where every page already has one, so the
    content pages sit one click from the home page and the click depth
    of the whole site stays flat.
    """
    if "<footer" not in html:
        return html
    pages = _content_pages()
    if not pages:
        return html
    mine = [p for p in pages if p["lang"] == lang]
    if not mine:
        return html

    up = "../" * out_depth(out_name)
    prefix = "" if lang == "en" else "zh-cn/"

    anchor = """          <a href="https://github.com/ppgs8903/meowstash-photo-organizer/issues" rel="noopener" data-design-text-token="body-sm" class="font-body text-body-sm text-light-on-surface-variant hover:text-light-primary">"""
    if anchor not in html:
        return html
    end_of_anchor = html.find(anchor)
    line_end = html.find("</a>", end_of_anchor)
    if line_end < 0:
        return html
    insert_at = line_end + len("</a>")

    label = "Blog" if lang == "en" else "博客"
    extra = f"""
          <span data-design-text-token="label-md" class="font-label text-label-md text-light-on-surface mt-2">{label}</span>"""
    for page in mine:
        text = page["meta"].get("nav_label") or page["meta"].get("title", "")
        extra += f"""
          <a href="{up}{prefix}{page['section']}/{page['slug']}/" data-design-text-token="body-sm" class="font-body text-body-sm text-light-on-surface-variant hover:text-light-primary">{text}</a>"""

    return html[:insert_at] + extra + html[insert_at:]


def inject_homepage_content_links(html: str, out_name: str, lang: str) -> str:
    """Put the content pages on the home page, above the download CTA.

    The home page carried five links and every one of them was a
    conversion link: four pointed at the App Store and one at the
    pricing table.  A search engine reading that has no reason to
    believe the site is about anything except downloading an app, and
    a reader has no path to the guides.

    The links go in as a block between the FAQ section and the download
    section, which is where a list of answers belongs.  They are
    injected at build time because the home page's text nodes are
    indexed positionally in the Chinese translation table: editing the
    markup would renumber every translation after it.
    """
    if "<footer" not in html:
        return html
    pages = _content_pages()
    mine = [p for p in pages if p["lang"] == lang]
    if not mine:
        return html

    up = "../" * out_depth(out_name)
    prefix = "" if lang == "en" else "zh-cn/"

    # The download section is the last one before the footer.  The block
    # is inserted in front of it.
    marker = '<section id="download"'
    pos = html.find(marker)
    if pos < 0:
        return html

    if lang == "en":
        heading = "Blog: iPhone photo tips for your camera roll"
        blurb = ("Plain answers to the questions people actually search for, "
                 "with no upsell attached.")
    else:
        heading = "博客：iPhone 照片整理技巧"
        blurb = "针对真实搜索问题的直白回答，不带任何推销。"

    thumbs = {
        "delete-screenshots-iphone": "screen-blurry.png",
        "free-up-iphone-storage": "screen-albums.png",
        "go-through-thousands-of-photos": "screen-drawer.png",
        "how-to-organize-iphone-photos": "screen-sort.png",
        "manage-large-iphone-photo-library": "screen-masonry.png",
        "organize-photos-into-albums-iphone": "screen-albums.png",
        "remove-photos-from-album-iphone": "screen-drawer.png",
    }
    cards = []
    for page in mine:
        title = page["meta"].get("title", "")
        desc = page["meta"].get("description", "")
        href = f"{up}{prefix}{page['section']}/{page['slug']}/"
        thumb = thumbs.get(page["slug"], "screen-sort.png")
        cards.append(f"""          <a href="{href}" class="group flex flex-row items-center gap-4 rounded-xl border border-light-outline-variant bg-light-surface-bright p-5 hover:border-light-primary">
            <img src="{up}assets/img/{thumb.replace('.png','.webp')}" alt="{title}" class="w-20 h-24 sm:w-24 sm:h-28 shrink-0 object-cover rounded-lg border border-light-outline-variant" width="642" height="1380" loading="lazy">
            <div class="flex flex-col gap-2 min-w-0">
              <span data-design-text-token="title-md" class="font-display text-title-md text-light-on-surface">{title}</span>
              <span data-design-text-token="body-sm" class="font-body text-body-sm text-light-on-surface-variant text-pretty">{desc}</span>
            </div>
          </a>""")

    block = f"""    <section id="guides" class="max-w-[1200px] mx-auto px-gutter-md md:px-gutter-lg py-gutter-xl md:py-section">
      <h2 data-component-id="typography-headline" data-component-type="typography" data-component-variant="headline" data-design-text-token="headline-lg" class="font-display text-headline-lg-mobile md:text-headline-lg text-light-on-surface text-balance">{heading}</h2>
      <p data-design-text-token="body-lg" class="font-body text-body-lg text-light-on-surface-variant text-pretty max-w-prose mt-3">{blurb}</p>
      <div class="grid grid-cols-1 md:grid-cols-2 gap-gutter-md mt-gutter-lg">
{chr(10).join(cards)}
      </div>
    </section>
"""

    return html[:pos] + block + html[pos:]


def inject_guides_index(html: str, out_name: str, lang: str) -> str:
    """Put a visual index of every Markdown article at the top of /blog/."""
    if not (out_name.endswith("guides/index.html") or out_name.endswith("blog/index.html")):
        return html
    pages = [p for p in _content_pages() if p["lang"] == lang]
    if not pages:
        return html
    import posixpath
    thumbs = {
        "delete-screenshots-iphone": "screen-blurry.png",
        "free-up-iphone-storage": "screen-albums.png",
        "go-through-thousands-of-photos": "screen-drawer.png",
        "how-to-organize-iphone-photos": "screen-sort.png",
        "manage-large-iphone-photo-library": "screen-masonry.png",
        "organize-photos-into-albums-iphone": "screen-albums.png",
        "remove-photos-from-album-iphone": "screen-drawer.png",
    }
    start = posixpath.dirname(out_name) or "."
    def rel(route):
        if route.startswith("/zh-cn"):
            target = route
        else:
            target = route if lang == "en" else "/zh-cn" + route
        r = posixpath.relpath(target.strip("/") or ".", start)
        return r + "/"
    cards = []
    for p in pages:
        title = p["meta"].get("title", "")
        desc = p["meta"].get("description", "")
        href = rel(p["route"])
        thumb = thumbs.get(p["slug"], "screen-sort.png")
        asset = posixpath.relpath("assets/img/" + thumb.replace(".png", ".webp"), start)
        import struct
        tw, th = 642, 1380
        try:
            with open(ROOT / "assets" / "img" / thumb, "rb") as fh:
                head = fh.read(24)
            if head[:8] == b"\x89PNG\r\n\x1a\n":
                tw, th = struct.unpack(">II", head[16:24])
        except OSError:
            pass
        cards.append(
            '          <a href="%s" class="group flex flex-row items-center gap-6 rounded-xl border border-light-outline-variant bg-light-surface-container-lowest p-5 hover:border-light-primary">\n'
            '            <div class="iphone-shell iphone-thumb shrink-0"><img src="%s" alt="%s" width="%d" height="%d" class="w-full object-cover" loading="lazy"></div>\n'
            '            <div class="flex flex-col gap-2 min-w-0">\n'
            '              <span data-design-text-token="title-md" class="font-display text-title-md text-light-on-surface">%s</span>\n'
            '              <span data-design-text-token="body-sm" class="font-body text-body-sm text-light-on-surface-variant text-pretty">%s</span>\n'
            '            </div>\n'
            '          </a>' % (href, asset, title.replace('"', '&quot;'), tw, th, title, desc))
    if lang == "en":
        heading = "Latest articles"
        blurb = "Practical iPhone photo organization guides, written in plain language."
    else:
        heading = "最新文章"
        blurb = "实用的 iPhone 照片整理指南，讲人话、可照着做。"
    block = (
        '\n      <section id="blog-index" class="max-w-[1200px] mx-auto px-gutter-md md:px-gutter-lg py-section">\n'
        '        <h2 data-design-text-token="headline-lg" class="font-display text-headline-lg-mobile md:text-headline-lg text-light-on-surface text-balance">%s</h2>\n'
        '        <p data-design-text-token="body-lg" class="font-body text-body-lg text-light-on-surface-variant text-pretty max-w-prose mt-3">%s</p>\n'
        '        <div class="blog-list grid grid-cols-1 md:grid-cols-2 gap-gutter-md mt-gutter-lg">\n%s\n        </div>\n'
        '      </section>\n' % (heading, blurb, "\n".join(cards)))
    m = re.search(r"<main[^>]*>.*?</section>", html, re.S)
    if not m:
        return html
    return html[:m.end()] + block + html[m.end():]


ICON_SPAN = re.compile(
    r'<span class="material-symbols-outlined([^"]*)"\s+aria-hidden="true"\s*>'
    r'([a-z_]+)</span>')


def hide_icon_ligatures(html: str) -> str:
    """Move the icon ligature names out of the document text.

    A Material Symbols icon is a span whose text content is the
    ligature name, and the font turns that text into a glyph.  The
    markup therefore reads:

        <span class="material-symbols-outlined">phone_iphone</span>

    Inside a link that becomes part of the anchor text, and a crawler
    that extracts the visible text - without honouring aria-hidden -
    sees "phone_iphone Get iOS App" and "download Download on the App
    Store".  Seventy-six links across the site carried a word like
    that, which is noise in the anchor text and, for a screen reader
    that does not respect aria-hidden either, a spoken "phone
    underscore iphone".

    The ligature moves into a data attribute and the CSS renders it
    with content: attr(...), so the glyph is unchanged and the name is
    no longer part of the text a crawler reads.
    """
    return ICON_SPAN.sub(
        lambda m: ('<span class="material-symbols-outlined%s" '
                   'aria-hidden="true" data-icon="%s"></span>'
                   % (m.group(1), m.group(2))),
        html)


def inject_lazy_images(html: str) -> str:
    """Let the browser defer every image but the first one.

    Every image on the site carries its width and height already, so
    deferring the load costs no layout shift.  The first image is the
    app icon in the header, which is the only one that is certainly
    above the fold; everything after it is assumed to be below and
    gets loading="lazy" plus decoding="async".
    """
    state = {"first": True}

    def repl(m: "re.Match") -> str:
        tag = m.group(0)
        if "loading=" in tag:
            # the page already marks this image as deferred; keep that
            # decision and only add the decoding hint
            if "decoding=" not in tag:
                return tag[:-1] + ' decoding="async">'
            return tag
        if state["first"]:
            state["first"] = False
            return tag
        return tag[:-1] + ' loading="lazy" decoding="async">'

    return re.sub(r"<img\b[^>]*>", repl, html)


def _content_pages() -> list:
    """Find the Markdown content pages.

    Returns a list of dicts with the slug, the language, the source
    path and the front matter.  A content page lives in
    content/<section>/<slug>/index.<lang>.md and is published at
    /<section>/<slug>/ (English) or /zh-cn/<section>/<slug>/ (Chinese).

    The English and the Chinese file are independent, so a translation
    never has to be renumbered when the other language changes - which
    is the failure mode the JSON translation tables on the older pages
    have.
    """
    content_dir = ROOT / "content"
    if not content_dir.exists():
        return []
    sys.path.insert(0, str(ROOT / "tools"))
    from markdown_lite import split_front_matter

    found = []
    for md_path in sorted(content_dir.rglob("index.*.md")):
        rel = md_path.relative_to(content_dir)
        section = rel.parts[0]
        slug = "/".join(rel.parts[1:-1])
        lang = md_path.name[len("index."):-len(".md")]
        if lang not in LANGS:
            raise SystemExit(f"unknown content language in {md_path}")
        meta, _ = split_front_matter(md_path.read_text(encoding="utf-8"))
        found.append({
            "key": f"{section}/{slug}",
            "section": section,
            "slug": slug,
            "lang": lang,
            "path": md_path,
            "meta": meta,
            "route": (f"/{section}/{slug}/" if lang == "en"
                      else f"/zh-cn/{section}/{slug}/"),
        })
    return found


def _page_updated(source: Path) -> str:
    """The ISO date a page's content was last changed.

    Taken from the page source's own mtime rather than the build time.
    A deploy that only touches one page must not relabel every page as
    freshly updated.
    """
    try:
        stamp = datetime.fromtimestamp(source.stat().st_mtime, tz=timezone.utc)
    except OSError:
        return ""
    return stamp.strftime("%Y-%m-%d")


def _page_updated_by_key(lang: str, key: str) -> str:
    """The update date for a page, looked up through the route registry.

    The Chinese page is generated from the English source, so its date
    comes from the generated .zh.html file -- that is the file whose text
    a reader actually sees.
    """
    src_name = ROUTES[key][0]
    if lang != "en":
        src_name = src_name.replace(".html", ".zh.html")
    return _page_updated(SRC / "pages" / src_name)


def inject_updated_at(html: str, out_name: str, lang: str, updated: str) -> str:
    """Show when the page's content was last updated.

    A static site cannot fetch anything at request time, so the date has
    to be stamped at build time.  It is the page source's own mtime, not
    the build time: a rebuild that changes one page must not claim that
    every other page was rewritten too, because a "last updated" stamp
    that changes on every deploy tells a reader (and a crawler) nothing.

    The stamp is also emitted as a `dateModified` property so search
    engines can read it without parsing the visible text.
    """
    if not updated or "<footer" not in html:
        return html

    if lang == "en":
        label = "Content last updated"
        iso = updated
        shown = updated
    else:
        label = "内容最后更新"
        iso = updated
        shown = updated

    # Sit directly under the brand tagline in the first footer column.
    # The match has to be scoped to the footer: the same paragraph class
    # is used all over the page, and matching the first one in the
    # document puts the stamp in the middle of the content.
    footer_start = html.find("<footer")
    if footer_start < 0:
        return html
    footer = html[footer_start:]
    anchor = re.search(
        r'(<p data-design-text-token="body-sm" class="font-body text-body-sm[^"]*">'
        r'[^<]*</p>)',
        footer,
    )
    if not anchor:
        return html

    stamp = f"""
          <p data-design-text-token="body-sm" class="font-body text-body-sm text-light-on-surface-variant" data-updated-at="{iso}">{label}: {shown}</p>"""
    year = datetime.now(tz=timezone.utc).year
    if lang == "en":
        copy = "&copy; %d MeowStash. All rights reserved." % year
    else:
        copy = "&copy; %d MeowStash. 保留所有权利。" % year
    copyright_line = f"""
          <p data-design-text-token="body-sm" class="font-body text-body-sm text-light-on-surface-variant">{copy}</p>"""
    at = footer_start + anchor.end()
    return html[:at] + stamp + copyright_line + html[at:]



def _rel_href(out_name: str, route: str, lang: str) -> str:
    """Relative URL from an output page to a route in the same language."""
    import posixpath
    target = route if lang == "en" else "/zh-cn" + (route if route != "/" else "/")
    is_file = "." in target.rsplit("/", 1)[-1]
    target_dir = target.strip("/") or "."
    start = posixpath.dirname(out_name) or "."
    rel = posixpath.relpath(target_dir, start)
    if is_file:
        return rel
    return rel if rel.endswith("/") else rel + "/"


def inject_blog_nav(html: str, out_name: str, lang: str) -> str:
    """Add the Blog entry to the primary navigation (top of every page)."""
    label = "Blog" if lang == "en" else "博客"
    href = _rel_href(out_name, "/blog/", lang)
    m = re.search(r'<nav aria-label="Primary"[^>]*>.*?</nav>', html, re.S)
    if not m:
        return html
    if ">%s</a>" % label in m.group(0):
        return html
    link = ('          <a href="%s" data-design-text-token="label-lg" class="font-label text-label-lg text-light-on-surface-variant hover:text-light-primary transition-colors duration-state-change">%s</a>\n' % (href, label))
    block = m.group(0)
    # Put Blog immediately after Features, not at the end of the nav.
    fm = re.search(r'<a href="[^"]*features[^"]*"[^>]*>.*?</a>\n?', block, re.S)
    if fm:
        new = block[:fm.end()] + link + block[fm.end():]
    else:
        new = block.replace("</nav>", link + "        </nav>", 1)
    return html[:m.start()] + new + html[m.end():]


def rebuild_footer(html: str, out_name: str, lang: str, updated: str = "") -> str:
    """Replace the footer with a clean, localized five-column layout."""
    if "<footer" not in html:
        return html
    zh = lang.startswith("zh")

    def href(route, anchor=""):
        h = _rel_href(out_name, route, lang)
        return h + anchor

    import posixpath
    home = href("/")
    start = posixpath.dirname(out_name) or "."
    icon_base = posixpath.relpath("assets/img/app-icon-1024", start)
    icon_webp = icon_base + ".webp"
    icon_png = icon_base + ".webp"

    if zh:
        tagline = "你的照片，井然有序。你的时间，由你掌控。"
        blurb = "100% 本地运行的 iPhone 相册整理工具。"
        cols = [
            ("产品", [
                ("功能", href("/features/")),
                ("价格与方案", href("/pricing/")),
                ("常见问题", href("/faq/")),
                ("下载", href("/download/")),
                ("对比 MeowStash", href("/compare/")),
                ("本地隐私", href("/privacy-on-device/")),
                ("最佳照片整理 App", href("/best-photo-organizer/")),
            ]),
            ("法律、信任与支持", [
                ("隐私政策", href("/legal/", "#privacy")),
                ("使用条款与 EULA", href("/legal/", "#terms")),
                ("订阅与退款政策", href("/legal/", "#subscription-terms")),
                ("完整隐私政策", href("/privacy/")),
                ("联系支持", "mailto:cypher8903@protonmail.com"),
                ("报告问题", "https://github.com/ppgs8903/meowstash-photo-organizer/issues"),
                ("App Store", "https://apps.apple.com/app/id6844024603"),
                ("AI 与机器可读", href("/llms.txt")),
                ("AI 全文", href("/llms-full.txt")),
            ]),
        ]
        updated_label = "内容最后更新"
        rights = "保留所有权利。"
    else:
        tagline = "Your Photos, Organized. Your Time, Yours."
        blurb = "A 100% on-device photo organizer for iPhone."
        cols = [
            ("Product", [
                ("Features", href("/features/")),
                ("Pricing & Plans", href("/pricing/")),
                ("FAQ & Help Center", href("/faq/")),
                ("Download", href("/download/")),
                ("Compare MeowStash", href("/compare/")),
                ("On-device privacy", href("/privacy-on-device/")),
                ("Best photo organizer apps", href("/best-photo-organizer/")),
            ]),
            ("Legal, Trust & Support", [
                ("Privacy Policy", href("/legal/", "#privacy")),
                ("Terms of Use & EULA", href("/legal/", "#terms")),
                ("Subscription & Refund Policy", href("/legal/", "#subscription-terms")),
                ("Privacy Policy (full)", href("/privacy/")),
                ("Support", "mailto:cypher8903@protonmail.com"),
                ("Report an Issue", "https://github.com/ppgs8903/meowstash-photo-organizer/issues"),
                ("App Store", "https://apps.apple.com/app/id6844024603"),
                ("AI & machine-readable", href("/llms.txt")),
                ("Full text for AI", href("/llms-full.txt")),
            ]),
        ]
        updated_label = "Content last updated"
        rights = "All rights reserved."

    col_html = []
    for title, links in cols:
        anchors = "\n".join(
            '          <a class="ms-footer-link" href="%s">%s</a>' % (u, t)
            for t, u in links)
        col_html.append(
            '        <div class="ms-footer-col">\n'
            '          <span class="ms-footer-title">%s</span>\n%s\n'
            '        </div>' % (title, anchors))

    year = datetime.now(tz=timezone.utc).year
    stamp = ""
    if updated:
        stamp = ('<span data-updated-at="%s">%s: %s</span>'
                 % (updated, updated_label, updated))
    footer = (
        '<footer class="bg-light-surface-container-low border-t border-light-outline-variant">\n'
        '  <div class="max-w-[1200px] mx-auto px-gutter-md md:px-gutter-lg py-gutter-xl">\n'
        '    <div class="ms-footer-grid">\n'
        '      <div class="ms-footer-col">\n'
        '        <div class="flex items-center gap-gutter-sm">\n'
        '          <picture><source srcset="%s" type="image/webp"><img src="%s" alt="MeowStash icon" class="w-8 h-8 rounded-sm object-cover" width="1024" height="1024"></picture>\n'
        '          <span data-design-text-token="title-lg" class="font-title text-title-lg text-light-on-surface">MeowStash</span>\n'
        '        </div>\n'
        '        <p class="ms-footer-text">%s</p>\n'
        '        <p class="ms-footer-muted">%s</p>\n'
        '      </div>\n%s\n'
        '    </div>\n'
        '    <div class="ms-footer-bottom">\n'
        '      <span>&copy; %d MeowStash. %s</span>\n'
        '      %s\n'
        '    </div>\n'
        '  </div>\n'
        '</footer>' % (icon_webp, icon_png, tagline, blurb,
                       "\n".join(col_html), year, rights, stamp))
    # Replace the site footer only. Pricing plan cards contain their own
    # small <footer> wrappers for their action buttons, so matching the
    # first <footer> in the document would drop the site footer inside a
    # pricing card.
    idx = html.rfind("<footer")
    if idx < 0:
        return html
    end = html.find("</footer>", idx)
    if end < 0:
        return html
    return html[:idx] + footer + html[end + len("</footer>"):]


def inject_responsive_images(html: str, out_name: str) -> str:
    """Add srcset/sizes for screenshot and app-icon pictures."""
    import json, posixpath
    meta_path = ROOT / "assets" / "img" / "responsive.json"
    if not meta_path.exists():
        return html
    meta = json.loads(meta_path.read_text())
    def repl(m):
        open_tag, source_tag, base, rest, close_tag = m.groups()
        fname = posixpath.basename(base) + ".png"
        info = meta.get(fname)
        if not info:
            return m.group(0)
        variants = list(info.get("variants", []))
        srcset = ", ".join("%s-%d.webp %dw" % (base, w, w) for w in variants)
        srcset += ", %s.webp %dw" % (base, info["width"])
        sizes = "72px" if fname == "app-icon-1024.png" else "(max-width: 767px) 60vw, 360px"
        new_source = '<source srcset="%s" sizes="%s" type="image/webp">' % (srcset, sizes)
        return open_tag + new_source + rest + close_tag
    html = re.sub(r'(<picture>)(<source srcset="([^"]+)\.webp" type="image/webp">)(.*?)(</picture>)', repl, html, flags=re.S)
    return html


def optimize_lcp(html: str) -> str:
    """Make the first in-content screenshot eager with high fetch priority."""
    main_pos = html.find("<main")
    if main_pos < 0:
        return html
    head, tail = html[:main_pos], html[main_pos:]
    m = re.search(r'<img\b[^>]*src="[^"]*screen-[^"]*"[^>]*>', tail)
    if not m:
        return html
    tag = m.group(0)
    tag = tag.replace(' loading="lazy"', '').replace(" loading='lazy'", '')
    if "fetchpriority=" not in tag:
        tag = tag[:-1] + ' fetchpriority="high">'
    return head + tail[:m.start()] + tag + tail[m.end():]


def swap_png_to_webp(html: str) -> str:
    """Use the WebP twin for every raster <img> tag (all images are WebP)."""
    import posixpath
    def repl(m):
        tag = m.group(0)
        srcm = re.search(r'src="([^"]+)\.png"', tag)
        if not srcm:
            return tag
        rel = srcm.group(1)
        fname = posixpath.basename(rel) + ".webp"
        if not (ROOT / "assets" / "img" / fname).exists():
            return tag
        return tag.replace(srcm.group(0), 'src="%s.webp"' % rel)
    return re.sub(r"<img\b[^>]*>", repl, html)


def minify_assets() -> None:
    """Minify the CSS/JS the site serves.

    Every page loads the same handful of assets, so an unminified file
    is flagged on every page that loads it.  Terser handles the two
    hand-written scripts, clean-css the generated fonts.css.

    The Tailwind bundle is minified by the Tailwind CLI itself and
    umami.js is vendored minified upstream, so neither is touched.

    A missing minifier is not a build failure: the site still works
    unminified, and the deploy pipeline installs the dev dependencies
    anyway.
    """
    terser = ROOT / "node_modules" / ".bin" / "terser"
    cleancss = ROOT / "node_modules" / "clean-css"

    for name in ("analytics.js", "google-analytics.js"):
        path = DIST / "assets" / "js" / name
        if not path.exists() or not terser.exists():
            continue
        result = subprocess.run(
            [str(terser), str(path), "--compress", "--mangle"],
            capture_output=True, text=True)
        if result.returncode == 0 and result.stdout.strip():
            path.write_text(result.stdout, encoding="utf-8")

    fonts_css = DIST / "assets" / "fonts" / "fonts.css"
    if fonts_css.exists() and cleancss.exists():
        # clean-css ships no CLI binary, so it is driven through its Node
        # API.  The script is a one-liner on purpose: it runs on every
        # build and a failure here must never fail the build.
        script = (
            "const CleanCSS=require('clean-css');const fs=require('fs');"
            "const p=process.argv[1];"
            "const out=new CleanCSS({}).minify(fs.readFileSync(p,'utf8'));"
            "if(!out.errors.length)fs.writeFileSync(p,out.styles);"
        )
        subprocess.run(
            ["node", "-e", script, str(fonts_css)],
            capture_output=True, text=True)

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
                lang: str = "en", updated: str = "",
                og_type: str = "website", published: str = "") -> str:
    """Replace the <title>/description/canonical/hreflang block and inject
    OG/Twitter/JSON-LD.  Everything is absolute."""
    canonical = rel_to_site(path)
    if lang == "en":
        alt_en = canonical
        alt_zh = SITE + "/zh-cn/" + path.lstrip("/")
        og_locale = "en_US"
        html_lang = "en"
        og_alt = ("MeowStash: Your Photos, Organized. Your Time, Yours. "
                  "\u2014 the blue-black cat app icon beside a screenshot "
                  "of the sorting screen")
    else:
        alt_zh = canonical
        alt_en = SITE + "/" + path[len("/zh-cn/"):]
        og_locale = "zh_CN"
        html_lang = "zh-CN"
        og_alt = ("MeowStash：你的照片，整理好了。你的时间，留给自己。"
                  "——蓝黑猫 App 图标与整理界面截图")

    up = "../" * out_depth(route_to_out(path))
    if not updated:
        updated = datetime.now(tz=timezone.utc).strftime("%Y-%m-%d")
    # x-default is the fallback for a visitor whose language matches
    # neither alternate.  It has to be the SAME URL across the whole
    # hreflang cluster, so every page (English and Chinese) points it at
    # the English page.  Pointing it at the page's own canonical left the
    # Chinese pages claiming a different x-default than their English
    # twin, which is a conflicting cluster and Google ignores it.
    article_meta = ""
    if og_type == "article":
        pub = published or updated
        article_meta = (
            '  <meta property="article:published_time" content="%s">\n'
            '  <meta property="article:modified_time" content="%s">\n'
            '  <meta property="article:author" content="MeowStash">\n'
            % (pub, updated)
        )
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
  <meta property="og:type" content="{og_type}">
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
  <meta property="og:image:alt" content="{og_alt}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{title}">
  <meta name="twitter:description" content="{description}">
  <meta name="twitter:image" content="{rel_to_site('/assets/img/og-card.jpg')}">
  <meta name="twitter:image:alt" content="{og_alt}">
{article_meta}  <script type="application/ld+json">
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

    # Minify the shipped CSS/JS.  Without this the site serves readable
    # source to every visitor and an auditor flags every page as pulling
    # an unminified asset (22 pages x the assets they reference).
    #
    # The Tailwind bundle is already minified by the Tailwind CLI, and
    # umami.js is a vendored third-party file that is minified upstream,
    # so only the two hand-written scripts and the generated fonts.css
    # need work here.
    minify_assets()

    # The Markdown content pages are rendered before Tailwind runs, so
    # their class names are in the scanner's input when the CSS is
    # compiled.  Without this the content pages would ship with no
    # styles at all.
    content_pages = _content_pages()
    if content_pages:
        import subprocess as _sp
        _sp.run([sys.executable, str(ROOT / "tools" / "build_content.py")],
                 check=True, cwd=ROOT)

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
                  "site.webmanifest", ".nojekyll"):
        p = ROOT / "public" / extra
        if p.exists():
            shutil.copy(p, DIST / extra)

    # The knowledge base lists the canonical URLs of the site.  The
    # content pages are part of it, so their entries are appended at
    # build time: a guide that exists but is not listed there is a page
    # an assistant will not know about or cite.
    full = DIST / "llms-full.txt"
    if full.exists():
        text = full.read_text(encoding="utf-8")
        entries = _llms_full_canonical_entries("en")
        if entries:
            marker = "- Sitemap: https://meowstash.online/sitemap.xml"
            if marker in text:
                text = text.replace(
                    marker,
                    entries + "\n" + marker, 1)
            else:
                text = text.rstrip() + "\n\n" + entries + "\n"
            full.write_text(text, encoding="utf-8")

    # The Chinese knowledge base lives under /zh-cn/ so a Chinese page
    # never links out of the Chinese site - a link from /zh-cn/ to the
    # site root reads as a language bleed to both crawlers and auditors.
    zh_dist = DIST / "zh-cn"
    zh_dist.mkdir(parents=True, exist_ok=True)
    for extra in ("llms-full.zh-cn.txt",):
        p = ROOT / "public" / extra
        if p.exists():
            shutil.copy(p, zh_dist / "llms-full.txt")
    zh_full = zh_dist / "llms-full.txt"
    if zh_full.exists():
        text = zh_full.read_text(encoding="utf-8")
        entries = _llms_full_canonical_entries("zh-cn")
        if entries:
            marker = "- 站点地图：https://meowstash.online/sitemap.xml"
            if marker in text:
                text = text.replace(marker, entries + "\n" + marker, 1)
            else:
                text = text.rstrip() + "\n\n" + entries + "\n"
            zh_full.write_text(text, encoding="utf-8")
    (zh_dist / "llms.txt").write_text(build_llms_txt_zh(), encoding="utf-8")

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
            updated = _page_updated(source)
            html = upsert_head(
                html,
                title=META[lang][key]["title"],
                description=META[lang][key]["description"],
                path=route,
                jsonld=jsonld[lang][key].strip(),
                og_image="/assets/img/og-card.jpg",
                priority=META[lang][key]["priority"],
                lang=lang,
                updated=updated,
            )
            html = hide_icon_ligatures(html)
            html = inject_lazy_images(html)
            html = inject_skip_link(html, lang)
            html = inject_homepage_content_links(html, out_name, lang)
            html = inject_guides_index(html, out_name, lang)
            html = inject_analytics(html, out_name)
            html = inject_google_tag(html, out_name)
            html = inject_llms_links(html, out_name, lang)
            html = inject_content_links(html, out_name, lang)
            html = inject_build9_cards(html, out_name, lang)
            html = inject_legal_links(html, out_name, lang)
            html = inject_app_store_footer(html, lang)
            html = inject_updated_at(html, out_name, lang, updated)
            html = inject_blog_nav(html, out_name, lang)
            html = rebuild_footer(html, out_name, lang, updated)
            html = inject_responsive_images(html, out_name)
            html = optimize_lcp(html)
            html = swap_png_to_webp(html)
            out = DIST / out_name
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(html, encoding="utf-8")
            print(f"  {route:26} <- {source.name}")

    # Error pages -------------------------------------------------------
    #
    # A missing URL gets a real page instead of a bare server message, and
    # every error page carries links back into the site's own routes.  The
    # links are ROOT-ABSOLUTE ("/blog/") rather than relative: a 404 is
    # served for whatever URL the visitor typed, so "/a/b/c" would resolve
    # a relative "guides/" to "/a/b/blog/".  The shell's own links come
    # through rewrite_links() as relative paths, so they are put back to
    # root-absolute at the end.
    #
    # GitHub Pages only honours 404.html; 403/500 are generated by the
    # platform itself.  The extra files cost nothing and help on hosts
    # that do let you override all of them.
    def _absolutize(html: str) -> str:
        def _h(m: "re.Match") -> str:
            v = m.group(1)
            if v.startswith(("http://", "https://", "//", "/", "#", "mailto:")):
                return m.group(0)
            return 'href="/%s"' % v if v else 'href="/"'

        def _s(m: "re.Match") -> str:
            v = m.group(1)
            if v.startswith(("http://", "https://", "//", "/", "data:")):
                return m.group(0)
            return 'src="/%s"' % v

        def _ss(m: "re.Match") -> str:
            v = m.group(1)
            if v.startswith(("http://", "https://", "//", "/")):
                return m.group(0)
            return 'srcset="/%s"' % v

        html = re.sub(r'href="([^"]*)"', _h, html)
        html = re.sub(r'src="([^"]*)"', _s, html)
        html = re.sub(r'srcset="([^"]*)"', _ss, html)
        return html

    error_pages = [
        ("404.html", "404", "Page not found",
         "The URL you opened isn't a page on MeowStash. It may have moved, "
         "or the link had a typo. Pick a page from the list."),
        ("403.html", "403", "Access denied",
         "You don't have access to that page. Try one of these instead."),
        ("500.html", "500", "Something went wrong",
         "That page couldn't load. Try one of these instead."),
    ]
    for fname, code, heading, lead in error_pages:
        home = (SRC / "pages" / "home.html").read_text(encoding="utf-8")
        main = f"""      <main id="top" class="flex-1">
        <section class="max-w-[1200px] mx-auto px-gutter-md md:px-gutter-lg py-gutter-xl md:py-section">
          <span class="inline-flex items-center gap-gutter-xs px-3 py-1.5 rounded-full bg-light-secondary-container text-light-on-secondary-container">
            <span class="material-symbols-outlined text-[16px]" aria-hidden="true" data-icon="search_off"></span>
            <span data-design-text-token="label-md" class="font-label text-label-md">{code}</span>
          </span>
          <h1 data-design-text-token="display-lg" class="font-display text-display-lg-mobile md:text-display-lg text-light-on-surface text-balance mt-4">{heading}</h1>
          <p data-design-text-token="body-lg" class="font-body text-body-lg text-light-on-surface-variant max-w-prose mt-4">{lead}</p>
          <ul class="font-body text-body-lg text-light-on-surface-variant leading-relaxed mt-4 space-y-2 list-disc pl-6">
            <li><a class="text-light-primary underline" href="/">Home</a></li>
            <li><a class="text-light-primary underline" href="/features/">Features</a></li>
            <li><a class="text-light-primary underline" href="/pricing/">Pricing &amp; plans</a></li>
            <li><a class="text-light-primary underline" href="/blog/">iPhone photo guides</a></li>
            <li><a class="text-light-primary underline" href="/faq/">FAQ &amp; help</a></li>
            <li><a class="text-light-primary underline" href="/download/">Download</a></li>
            <li><a class="text-light-primary underline" href="/privacy-on-device/">On-device privacy</a></li>
          </ul>
          <p data-design-text-token="body-lg" class="font-body text-body-lg text-light-on-surface-variant max-w-prose mt-4">中文页面：<a class="text-light-primary underline" href="/zh-cn/">首页</a> · <a class="text-light-primary underline" href="/zh-cn/features/">功能</a> · <a class="text-light-primary underline" href="/zh-cn/blog/">照片整理指南</a> · <a class="text-light-primary underline" href="/zh-cn/faq/">常见问题</a> · <a class="text-light-primary underline" href="/zh-cn/download/">下载</a></p>
          <div class="flex flex-wrap items-center gap-gutter-md pt-gutter-lg">
            <a href="/" class="inline-flex items-center justify-center gap-gutter-sm min-h-[48px] px-gutter-lg py-3 rounded-full bg-mascot-ink text-light-on-primary shadow-md transition-colors duration-state-change hover:bg-light-primary">
              <span class="material-symbols-outlined text-[20px]" aria-hidden="true" data-icon="home"></span>
              <span data-design-text-token="label-lg" class="font-label text-label-lg">Back to home</span>
            </a>
            <a href="/blog/" class="inline-flex items-center justify-center gap-gutter-sm min-h-[48px] px-gutter-lg py-3 rounded-full bg-light-surface-container-lowest text-light-on-surface border border-light-outline-variant transition-colors duration-state-change hover:bg-light-surface-container-low">
              <span data-design-text-token="label-lg" class="font-label text-label-lg">Browse the guides</span>
            </a>
          </div>
        </section>
      </main>"""
        html = re.sub(r'<main id="top".*?</main>', lambda m: main, home, count=1, flags=re.S)
        html = rewrite_links(html, "index.html", "en")
        html = upsert_head(
            html,
            title="%s | MeowStash" % heading,
            description=lead,
            path="/",
            jsonld=jsonld["en"]["home"].strip(),
            og_image="/assets/img/og-card.jpg",
            priority=META["en"]["home"]["priority"],
            lang="en",
        )
        # An error page must never be indexed; the home-page canonical and
        # hreflang pair it inherited would claim it IS the home page.
        html = html.replace(
            '<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">',
            '<meta name="robots" content="noindex, follow">', 1)
        html = re.sub(r'\s*<link rel="canonical"[^>]*>', "", html, count=1)
        html = re.sub(r'\s*<link rel="alternate" hreflang="[^"]*"[^>]*>', "", html)
        html = inject_analytics(html, fname)
        html = inject_google_tag(html, fname)
        html = _absolutize(html)
        html = swap_png_to_webp(html)
        (DIST / fname).write_text(html, encoding="utf-8")

    # --- Markdown content pages -------------------------------------------
    #
    # A content page is a Markdown file under content/, rendered into the
    # same shell the hand-written pages use.  It goes through the same
    # head injection, the same analytics and footer links, and it lands
    # in the sitemap, so a content page is indistinguishable from a
    # hand-written one to a crawler.
    content_pages = _content_pages()
    for page in content_pages:
        lang = page["lang"]
        meta = page["meta"]
        route = page["route"]
        out_name = route_to_out(route)
        built = (ROOT / "build" / "content" / lang / page["section"]
                 / page["slug"] / "index.html")
        html = built.read_text(encoding="utf-8")
        other = (f"/zh-cn/{page['section']}/{page['slug']}/"
                 if lang == "en"
                 else f"/{page['section']}/{page['slug']}/")
        html = rewrite_links(html, out_name, lang, other, route)
        if lang.startswith("zh"):
            html = localize_config(html)
        updated = _page_updated(page["path"])
        html = upsert_head(
            html,
            title=meta.get("title", ""),
            description=meta.get("description", ""),
            path=route,
            jsonld=_content_jsonld(page, updated),
            og_image="/assets/img/og-card.jpg",
            priority="0.7",
            lang=lang,
            updated=updated,
            og_type="article",
            published=updated,
        )
        html = hide_icon_ligatures(html)
        html = inject_lazy_images(html)
        html = inject_skip_link(html, lang)
        html = inject_analytics(html, out_name)
        html = inject_google_tag(html, out_name)
        html = inject_llms_links(html, out_name, lang)
        html = inject_content_links(html, out_name, lang)
        html = inject_legal_links(html, out_name, lang)
        html = inject_app_store_footer(html, lang)
        html = inject_updated_at(html, out_name, lang, updated)
        html = inject_blog_nav(html, out_name, lang)
        html = rebuild_footer(html, out_name, lang, updated)
        html = inject_responsive_images(html, out_name)
        html = optimize_lcp(html)
        html = swap_png_to_webp(html)
        out = DIST / out_name
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html, encoding="utf-8")
        print(f"  {route:44} <- {page['path'].relative_to(ROOT)}")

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

    # The content pages are part of the site, so they belong in the
    # sitemap too.  Their lastmod is the Markdown file's mtime, the same
    # rule as the hand-written pages.
    content_urls = []
    for page in content_pages:
        stamp = datetime.fromtimestamp(
            page["path"].stat().st_mtime, tz=timezone.utc).strftime("%Y-%m-%d")
        content_urls.append(
            f"  <url>\n    <loc>{rel_to_site(page['route'])}</loc>\n"
            f"    <lastmod>{stamp}</lastmod>\n"
            f"    <changefreq>monthly</changefreq>\n"
            f"    <priority>0.7</priority>\n  </url>")

    (DIST / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + urls + "\n" + "\n".join(content_urls) + "\n</urlset>\n", encoding="utf-8")

    # llms.txt is generated from the same registry so it can never drift
    (DIST / "llms.txt").write_text(build_llms_txt(), encoding="utf-8")

    print(f"\nBuilt {DIST}")


# --- metadata registry ----------------------------------------------------
META_EN = {
    "home": {
        "title": "iPhone Photo Organizer — Sort Photos Into Albums | MeowStash",
        "description": (
            "Organize photos on your iPhone and sort pictures into albums. "
            "MeowStash is a 100% on-device photo organizer: tap-to-file "
            "sorting, review queue, no cloud."),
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
        "title": "MeowStash Blog: iPhone Photo Tips, Albums & Cleanup",
        "description": (
            "Step-by-step iPhone photo guides: organizing a big camera roll, "
            "filing photos into albums, screenshot cleanup, and safe bulk "
            "cleanup with a review step."),
        "priority": "0.8",
    },
    "blog": {
        "title": "MeowStash Blog: iPhone Photo Tips & Guides",
        "description": (
            "Practical guides for organizing iPhone photos, cleaning up "
            "screenshots and duplicates, and keeping your camera roll tidy."),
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
            "在 iPhone 上整理照片，把照片分类进相册。MeowStash 是 100% 本地运行的"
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
        "title": "MeowStash 博客：iPhone 照片整理技巧、相册与清理",
        "description": (
            "一步步的 iPhone 照片整理指南：整理超大相机胶卷、把照片批量归入相册、"
            "清理截图，以及动手之前先复核一遍的安全批量清理流程。"),
        "priority": "0.8",
    },
    "blog": {
        "title": "MeowStash 博客：iPhone 照片整理技巧与指南",
        "description": (
            "实用的 iPhone 照片整理指南：清理截图与重复照片、整理大图库、"
            "把照片归档进相册。"),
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
            "MeowStash 隐私政策全文：无需注册账号、没有服务器、不上传照片。"
            "说明哪些内容只在本机处理、哪些数据从不收集，"
            "以及购买、支持邮件与第三方分析服务的处理方式。"),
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
        "blog": (
            "Practical iPhone photo organization guides: cleaning up "
            "screenshots and duplicates, sorting large libraries, and filing "
            "photos into albums."),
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
        "blog": (
            "实用的 iPhone 照片整理指南：清理截图和重复照片、整理大图库、"
            "把照片归档进相册。"),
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


_APPSTORE_RATING: dict | None = None
_APPSTORE_RATING_LOADED = False


def _appstore_rating() -> dict | None:
    """The app's real App Store rating, or None when it has none yet.

    Cached for the lifetime of the process so one build fetches once.
    The helper never raises: an offline build simply produces no rating.
    """
    global _APPSTORE_RATING, _APPSTORE_RATING_LOADED
    if _APPSTORE_RATING_LOADED:
        return _APPSTORE_RATING
    _APPSTORE_RATING_LOADED = True
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "tools"))
        import appstore_rating  # type: ignore
        _APPSTORE_RATING = appstore_rating.load(refresh=True)
    except Exception:
        _APPSTORE_RATING = None
    return _APPSTORE_RATING


def _app_node(lang: str = "en", page: str = "home", route: str | None = None,
              updated: str = "") -> str:
    """Structured data for the app itself.

    `route` is the canonical path of the page the node is embedded in.
    It matters: a validator compares the node's `url` with the page's
    canonical and hreflang.  Stamping the home page's URL on every page
    left 20 of the site's 22 pages claiming a `url` that was not their
    own, and the same for `inLanguage`, which listed both languages on
    every page instead of the one the page is actually written in.

    The app description and feature list are per-page; the app's own
    identity (name, download URL, screenshots) is the same everywhere.

    Google requires a rating (or a review) for the `SoftwareApplication`
    rich result, and the app currently has no App Store ratings at all.
    We therefore only declare `SoftwareApplication` when a real rating
    exists - `tools/appstore_rating.py` fetches it from the live store.
    Until then we emit a `WebSite` node, which carries the same facts but
    has no rating requirement, so we never publish invented ratings.
    """
    if route is None:
        route = ROUTES[page][1] if lang == "en" else ROUTES[page][2]
    if not updated:
        updated = _page_updated_by_key(lang, page)
    lang_code = "zh-CN" if lang == "zh-cn" else "en"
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
    rating = _appstore_rating()
    if rating is not None:
        # A real rating exists, so the Software App rich result is
        # eligible and we declare it with the required rating.
        return """    {
      "@type": "SoftwareApplication",
      "@id": "%s/#app",
      "name": "MeowStash: Photo Organizer",
      "alternateName": "MeowStash",
      "operatingSystem": "iOS",
      "applicationCategory": "MultimediaApplication",
      "url": "%s",
      "downloadUrl": "%s/download/",
      "installUrl": "%s/download/",
      "inLanguage": %s,
      "dateModified": "%s",
      "image": "%s/assets/img/og-card.jpg",
      "screenshot": [
        "%s/assets/img/screen-sort.webp",
        "%s/assets/img/screen-albums.webp",
        "%s/assets/img/screen-drawer.webp"
      ],
      "description": %s,
      "featureList": [
%s
      ],
      "aggregateRating": {
        "@type": "AggregateRating",
        "ratingValue": %s,
        "ratingCount": %d,
        "bestRating": 5,
        "worstRating": 1
      },
      "offers": {
        "@type": "Offer",
        "price": 0,
        "priceCurrency": "USD",
        "availability": "https://schema.org/InStock"
      },
      "softwareVersion": "1.0.0",
      "author": { "@id": "%s/#organization" },
      "publisher": { "@id": "%s/#organization" },
      "isPartOf": { "@id": "%s/#website" }
    }""" % (SITE + route,
           SITE, SITE,
           json.dumps([lang_code]),
           updated,
           SITE, SITE, SITE, SITE,
           json_str(desc),
           ",\n".join('        %s' % json_str(f) for f in features),
           rating["ratingValue"],
           int(rating["ratingCount"]),
           SITE, SITE, SITE)
    # No rating on the store yet, so the Software App rich result is not
    # eligible.  We describe the app with a WebSite node instead, which
    # has no rating requirement, rather than publishing a fake rating.
    return """    {
      "@type": "WebSite",
      "@id": "%s/#website",
      "name": "MeowStash: Photo Organizer",
      "alternateName": "MeowStash",
      "url": "%s",
      "inLanguage": %s,
      "dateModified": "%s",
      "description": %s,
      "publisher": { "@id": "%s/#organization" },
      "about": {
        "@type": "MobileApplication",
        "@id": "%s/#app",
        "name": "MeowStash: Photo Organizer",
        "alternateName": "MeowStash",
        "operatingSystem": "iOS",
        "applicationCategory": "MultimediaApplication",
        "url": "%s/download/",
        "downloadUrl": "%s/download/",
        "installUrl": "%s/download/",
        "image": "%s/assets/img/og-card.jpg",
        "featureList": [
%s
        ],
        "offers": {
          "@type": "Offer",
          "price": 0,
          "priceCurrency": "USD",
          "availability": "https://schema.org/InStock"
        },
        "softwareVersion": "1.0.0",
        "author": { "@id": "%s/#organization" },
        "publisher": { "@id": "%s/#organization" }
      }
    }""" % (SITE,
           SITE + "/",
           json.dumps([lang_code]),
           updated,
           json_str(desc),
           SITE,
           SITE,
           SITE, SITE, SITE,
           SITE,
           ",\n".join('        %s' % json_str(f) for f in features),
           SITE, SITE)


def _organization_node(lang: str = "en") -> str:
    """The site-wide Organization entity.

    Modelled on the way TanStack and WordPress.org do it: one node with a
    stable `@id`, referenced from every page by `@id` instead of being
    re-expanded.  Google reads the reference as the same entity on every
    page, so the publisher of a SoftwareApplication, the author of a
    BlogPosting and the owner of the WebSite are provably one thing.

    `sameAs` points at the profiles that identify the product, which is
    what lets a search engine connect the website, the App Store listing
    and the source repository.
    """
    return """    {
      "@type": "Organization",
      "@id": "%s/#organization",
      "name": "MeowStash",
      "url": "%s/",
      "logo": {
        "@type": "ImageObject",
        "@id": "%s/#organization-logo",
        "url": "%s/assets/img/app-icon-1024.webp",
        "contentUrl": "%s/assets/img/app-icon-1024.webp",
        "width": 1024,
        "height": 1024
      },
      "sameAs": [
        "https://apps.apple.com/app/id6844024603",
        "https://github.com/ppgs8903/meowstash-photo-organizer"
      ]
    }""" % (SITE, SITE, SITE, SITE, SITE)


def _web_page_node(lang: str, page: str, route: str | None = None,
                   title: str = "", description: str = "",
                   updated: str = "") -> str:
    """The page-level entity.

    A WebSite node describes the site; a WebPage node describes this
    particular document.  Without the WebPage, every page in the build
    carried the same WebSite identity and there was nothing in the
    structured data that tied a page to its own title, language or
    modification date -- the breadcrumb was the only page-scoped node.
    """
    if route is None:
        route = ROUTES[page][1] if lang == "en" else ROUTES[page][2]
    if not updated:
        updated = _page_updated_by_key(lang, page)
    if not title:
        title = META[lang].get(page, {}).get("title", "")
    if not description:
        description = PAGE_DESCRIPTIONS[lang].get(page, "")
    lang_code = "zh-CN" if lang == "zh-cn" else "en"
    return """    {
      "@type": "WebPage",
      "@id": "%s%s#webpage",
      "url": "%s%s",
      "name": %s,
      "description": %s,
      "inLanguage": %s,
      "dateModified": "%s",
      "isPartOf": { "@id": "%s/#website" },
      "publisher": { "@id": "%s/#organization" }
    }""" % (SITE, route, SITE, route,
           json_str(title), json_str(description),
           json.dumps([lang_code]), updated,
           SITE, SITE)


def _content_jsonld(page: dict, updated: str) -> str:
    """Structured data for a Markdown content page.

    A how-to page is an article, so it is described with `Article`
    rather than the `WebSite` node the product pages use.  It also gets
    the site-wide Organization entity and a WebPage, linked by `@id`,
    the same way the hand-written pages do.
    """
    lang = page["lang"]
    meta = page["meta"]
    route = page["route"]
    lang_code = "zh-CN" if lang == "zh-cn" else "en"
    title = meta.get("title", "")
    description = meta.get("description", "")

    article = """    {
      "@type": "Article",
      "@id": "%s%s#article",
      "url": "%s%s",
      "headline": %s,
      "name": %s,
      "description": %s,
      "inLanguage": %s,
      "dateModified": "%s",
      "datePublished": "%s",
      "author": { "@id": "%s/#organization" },
      "publisher": { "@id": "%s/#organization" },
      "mainEntityOfPage": { "@id": "%s%s#webpage" },
      "image": "%s/assets/img/og-card.jpg"
    }""" % (SITE, route, SITE, route,
           json_str(title), json_str(title), json_str(description),
           json.dumps([lang_code]), updated, updated,
           SITE, SITE, SITE, route, SITE)

    return _graph(
        _organization_node(lang),
        _app_node(lang, "blog", route=route, updated=updated),
        _web_page_node(lang, page["key"], route=route, title=title,
                       description=description, updated=updated),
        article,
        _breadcrumbs(route, title) if lang == "en" else _breadcrumbs_zh(route, title),
    )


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
      "@id": "%s%s#breadcrumb",
      "itemListElement": [
%s
      ]
    }""" % (SITE, route, ",\n".join(parts))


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
      "@id": "%s%s#breadcrumb",
      "itemListElement": [
%s
      ]
    }""" % (SITE, route, ",\n".join(parts))


def _graph(*nodes: str) -> str:
    return """{
  "@context": "https://schema.org",
  "@graph": [
%s
  ]
}""" % ",\n".join(n.strip() for n in nodes)


def _collection_page(route: str, label: str, items: list) -> str:
    """The guide index, described as a collection of its own pages.

    A directory page that lists its children in the markup but says
    nothing about them in the structured data gives a crawler less to
    work with than a page that does.  The ItemList below names every
    guide on the index, so the relationships between the index and the
    articles are stated in the data as well as in the links.
    """
    entries = []
    for i, (name, url) in enumerate(items, start=1):
        entries.append(
            '        { "@type": "ListItem", "position": %d, "name": "%s", "url": "%s%s" }'
            % (i, name, SITE, url))
    return """    {
      "@type": "CollectionPage",
      "name": "%s",
      "url": "%s%s",
      "isPartOf": { "@type": "WebSite", "@id": "%s/#website" },
      "breadcrumb": { "@id": "%s%s#breadcrumb" },
      "mainEntity": {
        "@type": "ItemList",
        "numberOfItems": %d,
        "itemListElement": [
%s
        ]
      }
    }""" % (label, SITE, route, SITE, SITE, route, len(items), ",\n".join(entries))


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
            ("Monthly subscription", "3.99", "/month",
             "Low-barrier entry, suited to users organising photos for a short period."),
            ("Quarterly subscription", "9.99", "/3 months",
             "Approx. $3.33 per month, about 17% cheaper than paying monthly."),
            ("Annual subscription", "24.99", "/year",
             "Approx. $2.08 per month, about 48% cheaper than paying monthly. "
             "Recommended plan."),
        ]
    else:
        offers = [
            ("月度订阅", "3.99", "/月",
             "低门槛体验，适合短期整理照片的用户。"),
            ("季度订阅", "9.99", "/3个月",
             "约 $3.33/月，比按月购买便宜约 17%。"),
            ("年度订阅", "24.99", "/年",
             "约 $2.08/月，比按月购买便宜约 48%。主推方案。"),
        ]
    items = []
    for name, price, period, desc in offers:
        # schema.org wants a bare number for `price` -- "$3.99" is a
        # string, not a Number, and a validator that checks the type
        # rejects the whole Offer.  The currency is carried by
        # priceCurrency, so the dollar sign is dropped here; the page
        # still shows "$3.99" to the reader.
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
        }""" % (json_str(name), json_str(desc), price, price,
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
        "blog": _graph(
            _breadcrumbs("/blog/", "Blog"),
            _collection_page(
                "/blog/", "Blog",
                _content_index("en")),
            _app_node("en", "blog"),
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
        "blog": _graph(
            _breadcrumbs_zh("/zh-cn/blog/", "博客"),
            _collection_page(
                "/zh-cn/blog/", "博客",
                _content_index("zh-cn")),
            _app_node("zh-cn", "blog"),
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

    # Every page carries the site-wide Organization and its own WebPage,
    # so the @id references inside the WebSite/Article nodes resolve on
    # the same page instead of pointing at nodes that only exist
    # elsewhere.  (Previously only the 14 content pages had them.)
    def _with_entity_nodes(graph: str, lang: str, key: str) -> str:
        extra = _organization_node(lang) + ",\n" + _web_page_node(lang, key)
        return graph.replace('"@graph": [\n',
                             '"@graph": [\n' + extra + ",\n", 1)

    en = {k: _with_entity_nodes(v, "en", k) for k, v in en.items()}
    zh = {k: _with_entity_nodes(v, "zh-cn", k) for k, v in zh.items()}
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
- **Languages:** English (the app ships in English; this website also has a
  Simplified Chinese version)
- **Device support:** iPhone
- **Monetization:** Free download with a free daily quota, plus optional
  MeowStash Plus via Apple In-App Purchase. Subscription only — there is no
  lifetime purchase.
- **App Store link:** https://apps.apple.com/app/id6844024603
- **Download page:** {u('/download/')}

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
- [How to Organize 20,000+ iPhone Photos]({u('/blog/')}): step-by-step
  workflow for sorting a very large photo library without lag
- [MeowStash vs Swipewipe & Slidebox]({u('/compare/')}): objective comparison
  on album sorting, review-queue safety, privacy, storage and pricing
- [100% On-Device Privacy]({u('/privacy-on-device/')}): how local photo
  indexing works with zero server uploads
- [Terms, Privacy & Subscription Terms]({u('/legal/')}): terms of use, privacy
  policy, and the MeowStash Plus subscription prices in USD
- [Best Photo Organizer Apps]({u('/best-photo-organizer/')}): how to choose a
  photo organizer app, and where MeowStash fits
- [Privacy Policy]({u('/privacy/')}): the full policy document

### Guides

{_llms_content_entries('en')}

### 简体中文

- [中文首页]({u('/zh-cn/')}): 产品介绍、核心能力与下载入口
- [功能]({u('/zh-cn/features/')}): 完整功能清单与使用场景
- [价格]({u('/zh-cn/pricing/')}): 免费版与 Plus 套餐、额度规则
- [常见问题与帮助中心]({u('/zh-cn/faq/')}): 17 条常见问题与横向对比
- [下载]({u('/zh-cn/download/')}): App Store 下载与应用预览
- [如何整理两万张 iPhone 照片]({u('/zh-cn/blog/')}): 大型照片库分步整理教程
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


def _llms_full_canonical_entries(lang: str) -> str:
    """The content pages, for the canonical-URL section of llms-full.txt.

    The knowledge base is the file an assistant reads when it needs the
    authoritative facts about the product.  A guide that exists but is
    not listed there is a page the assistant will not cite, so the
    entries are generated rather than written by hand.
    """
    pages = [p for p in _content_pages() if p["lang"] == lang]
    if not pages:
        return ""
    lines = []
    for page in pages:
        title = page["meta"].get("title", "")
        lines.append(f"- {title}: {SITE}{page['route']}")
    return "\n".join(lines)


def _content_index(lang: str) -> list:
    """The content pages of one language, as (title, route) pairs.

    Used for the guide index structured data and for the link list
    injected into the index page, so the two can never disagree about
    which guides exist.
    """
    out = []
    for page in _content_pages():
        if page["lang"] != lang:
            continue
        out.append((page["meta"].get("title", ""), page["route"]))
    return out


def _llms_content_entries(lang: str) -> str:
    """The content pages, as a list for llms.txt.

    llms.txt is the file an AI assistant reads when it is asked about
    the product.  A page that exists but is not listed there is a page
    the assistant will not know about, so the list is generated from
    the same source the pages are built from and can never drift.
    """
    pages = [p for p in _content_pages() if p["lang"] == lang]
    if not pages:
        return ""
    lines = []
    for page in pages:
        title = page["meta"].get("title", "")
        desc = page["meta"].get("description", "")
        lines.append(f"- [{title}]({SITE}{page['route']}): {desc}")
    return "\n".join(lines)


def build_llms_txt_zh() -> str:
    """The Chinese summary, served from /zh-cn/llms.txt.

    Kept inside the Chinese site so a reader (or crawler) on /zh-cn/ is
    never pointed back at the English root.
    """
    def u(path: str) -> str:
        return SITE + path

    return f"""# MeowStash - iPhone 照片整理

> MeowStash 是一款 100% 在 iPhone 本地运行的照片整理 App：把散乱的相机胶卷
> 整理进相册、把截图归类、快速管理庞大的本地图库。无需账号、不上传云端、
> 不占用额外存储。
>
> MeowStash does not find duplicate, similar or blurry photos, and it does
> not do AI tagging. It files photos into the albums you choose.
>
> MeowStash is a 100% on-device iPhone photo organizer app. No account, no cloud
> uploads, no duplicate storage.

## 关键信息

- **产品名称：** MeowStash: Photo Organizer（中文名：MeowStash 照片整理）
- **分类：** iOS 照片与视频整理 App
- **平台：** iOS（iPhone）
- **隐私：** 100% 本地处理，照片永不离开你的设备
- **账号：** 无需注册
- **App 语言：** 英文
- **设备支持：** iPhone
- **价格：** 免费下载并含每日免费额度，可选通过 Apple 内购订阅 MeowStash Plus。
  只有订阅，没有买断。
- **App Store 链接：** https://apps.apple.com/app/id6844024603
- **下载页面：** {u('/zh-cn/download/')}

## 核心功能

- 点击即归档：一边翻照片一边直接归入多个 iOS 相册
- 批量操作队列：先复核再统一确认，不满意可以取消
- 整理中一键收藏
- 执行前可撤销决定，外加 30 天 iOS「最近删除」安全保障
- 零额外存储占用：文件直接引用系统相册里的原图
- 截图归类：把还没处理的截图收进一个相册
- 每日免费额度 {u('/zh-cn/pricing/')}

## 页面

- [功能详解]({u('/zh-cn/features/')})
- [价格与额度状态]({u('/zh-cn/pricing/')})
- [常见问题与帮助中心]({u('/zh-cn/faq/')})
- [如何整理两万张 iPhone 照片]({u('/zh-cn/blog/')})
- [MeowStash vs Swipewipe vs Slidebox]({u('/zh-cn/compare/')})
- [100% 本地隐私架构]({u('/zh-cn/privacy-on-device/')})
- [使用条款、隐私政策与订阅条款]({u('/zh-cn/legal/')})
- [隐私政策]({u('/zh-cn/privacy/')})
- [最好的照片整理 App 推荐]({u('/zh-cn/best-photo-organizer/')})

## 使用指南

{_llms_content_entries('zh-cn')}

## 隐私与条款

- 照片完全在你的 iPhone 上处理。MeowStash 没有账号系统，也不做任何服务器上传。
- 所有订阅由 Apple 内购处理，退款由 Apple 处理。

## 机器可读

- [llms-full.txt]({u('/zh-cn/llms-full.txt')}): 完整产品知识库
- [sitemap.xml]({u('/sitemap.xml')}): 全部可收录 URL
"""


def site_page_count() -> int:
    """How many URLs the sitemap is expected to hold.

    The hand-written pages are two per route, and every Markdown
    content page adds one URL per language it exists in.  The CI
    assertions use this so a content page can never be published
    without also being in the sitemap.
    """
    return len(ROUTES) * len(LANGS) + len(_content_pages())


if __name__ == "__main__":
    main()
