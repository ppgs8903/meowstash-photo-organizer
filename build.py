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
# key -> (source file, output path, route path)
EN_PAGES = {
    "home": ("home.html", "en/index.html", "/en/"),
    "features": ("features.html", "en/features/index.html", "/en/features/"),
    "pricing": ("pricing.html", "en/pricing/index.html", "/en/pricing/"),
    "faq": ("faq.html", "en/faq/index.html", "/en/faq/"),
    "download": ("download.html", "en/download/index.html", "/en/download/"),
}

# The Chinese pages are generated from the English sources by substituting a
# translation table, so the two languages can never drift structurally.
ZH_PAGES = {
    key: (src.replace(".html", ".zh.html"),
          out.replace("en/", "zh-cn/", 1),
          route.replace("/en/", "/zh-cn/", 1))
    for key, (src, out, route) in EN_PAGES.items()
}

LANGS = {"en": EN_PAGES, "zh-cn": ZH_PAGES}

NAV = [
    ("Features", "/en/features/"),
    ("Pricing", "/en/pricing/"),
    ("FAQ", "/en/faq/"),
    ("Download", "/en/download/"),
]


def rel_to_site(path: str) -> str:
    """Turn an internal route path into a site-absolute URL."""
    return SITE + path


def rewrite_links(html: str, out_name: str, lang: str) -> str:
    """Rewrite old relative .html links and local asset paths.

    Internal links use paths RELATIVE to the page's own directory. That keeps
    the site working unchanged whether it is served from
    ppgs8903.github.io/meowstash-photo-organizer/ (project Pages) or from the
    domain root once a CNAME is added -- an absolute /meowstash-photo-organizer
    prefix would 404 in the custom-domain case.
    """
    # depth of the page below the site root: en/ -> 1, en/faq/ -> 2
    depth = out_name.count("/")
    up = "../" * depth

    repl = {
        r"\.\./pricing-en/MeowStashPricing\.html": up + "en/pricing/",
        r"\.\./features-en/MeowStashFeatures\.html": up + "en/features/",
        r"\.\./faq-en/MeowStashFAQ\.html": up + "en/faq/",
        r"\.\./download-en/MeowStashDownload\.html": up + "en/download/",
        r"\.\./home-en/MeowStashHome\.html": up + "en/",
    }
    for pat, rep in repl.items():
        html = re.sub(pat, rep, html)

    # cross-page section anchors
    html = html.replace('href="../home-en/MeowStashHome.html#features"',
                        'href="' + up + 'en/#features"')
    html = html.replace('href="../home-en/MeowStashHome.html#download"',
                        'href="' + up + 'en/#download"')

    # local assets -> relative
    html = html.replace('src="assets/', 'src="' + up + "assets/")
    html = html.replace('src="../assets/', 'src="' + up + "assets/")

    # absolute site-prefixed links left over from an earlier build
    html = html.replace('"' + BASE + "/", '"')
    html = html.replace('href="/en/', 'href="' + up + 'en/')

    # point the language switcher at the real translated page
    other = "zh-cn" if lang == "en" else "en"
    html = html.replace('href="#zh-cn"', f'href="{up}{other}/"')
    html = html.replace('href="#en"', f'href="{up}{other}/"')

    # the old absolute meowstash.com locale links
    for old in (f"https://meowstash.com/{other}/", f"https://meowstash.com/en/",
                f"https://meowstash.com/zh-cn/"):
        html = html.replace(old, f"{up}{other}/")

    return html


def upsert_head(html: str, *, title: str, description: str, path: str,
                jsonld: str, og_image: str, priority: str,
                lang: str = "en") -> str:
    """Replace the <title>/description/canonical/hreflang block and inject
    OG/Twitter/JSON-LD.  Everything is absolute."""
    canonical = rel_to_site(path)
    if lang == "en":
        alt_en = canonical
        alt_zh = SITE + "/zh-cn/" + path[len("/en/"):]
        og_locale = "en_US"
        html_lang = "en"
    else:
        alt_zh = canonical
        alt_en = SITE + "/en/" + path[len("/zh-cn/"):]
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

    for lang, pages in LANGS.items():
        for key, (src_name, out_name, route) in pages.items():
            html = (SRC / "pages" / src_name).read_text(encoding="utf-8")
            html = rewrite_links(html, out_name, lang)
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
            print(f"  {route:24} <- src/pages/{src_name}")

    # root redirect to /en/
    (DIST / "index.html").write_text(
        '<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8">'
        '<meta http-equiv="refresh" content="0; url=' + BASE + '/en/">'
        '<link rel="canonical" href="' + SITE + '/en/">'
        '<title>MeowStash: Photo Organizer — Sort iPhone Photos into Albums</title>'
        '</head><body><p>Redirecting to <a href="' + BASE + '/en/">MeowStash</a>…</p>'
        '</body></html>',
        encoding="utf-8")

    # 404 -> a real page so deep links land on styled content. It lives at the
    # site root, so its relative links are rewritten for depth 0.
    html = (SRC / "pages" / "home.html").read_text(encoding="utf-8")
    html = rewrite_links(html, "index.html", "en")
    html = upsert_head(
        html,
        title=META["en"]["home"]["title"],
        description=META["en"]["home"]["description"],
        path="/en/",
        jsonld=JSONLD["en"]["home"].strip(),
        og_image="/assets/img/app-icon-1024.png",
        priority=META["en"]["home"]["priority"],
        lang="en",
    )
    (DIST / "404.html").write_text(html, encoding="utf-8")

    # sitemap
    urls = "\n".join(
        f"  <url>\n    <loc>{rel_to_site(pages[k][2])}</loc>\n"
        f"    <changefreq>monthly</changefreq>\n"
        f"    <priority>{META[lang][k]['priority']}</priority>\n  </url>"
        for lang, pages in LANGS.items() for k in pages)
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
}

