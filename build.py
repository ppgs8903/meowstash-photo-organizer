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

import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / "src"
DIST = ROOT / "dist"
ASSETS = ROOT / "assets"

SITE = "https://ppgs8903.github.io/meowstash-photo-organizer"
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


def rewrite_links(html: str, out_name: str, lang: str,
                  other_route: str = "/") -> str:
    """Rewrite internal links and local asset paths.

    Sources use ROOT-RELATIVE paths ("/pricing/", "/zh-cn/faq/").  At build
    time they are resolved to paths RELATIVE to the page's own directory, so
    the site works unchanged whether it is served from
    ppgs8903.github.io/meowstash-photo-organizer/ (project Pages) or from the
    domain root once a CNAME is added -- an absolute /meowstash-photo-organizer
    prefix would 404 in the custom-domain case.
    """
    up = "../" * out_depth(out_name)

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
                 "/guides/", "/compare/", "/privacy-on-device/"):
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

    # 5. the language switcher points at the same page in the other language
    html = html.replace('href="#zh-cn"', 'href="' + up + other_route.lstrip("/") + '"')
    html = html.replace('href="#en"', 'href="' + up + other_route.lstrip("/") + '"')

    # 6. resolve every remaining root-relative internal path to a relative one
    html = re.sub(r'href="/(?!/|https?:)([^"]*)"',
                  lambda m: 'href="' + up + m.group(1) + '"', html)

    # 6b. a section anchor only makes sense on the page that owns the section.
    # The header/footer shell is shared across every page, so on a page without
    # that section the link must point at the page that has it.
    present = set(re.findall(r'id="([^"]+)"', html))
    for anchor, route in (("features", "/features/"), ("faq", "/faq/"),
                          ("download", "/download/"), ("privacy", "/privacy-on-device/")):
        if anchor not in present:
            html = html.replace(f'href="#{anchor}"', f'href="{up}{route.lstrip("/")}"')

    # 7. drop the old site-prefix prefix if it ever shows up
    html = html.replace('"' + BASE + "/", '"')

    return html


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

    head_block = f"""  <title>{title}</title>
  <meta name="description" content="{description}">
  <link rel="canonical" href="{canonical}">
  <link rel="alternate" hreflang="en" href="{alt_en}">
  <link rel="alternate" hreflang="zh-CN" href="{alt_zh}">
  <link rel="alternate" hreflang="x-default" href="{alt_en}">
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="MeowStash">
  <meta property="og:locale" content="{og_locale}">
  <meta property="og:locale:alternate" content="{'zh_CN' if lang == 'en' else 'en_US'}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{description}">
  <meta property="og:image" content="{rel_to_site('/assets/img/app-icon-1024.png')}">
  <meta property="og:image:width" content="1024">
  <meta property="og:image:height" content="1024">
  <meta property="og:image:alt" content="MeowStash app icon: blue-black cat in a blue photo folder">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{title}">
  <meta name="twitter:description" content="{description}">
  <meta name="twitter:image" content="{rel_to_site('/assets/img/app-icon-1024.png')}">
  <meta name="twitter:image:alt" content="MeowStash app icon: blue-black cat in a blue photo folder">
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
    return html


def main() -> None:
    # Regenerate the Chinese pages from the English sources so a translated
    # page can never drift from its English counterpart.
    import subprocess
    subprocess.run([sys.executable, str(ROOT / "gen_zh.py")], check=True)

    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True)

    # copy static assets
    shutil.copytree(ASSETS / "img", DIST / "assets" / "img")
    for extra in ("robots.txt", "sitemap.xml", "llms.txt", "llms-full.txt",
                  "llms-full.zh-cn.txt", ".nojekyll"):
        p = ROOT / "public" / extra
        if p.exists():
            shutil.copy(p, DIST / extra)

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
            html = rewrite_links(html, out_name, lang, other_route)
            html = upsert_head(
                html,
                title=META[lang][key]["title"],
                description=META[lang][key]["description"],
                path=route,
                jsonld=JSONLD[lang][key].strip(),
                og_image="/assets/img/app-icon-1024.png",
                priority=META[lang][key]["priority"],
                lang=lang,
            )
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
        jsonld=JSONLD["en"]["home"].strip(),
        og_image="/assets/img/app-icon-1024.png",
        priority=META["en"]["home"]["priority"],
        lang="en",
    )
    (DIST / "404.html").write_text(html, encoding="utf-8")

    # sitemap
    urls = "\n".join(
        f"  <url>\n    <loc>{rel_to_site(en_route if lang == 'en' else zh_route)}</loc>\n"
        f"    <changefreq>monthly</changefreq>\n"
        f"    <priority>{META[lang][k]['priority']}</priority>\n  </url>"
        for lang in LANGS for k, (_src, en_route, zh_route) in ROUTES.items())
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
        "title": "MeowStash: Photo Organizer — Sort iPhone Photos into Albums",
        "description": ("MeowStash is a 100% on-device iPhone photo organizer: "
                        "swipe photos into albums, batch actions, favorites, and "
                        "instant Undo. No account, no cloud, no duplicate storage."),
        "priority": "1.0",
    },
    "features": {
        "title": "Features & Capabilities — MeowStash: Private iPhone Photo Organizer",
        "description": ("Explore MeowStash features: 100% on-device swipe sorting, "
                        "multiple albums, batch review queue, favorite management, "
                        "instant undo, and zero storage duplication."),
        "priority": "0.9",
    },
    "pricing": {
        "title": "Pricing & Quota States — MeowStash: Photo Organizer",
        "description": ("Compare MeowStash Free and MeowStash Plus plans, Apple "
                        "In-App Purchase terms, restore purchases guidance, and "
                        "transparent quota states."),
        "priority": "0.8",
    },
    "faq": {
        "title": "FAQ, Comparison & Privacy Help Center — MeowStash (100% On-Device)",
        "description": ("Answers on MeowStash 100% on-device photo organization, "
                        "zero storage duplication, 30-day Recently Deleted safety, "
                        "50,000+ photo library performance, and Apple IAP."),
        "priority": "0.9",
    },
    "download": {
        "title": "Download MeowStash: Photo Organizer for iPhone — App Store",
        "description": ("Download MeowStash: Photo Organizer on iPhone. Sort photos "
                        "into albums 100% on-device with instant Undo, zero storage "
                        "duplication, and no account required."),
        "priority": "0.9",
    },
    "guides": {
        "title": "How to Organize 50,000+ iPhone Photos Into Albums — MeowStash",
        "description": ("Step-by-step workflow for sorting a large iPhone photo "
                        "library into albums without lag. Batched on-device "
                        "indexing, batch review queue, instant undo, zero duplicate "
                        "storage."),
        "priority": "0.8",
    },
    "compare": {
        "title": "MeowStash vs Swipewipe & Slidebox — Photo Organizer Comparison",
        "description": ("Objective comparison of MeowStash, Swipewipe and Slidebox "
                        "on album sorting, undo safety, privacy, storage footprint "
                        "and pricing transparency."),
        "priority": "0.8",
    },
    "privacy": {
        "title": "100% On-Device Photo Organization — No Cloud, No Uploads | MeowStash",
        "description": ("How MeowStash sorts iPhone photos entirely on-device: no "
                        "account, no server, no uploads, and zero duplicate storage. "
                        "Works offline, with or without iCloud."),
        "priority": "0.8",
    },
}

META_ZH = {
    "home": {
        "title": "MeowStash 照片整理 — iPhone 照片滑动分类 App",
        "description": ("MeowStash 是一款 100% 本地运行的 iPhone 照片整理 App：滑动归档、"
                        "批量操作、一键收藏、随时撤销。不需要注册、不上传云端、不占额外空间。"),
        "priority": "1.0",
    },
    "features": {
        "title": "功能与能力 — MeowStash：隐私优先的 iPhone 照片整理工具",
        "description": ("了解MeowStash 的完整功能：100% 本地滑动归档、多相册管理、批量复核队列、"
                        "收藏管理、即时撤销，以及零额外存储占用。"),
        "priority": "0.9",
    },
    "pricing": {
        "title": "价格与额度说明 — MeowStash 照片整理",
        "description": ("对比MeowStash 免费版与MeowStash Plus 套餐，了解 Apple 内购条款、"
                        "恢复购买方式，以及透明的额度规则。"),
        "priority": "0.8",
    },
    "faq": {
        "title": "常见问题、对比与隐私帮助中心 — MeowStash（100% 本地处理）",
        "description": ("关于MeowStash 100% 本地照片整理、零存储占用、30 天最近删除安全保障、"
                        "五万张照片图库性能，以及 Apple 内购的详细解答。"),
        "priority": "0.9",
    },
    "download": {
        "title": "下载MeowStash 照片整理 for iPhone — App Store",
        "description": ("在 iPhone 上下载MeowStash 照片整理。100% 本地滑动归档，支持即时撤销，"
                        "不占用额外存储，无需注册账号。"),
        "priority": "0.9",
    },
    "guides": {
        "title": "如何整理五万张 iPhone 照片并分类进相册 — MeowStash",
        "description": ("批量整理超大 iPhone 照片库的分步教程。分批本地索引、批量复核队列、"
                        "即时撤销、零额外存储占用。"),
        "priority": "0.8",
    },
    "compare": {
        "title": "MeowStash vs Swipewipe vs Slidebox — 照片整理 App 对比",
        "description": ("客观对比MeowStash、Swipewipe 与 Slidebox 在相册整理、撤销安全、隐私、"
                        "存储占用和价格透明度上的差异。"),
        "priority": "0.8",
    },
    "privacy": {
        "title": "100% 本地照片整理 — 不上传云端 | MeowStash",
        "description": ("MeowStash 如何完全在本地整理 iPhone 照片：无需注册账号、没有服务器、"
                        "零上传，且不占用额外存储。离线可用，不依赖 iCloud。"),
        "priority": "0.8",
    },
}

META = {"en": META_EN, "zh-cn": META_ZH}


def _app_node(lang: str = "en") -> str:
    if lang == "en":
        desc = ("MeowStash is a 100% on-device iPhone photo and album organizer. "
                "Swipe photos into Travel, Family, Friends or custom albums, "
                "batch-review decisions, star favorites, and undo any swipe instantly.")
        features = [
            "100% on-device photo sorting with zero cloud uploads",
            "Swipe to file photos directly into multiple iOS albums",
            "Batch action queue with a review-before-confirm step",
            "One-tap favorite management while sorting",
            "Instant Undo plus 30-day iOS Recently Deleted safety",
            "Zero duplicate storage - files are referenced in the native library",
            "Works on iPhone and iPad",
            "Free download with a free daily quota - no lifetime purchase required",
        ]
        prefix = "en"
    else:
        desc = ("MeowStash 照片整理是一款 100% 本地运行的 iPhone 照片与相册整理 App。"
                "滑动即可把照片归入旅行、家人、朋友或自定义相册，支持批量复核、"
                "一键收藏，并可随时撤销任意一次滑动。")
        features = [
            "100% 本地照片整理，零云端上传",
            "滑动即归档，可直接归入多个 iOS 相册",
            "批量操作队列，确认前可统一复核",
            "整理过程中一键收藏",
            "即时撤销，外加 30 天 iOS 最近删除安全保障",
            "零额外存储占用，直接引用系统相册文件",
            "支持 iPhone 与 iPad",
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
      "image": "%s/assets/img/app-icon-1024.png",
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
        "name": "MeowStash"
      },
      "publisher": {
        "@type": "Organization",
        "name": "MeowStash"
      }
    }""" % (SITE, SITE, SITE, SITE, SITE, SITE, SITE,
           json_str(desc),
           ",\n".join('        %s' % json_str(f) for f in features))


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


