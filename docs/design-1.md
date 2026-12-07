---
name: MeowStash Design System
description: Visual and product-design system for the MeowStash iOS photo organizer website.
version: 1.0
brand: MeowStash
platform: Marketing website for an iOS app
languages:
  - en
  - zh-CN
---

# MeowStash — Design System

## 1. Product and brand identity

**Brand:** MeowStash  
**Chinese brand name:** MeowStash  
**Product:** MeowStash: Photo Organizer  
**Chinese product name:** MeowStash 照片整理  
**Website:** `https://ppgs8903.github.io/meowstash-photo-organizer/`  
**Primary platform:** iOS  
**Primary website language:** English  
**Chinese locale:** `/zh-cn/`  
**English locale:** `/` (the site root)

**English tagline:** Your Photos, Organized. Your Time, Yours.  
**Chinese tagline:** 把照片交给猫猫，把时间留给生活。  
**English product descriptor:** Sort Photos into Albums  
**Chinese product descriptor:** 轻松分类，整理相册

MeowStash is an iPhone photo organization app. The website is the product's public-facing marketing, education, support, and trust destination. It is not a generic SaaS dashboard, cloud-storage service, or AI photo platform.

The brand mascot is a **blue-black cat**. Preserve this identity consistently in illustrations, 3D artwork, icons, and motion. Do not substitute an orange cat, a white cat, or a generic black-and-white cat.

## 2. Design goals

Create a visually distinctive, premium-feeling, modern website that makes the product immediately understandable and encourages visitors to download the iOS app.

Priorities, in order:

1. Explain the product within the first screen.
2. Show believable product UI and the photo-to-album organizing experience.
3. Build trust through clear privacy, subscription, support, and legal information.
4. Convert visitors to the official App Store listing.
5. Provide useful answers and educational content for search visitors.

The visual direction should feel expressive, polished, playful, and technology-forward, with a strong blue-black cat identity. It may use dimensional artwork, tasteful glass-like surfaces, layered photo tiles, subtle depth, and refined motion. Avoid visual clichés that make the site look like a generic AI startup.

Do not imply that the app uses AI, cloud processing, automatic recognition, or other capabilities unless those features are confirmed as shipped product functionality.

## 3. Visual direction and creative exploration

Explore a distinctive color system rather than starting from a fixed template or copying another product's palette. The selected system must:

- Make the blue-black cat mascot recognizable and visually integrated.
- Provide strong contrast and readable text.
- Work across light and dark surfaces if both are used.
- Feel cohesive across the marketing pages, pricing, support, and legal pages.
- Include accessible interactive states.

After choosing the visual direction, record the actual final color values in the token section below. Do not leave color tokens as vague descriptions in the completed implementation.

### Visual ingredients

Use these ingredients selectively:

- Large, confident hero composition.
- Realistic iPhone device mockups showing plausible MeowStash screens.
- Photo tiles moving into clearly named album cards.
- Blue-black cat mascot as a recognizable brand character.
- Layered cards, soft depth, restrained translucency, and subtle highlights.
- Small progress indicators and organizing-status details when they reflect real product behavior.
- Strong whitespace and clear visual hierarchy.

Avoid:

- Generic SaaS dashboard hero layouts.
- Generic stock photography as the primary product explanation.
- Excessive gradients, glows, blur, or glass effects that reduce legibility.
- Unrelated AI imagery such as neural networks, robots, or magic sparkles.
- Fake App Store ratings, reviews, download counts, awards, or customer logos.
- Fake product screenshots or controls that imply unshipped features.

## 4. Color tokens

The design exploration should determine the final palette. Once selected, replace every `TBD` with a real HEX value and use these tokens consistently.

| Token | Purpose | Final value |
|---|---|---|
| `color.brand.primary` | Main brand color | TBD |
| `color.brand.secondary` | Supporting brand color | TBD |
| `color.brand.accent` | Accent and emphasis | TBD |
| `color.brand.mascot` | Blue-black cat identity color | TBD |
| `color.background.page` | Main page background | TBD |
| `color.background.surface` | Cards and panels | TBD |
| `color.background.subtle` | Secondary sections | TBD |
| `color.text.primary` | Main text | TBD |
| `color.text.secondary` | Supporting text | TBD |
| `color.text.inverse` | Text on dark/strong surfaces | TBD |
| `color.border.default` | Standard borders | TBD |
| `color.state.success` | Success state | TBD |
| `color.state.warning` | Warning state | TBD |
| `color.state.error` | Error state | TBD |
| `color.state.info` | Informational state | TBD |

