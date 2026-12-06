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
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / "src"
DIST = ROOT / "dist"
ASSETS = ROOT / "assets"

SITE = "https://ppgs8903.github.io/meowstash-photo-organizer"
BASE = "/meowstash-photo-organizer"

# --- page registry -------------------------------------------------------
# key -> (source file, output path, route path, breadcrumbs)
PAGES = {
    "home": ("home.html", "en/index.html", "/en/"),
    "features": ("features.html", "en/features/index.html", "/en/features/"),
    "pricing": ("pricing.html", "en/pricing/index.html", "/en/pricing/"),
    "faq": ("faq.html", "en/faq/index.html", "/en/faq/"),
    "download": ("download.html", "en/download/index.html", "/en/download/"),
}

NAV = [
    ("Features", "/en/features/"),
    ("Pricing", "/en/pricing/"),
    ("FAQ", "/en/faq/"),
    ("Download", "/en/download/"),
]


def rel_to_site(path: str) -> str:
    """Turn an internal route path into a site-absolute URL."""
    return SITE + path


def rewrite_links(html: str, out_name: str) -> str:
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

    return html


def upsert_head(html: str, *, title: str, description: str, path: str,
                jsonld: str, og_image: str, priority: str) -> str:
    """Replace the <title>/description/canonical/hreflang block and inject
    OG/Twitter/JSON-LD.  Everything is absolute."""
    canonical = rel_to_site(path)
    alt_en = canonical
    alt_zh = SITE + "/zh-cn/" + path[len("/en/"):]

    head_block = f"""  <title>{title}</title>
  <meta name="description" content="{description}">
  <link rel="canonical" href="{canonical}">
  <link rel="alternate" hreflang="en" href="{alt_en}">
  <link rel="alternate" hreflang="zh-CN" href="{alt_zh}">
  <link rel="alternate" hreflang="x-default" href="{alt_en}">
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="MeowStash">
  <meta property="og:locale" content="en_US">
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
    return html


def main() -> None:
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True)

    # copy static assets
    shutil.copytree(ASSETS / "img", DIST / "assets" / "img")
    for extra in ("robots.txt", "sitemap.xml", "llms.txt", "llms-full.txt",
                  ".nojekyll"):
        p = ROOT / "public" / extra
        if p.exists():
            shutil.copy(p, DIST / extra)

    for key, (src_name, out_name, route) in PAGES.items():
        html = (SRC / "pages" / src_name).read_text(encoding="utf-8")
        html = rewrite_links(html, out_name)
        html = upsert_head(
            html,
            title=META[key]["title"],
            description=META[key]["description"],
            path=route,
            jsonld=JSONLD[key].strip(),
            og_image="/assets/img/app-icon-1024.png",
            priority=META[key]["priority"],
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

    # 404 -> home copy so deep links land on a real page
    shutil.copy(DIST / "en" / "index.html", DIST / "404.html")

    # sitemap
    urls = "\n".join(
        f"  <url>\n    <loc>{rel_to_site(PAGES[k][2])}</loc>\n"
        f"    <changefreq>monthly</changefreq>\n"
        f"    <priority>{META[k]['priority']}</priority>\n  </url>"
        for k in PAGES)
    (DIST / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + urls + "\n</urlset>\n", encoding="utf-8")

    # llms.txt is generated from the same registry so it can never drift
    (DIST / "llms.txt").write_text(build_llms_txt(), encoding="utf-8")

    print(f"\nBuilt {DIST}")


# --- metadata registry ----------------------------------------------------
META = {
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


def _app_node() -> str:
    return """    {
      "@type": "SoftwareApplication",
      "name": "MeowStash: Photo Organizer",
      "alternateName": "喵藏",
      "operatingSystem": "iOS",
      "applicationCategory": "PhotographyApplication",
      "url": "%s/en/",
      "downloadUrl": "%s/en/download/",
      "installUrl": "%s/en/download/",
      "inLanguage": ["en", "zh-CN"],
      "image": "%s/assets/img/app-icon-1024.png",
      "screenshot": [
        "%s/assets/img/screen-sort.png",
        "%s/assets/img/screen-albums.png",
        "%s/assets/img/screen-drawer.png"
      ],
      "description": "MeowStash is a 100%% on-device iPhone photo and album organizer. Swipe photos into Travel, Family, Friends or custom albums, batch-review decisions, star favorites, and undo any swipe instantly.",
      "featureList": [
        "100%% on-device photo sorting with zero cloud uploads",
        "Swipe to file photos directly into multiple iOS albums",
        "Batch action queue with a review-before-confirm step",
        "One-tap favorite management while sorting",
        "Instant Undo plus 30-day iOS Recently Deleted safety",
        "Zero duplicate storage - files are referenced in the native library"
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
    }""" % (SITE, SITE, SITE, SITE, SITE, SITE, SITE)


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

JSONLD = {
    "home": _graph(
        _breadcrumbs("/en/", "Home"),
        _app_node(),
        _faq_page(HOME_FAQ),
    ),
    "features": _graph(
        _breadcrumbs("/en/features/", "Features"),
        _app_node(),
    ),
    "pricing": _graph(
        _breadcrumbs("/en/pricing/", "Pricing"),
        _app_node(),
    ),
    "faq": _graph(
        _breadcrumbs("/en/faq/", "FAQ & Help Center"),
        _app_node(),
        _faq_page(FAQ_QA),
    ),
    "download": _graph(
        _breadcrumbs("/en/download/", "Download"),
        _app_node(),
    ),
}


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

- [English Home]({u('/en/')}): product overview, core capabilities, download link
- [Features]({u('/en/features/')}): full capability breakdown and use cases
- [Pricing]({u('/en/pricing/')}): Free vs Plus plans and quota states
- [FAQ & Help Center]({u('/en/faq/')}): 16 FAQs and a side-by-side comparison
- [Download]({u('/en/download/')}): App Store download and app preview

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