import json


def json_str(s: str) -> str:
    return json.dumps(s, ensure_ascii=False)


HOME_FAQ = [
    ("What is MeowStash?",
     "MeowStash: Photo Organizer is an iOS app that helps you sort iPhone photos "
     "into albums using swipe gestures, batch actions, favorites, and undo."),
    ("Can I undo an organizing action?",
     "Yes. MeowStash includes an Undo action right in the organizing screen so you "
     "can step back and adjust your sorting choice."),
    ("Does MeowStash upload my photos to a server?",
     "No. All photo scanning, album sorting, and cleanup happen 100% on-device on "
     "your iPhone. No account is required and your photos never leave the device."),
    ("How do I restore or cancel a subscription?",
     "Purchases are processed by Apple In-App Purchase. Tap Restore Purchases "
     "inside MeowStash to sync an existing entitlement, or open iOS Settings - "
     "Apple Account - Subscriptions to manage or cancel."),
]

FAQ_QA = [
    ("Does MeowStash upload my photos to any server?",
     "No. All photo scanning, album sorting, and cleanup happen 100% on-device on "
     "your iPhone. No account is required, and your photos never leave your device."),
    ("What happens if I accidentally swipe to delete an important photo?",
     "You can tap Undo at any time, and marked photos stay in a review queue before "
     "final confirmation. Even after confirmation, deleted items go to your iOS "
     "Recently Deleted album for 30 days so you can recover them anytime."),
    ("Does sorting photos into albums duplicate files or take extra storage?",
     "No. MeowStash organizes photos directly within your native iOS Photo Library "
     "without copying files, so it uses zero duplicate storage space."),
    ("How is MeowStash different from basic swipe-to-delete photo cleaners?",
     "Most swipe cleaners only let you keep or delete. MeowStash combines fast "
     "one-handed album sorting with safe clutter cleanup so you can both organize "
     "meaningful memories and free up storage."),
    ("Can MeowStash handle large photo libraries with 50,000+ photos?",
     "Yes. MeowStash indexes and loads photos in lightweight batches by timeline "
     "and category, letting you start organizing smoothly without waiting minutes "
     "or crashing on 50,000+ photo libraries."),
    ("How do I sort photos into multiple albums?",
     "Use the Albums tab or album selector drawer to create new albums or switch "
     "your active destination album - such as Travel, Family, Friends, or Daily "
     "Favorites - at any time."),
    ("Does MeowStash support batch organizing and full-aspect preview?",
     "Yes. You can queue multiple photo decisions into your pending batch list and "
     "review them together before committing, and every photo is shown in full "
     "proportion without cropping."),
    ("Is a user account required to use MeowStash?",
     "No. MeowStash has no sign-up wall. You can start sorting photos locally as "
     "soon as you install it."),
    ("How does MeowStash manage subscriptions?",
     "MeowStash Plus is purchased through Apple In-App Purchase and billed to your "
     "Apple Account. Free plan users can organize within the daily and session "
     "limits shown inside the app."),
    ("How do I restore purchases after reinstalling the app?",
     "Open MeowStash and tap Restore Purchases while signed in to the same Apple "
     "Account. This re-syncs an existing MeowStash Plus entitlement."),
    ("Can I cancel my MeowStash Plus subscription?",
     "Yes. Subscriptions renew automatically unless cancelled in iOS Settings - "
     "Apple Account - Subscriptions at least 24 hours before the current period ends."),
    ("How do refunds work for MeowStash Plus?",
     "App Store refund requests are handled directly by Apple via "
     "reportaproblem.apple.com. Review our Subscription Terms, Privacy Policy, and "
     "EULA for the full policy text."),
    ("Does MeowStash work on iPad?",
     "Yes. MeowStash runs on iPad in compatibility mode, so you can continue "
     "sorting on a larger screen when you want to review many shots at once. The "
     "same on-device privacy model applies: nothing is uploaded, and photos are "
     "referenced in the native Photo Library rather than copied."),
]

