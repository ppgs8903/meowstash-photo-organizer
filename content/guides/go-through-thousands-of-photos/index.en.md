---
nav_label: Go through thousands of photos
title: How to Go Through Thousands of iPhone Photos Fast
description: How to get through a 20,000 photo iPhone library in an afternoon - batch indexing, one-tap filing, and a review queue so nothing is committed by accident.
eyebrow: iPhone Guide
---


Nobody has a 20,000 photo library and a free weekend. The real problem is that the standard advice - open Photos, scroll, look at each one - scales badly. At thirty photos a minute, twenty thousand photos is eleven hours. At the rate most people actually manage, it is a weekend that gets cancelled.

![The queue keeps your place, so a large library can be sorted in short sessions.](/assets/img/screen-drawer.png "The queue keeps your place, so a large library can be sorted in short sessions.")


| Session length | Photos per session | What to do at the end |
| --- | --- | --- |
| 10 minutes | 40-60 | Review and run the queue |
| 20 minutes | 80-120 | Review the queue, then take a break |
| 40 minutes | 150-250 | Run in batches of up to 100 |

- [How To Organize Iphone Photos](/guides/how-to-organize-iphone-photos/)
- [Manage Large Iphone Photo Library](/guides/manage-large-iphone-photo-library/)
- [Organize Photos Into Albums Iphone](/guides/organize-photos-into-albums-iphone/)

he fix is not working faster. It is changing what a unit of work is.

## Why scrolling does not scale

Every photo you open while scrolling costs you a decision. Did I already keep this? Is this a duplicate? Which album does this belong to? Six of those questions per photo, and the questions are what make it slow.

The apps that promise to solve this fall into two groups. The first group claims to use AI to recognise what each photo is, sort it into an album by itself, and let you sleep. The second group asks you to swipe through a deck and tap keep or delete.

Both have a problem. The first needs to upload your library to a server to do the recognition, which is exactly the trade most people do not want to make with their camera roll. The second is fast but it only offers one decision, and one decision is not enough if you are sorting rather than cleaning.

## What actually helps: one decision per photo, batched

The middle path is to make the decision cheap and then batch the execution.

That is what MeowStash does. It indexes your library locally in small batches, so a large library stays responsive and the phone does not lock up trying to read twenty thousand assets at once.

Then the work becomes: look at one photo, tap the album it belongs to. One tap, one decision.

The album you tap is not a swipe. It is a filing decision, and the same photo can go into more than one album, which matters because a holiday snapshot often belongs in both "Iceland 2024" and "photos worth keeping".

## The review step is the part people skip

Here is where most batch-sorting goes wrong: the app does the filing and you find out afterwards.

MeowStash queues the actions instead. You tap through the deck, the app records what you decided, and nothing is written to your library until you review the queue and confirm. If you want to undo a decision before you commit, you can - the decisions are still just decisions.

This matters for two reasons. The first is obvious: you do not want an app silently reorganising thousands of photos. The second is that a decision you cannot take back is a decision you will hesitate over, and hesitation is what makes the whole process slow.

## Before you start

A few things that make the first pass faster:

- **Decide your album set first.** Write down the six or eight albums you actually want. Deciding while you swipe means deciding every single time.
- **Start with a filter, not with everything.** A date range or a specific album will get you a meaningful result faster than starting from the top of a decade.
- **Do it in sessions of twenty minutes.** The queue keeps your place. You do not have to remember where you stopped.

## How to sort a large library with MeowStash

1. Install MeowStash from the App Store and grant photo library access. No account is created.
2. Tap Organize. The app indexes your library on the device, in batches.
3. Work through the deck. Tap the album for each photo; tap more than one if it belongs in more than one album.
4. Review the queue. Check the decisions, undo anything you want back.
5. Confirm. The photos are filed into the albums you chose.

Everything runs on the device. Your library is never uploaded, and no account is required. The free tier handles 100 photos per action, and a daily check-in adds more.

## What MeowStash does not do

- It does **not** find duplicate or near-duplicate photos. There is no similarity detection.
- It does **not** detect blurry shots.
- It does **not** do AI tagging or semantic search. Nothing is recognised or named automatically.
- It does **not** create albums for you based on what a photo contains.
- It does **not** work on Android.

It is a filing tool: you make the call, the app files it fast and stays out of the way.

## Related

- [How to delete screenshots on iPhone](/guides/delete-screenshots-iphone/) - the screenshot case, in detail
- [How to remove photos from an album on iPhone](/guides/remove-photos-from-album-iphone/) - taking photos back out
- [100% on-device privacy](/privacy-on-device/) - what leaves your phone, and what does not
