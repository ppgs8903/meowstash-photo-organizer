---
name: "MeowStash Design System"
description: "Visual, product, and monetization design system for the MeowStash (喵藏) international iOS photo organizer website."
version: "1.0"
brand: "MeowStash"
platform: "Marketing, support, and account website for iOS App"
languages:
  - en
  - zh-CN
---

# MeowStash — Design System

## 1. Brand Identity

- **Brand (EN / ZH):** MeowStash / 喵藏
- **App Name (EN / ZH):** MeowStash: Photo Organizer / 喵藏照片整理
- **Tagline (EN):** Your Photos, Organized. Your Time, Yours.
- **Tagline (ZH):** 把照片交给猫猫，把时间留给生活。
- **Subtitle (EN / ZH):** Sort Photos into Albums / 轻松分类，整理相册
- **Bundle ID:** `com.meowstash.app`
- **URL Scheme:** `meowstash`
- **Website:** `https://meowstash.com` (English default `/en/`, Simplified Chinese `/zh-cn/`)
- **GitHub Repository:** `meowstash-website`
- **App Store Category:** Photo & Video
- **Core Visual Mascot:** A **blue-black cat** (`mascot-ink` `#0B0F17` fur with crisp white linework and a signature cobalt-blue beret or scarf `#1668C4`). Preserve this blue-black cat identity across all 3D artwork, app icons, empty states, and micro-interactions. Never substitute an orange cat, white cat, or generic tuxedo cat.

## Overview

MeowStash is a consumer iOS photo organization app—never a generic B2B SaaS dashboard, cloud storage locker, or speculative AI platform. The website blends **Apple HIG-inspired clarity** with **Linear/Arc/Raycast craft**: an expansive, sunlit ice-blue canvas (`#F6FAFE`) paired with deep midnight-navy ink (`#171C1F`), tactile frosted-glass surfaces, realistic iPhone device frames, and the expressive blue-black cat mascot guiding users as photos glide into neatly labeled albums.

Both light mode (default for marketing, pricing, help, and legal clarity) and dark mode (for immersive hero/feature showcases and OS-matched visitors) are supported as first-class polarities.

## Colors

The palette anchors on **Cobalt Sapphire** (`#00509D` / `#1668C4`), derived directly from the MeowStash app icon and iPhone UI, paired with **Midnight Cat Ink** (`#0B0F17`) for mascot contrast, **Sky Glow** (`#4CB5FF`) for album folder accents, and **Sun Gold** (`#F5B82E`) for celebratory highlights and favorites. All `on-<role>` pairs meet WCAG 2.2 AA contrast (≥ 4.5:1 for normal text, ≥ 3:1 for large text and UI shapes). Status colors are always paired with icons and text labels—never color alone.

```yaml
colors:
  mascot-ink: "#0B0F17"
  mascot-beret: "#1668C4"
  sky-glow: "#4CB5FF"
  sun-gold: "#F5B82E"
  success: "#12805C"
  on-success: "#FFFFFF"
  warning: "#B45309"
  on-warning: "#FFFFFF"
  info: "#00509D"
  on-info: "#FFFFFF"
  light:
    primary: "#00509D"
    on-primary: "#FFFFFF"
    primary-container: "#1668C4"
    on-primary-container: "#E1E9FF"
    secondary: "#4C6075"
    on-secondary: "#FFFFFF"
    secondary-container: "#CCE2FA"
    on-secondary-container: "#1D3245"
    tertiary: "#694B00"
    on-tertiary: "#FFFFFF"
    tertiary-container: "#886200"
    on-tertiary-container: "#FFE6BC"
    error: "#BA1A1A"
    on-error: "#FFFFFF"
    error-container: "#FFDAD6"
    on-error-container: "#93000A"
    background: "#F6FAFE"
    on-background: "#171C1F"
    surface: "#F6FAFE"
    surface-dim: "#D6DADE"
    surface-bright: "#FFFFFF"
    surface-container-lowest: "#FFFFFF"
    surface-container-low: "#F0F4F8"
    surface-container: "#EAEEF2"
    surface-container-high: "#E4E9ED"
    surface-container-highest: "#DFE3E7"
    on-surface: "#171C1F"
    surface-variant: "#DEE2F0"
    on-surface-variant: "#414752"
    outline: "#727783"
    outline-variant: "#C1C6D4"
    inverse-surface: "#2C3134"
    inverse-on-surface: "#EDF1F5"
    inverse-primary: "#A9C7FF"
  dark:
    primary: "#A9C7FF"
    on-primary: "#003063"
    primary-container: "#1668C4"
    on-primary-container: "#E1E9FF"
    secondary: "#B3C9E0"
    on-secondary: "#1D3245"
    secondary-container: "#374B5F"
    on-secondary-container: "#E8F2FF"
    tertiary: "#FABC33"
    on-tertiary: "#412D00"
    tertiary-container: "#886200"
    on-tertiary-container: "#FFE6BC"
    error: "#FFB4AB"
    on-error: "#690005"
    error-container: "#93000A"
    on-error-container: "#FFDAD6"
    background: "#0F1417"
    on-background: "#DFE3E7"
    surface: "#0F1417"
    surface-dim: "#0A0F12"
    surface-bright: "#353A3D"
    surface-container-lowest: "#0A0F12"
    surface-container-low: "#171C1F"
    surface-container: "#1B2023"
    surface-container-high: "#262B2E"
    surface-container-highest: "#313539"
    on-surface: "#DFE3E7"
    surface-variant: "#414752"
    on-surface-variant: "#C1C6D4"
    outline: "#8C919E"
    outline-variant: "#414752"
    inverse-surface: "#DFE3E7"
    inverse-on-surface: "#2C3134"
    inverse-primary: "#005DB6"
```