HOME_FAQ_ZH = [
    ("MeowStash 是什么？",
     "MeowStash 照片整理是一款 iOS App，用滑动手势、批量操作、收藏和撤销来帮你把 iPhone "
     "照片整理进相册。"),
    ("整理操作可以撤销吗？",
     "可以。MeowStash 在整理界面直接提供撤销操作，让你随时退回上一步并调整分类选择。"),
    ("MeowStash 会把照片上传到服务器吗？",
     "不会。所有照片扫描、相册归档和清理都 100% 在你的 iPhone 本地完成。"
     "不需要注册账号，照片永远不会离开设备。"),
    ("如何恢复或取消订阅？",
     "购买通过 Apple 内购完成。在MeowStash 内点击「恢复购买」即可同步已有权益，"
     "或前往 iOS 设置 - Apple 账户 - 订阅进行管理或取消。"),
]

FAQ_QA_ZH = [
    ("MeowStash 会把照片上传到任何服务器吗？",
     "不会。所有照片扫描、相册归档和清理都 100% 在你的 iPhone 本地完成。"
     "不需要注册账号，照片永远不会离开设备。"),
    ("如果误滑删了重要照片怎么办？",
     "你可以随时点击撤销，被标记的照片在最终确认前会留在复核队列中。"
     "即使确认删除，文件也会进入 iOS 的「最近删除」相册保留 30 天，随时可以找回。"),
    ("把照片分类到相册会复制文件、占用额外空间吗？",
     "不会。MeowStash 直接在原生 iOS 照片库中整理照片，不复制任何文件，因此不占用任何额外存储空间。"),
    ("MeowStash 和普通的滑动清理类 App 有什么不同？",
     "大多数滑动清理工具只能保留或删除。MeowStash 把快速的单手相册归档与安全的杂项清理结合起来，"
     "让你既能整理有意义的回忆，也能释放存储空间。"),
    ("MeowStash 能处理五万张以上的大型照片库吗？",
     "可以。MeowStash 按时间线和分类以轻量批次索引加载照片，"
     "在五万张以上的照片库中也能流畅开始整理，不会长时间等待或崩溃。"),
    ("如何把照片整理到多个相册？",
     "使用相册标签页或相册选择抽屉，可以随时新建相册，或切换当前的目标相册，"
     "比如旅行、家人、朋友或每日收藏。"),
    ("MeowStash 支持批量整理和完整比例预览吗？",
     "支持。你可以把多个照片决策加入待处理列表，统一复核后再提交；"
     "每张照片都以完整比例显示，不会被裁切。"),
    ("使用MeowStash 需要注册账号吗？",
     "不需要。MeowStash 没有任何注册门槛，安装后即可在本地开始整理照片。"),
    ("MeowStash 的订阅是怎么运作的？",
     "MeowStash Plus 通过 Apple 内购购买，并从你的 Apple 账户扣费。"
     "免费版用户可以在 App 内显示的每日和单次会话额度内整理照片。"),
    ("重装 App 后如何恢复购买？",
     "打开MeowStash，点击「恢复购买」，并使用与最初购买相同的 Apple 账户登录，"
     "即可重新同步已有的MeowStash Plus 权益。"),
    ("如何取消MeowStash Plus 订阅？",
     "可以。订阅默认自动续期，需在当前周期结束至少 24 小时前，"
     "通过 iOS 设置 - Apple 账户 - 订阅 手动取消。"),
    ("MeowStash Plus 如何申请退款？",
     "所有 App Store 扣费与退款请求都由 Apple 直接处理，"
     "请前往 reportaproblem.apple.com。完整政策请查阅订阅条款、隐私政策与 EULA。"),
    ("MeowStash 支持 iPad 吗？",
     "可以。MeowStash 支持 iPad 兼容模式，当你想一次审阅大量照片时，可以在更大的屏幕上继续整理。"
     "同样的本地隐私模型同样适用：不会上传任何内容，照片是在原生照片图库中被引用而非复制。"),
]

