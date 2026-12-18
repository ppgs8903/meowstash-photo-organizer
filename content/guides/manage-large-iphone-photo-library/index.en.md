---
nav_label: Manage a large photo library
title: How to Manage a Large iPhone Photo Library
description: What actually works when you have tens of thousands of photos on an iPhone. Batch size, a daily routine, and why apps that read every image make your phone hot.
eyebrow: iPhone Guide
---

Once you're past a few tens of thousands of photos, this stops being a sorting problem and turns into a time problem. The job has to be small enough that you do it again tomorrow.

T| Library size | Batch size | Suggested sessions |
| --- | --- | --- |
| 5,000 photos | Up to 100 per run | 3-5 sessions |
| 20,000 photos | Up to 100 per run | 10-15 short sessions |
| 20,000+ photos | Up to 100 per run | 10-15 short sessions |

- [Go Through Thousands Of Photos](/guides/go-through-thousands-of-photos/)
- [How To Organize Iphone Photos](/guides/how-to-organize-iphone-photos/)
- [Free Up Iphone Storage](/guides/free-up-iphone-storage/)

wo threads say it better than I can. r/ios: ["I have 300000+ photos in my iphone camera roll and nothing works"](https://www.reddit.com/r/ios/comments/1klaxf6/i_have_300000_photos_in_my_iphone_camera_roll_and/). r/ApplePhotos: ["I have over 300 thousand photos in my phone, I no longer want that many"](https://www.reddit.com/r/ApplePhotos/comments/1wqg5zz/i_have_over_300_thousand_photos_in_my_phone_i_no/).

Nobody who comments in those threads found a one-afternoon fix. The answer they land on is always the same boring thing: small chunks, ten to twenty minutes a day, oldest first.

## Pick a batch size you can finish on a bad day

The number that matters isn't your library size. It's what you'll still do when you're tired.

MeowStash's free tier does 100 photos per day, 100 per batch. That's deliberately small. A hundred photos is five to ten minutes of actual looking. Short enough for a bus ride. Long enough that you can see a difference.

Want to do more in one sitting? Run the queue a few times. The cap is on how much moves at once, not on how much you're allowed to sort.

There's a check-in too. Check in once and that day's sorting is unlimited. Keep a seven-day streak and you get another unlimited day. Showing up seven days running beats one heroic weekend, and it's what stops a big library turning into a permanent backlog.

## Apps that read your images will run your phone hot

If your library is genuinely large, this part matters.

Some organisers read the content of your images to decide what they are. That means running a recognition model over every photo on the device. The results are good, but it costs something, and people notice.

The complaint I keep coming across is overheating. One user with a quarter of a million photos said a local-model screenshot organiser made the phone extremely hot, and they deleted it. Same conversation raised the other half: how many people are going to hand an app the whole camera roll in the first place.

That worry comes up every time a cleaner app asks for full library access. The photos people worry about are exactly the ones they don't want a stranger's software reading.

There's a post on X doing the rounds that spells out what is usually in there: [Kick Out the Camera Roll Snoops](https://x.com/jaxoncoder/status/2125722648479183073). Driver's licence, passport, tax forms, insurance card, bank screenshots. And the reason a lot of people have an app with Full Access in the first place is that they tapped yes years ago, just to upload one profile picture. Check it whoever you use: Settings > Privacy & Security > Photos.

MeowStash doesn't read your image contents. It indexes file metadata (dates, types, identifiers) and never runs a recognition model over your photos. It can't tell you which shot is blurry by looking. It can't find your cat.

Two things follow from that. It can't heat up your phone reading 250,000 images, because it doesn't read them. And it asks for less.

Be clear about the trade, though. An app that reads your images can tell you more about them. You decide which one you want. A tool that finds every blurry shot and a tool that lets you check every shot are different products.

## Start with screenshots

If you only do one thing, do screenshots.

Most screenshots are logistics that already did their job. A recipe, a Wi-Fi password, a delivery confirmation, a quote. Very few are memories. MeowStash collects them into their own album in one pass. Nothing is deleted, they're just out of the way, and you can go through that album later on your own terms.

After that, work by date, oldest first. Old screenshots are the ones most likely to be expired, and old photos are the ones you're least likely to still love.

![MeowStash labels screen with file, photo, video, album and duplicate counts, a list of labels, and Similar, Duplicates and Blurry groups](/assets/img/screen-drawer.png "Labels and the grouped review lists, all on the phone.")

## Three rules that keep it safe

People are nervous about cleaning apps because a mistake is permanent. These three rules take most of that away.

Nothing moves until you run it. Every decision sits in a queue you can review, edit and shrink before it runs.

Filing and deleting are separate actions. You can't file something by accident and lose it.

iOS keeps deleted photos for 30 days. Run a delete and the photo goes to Recently Deleted, where it stays for 30 days before it's gone. That's Apple's behaviour, not the app's, and it means a mistake is fixable even after the queue has run. Someone on X pointed out that Recently Deleted syncs to every device on the account through iCloud Photos, so it's worth clearing that album too if you're dealing with something sensitive: [a reminder that deleted photos stick around](https://x.com/alex_verem/status/2114764819891183951).

## What a week looks like

Day one: install it, check in, collect the screenshots into their own album. Five minutes.

Days two to seven: 100 photos a day, oldest first. Ten minutes each, mostly on the bus.

By the end of the week: 700 photos decided, screenshots out of the way, and a routine cheaper than a coffee break. At that rate a 50,000-photo library is a couple of months, not a crisis.

## Sources

- r/ios: [I have 300000+ photos in my iphone camera roll and nothing works](https://www.reddit.com/r/ios/comments/1klaxf6/i_have_300000_photos_in_my_iphone_camera_roll_and/)
- r/ApplePhotos: [I have over 300 thousand photos in my phone, I no longer want that many](https://www.reddit.com/r/ApplePhotos/comments/1wqg5zz/i_have_over_300_thousand_photos_in_my_phone_i_no/)
- r/ApplePhotos: [Is bulk cleanup in Photos harder than it needs to be, or am I doing it wrong](https://reddit.com/r/ApplePhotos/comments/1vwyj7r/is_bulk_cleanup_in_photos_harder_than_it_needs_to)
- r/iosapps: [My mother downloaded a 'Clean Up' app and gave it Full Access to her photo album](https://www.reddit.com/r/iosapps/comments/1mfhd0d/my_mother_downloaded_a_clean_up_app_and_gave_it)
- X: [Kick Out the Camera Roll Snoops](https://x.com/jaxoncoder/status/2125722648479183073)
- X: [a reminder that deleted photos stick around](https://x.com/alex_verem/status/2114764819891183951)
- [Apple Support: find and delete photos and videos](https://support.apple.com/guide/iphone/find-and-delete-photos-and-videos-iph9b1b93d3b/ios)

## Related

- [How to organize iPhone photos](/guides/how-to-organize-iphone-photos/)
- [How to free up iPhone photo storage](/guides/free-up-iphone-storage/)
- [100% on-device privacy](/privacy-on-device/)