META_ZH = {
    "home": {
        "title": "喵藏照片整理 — iPhone 照片滑动分类 App",
        "description": ("喵藏是一款 100% 本地运行的 iPhone 照片整理 App：滑动归档、"
                        "批量操作、一键收藏、随时撤销。不需要注册、不上传云端、不占额外空间。"),
        "priority": "1.0",
    },
    "features": {
        "title": "功能与能力 — 喵藏：隐私优先的 iPhone 照片整理工具",
        "description": ("了解喵藏的完整功能：100% 本地滑动归档、多相册管理、批量复核队列、"
                        "收藏管理、即时撤销，以及零额外存储占用。"),
        "priority": "0.9",
    },
    "pricing": {
        "title": "价格与额度说明 — 喵藏照片整理",
        "description": ("对比喵藏免费版与喵藏 Plus 套餐，了解 Apple 内购条款、"
                        "恢复购买方式，以及透明的额度规则。"),
        "priority": "0.8",
    },
    "faq": {
        "title": "常见问题、对比与隐私帮助中心 — 喵藏（100% 本地处理）",
        "description": ("关于喵藏 100% 本地照片整理、零存储占用、30 天最近删除安全保障、"
                        "五万张照片图库性能，以及 Apple 内购的详细解答。"),
        "priority": "0.9",
    },
    "download": {
        "title": "下载喵藏照片整理 for iPhone — App Store",
        "description": ("在 iPhone 上下载喵藏照片整理。100% 本地滑动归档，支持即时撤销，"
                        "不占用额外存储，无需注册账号。"),
        "priority": "0.9",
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
        ]
        prefix = "en"
    else:
        desc = ("喵藏照片整理是一款 100% 本地运行的 iPhone 照片与相册整理 App。"
                "滑动即可把照片归入旅行、家人、朋友或自定义相册，支持批量复核、"
                "一键收藏，并可随时撤销任意一次滑动。")
        features = [
            "100% 本地照片整理，零云端上传",
            "滑动即归档，可直接归入多个 iOS 相册",
            "批量操作队列，确认前可统一复核",
            "整理过程中一键收藏",
            "即时撤销，外加 30 天 iOS 最近删除安全保障",
            "零额外存储占用，直接引用系统相册文件",
        ]
        prefix = "zh-cn"
    return """    {
      "@type": "SoftwareApplication",
      "name": "MeowStash: Photo Organizer",
      "alternateName": "喵藏照片整理",
      "operatingSystem": "iOS",
      "applicationCategory": "PhotographyApplication",
      "url": "%s/%s/",
      "downloadUrl": "%s/%s/download/",
      "installUrl": "%s/%s/download/",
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
    }""" % (SITE, prefix, SITE, prefix, SITE, prefix, SITE, SITE, SITE, SITE,
           json_str(desc),
           ",\n".join('        %s' % json_str(f) for f in features))


def _breadcrumbs(route: str, label: str) -> str:
    items = [("Home", "/en/")]
    if route != "/en/":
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
]

HOME_FAQ_ZH = [
    ("喵藏是什么？",
     "喵藏照片整理是一款 iOS App，用滑动手势、批量操作、收藏和撤销来帮你把 iPhone "
     "照片整理进相册。"),
    ("整理操作可以撤销吗？",
     "可以。喵藏在整理界面直接提供撤销操作，让你随时退回上一步并调整分类选择。"),
    ("喵藏会把照片上传到服务器吗？",
     "不会。所有照片扫描、相册归档和清理都 100% 在你的 iPhone 本地完成。"
     "不需要注册账号，照片永远不会离开设备。"),
    ("如何恢复或取消订阅？",
     "购买通过 Apple 内购完成。在喵藏内点击「恢复购买」即可同步已有权益，"
     "或前往 iOS 设置 - Apple 账户 - 订阅进行管理或取消。"),
]