# --- FAQ data for the long-tail pages -------------------------------------
GUIDES_FAQ = [
    ("How many photos can MeowStash handle?",
     "MeowStash is designed for large libraries and is tested with 50,000+ photo "
     "collections. Because it indexes in lightweight batches, performance stays "
     "stable as your library grows."),
    ("Will organizing 50,000 photos take up extra storage?",
     "No. MeowStash never copies your photos into its own sandbox. It references "
     "the files already in your native iOS Photo Library, so sorting a huge "
     "library adds zero duplicate storage."),
    ("Does sorting a large library work without internet?",
     "Yes. All indexing and sorting happens on your device. You can sort a 50,000 "
     "photo library in airplane mode — no upload, no server, no waiting."),
    ("Can I use MeowStash on an iPad?",
     "Yes. MeowStash runs on iPad in compatibility mode, so you can continue "
     "sorting a large library on a bigger screen when you need to review many "
     "shots at once."),
    ("What if I sort a photo into the wrong album?",
     "Undo it immediately. Every swipe and album move is reversible in one step, "
     "so a mistake on a 50,000 photo library costs you nothing."),
]

COMPARE_FAQ = [
    ("Is MeowStash free to download?",
     "Yes. MeowStash is free to download from the App Store and includes a free "
     "daily quota for sorting. MeowStash Plus is an optional subscription that "
     "raises the quota. There is no lifetime purchase."),
    ("Does MeowStash work offline?",
     "Yes. Everything happens on your device, so privacy holds whether you are on "
     "Wi-Fi or in airplane mode."),
    ("Will MeowStash slow down my phone or fill up storage?",
     "No. Photos are referenced in the native iOS Photo Library, never copied, so "
     "MeowStash adds no duplicate storage and no background upload traffic."),
    ("Can I try MeowStash on an iPad?",
     "Yes. MeowStash runs on iPad in compatibility mode, which is useful when you "
     "want to review many shots at once."),
]