## Typography

A dual-sans + monospace pairing designed for bilingual English and Simplified Chinese clarity:
- **Headline / Display:** `Red Hat Text` — geometric, friendly, and crisp at large hero scales.
- **Body / UI:** `Instrument Sans` — neo-grotesque with open counters for effortless mobile reading and tabular numbers (`tabular-nums`) for quota counters and pricing.
- **Mono:** `Source Code Pro` — for configuration keys, bundle identifiers, and technical documentation.
- **Chinese Fallback Stack:** `"PingFang SC", "Noto Sans SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif` appended in CSS so Simplified Chinese punctuation, line wrapping, and mixed EN/ZH copy render naturally.

```yaml
typography:
  display-lg:
    fontFamily: "Red Hat Text"
    fontSize: 60px
    fontWeight: 700
    lineHeight: 66px
    letterSpacing: -1.5px
  display-lg-mobile:
    fontFamily: "Red Hat Text"
    fontSize: 32px
    fontWeight: 700
    lineHeight: 38px
    letterSpacing: -0.5px
  display-md:
    fontFamily: "Red Hat Text"
    fontSize: 44px
    fontWeight: 700
    lineHeight: 50px
    letterSpacing: -1px
  display-md-mobile:
    fontFamily: "Red Hat Text"
    fontSize: 28px
    fontWeight: 700
    lineHeight: 34px
    letterSpacing: -0.4px
  headline-lg:
    fontFamily: "Red Hat Text"
    fontSize: 36px
    fontWeight: 700
    lineHeight: 44px
    letterSpacing: -0.6px
  headline-lg-mobile:
    fontFamily: "Red Hat Text"
    fontSize: 24px
    fontWeight: 700
    lineHeight: 30px
    letterSpacing: -0.3px
  headline-md:
    fontFamily: "Red Hat Text"
    fontSize: 24px
    fontWeight: 600
    lineHeight: 32px
    letterSpacing: -0.3px
  headline-sm:
    fontFamily: "Red Hat Text"
    fontSize: 20px
    fontWeight: 600
    lineHeight: 28px
    letterSpacing: -0.2px
  title-lg:
    fontFamily: "Instrument Sans"
    fontSize: 18px
    fontWeight: 600
    lineHeight: 26px
    letterSpacing: 0px
  title-md:
    fontFamily: "Instrument Sans"
    fontSize: 16px
    fontWeight: 600
    lineHeight: 24px
    letterSpacing: 0px
  body-lg:
    fontFamily: "Instrument Sans"
    fontSize: 18px
    fontWeight: 400
    lineHeight: 28px
    letterSpacing: 0px
  body-md:
    fontFamily: "Instrument Sans"
    fontSize: 15px
    fontWeight: 400
    lineHeight: 24px
    letterSpacing: 0px
  body-sm:
    fontFamily: "Instrument Sans"
    fontSize: 13px
    fontWeight: 400
    lineHeight: 20px
    letterSpacing: 0.1px
  label-lg:
    fontFamily: "Instrument Sans"
    fontSize: 15px
    fontWeight: 600
    lineHeight: 20px
    letterSpacing: 0.1px
  label-md:
    fontFamily: "Instrument Sans"
    fontSize: 13px
    fontWeight: 600
    lineHeight: 18px
    letterSpacing: 0.2px
  label-sm:
    fontFamily: "Instrument Sans"
    fontSize: 11px
    fontWeight: 600
    lineHeight: 16px
    letterSpacing: 0.4px
  mono-sm:
    fontFamily: "Source Code Pro"
    fontSize: 13px
    fontWeight: 500
    lineHeight: 20px
    letterSpacing: 0px
```