Color requirements:

- Meet WCAG AA contrast for normal text wherever practical.
- Never communicate status by color alone; pair color with labels or icons.
- Define hover, focus, active, disabled, and selected states.
- Keep the mascot's blue-black identity consistent even when adapting the palette.

## 5. Typography

Choose a contemporary, highly legible type system that supports English and Simplified Chinese.

Define and document:

- Display / hero typeface.
- Heading typeface.
- Body typeface.
- UI / numeric typeface.
- Chinese fallback stack.
- Font weights and line heights.

Typography principles:

- Hero headings should be short, distinctive, and easy to scan.
- Body copy should be comfortable on mobile.
- Use a clear H1–H3 hierarchy.
- Avoid overly condensed display fonts for long text.
- Ensure Chinese punctuation, line wrapping, and mixed-language text render naturally.

Suggested semantic scale (adapt to the chosen typeface):

| Token | Use |
|---|---|
| `type.display` | Homepage hero |
| `type.h1` | Page title |
| `type.h2` | Major section title |
| `type.h3` | Card and subsection title |
| `type.body.large` | Introductory copy |
| `type.body` | Main content |
| `type.body.small` | Supporting content |
| `type.label` | Buttons, tags, metadata |
| `type.caption` | Captions and legal metadata |

## 6. Layout, spacing, and shape

Use a consistent spacing scale and a responsive grid. Record final implementation values in code tokens.

Recommended principles:

- Wide desktop content container with a readable maximum width.
- Generous horizontal spacing on desktop.
- Compact, intentional spacing on mobile.
- Consistent section rhythm across all pages.
- Rounded cards and controls with a coherent radius scale.
- Borders and shadows should clarify hierarchy, not decorate every element.
- Keep long-form legal and help content at a comfortable reading width.

Define tokens for:

- Page max width.
- Desktop, tablet, and mobile gutters.
- Section vertical spacing.
- Card padding.
- Grid gaps.
- Small, medium, and large radii.
- Border widths.
- Elevation/shadow levels.

## 7. Website information architecture

The website is an iOS app marketing and support website. Keep the navigation focused and avoid making account features appear more mature than the actual backend.

### Public pages

- Home
- Features
- Pricing
- About
- FAQ
- Help Center
- Guides / Blog
- Download
- Contact

### Account and subscription pages

Design these only to the extent supported by the actual product and backend:

- Account
- Sign in
- Sign up
- Subscription status
- Purchase history
- Restore purchases guidance
- Manage subscription guidance
- Delete account

Do not invent web account functionality. If subscriptions are managed by Apple, explain that users manage or cancel them through their Apple account settings.

### Legal and trust pages

- Privacy Policy
- Terms of Use
- End User License Agreement (EULA)
- Subscription Terms
- Refund Policy
- Contact

Include a visible last-updated date and a readable table of contents on long legal pages. Legal copy must be supplied and reviewed as actual policy text; do not fabricate legal promises.

### Suggested routes

English:
- `/en/`
- `/en/features/`
- `/en/pricing/`
- `/en/about/`
- `/en/faq/`
- `/en/help/`
- `/en/guides/`
- `/en/contact/`
- `/en/download/`
- `/en/privacy/`
- `/en/terms/`
- `/en/eula/`
- `/en/subscription-terms/`
- `/en/refund/`

Chinese equivalents should live under `/zh-cn/`. Keep language switching on the equivalent page whenever that translation exists.

## 8. Homepage and page patterns

### Homepage hero

The hero should occupy approximately 85–100% of the first viewport on desktop, while remaining focused and usable on mobile.

Include:

- A clear H1 describing photo organization.
- A short supporting sentence.
- Primary CTA: **Download on the App Store**.
- Secondary CTA: **Explore Features**.
- A prominent iPhone mockup with believable product UI.
- Photo tiles visibly being sorted into multiple album cards.
- The blue-black cat mascot as a distinctive brand element.

The App Store URL must be supplied from the real listing. Until then, use a clearly marked configuration placeholder; never invent a URL.

### Features page

Explain only verified product capabilities. Candidate feature areas, subject to implementation verification:

- Organize photos.
- Sort photos into albums.
- Manage multiple albums.
- Swipe-based sorting.
- Batch actions.
- Favorite management.
- Undo and recovery.
- Organizing progress.

Use real app screenshots or accurate reconstructions based on the shipped UI. Do not display fake toggles or unsupported workflows.