PRIVACY_FAQ = [
    ("Does MeowStash upload my photos to a server?",
     "No. Sorting runs entirely on your device. MeowStash does not upload photos, "
     "thumbnails, or metadata to any backend."),
    ("Do I need an account to use MeowStash?",
     "No. There is no sign-up and no account at all. Install the app and start "
     "sorting."),
    ("Does MeowStash need iCloud to work?",
     "No. MeowStash reads and writes the local iOS Photo Library directly, so it "
     "works with iCloud Photo Library switched on or off."),
    ("Does sorting photos duplicate my files and use more storage?",
     "No. MeowStash references photos already in your Photo Library instead of "
     "copying them into an app sandbox, so organizing a library costs you zero "
     "extra storage."),
    ("Can I sort photos on an iPad?",
     "Yes. MeowStash runs on iPad in compatibility mode, and the same on-device "
     "privacy model applies there."),
]

GUIDES_FAQ_ZH = [
    ("MeowStash 最多能处理多少张照片？",
     "MeowStash 专为大型照片库设计，已在五万张以上的照片集合上验证。因为采用分批轻量索引，"
     "照片库不断增长时性能依然稳定。"),
    ("整理五万张照片会占用额外存储空间吗？",
     "不会。MeowStash 绝不会把照片复制进自己的沙盒目录，而是直接引用原生 iOS 照片图库中"
     "已有的文件，所以整理超大照片库的额外存储占用为零。"),
    ("整理大型照片库需要联网吗？",
     "不需要。所有索引与排序都在设备本地完成。你可以开着飞行模式整理五万张照片——"
     "不上传、无服务器、无需等待。"),
    ("我可以在 iPad 上使用MeowStash 吗？",
     "可以。MeowStash 支持 iPad 兼容模式，当你想一次审阅大量照片时，可以在更大的屏幕上"
     "继续整理。"),
    ("如果把照片分到了错误的相册怎么办？",
     "立即撤销。任何一次滑动或相册移动都能一步还原，因此在五万张照片的照片库里"
     "犯一个错误不会有任何损失。"),
]

