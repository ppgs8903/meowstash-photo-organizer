# App Store listing copy — corrected

The live listing (as of 2026-12-13, v1.0) contains two statements the app
does not support. Both are Accurate Metadata (2.3) findings, and AI
crawlers read the App Store description more often than they read the
marketing site, so the wrong facts propagate further.

## What is wrong in the live description

| Live text | Problem | What the app actually does |
|---|---|---|
| "Nothing touches your photo library until you press **Run all**" | There is no "Run all" control anywhere in the app. | The Pending sheet has per-group **"Run this group"**, a delete-queue **"Start deleting"**, and a per-group **"Clear"**. The empty state has a **"Run"** button. |
| "and **every batch can be undone afterwards**" | Already-executed decisions cannot be undone — `PhotoWriter.undoOne` returns `E_ALREADY_DONE` for anything past `pending`. | Only **queued, not-yet-run** decisions can be cancelled, via the per-group **"Clear"** button (and the delete queue's **"Clear"**). Deleted photos remain recoverable from the iOS Recently Deleted album for 30 days. |

Verified against:
- `web/src/prototype/markup.html` — the Pending sheet's actual button labels
- `modules/photo-library/ios/PhotoWriter.swift` — `undoOne` / `undoCandidates`
  ("只取消尚未执行的队列项（pending / pending_delete）；已执行的如实拒绝")

## Corrected description — paste this into App Store Connect

```
MeowStash turns photo cleanup into a few quiet taps instead of an afternoon of scrolling.

ONE DECISION AT A TIME
Every photo arrives as a card. Tap to delete it, or tap to file it into an album. The whole flow is built on taps, so it works with one hand while you are waiting for coffee.

A SAFETY NET, NOT A MINEFIELD
Deletes and album moves go into a pending queue first. Nothing touches your photo library until you run the queue, and every queued decision can be cleared before you run it. You can see exactly what is waiting before anything happens.

KEEP THE PHOTOS YOU ACTUALLY WANT
Sort into the albums that already exist in your Photos app, favorite the keepers, and pick up exactly where you left off the next time you open it. The camera roll, a single album, or your favorites — each view remembers its own place.

NOTHING LEAVES YOUR IPHONE
Decisions, queue state and progress all live on your device. No account, no sign up, no upload, no analytics on what you keep or delete.

BUILT FOR BIG LIBRARIES
Works through tens of thousands of photos without freezing. Batches are capped at 100 photos so a mistake stays small and easy to clear.

FREE EVERY DAY
The free plan sorts 100 photos a day. A daily check-in unlocks a day of unlimited sorting. MeowStash Plus removes the limit for good.

MEOWSTASH PLUS
Monthly $3.99, 3 months $9.99, or yearly $24.99 (US App Store prices, USD). Auto-renewing; cancel anytime in Settings → Apple Account → Subscriptions. Refunds are handled by Apple.

Terms of Use: https://ppgs8903.github.io/meowstash-photo-organizer/legal/
Privacy Policy: https://ppgs8903.github.io/meowstash-photo-organizer/privacy/
```

### What changed vs. the live text

1. "until you press Run all" → "until you run the queue" (no such button exists)
2. "every batch can be undone afterwards" → "every queued decision can be cleared before you run it"
3. "so a mistake stays small and undoable" → "so a mistake stays small and easy to clear"
4. Added the subscription block with the actual prices (3.1.2 wants the
   description to carry title + each period + each price + auto-renew + how
   to cancel)
5. **Privacy Policy URL changed** from `/legal/` to `/privacy/` — 5.1.1 wants a
   real privacy-policy document, and the site has a standalone one. Pointing
   both links at `/legal/` reads as a missing privacy policy.

## Why this could not be applied automatically

The App Store Connect API key is on disk (`~/.appstoreconnect/private_keys/`),
but the **Issuer ID is not**, so no authenticated ASC call can be made. To
apply this yourself:

- App Store Connect → My Apps → MeowStash → App Store → Description →
  paste the block above → Save.
- App Store Connect → My Apps → MeowStash → App Information → Privacy
  Policy URL → `https://ppgs8903.github.io/meowstash-photo-organizer/privacy/`

Alternatively, give me the Issuer ID and I will PATCH
`appStoreVersionLocalizations` / `appInfoLocalizations` directly.

## Also worth checking while you are in there

- **Promotional text / What's New** — the release notes field is empty.
- **Keywords** — the description is the only place the phrase "photo
  organizer" appears; the keyword field is what ASO actually reads.
- **Subtitle** (30 chars max) — the site's slogan "Your Photos, Organized.
  Your Time, Yours." is 40 characters and will not fit. Use the first
  clause.