## Layout & Spacing

The layout uses a **12-column responsive grid** on desktop (`1280px`–`1440px` max container `1200px` for marketing, `760px` max reading width for legal/guides) and collapses cleanly to **8 columns** on tablet (`768px`) and **4 columns** on mobile (`390px`). All spacing follows a strict **8px base grid** (with `4px` half-step).

- **Hero Viewport:** Desktop homepage hero occupies `85vh–100vh` (`min-h-[680px]`), spotlighting the H1, Download on the App Store CTA, Explore Features CTA, prominent iPhone device mockup, floating photo tiles sorting into albums, and the 3D blue-black cat mascot.
- **Mobile First-Class Rules:** Keep primary CTAs above the fold, stack hero columns intentionally, prevent horizontal overflow, simplify decorative layers, and maintain `44px × 44px` minimum tap targets.

```yaml
spacing:
  gutter-xs: 4px
  gutter-sm: 8px
  gutter-md: 16px
  gutter-lg: 24px
  gutter-xl: 32px
  section: 64px
  section-lg: 96px
  page-margin: 24px
```

## Elevation & Depth

Hierarchy relies on **tonal surface stepping** (`surface` → `surface-container-low` → `surface-container-lowest`) before borders. Floating navigation bars, iPhone overlays, and album chips may use restrained frosted glass (`backdrop-blur-md` with `85%` surface opacity) and soft blue-tinted ambient shadows (`0 12px 32px -8px rgba(0, 80, 157, 0.12)`). Never pair hairline borders with heavy drop shadows, and never use pure `#000000` backgrounds in dark mode.

## Shapes

Friendly, tactile iOS geometry: pill-shaped primary CTAs (`rounded-full`), generous Bento cards (`rounded-xl` / `24px`), iPhone hardware bezels (`rounded-2xl` / `32px`), and nested inner photo tiles stepped down in radius (`outer - padding`).

```yaml
rounded:
  sm: 8px
  DEFAULT: 12px
  md: 16px
  lg: 20px
  xl: 24px
  2xl: 32px
  full: 9999px
```

## Motion & Micro-interaction

Motion clarifies how MeowStash works—photos gliding smoothly from an unsorted stack into named album cards, subtle mascot ear/paw reactions, and crisp hover/press feedback. All motion respects `@media (prefers-reduced-motion: reduce)` by disabling parallax and continuous float while preserving instant state transitions. Animate only `transform`, `opacity`, and color—never layout properties.

```yaml
motion:
  state-change:
    duration: 120ms
    delay: 0ms
    timingFunction: ease-out
  surface-enter:
    duration: 280ms
    delay: 0ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
  surface-exit:
    duration: 180ms
    delay: 0ms
    timingFunction: cubic-bezier(0.3, 0, 1, 1)
  photo-sort:
    duration: 420ms
    delay: 0ms
    timingFunction: cubic-bezier(0.22, 1, 0.36, 1)
```

## Voice & Content Strategy

- **Tone:** Warm, reassuring, practical, lightly playful.
- **Concrete Benefits:** "Spend less time sorting photos." / "Put photos into albums that make sense to you." / "Undo any step with confidence."
- **Strict Honesty:** Never claim AI auto-tagging, cloud photo storage, fake App Store ratings, fake download counts, or unconfirmed free-trial/quota numbers. Use verb-first button labels (`Download on the App Store`, `Explore Features`, `Restore Purchases`, `Manage in Apple Settings`).