COMPARE_FAQ_ZH = [
    ("MeowStash 可以免费下载吗？",
     "可以。MeowStash 可从 App Store 免费下载，并包含每日免费整理额度。MeowStash Plus 是可选的"
     "订阅，可提升额度。没有买断选项。"),
    ("MeowStash 可以离线使用吗？",
     "可以。所有处理都在设备本地完成，因此无论你用 Wi-Fi 还是飞行模式，"
     "隐私承诺都不受影响。"),
    ("MeowStash 会让手机变慢或占满存储吗？",
     "不会。照片是在原生 iOS 照片图库中被引用而非复制，所以MeowStash 不会产生重复存储，"
     "也没有后台上传流量。"),
    ("我可以在 iPad 上试用MeowStash 吗？",
     "可以。MeowStash 支持 iPad 兼容模式，当你想一次审阅大量照片时尤其方便。"),
]

PRIVACY_FAQ_ZH = [
    ("MeowStash 会把我的照片上传到服务器吗？",
     "不会。排序完全在你的设备上进行。MeowStash 不会向任何后端上传照片、缩略图或元数据。"),
    ("使用MeowStash 需要注册账号吗？",
     "不需要。完全没有注册流程，也没有账号。装好 App 就可以开始整理。"),
    ("MeowStash 需要依赖 iCloud 才能工作吗？",
     "不需要。MeowStash 直接读写本地 iOS 照片图库，因此无论 iCloud 照片图库开启还是关闭，"
     "都能正常使用。"),
    ("整理照片会复制文件、占用更多存储空间吗？",
     "不会。MeowStash 引用照片图库中已有的照片，而不是把照片复制进 App 沙盒目录，"
     "所以整理照片库的额外存储占用为零。"),
    ("我可以在 iPad 上整理照片吗？",
     "可以。MeowStash 支持 iPad 兼容模式，同样的本地隐私模型在 iPad 上同样适用。"),
]