### Pricing page

Provide a clear comparison of available plans only after commercial rules are confirmed. Pricing must be data-driven and easy to update without redesigning the page.

The page must explain, where applicable:

- What the free plan includes.
- What MeowStash Plus includes.
- Billing period and renewal terms.
- How to cancel.
- How to restore purchases.
- Where Apple subscription management happens.
- Refund guidance and links to the applicable policy.

Do not use Stripe or a website checkout flow for subscriptions if the product uses Apple In-App Purchase. The website may explain plans and link to the app, but purchases and restores must follow the actual iOS StoreKit flow.

### FAQ and Help Center

Organize answers by real user questions, including:

- How do I organize photos into albums?
- Can I organize photos into multiple albums?
- What happens when I undo an action?
- How do I restore a purchase?
- How do I manage or cancel a subscription?
- What are the free-plan limits?
- What happens when I reach a limit?
- Are my photos uploaded or stored remotely?

The final answer to privacy and photo-storage questions must match the shipped implementation and published Privacy Policy. Do not assume local-only or cloud behavior without verification.

### Guides / Blog

Create useful, original guides around real user needs, for example:

- How to organize thousands of photos on iPhone.
- How to sort photos into albums on iPhone.
- How to organize travel photos.
- How to build a simple family photo organization workflow.

Articles should be genuinely helpful, not keyword-stuffed.

## 9. Product quota and monetization rules

This section is part of the design system because quota rules affect pricing, onboarding, empty states, upgrade prompts, and user trust.

**Important source-of-truth rule:** The exact quota numbers and final commercial entitlements have not been confirmed in the available project decisions. Do not guess, infer, or silently choose values. Keep unknown values as `TBD` until the product owner supplies the final rules. All displayed values must come from one centralized product configuration or a trusted backend/config source, not duplicated page copy.

### Required configuration fields

| Key | Meaning | Confirmed value |
|---|---|---|
| `FREE_QUOTA` | Free-plan included organizing quota | TBD |
| `PREMIUM_QUOTA` | Premium-plan quota or entitlement | TBD |
| `DAILY_LIMIT` | Daily operation limit, if applicable | TBD |
| `SESSION_LIMIT` | Per-session / per-round limit, if applicable | TBD |
| `FREE_TRIAL_DAYS` | Free-trial duration, if offered | TBD |
| `SUBSCRIPTION_PRICE_MONTHLY` | Monthly price and currency | TBD |
| `SUBSCRIPTION_PRICE_YEARLY` | Annual price and currency | TBD |
| `SUBSCRIPTION_PRICE_LIFETIME` | Lifetime price, only if offered | TBD |
| `FREE_FEATURES` | Confirmed free-plan feature list | TBD |
| `PREMIUM_FEATURES` | Confirmed Premium feature list | TBD |
| `QUOTA_RESET_RULE` | Reset timing and timezone semantics | TBD |
| `QUOTA_CONSUMPTION_RULE` | What action consumes quota | TBD |
| `UNDO_QUOTA_RULE` | Whether undo restores quota | TBD |
| `FAILED_ACTION_QUOTA_RULE` | Whether failed actions consume quota | TBD |
| `RESTORE_PURCHASE_RULE` | Entitlement restoration behavior | TBD |
| `UPGRADE_EFFECTIVE_RULE` | When an upgrade takes effect | TBD |
| `DOWNGRADE_EFFECTIVE_RULE` | When a downgrade takes effect | TBD |

Do not present `PREMIUM_QUOTA` as unlimited unless the product rules explicitly confirm unlimited usage.

### Required quota UX states

Design reusable, consistent components for the states that the final product actually supports:

1. **Normal usage:** Show remaining quota only if users need it to understand their plan.
2. **Quota running low:** Explain the remaining amount and what happens next. Avoid alarmist language.
3. **Quota exhausted:** State clearly that the current limit has been reached and explain the next available action.
4. **Premium active:** Show the actual active entitlement without overstating benefits.
5. **Subscription expired:** Explain the current plan state and the supported renewal or purchase path.
6. **Purchase pending:** Show a neutral pending state; do not claim success before StoreKit confirms it.
7. **Purchase succeeded:** Show confirmation only after verified purchase completion.
8. **Purchase failed or cancelled:** Explain the outcome and provide a retry path where supported.
9. **Restore in progress / restored / failed:** Provide distinct, truthful states.
10. **Network or configuration unavailable:** Avoid displaying guessed quota values; show a safe fallback message.