FAQ_QA_ZH = [
    ("喵藏会把照片上传到任何服务器吗？",
     "不会。所有照片扫描、相册归档和清理都 100% 在你的 iPhone 本地完成。"
     "不需要注册账号，照片永远不会离开设备。"),
    ("如果误滑删了重要照片怎么办？",
     "你可以随时点击撤销，被标记的照片在最终确认前会留在复核队列中。"
     "即使确认删除，文件也会进入 iOS 的「最近删除」相册保留 30 天，随时可以找回。"),
    ("把照片分类到相册会复制文件、占用额外空间吗？",
     "不会。喵藏直接在原生 iOS 照片库中整理照片，不复制任何文件，因此不占用任何额外存储空间。"),
    ("喵藏和普通的滑动清理类 App 有什么不同？",
     "大多数滑动清理工具只能保留或删除。喵藏把快速的单手相册归档与安全的杂项清理结合起来，"
     "让你既能整理有意义的回忆，也能释放存储空间。"),
    ("喵藏能处理五万张以上的大型照片库吗？",
     "可以。喵藏按时间线和分类以轻量批次索引加载照片，"
     "在五万张以上的照片库中也能流畅开始整理，不会长时间等待或崩溃。"),
    ("如何把照片整理到多个相册？",
     "使用相册标签页或相册选择抽屉，可以随时新建相册，或切换当前的目标相册，"
     "比如旅行、家人、朋友或每日收藏。"),
    ("喵藏支持批量整理和完整比例预览吗？",
     "支持。你可以把多个照片决策加入待处理列表，统一复核后再提交；"
     "每张照片都以完整比例显示，不会被裁切。"),
    ("使用喵藏需要注册账号吗？",
     "不需要。喵藏没有任何注册门槛，安装后即可在本地开始整理照片。"),
    ("喵藏的订阅是怎么运作的？",
     "喵藏 Plus 通过 Apple 内购购买，并从你的 Apple 账户扣费。"
     "免费版用户可以在 App 内显示的每日和单次会话额度内整理照片。"),
    ("重装 App 后如何恢复购买？",
     "打开喵藏，点击「恢复购买」，并使用与最初购买相同的 Apple 账户登录，"
     "即可重新同步已有的喵藏 Plus 权益。"),
    ("如何取消喵藏 Plus 订阅？",
     "可以。订阅默认自动续期，需在当前周期结束至少 24 小时前，"
     "通过 iOS 设置 - Apple 账户 - 订阅 手动取消。"),
    ("喵藏 Plus 如何申请退款？",
     "所有 App Store 扣费与退款请求都由 Apple 直接处理，"
     "请前往 reportaproblem.apple.com。完整政策请查阅订阅条款、隐私政策与 EULA。"),
]

JSONLD_EN = {
    "home": _graph(
        _breadcrumbs("/en/", "Home"),
        _app_node("en"),
        _faq_page(HOME_FAQ),
    ),
    "features": _graph(
        _breadcrumbs("/en/features/", "Features"),
        _app_node("en"),
    ),
    "pricing": _graph(
        _breadcrumbs("/en/pricing/", "Pricing"),
        _app_node("en"),
    ),
    "faq": _graph(
        _breadcrumbs("/en/faq/", "FAQ & Help Center"),
        _app_node("en"),
        _faq_page(FAQ_QA),
    ),
    "download": _graph(
        _breadcrumbs("/en/download/", "Download"),
        _app_node("en"),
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
}

JSONLD = {"en": JSONLD_EN, "zh-cn": JSONLD_ZH}


def build_llms_txt() -> str:
    def u(path: str) -> str:
        return SITE + path

    return f"""# MeowStash (喵藏) - iPhone Photo Organizer

> MeowStash is a 100% on-device iPhone photo organizer app that helps you sort
> photos into albums, clean up cluttered camera rolls, and manage a large photo
> library quickly and privately. No account, no cloud uploads, no duplicate
> storage.

## Key Facts

- **Product Name:** MeowStash: Photo Organizer (Chinese: 喵藏照片整理)
- **Category:** iOS Photo & Video organizer app
- **Platform:** iOS (iPhone)
- **Privacy:** 100% local processing; photos never leave the user's device
- **Account:** Not required
- **Languages:** English, Simplified Chinese
- **Monetization:** Free plan plus optional MeowStash Plus via Apple In-App Purchase
- **App Store link:** {u('/en/download/')}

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

- [English Home]({u('/en/')}): product overview, core capabilities, download link
- [Features]({u('/en/features/')}): full capability breakdown and use cases
- [Pricing]({u('/en/pricing/')}): Free vs Plus plans and quota states
- [FAQ & Help Center]({u('/en/faq/')}): 16 FAQs and a side-by-side comparison
- [Download]({u('/en/download/')}): App Store download and app preview

### 简体中文

- [中文首页]({u('/zh-cn/')}): 产品介绍、核心能力与下载入口
- [功能]({u('/zh-cn/features/')}): 完整功能清单与使用场景
- [价格]({u('/zh-cn/pricing/')}): 免费版与 Plus 套餐、额度规则
- [常见问题与帮助中心]({u('/zh-cn/faq/')}): 16 条常见问题与横向对比
- [下载]({u('/zh-cn/download/')}): App Store 下载与应用预览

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