JSONLD_EN = {
    "home": _graph(
        _breadcrumbs("/", "Home"),
        _app_node("en"),
        _faq_page(HOME_FAQ),
    ),
    "features": _graph(
        _breadcrumbs("/features/", "Features"),
        _app_node("en"),
    ),
    "pricing": _graph(
        _breadcrumbs("/pricing/", "Pricing"),
        _app_node("en"),
    ),
    "faq": _graph(
        _breadcrumbs("/faq/", "FAQ & Help Center"),
        _app_node("en"),
        _faq_page(FAQ_QA),
    ),
    "download": _graph(
        _breadcrumbs("/download/", "Download"),
        _app_node("en"),
    ),
    "guides": _graph(
        _breadcrumbs("/guides/", "How to Organize 50,000+ iPhone Photos"),
        _app_node("en"),
        _faq_page(GUIDES_FAQ),
    ),
    "compare": _graph(
        _breadcrumbs("/compare/", "MeowStash vs Swipewipe & Slidebox"),
        _app_node("en"),
        _faq_page(COMPARE_FAQ),
    ),
    "privacy": _graph(
        _breadcrumbs("/privacy-on-device/", "100% On-Device Privacy"),
        _app_node("en"),
        _faq_page(PRIVACY_FAQ),
    ),
}