## Product & Monetization Rules

All quota, limit, and pricing values MUST be driven by a single centralized configuration source. Unconfirmed commercial fields remain `TBD`—never guessed or fabricated in UI copy.

| Config Key | Meaning | Confirmed Value |
|---|---|---|
| `FREE_QUOTA` | Free-plan included organizing quota | `TBD` |
| `PREMIUM_QUOTA` | Premium-plan quota or entitlement | `TBD` |
| `DAILY_LIMIT` | Daily operation limit, if applicable | `TBD` |
| `SESSION_LIMIT` | Per-session / per-round limit, if applicable | `TBD` |
| `FREE_TRIAL_DAYS` | Free-trial duration, if offered | `TBD` |
| `SUBSCRIPTION_PRICE_MONTHLY` | Monthly price and currency | `TBD` |
| `SUBSCRIPTION_PRICE_YEARLY` | Annual price and currency | `TBD` |
| `SUBSCRIPTION_PRICE_LIFETIME` | Lifetime price (display only if offered) | `TBD` |
| `APP_STORE_URL` | Official App Store listing URL | `TBD` |

- **Apple IAP Architecture:** Subscriptions use **Apple StoreKit 2 / In-App Purchase** inside the iOS app. Never present Stripe or direct web checkout as the primary subscription path. Internal identifiers (`meowstash_plus` subscription group, `com.meowstash.app.plus.*` product namespace) must NEVER appear in public-facing UI.
- **Required UX States:** Design distinct, honest components for: (A) Free normal usage, (B) Free quota running low, (C) Free quota exhausted, (D) Premium active, (E) Premium quota approaching limit (if applicable), (F) Subscription expired, (G) Purchase processing / succeeded / failed / cancelled, (H) Restore purchases succeeded, (I) Restore purchases failed.

## SEO, GEO & Localization Rules

- **Routes:** English at `/en/` (`/en/features/`, `/en/pricing/`, `/en/faq/`, `/en/help/`, `/en/guides/`, `/en/account/`, `/en/download/`, `/en/privacy/`, `/en/terms/`, `/en/eula/`, `/en/subscription-terms/`, `/en/refund/`, `/en/contact/`) and Simplified Chinese equivalents at `/zh-cn/`.
- **Technical SEO:** Unique `<title>` and `<meta name="description">`, single `<h1>` with logical `<h2>`/`<h3>` hierarchy, `canonical`, `hreflang="en"` & `hreflang="zh-CN"`, XML sitemap, `robots.txt`, breadcrumbs, and Schema.org (`Organization`, `WebSite`, `MobileApplication`, `BreadcrumbList`, `FAQPage`, `Article`) reflecting only verified data. No forced IP redirects.
- **GEO (AI Search Discoverability):** Clear, factual, self-contained answers for ChatGPT, Gemini, Perplexity, Copilot, DeepSeek, and Doubao covering what MeowStash is, how iPhone photo-to-album sorting works, pricing/quota rules, download steps, and privacy facts.

## Components

Component implementations live as individual HTML sticker sheet files in
`components/`. Each file contains the canonical, styled HTML components with
`<!-- COMPONENT: name -->` comment markers. Read each file before use.

- **Accordion** → `@components/accordion.html` — `accordion-single`, `accordion-group`
- **Badge** → `@components/badge.html` — `badge-numeric`, `badge-dot`
- **Button** → `@components/button.html` — `button-primary`, `button-icon`, `button-with-icon`
- **Card** → `@components/card.html` — `card-elevated`, `card-action`, `card-interactive`, `card-interactive-2`
- **Typography** → `@components/typography.html` — `typography-display`, `typography-body`, `typography-label`

## Do's and Don'ts

- **Do:** Keep the blue-black cat mascot central; use real iPhone screenshots (`uploads/image-*.png`) and authentic UI; keep `TBD` placeholders centralized for unconfirmed quotas/prices; pair all status colors with icons and text; support both `/en/` and `/zh-cn/`.
- **Don't:** Do not replace the blue-black cat; do not invent AI features, cloud claims, ratings, reviews, download numbers, or prices; do not use Stripe checkout for Apple IAP; do not expose `com.meowstash.app.plus.*` or `meowstash_plus` in UI; do not use arbitrary Tailwind hexes or generic classes.
