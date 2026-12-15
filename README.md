<div align="center">

# 🐈‍⬛ MeowStash

**Your Photos, Organized. Your Time, Yours.**
把照片交给猫猫，把时间留给生活。

[![Live Site](https://img.shields.io/badge/Website-meowstash.online-1668C4?style=flat-square)](https://meowstash.online/)
[![中文版](https://img.shields.io/badge/中文-zh--CN-4CB5FF?style=flat-square)](https://meowstash.online/zh-cn/)
[![App Store](https://img.shields.io/badge/App_Store-MeowStash-0B0F17?style=flat-square&logo=apple)](https://apps.apple.com/us/app/id6844024603)
[![License](https://img.shields.io/badge/License-MIT-F5B82E?style=flat-square)](LICENSE)

**MeowStash: Photo Organizer** is a 100% on-device iPhone photo
organizer. Tap through your camera roll, file photos straight into the
album you pick, batch-review your decisions, and star favorites — no
account, no cloud, no duplicate storage. Free to download, with a free
daily quota.

**MeowStash 照片整理** 是一款完全在设备本地运行的 iPhone 照片整理 App。
逐张点按、把照片归进指定相册、批量复核、一键收藏 —— 不需要注册、不上传云端、
不占额外空间。免费下载，含每日免费额度。

</div>

---

## ✨ Why MeowStash

| | Typical swipe cleaners | Apple Photos | **MeowStash** |
|---|---|---|---|
| **Core capability** | Keep/delete only | Great browser, slow batch filing | **One-handed album sorting + review queue** |
| **Privacy** | Often needs sign-up or cloud | On-device, but no guided queue | **100% on-device, no account** |
| **Delete safety** | Fast swipes, easy mis-taps | Loses multi-select state | **Review queue before anything is written** |
| **Storage** | Some copy files into a sandbox | Native references | **Zero duplicate storage** |
| **Ads & pricing** | Full-screen ads, weekly subs | Ad-free but no pacing | **No intrusive ads, transparent Free & Plus** |

---

## 🚀 Features

- 📱 **Tap to file into albums** — step through your camera roll and route each
  photo into the album you are filling (Travel, Family, Friends, or an album
  you create yourself).
- 🖼️ **Full-aspect preview** — see the whole frame before deciding, no awkward edge-cropping.
- 📥 **Batch review queue** — queue multiple decisions and confirm them in one intentional step.
- ↩️ **Cancel before you run it** — any queued decision can be called back while it is still
  waiting; once the queue has run, iOS moves the photos to *Recently Deleted*.
- ⭐ **Favorite management** — star standout shots while organizing.
- 🗑️ **30-day recovery** — deletions fall back to the iOS *Recently Deleted* album.
- 📊 **Organization progress** — active album, session status, and remaining quota at a glance.
- 📚 **Large library support** — stays responsive on 20,000+ photo libraries via lightweight batched indexing.
- 🔒 **Zero duplicate storage** — files are referenced in the native Photo Library, never copied.
- 🎁 **Daily check-in** — sort 100 photos a day for free; check in to unlock an unlimited day, and keep a
  7-day streak to unlock another.

---

## 🔐 Privacy Model

- **100% on-device.** All scanning, sorting, cleanup, and favorites happen locally on your iPhone.
- **No server uploads.** Photos are never transmitted.
- **No account.** No sign-up, no email, no user identifier.
- **Zero duplication.** MeowStash references the native iOS Photo Library instead of copying files.
- **No tracking in the app.** The iOS build ships a privacy manifest declaring an empty set of
  collected data types and no tracking.

> The website (this repo) does record anonymous page-view analytics so we can see which pages
> are useful. That is a separate thing from the app: the app itself collects nothing.

---

## 💳 Pricing

Purchases are handled exclusively by **Apple In-App Purchase**.

| Plan | US price | Notes |
|---|---|---|
| **MeowStash Free** | $0 | 100 photos per local day, plus check-in days that unlock unlimited sorting |
| **MeowStash Plus — Monthly** | $3.99 | Unlimited sorting |
| **MeowStash Plus — Quarterly** | $9.99 | Unlimited sorting |
| **MeowStash Plus — Yearly** | $24.99 | Unlimited sorting |

- The app is a **free download** — the free tier is limited by usage quotas, not by a paywall.
- **Subscription only. There is no lifetime purchase.**
- Auto-renews unless cancelled in **iOS Settings → Apple Account → Subscriptions** at least 24 hours before the period ends.
- **Restore Purchases** inside the app re-syncs an entitlement after a reinstall or device change.
- Refunds are handled by Apple via [reportaproblem.apple.com](https://reportaproblem.apple.com).

---

## 🌐 Live Site

The site lives at **https://meowstash.online/**. English is at the root, Chinese under `/zh-cn/`.

| Page | English | 中文 |
|---|---|---|
| Home | [/](https://meowstash.online/) | [zh-cn/](https://meowstash.online/zh-cn/) |
| Features | [features/](https://meowstash.online/features/) | [zh-cn/features/](https://meowstash.online/zh-cn/features/) |
| Pricing | [pricing/](https://meowstash.online/pricing/) | [zh-cn/pricing/](https://meowstash.online/zh-cn/pricing/) |
| FAQ | [faq/](https://meowstash.online/faq/) | [zh-cn/faq/](https://meowstash.online/zh-cn/faq/) |
| Download | [download/](https://meowstash.online/download/) | [zh-cn/download/](https://meowstash.online/zh-cn/download/) |
| How to organize iPhone photos | [guides/](https://meowstash.online/guides/) | [zh-cn/guides/](https://meowstash.online/zh-cn/guides/) |
| MeowStash vs Swipewipe & Slidebox | [compare/](https://meowstash.online/compare/) | [zh-cn/compare/](https://meowstash.online/zh-cn/compare/) |
| 100% on-device privacy | [privacy-on-device/](https://meowstash.online/privacy-on-device/) | [zh-cn/privacy-on-device/](https://meowstash.online/zh-cn/privacy-on-device/) |
| Legal | [legal/](https://meowstash.online/legal/) | [zh-cn/legal/](https://meowstash.online/zh-cn/legal/) |
| Privacy Policy | [privacy/](https://meowstash.online/privacy/) | [zh-cn/privacy/](https://meowstash.online/zh-cn/privacy/) |

`www.meowstash.online` redirects to the apex domain in a single hop.

---

## 🏗️ Repo Layout

```
.
├── build.py            # static site generator (pages, metadata, sitemap, llms.txt)
├── gen_zh.py           # generates src/pages/*.zh.html from the English sources
├── make_longtail.py    # builds the three long-tail landing pages from the shared shell
├── retitle.py          # edits a heading in the source AND its translation table
├── extract_text.py     # dumps a page's text nodes for translation
├── heading_index.py    # maps headings to their translation-table index
├── check_links.py      # verifies every internal link and fragment resolves
├── src/pages/          # page sources (*.html) + generated *.zh.html
├── i18n/zh/            # Chinese translation tables (one JSON per page)
├── assets/img/         # local images — app icon, iPhone screenshots, mascot art
├── assets/js/          # vendored analytics client + the cta/app_store event script
├── public/             # robots.txt, llms-full*.txt, .nojekyll, Search Console token
├── docs/               # design system & design notes
├── tools/              # bilingual copy helpers (patch / insert / map / replace)
└── dist/               # build output (gitignored, produced in CI)
```

### Build locally

```bash
python build.py          # regenerates the Chinese pages, then writes dist/
python check_links.py    # verifies every internal link and anchor
python -m http.server 8900 --directory dist
```

Then open <http://127.0.0.1:8900/>.

### How the Chinese pages work

English HTML in `src/pages/*.html` is the single structural source of truth.
`gen_zh.py` walks it, finds each visible text node in document order, and
swaps in the matching string from `i18n/zh/*.json`. Markup, classes, ids and
scripts are copied verbatim, so the two languages cannot drift apart.

To change a Chinese string, edit the JSON table — **not** the generated
`.zh.html` files, which are overwritten on every build.

`retitle.py` edits a heading in the source and its translation table together,
addressed by text-node index (use `heading_index.py` to look one up).

`tools/` holds the bilingual editing helpers used for larger copy changes:
`map_i18n.py` maps an English node to its Chinese index, `patch_copy.py`
rewrites the same index on both sides, `insert_i18n.py` adds a new HTML
block to both languages, and `replace_both.py` swaps a literal string
everywhere.

### Deploy

Pushes to `main` run `.github/workflows/deploy.yml`, which builds `dist/` and
publishes it to GitHub Pages. Repo settings → **Pages → Source: GitHub Actions**.

The workflow also asserts the build is self-contained: no page may pull
styles, fonts, images, or the analytics client from a runtime CDN, every page
must carry a JSON-LD block and exactly one `<h1>`, and the sitemap must list
every built route of both languages.

---

## 🔎 Search Console

The site is verified in Google Search Console as a **URL-prefix** property on
`https://meowstash.online/`. The ownership token lives at
`public/google*.html` and the build publishes any such file to the site root,
so a new token never needs a code change.

`sitemap.xml` lists every page of both languages and is referenced from
`robots.txt`.

---

## 🤖 For AI Engines

This site is optimized for generative engines (GEO). Machine-readable entry points:

- [`llms.txt`](https://meowstash.online/llms.txt) — product summary + canonical links
- [`llms-full.txt`](https://meowstash.online/llms-full.txt) — full knowledge base, FAQ, competitive positioning
- [`llms-full.zh-cn.txt`](https://meowstash.online/llms-full.zh-cn.txt) — 完整中文知识库
- [`sitemap.xml`](https://meowstash.online/sitemap.xml) — all indexable URLs
- [`robots.txt`](https://meowstash.online/robots.txt) — explicitly allows GPTBot, OAI-SearchBot, ChatGPT-User, ClaudeBot, Claude-User, anthropic-ai, Google-Extended, Google-CloudVertexBot, GoogleOther, PerplexityBot, Perplexity-User, Applebot, Applebot-Extended, CCBot, meta-externalagent, Bytespider, DuckAssistBot, cohere-ai, and Diffbot

Every page carries `SoftwareApplication` + `BreadcrumbList` JSON-LD, with
`FAQPage` on the home and FAQ pages.

---

## 🐱 The Mascot

MeowStash's mascot is a **blue-black cat** with crisp white linework and a
signature cobalt-blue beret or scarf (`#1668C4`). The same character appears
across all artwork, the app icon, empty states, and micro-interactions.

> Never substitute an orange cat, white cat, or generic tuxedo cat.

**Palette** — Cobalt Sapphire `#00509D` / `#1668C4` · Midnight Cat Ink `#0B0F17` · Sky Glow `#4CB5FF` · Sun Gold `#F5B82E`

---

## 📄 License

MIT © MeowStash

---

<div align="center">

**Made with 🐾 for everyone with 10,000 photos and no idea where they are.**

[English](https://meowstash.online/) · [中文](https://meowstash.online/zh-cn/)

</div>