JSONLD_ZH = {
    "home": _graph(
        _breadcrumbs_zh("/zh-cn/", "首页"),
        _app_node("zh-cn"),
        _faq_page(HOME_FAQ_ZH),
    ),
    "features": _graph(
        _breadcrumbs_zh("/zh-cn/features/", "功能"),
        _app_node("zh-cn"),
    ),
    "pricing": _graph(
        _breadcrumbs_zh("/zh-cn/pricing/", "价格"),
        _app_node("zh-cn"),
    ),
    "faq": _graph(
        _breadcrumbs_zh("/zh-cn/faq/", "常见问题与帮助中心"),
        _app_node("zh-cn"),
        _faq_page(FAQ_QA_ZH),
    ),
    "download": _graph(
        _breadcrumbs_zh("/zh-cn/download/", "下载"),
        _app_node("zh-cn"),
    ),
    "guides": _graph(
        _breadcrumbs_zh("/zh-cn/guides/", "如何整理五万张 iPhone 照片"),
        _app_node("zh-cn"),
        _faq_page(GUIDES_FAQ_ZH),
    ),
    "compare": _graph(
        _breadcrumbs_zh("/zh-cn/compare/", "MeowStash vs Swipewipe vs Slidebox"),
        _app_node("zh-cn"),
        _faq_page(COMPARE_FAQ_ZH),
    ),
    "privacy": _graph(
        _breadcrumbs_zh("/zh-cn/privacy-on-device/", "100% 本地隐私架构"),
        _app_node("zh-cn"),
        _faq_page(PRIVACY_FAQ_ZH),
    ),
}

JSONLD = {"en": JSONLD_EN, "zh-cn": JSONLD_ZH}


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
- **Device support:** iPhone and iPad (compatibility mode)
- **Monetization:** Free download with a free daily quota, plus optional
  MeowStash Plus via Apple In-App Purchase. Subscription only — there is no
  lifetime purchase.
- **App Store link:** {u('/download/')}

## Core Features

- **Swipe to sort into albums:** file each photo directly into Travel, Family,
  Friends or a custom iOS album with a single gesture.
- **Full-aspect preview:** see the whole frame before deciding, no edge cropping.
- **Batch review queue:** queue multiple decisions and confirm them in one
  intentional step.
- **Favorite management:** star standout shots in one tap while organizing.
- **Instant Undo:** reverse any swipe or album move immediately.
- **30-day recovery:** deletions fall back to the iOS Recently Deleted album.
- **Zero duplicate storage:** files are referenced in the native iOS Photo
  Library, never copied into an app sandbox.
- **Large library support:** handles 50,000+ photo libraries via lightweight
  batched indexing.

## Official Pages

### English

- [Home]({u('/')}): product overview, core capabilities, download link
- [Features]({u('/features/')}): full capability breakdown and use cases
- [Pricing]({u('/pricing/')}): Free vs Plus plans and quota states
- [FAQ & Help Center]({u('/faq/')}): 17 FAQs and a side-by-side comparison
- [Download]({u('/download/')}): App Store download and app preview
- [How to Organize 50,000+ iPhone Photos]({u('/guides/')}): step-by-step
  workflow for sorting a very large photo library without lag
- [MeowStash vs Swipewipe & Slidebox]({u('/compare/')}): objective comparison
  on album sorting, undo safety, privacy, storage and pricing
- [100% On-Device Privacy]({u('/privacy-on-device/')}): how local photo
  indexing works with zero server uploads

### 简体中文

- [中文首页]({u('/zh-cn/')}): 产品介绍、核心能力与下载入口
- [功能]({u('/zh-cn/features/')}): 完整功能清单与使用场景
- [价格]({u('/zh-cn/pricing/')}): 免费版与 Plus 套餐、额度规则
- [常见问题与帮助中心]({u('/zh-cn/faq/')}): 16 条常见问题与横向对比
- [下载]({u('/zh-cn/download/')}): App Store 下载与应用预览
- [如何整理五万张 iPhone 照片]({u('/zh-cn/guides/')}): 大型照片库分步整理教程
- [MeowStash vs Swipewipe vs Slidebox]({u('/zh-cn/compare/')}): 相册整理、撤销安全、
  隐私、存储与价格的客观对比
- [100% 本地隐私架构]({u('/zh-cn/privacy-on-device/')}): 本地照片索引如何做到
  零服务器上传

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