### Quota copy rules

- Use exact values from configuration.
- State the unit clearly (photos, actions, sessions, or another confirmed unit).
- Explain when and how limits reset, only if confirmed.
- Do not imply that deleting photos, undoing actions, or reinstalling resets quota unless the actual rules say so.
- Do not create artificial urgency or dark patterns.
- Do not hide renewal, billing, or cancellation information.
- Do not label a plan “free forever” unless that promise is approved.
- Do not claim a free trial unless one is actually configured and available.

### Subscription identifiers (internal only)

The following identifiers are implementation references and must never appear in public-facing UI:

- Subscription group: `meowstash_plus`
- Product ID namespace: `com.meowstash.app.plus.*`

Do not assume that monthly, yearly, or lifetime products have all been created or approved. Display only products confirmed in App Store Connect and available to the app.

### Apple In-App Purchase requirements

- Use Apple IAP / StoreKit for in-app subscription purchases.
- Do not design a Stripe checkout or direct web-payment path for these subscriptions unless the product owner explicitly changes the business model and applicable platform rules are reviewed.
- Clearly explain auto-renewal and billing terms where applicable.
- Provide restore-purchase guidance.
- Direct users to Apple's subscription management flow when they need to manage or cancel an Apple-billed subscription.
- Never fabricate prices, trial periods, renewal periods, or refund guarantees.

## 10. Components and interaction patterns

Create a consistent component library for:

- Header / navigation.
- Mobile navigation.
- Language switcher.
- Primary and secondary buttons.
- App Store download CTA.
- Feature cards.
- iPhone mockup frames.
- Album cards and photo tiles.
- Mascot artwork containers.
- Pricing plan cards.
- Plan comparison tables.
- Quota status indicators.
- Upgrade prompts.
- FAQ accordions.
- Article cards.
- Form fields and validation messages.
- Empty, loading, success, warning, and error states.
- Footer and legal navigation.

Every interactive control must have visible hover, focus, pressed, disabled, and (where relevant) selected states. Use semantic controls and keyboard-accessible interactions.

## 11. Motion design

Motion should make the photo organization concept easier to understand, not distract from it.

Suitable motion:

- Photo tiles gently moving into album cards.
- Subtle mascot reactions.
- Hero depth and restrained parallax.
- Scroll-triggered section entrances.
- Small hover and press feedback.
- Pricing-period transitions.
- FAQ expand/collapse transitions.
- Smooth page transitions where they do not harm navigation.

Requirements:

- Respect `prefers-reduced-motion`.
- Provide a reduced-motion experience with no essential information lost.
- Avoid continuous motion that competes with reading.
- Avoid heavy animation libraries or effects that harm Core Web Vitals.
- Do not animate controls in ways that imply unsupported app behavior.

## 12. Responsive behavior

Design and verify at these representative widths:

- Desktop: 1440 px.
- Laptop: 1280 px.
- Tablet: 768 px.
- Mobile: 390 px.

Mobile is a first-class experience, not a compressed desktop layout.

On mobile:

- Keep the main CTA easy to find.
- Stack hero content intentionally.
- Ensure iPhone mockups remain legible without overflowing.
- Simplify decorative layers.
- Keep navigation and language switching usable.
- Make pricing comparisons readable; use stacked plan cards or a carefully designed comparison interaction.
- Prevent horizontal scrolling.
- Maintain comfortable tap targets.

## 13. Accessibility and usability

- Target WCAG 2.2 AA where practical.
- Use semantic landmarks and heading order.
- Ensure keyboard navigation and visible focus indicators.
- Provide meaningful alt text for product and mascot imagery.
- Do not put essential text inside images.
- Pair status colors with text or icons.
- Support reduced motion.
- Maintain sufficient contrast in all themes and states.
- Ensure forms have labels, clear validation, and understandable error messages.

## 14. SEO, internationalization, and GEO

### Technical SEO

- Give every indexable page a unique title and meta description.
- Use one clear H1 per page and a logical H2/H3 hierarchy.
- Use semantic HTML and descriptive internal links.
- Add canonical URLs.
- Add `hreflang` for English and Simplified Chinese equivalents.
- Maintain `/` (English, the site root) and `/zh-cn/` language paths.
- Generate XML sitemap and a correct `robots.txt`.
- Add descriptive image alt text and optimize image sizes.
- Use structured data only when it accurately reflects visible, verified content.
- Prefer static generation or server rendering / pre-rendering for indexable pages.
- Monitor Core Web Vitals.
- Do not force IP-based language redirects; let users choose and remember their language preference where appropriate.

