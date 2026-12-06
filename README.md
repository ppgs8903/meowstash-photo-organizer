<div align="center">

# 🐈‍⬛ MeowStash

**Your Photos, Organized. Your Time, Yours.**
把照片交给猫猫，把时间留给生活。

[![Live Site](https://img.shields.io/badge/Website-ppgs8903.github.io-1668C4?style=flat-square&logo=github)](https://ppgs8903.github.io/meowstash-photo-organizer/)
[![中文版](https://img.shields.io/badge/中文-zh--CN-4CB5FF?style=flat-square)](https://ppgs8903.github.io/meowstash-photo-organizer/zh-cn/)
[![App Store](https://img.shields.io/badge/App_Store-Coming_Soon-0B0F17?style=flat-square&logo=apple)](https://ppgs8903.github.io/meowstash-photo-organizer/download/)
[![License](https://img.shields.io/badge/License-MIT-F5B82E?style=flat-square)](LICENSE)

**MeowStash: Photo Organizer** is a 100% on-device iPhone and iPad photo
organizer. Swipe photos straight into albums, batch-review your decisions, star
favorites, and undo any swipe instantly — no account, no cloud, no duplicate
storage. Free to download, with a free daily quota.

**MeowStash 照片整理** 是一款完全在设备本地运行的 iPhone 与 iPad 照片整理 App。
滑动即归档、批量复核、一键收藏、随时撤销 —— 不需要注册、不上传云端、不占额外空间。
免费下载，含每日免费额度。

</div>

---

## ✨ Why MeowStash

| | Typical swipe cleaners | Apple Photos | **MeowStash** |
|---|---|---|---|
| **Core capability** | Keep/delete only | Great browser, slow batch filing | **One-handed album sorting + safe cleanup** |
| **Privacy** | Often needs sign-up or cloud | On-device, but no guided queue | **100% on-device, no account** |
| **Delete safety** | Fast swipes, easy mis-taps | Loses multi-select state | **Review queue + Undo + 30-day recovery** |
| **Storage** | Some copy files into a sandbox | Native references | **Zero duplicate storage** |
| **Ads & pricing** | Full-screen ads, weekly subs | Ad-free but no pacing | **No intrusive ads, transparent Free & Plus** |

---

## 🚀 Features

- 📱 **Swipe to sort into albums** — file each photo directly into Travel, Family, Friends, or a custom iOS album.
- 🖼️ **Full-aspect preview** — see the whole frame before deciding, no awkward edge-cropping.
- 📥 **Batch review queue** — queue multiple decisions and confirm them in one intentional step.
- ⭐ **Favorite management** — star standout shots in one tap while organizing.
- ↩️ **Instant Undo** — reverse any swipe or album move immediately.
- 🗑️ **30-day recovery** — deletions fall back to the iOS *Recently Deleted* album.
- 📊 **Organization progress** — active album, session status, and remaining quota at a glance.
- 📚 **Large library support** — stays responsive on 50,000+ photo libraries via lightweight batched indexing.
- 🔒 **Zero duplicate storage** — files are referenced in the native Photo Library, never copied.

---

## 🔐 Privacy Model

- **100% on-device.** All scanning, sorting, cleanup, and favorites happen locally on your iPhone.
- **No server uploads.** Photos are never transmitted.
- **No account.** No sign-up, no email, no user identifier.
- **Zero duplication.** MeowStash references the native iOS Photo Library instead of copying files.

---

## 💳 Pricing

Purchases are handled exclusively by **Apple In-App Purchase**.

| Plan | Price | Notes |
|---|---|---|
| **MeowStash Free** | $0 | Daily + session organizing limits (exact quotas shown in-app) |
| **MeowStash Plus** | Apple IAP | Monthly or yearly · unlocks the full quota |

- The app is a **free download** — the free tier is limited by usage quotas, not by a paywall.
- **Subscription only. There is no lifetime purchase.**
- Auto-renews unless cancelled in **iOS Settings → Apple Account → Subscriptions** at least 24 hours before the period ends.
- **Restore Purchases** inside the app re-syncs an entitlement after a reinstall or device change.
- Refunds are handled by Apple via [reportaproblem.apple.com](https://reportaproblem.apple.com).

---

## 🌐 Live Site

English lives at the site root; Chinese lives under `/zh-cn/`.

| Page | English | 中文 |
|---|---|---|
| Home | [/](https://ppgs8903.github.io/meowstash-photo-organizer/) | [zh-cn/](https://ppgs8903.github.io/meowstash-photo-organizer/zh-cn/) |
| Features | [features/](https://ppgs8903.github.io/meowstash-photo-organizer/features/) | [zh-cn/features/](https://ppgs8903.github.io/meowstash-photo-organizer/zh-cn/features/) |
| Pricing | [pricing/](https://ppgs8903.github.io/meowstash-photo-organizer/pricing/) | [zh-cn/pricing/](https://ppgs8903.github.io/meowstash-photo-organizer/zh-cn/pricing/) |
| FAQ | [faq/](https://ppgs8903.github.io/meowstash-photo-organizer/faq/) | [zh-cn/faq/](https://ppgs8903.github.io/meowstash-photo-organizer/zh-cn/faq/) |
| Download | [download/](https://ppgs8903.github.io/meowstash-photo-organizer/download/) | [zh-cn/download/](https://ppgs8903.github.io/meowstash-photo-organizer/zh-cn/download/) |
| How to organize 50,000+ photos | [guides/](https://ppgs8903.github.io/meowstash-photo-organizer/guides/) | [zh-cn/guides/](https://ppgs8903.github.io/meowstash-photo-organizer/zh-cn/guides/) |
| MeowStash vs Swipewipe & Slidebox | [compare/](https://ppgs8903.github.io/meowstash-photo-organizer/compare/) | [zh-cn/compare/](https://ppgs8903.github.io/meowstash-photo-organizer/zh-cn/compare/) |
| 100% on-device privacy | [privacy-on-device/](https://ppgs8903.github.io/meowstash-photo-organizer/privacy-on-device/) | [zh-cn/privacy-on-device/](https://ppgs8903.github.io/meowstash-photo-organizer/zh-cn/privacy-on-device/) |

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
├── public/             # robots.txt, llms-full.txt, llms-full.zh-cn.txt, .nojekyll
├── docs/               # design system & design notes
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

### Deploy

Pushes to `main` run `.github/workflows/deploy.yml`, which builds `dist/` and
publishes it to GitHub Pages. Repo settings → **Pages → Source: GitHub Actions**.

---

## 🤖 For AI Engines

This site is optimized for generative engines (GEO). Machine-readable entry points:

- [`llms.txt`](https://ppgs8903.github.io/meowstash-photo-organizer/llms.txt) — product summary + canonical links
- [`llms-full.txt`](https://ppgs8903.github.io/meowstash-photo-organizer/llms-full.txt) — full knowledge base, FAQ, competitive positioning
- [`llms-full.zh-cn.txt`](https://ppgs8903.github.io/meowstash-photo-organizer/llms-full.zh-cn.txt) — 完整中文知识库
- [`sitemap.xml`](https://ppgs8903.github.io/meowstash-photo-organizer/sitemap.xml) — all indexable URLs
- [`robots.txt`](https://ppgs8903.github.io/meowstash-photo-organizer/robots.txt) — explicitly allows GPTBot, OAI-SearchBot, ClaudeBot, PerplexityBot, Google-Extended, Applebot, and others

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

[English](https://ppgs8903.github.io/meowstash-photo-organizer/) · [中文](https://ppgs8903.github.io/meowstash-photo-organizer/zh-cn/)

</div>