### Structured data

Use relevant Schema.org types only when supported by the page content, such as:

- `Organization`
- `WebSite`
- `SoftwareApplication` or `MobileApplication`
- `BreadcrumbList`
- `Article`

Do not publish fabricated aggregate ratings, reviews, offers, prices, or availability. Use FAQ structured data only when it complies with current search-engine eligibility requirements.

### GEO / AI search discoverability

Write clear, factual, self-contained explanations that help answer real questions. Ensure the brand, product category, platform, features, pricing rules, and privacy statements are consistent across the website.

Support discoverability across search and answer engines, including Google, Bing, ChatGPT, Gemini, Perplexity, Copilot, DeepSeek, and Doubao. This is an optimization goal, not a guarantee of indexing, citation, or recommendation.

Avoid keyword stuffing, unsupported superlatives, fake comparisons, and claims that MeowStash has AI capabilities unless those capabilities are shipped and documented.

### Localization

- English is the primary website language.
- Simplified Chinese lives under `/zh-cn/`.
- Translate meaning and product terminology, not just individual words.
- Keep brand names and product identifiers consistent.
- Language switching should preserve the corresponding page when a translation exists.
- Do not mix English and Chinese navigation labels on the same localized page unless intentional.

## 15. Trust, privacy, and legal content

The website must accurately describe the actual app behavior.

Do not make unverified claims about:

- Whether photos are processed locally or uploaded.
- Whether photos are stored on servers.
- Encryption or security certifications.
- Data collection or analytics.
- Account deletion and data deletion.
- Backup and recovery.
- Third-party sharing.

Use the approved Privacy Policy and actual implementation as the source of truth. Keep legal documents easy to find from the footer and relevant purchase explanations.

## 16. Brand voice and copywriting

Voice:

- Friendly and reassuring.
- Clear, concise, and practical.
- Lightly playful, with the cat mascot adding warmth.
- Confident without exaggerated promises.
- Helpful rather than pushy.

Prefer concrete benefits:

- Spend less time sorting photos.
- Put photos into albums that make sense to you.
- Make a large photo library feel more manageable.

Avoid:

- “Revolutionary AI” unless true.
- “Perfectly organizes everything.”
- Guaranteed time savings or guaranteed results.
- Fake social proof.
- Fear-based upgrade prompts.
- Ambiguous quota or subscription language.

## 17. Do and don't

### Do

- Keep the blue-black cat mascot central to brand recognition.
- Show believable iPhone app screens.
- Explain photo-to-album organization visually.
- Use real product behavior and approved screenshots.
- Make pricing, limits, and renewal terms transparent.
- Keep quota values centralized and configurable.
- Make the App Store download action prominent.
- Build English and Chinese pages as deliberate localized experiences.
- Treat privacy and legal content as first-class trust surfaces.

### Don't

- Do not replace the mascot with another cat color or style.
- Do not turn the website into a generic SaaS dashboard.
- Do not invent AI, cloud, or automation capabilities.
- Do not invent quota numbers, prices, trial periods, ratings, reviews, or download counts.
- Do not imply that a website checkout replaces Apple IAP.
- Do not expose internal product identifiers to customers.
- Do not create fake screenshots or unsupported app flows.
- Do not use motion or decoration at the expense of clarity, accessibility, or performance.

## 18. Completion checklist

Before treating the design system and website as complete, verify:

- [ ] The blue-black cat mascot is used consistently.
- [ ] The homepage explains MeowStash in the first viewport.
- [ ] Product UI shown on the site matches shipped functionality.
- [ ] App Store links point to the real listing.
- [ ] English and Chinese routes are complete and correctly linked.
- [ ] All final color tokens contain actual HEX values.
- [ ] Typography, spacing, radius, and elevation tokens are documented.
- [ ] Pricing only shows confirmed products and prices.
- [ ] All quota values remain `TBD` until formally confirmed.
- [ ] Quota and subscription states use one source of truth.
- [ ] Apple IAP, restore, renewal, and cancellation explanations are accurate.
- [ ] Privacy and legal statements match approved documents and implementation.
- [ ] SEO metadata, canonical, hreflang, sitemap, and robots rules are implemented.
- [ ] Responsive layouts work at desktop, tablet, and mobile sizes.
- [ ] Keyboard access, contrast, focus, and reduced-motion behavior are checked.
- [ ] No fake reviews, ratings, downloads, awards, or AI claims appear.
