#!/usr/bin/env python3
"""
Create the three long-tail landing pages.

Each page reuses the exact header/footer shell from src/pages/home.html so
the new pages are visually identical to the existing ones.  Only the <main>
content is new.

Run:  python make_longtail.py
"""

import re
from pathlib import Path

ROOT = Path(__file__).parent
PAGES = ROOT / "src" / "pages"

home = (PAGES / "home.html").read_text(encoding="utf-8")

# --- carve the shared shell out of home.html ------------------------------
head = home[: home.find("</head>") + len("</head>")]

body_open = home[home.find("<body"): home.find("<header")]
header = home[home.find("<header"): home.find("</header>") + len("</header>")]

footer = home[home.find("<footer"): home.find("</body>")]

# the config script at the very end
config_script = home[home.rfind("<script>"): home.find("</body>")]


def page(main: str) -> str:
    """Assemble a full page from the shared shell."""
    return (head + "\n" + body_open + header + "\n\n    <main id=\"top\" class=\"flex-1\">\n"
            + main + "\n    </main>\n\n" + footer + config_script + "\n</body></html>\n")


# --- shared section helpers ----------------------------------------------
def hero(eyebrow: str, h1: str, lead: str, primary: str, secondary: str,
         img: str, alt: str, secondary_href: str = "/faq/") -> str:
    return f"""
      <section class="relative overflow-hidden bg-light-surface border-b border-light-outline-variant">
        <div class="max-w-[1200px] mx-auto px-gutter-md md:px-gutter-lg py-gutter-xl md:py-section grid grid-cols-1 lg:grid-cols-12 items-center gap-gutter-xl">
          <div class="lg:col-span-7 flex flex-col items-start gap-gutter-lg">
            <span data-component-id="badge-status" data-component-type="badge" data-component-variant="status" role="status" class="inline-flex items-center gap-gutter-xs px-3 py-1.5 rounded-full bg-light-secondary-container text-light-on-secondary-container">
              <span class="material-symbols-outlined text-[16px]" aria-hidden="true">photo_library</span>
              <span data-design-text-token="label-md" class="font-label text-label-md">{eyebrow}</span>
            </span>

            <h1 data-component-id="typography-display" data-component-type="typography" data-component-variant="display" data-design-text-token="display-lg" class="font-display text-display-lg-mobile md:text-display-lg text-light-on-surface text-balance">{h1}</h1>

            <p data-design-text-token="body-lg" class="font-body text-body-lg text-light-on-surface-variant text-pretty max-w-prose">
              {lead}
            </p>

            <div class="flex flex-wrap items-center gap-gutter-md pt-gutter-xs">
              <a href="#download" data-component-id="button-primary" data-component-type="button" data-component-variant="primary" class="inline-flex items-center justify-center gap-gutter-sm min-h-[48px] px-gutter-lg py-3 rounded-full bg-mascot-ink text-light-on-primary shadow-md transition-colors duration-state-change hover:bg-light-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-light-primary focus-visible:ring-offset-2">
                <span class="material-symbols-outlined text-[20px]" aria-hidden="true">download</span>
                <span data-design-text-token="label-lg" class="font-label text-label-lg">{primary}</span>
              </a>

              <a href="{secondary_href}" data-component-id="button-secondary" data-component-type="button" data-component-variant="secondary" class="inline-flex items-center justify-center gap-gutter-sm min-h-[48px] px-gutter-lg py-3 rounded-full bg-light-surface-container-lowest text-light-on-surface border border-light-outline-variant transition-colors duration-state-change hover:bg-light-surface-container-low focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-light-primary focus-visible:ring-offset-2">
                <span data-design-text-token="label-lg" class="font-label text-label-lg">{secondary}</span>
              </a>
            </div>
          </div>

          <div class="lg:col-span-5 relative flex items-center justify-center py-gutter-lg">
            <img src="assets/img/{img}" alt="{alt}" class="w-full max-w-[340px] rounded-xl object-contain">
          </div>
        </div>
      </section>"""


def h2block(eyebrow: str, h2: str, lead: str = "") -> str:
    lead_html = ""
    if lead:
        lead_html = f"""
            <p data-design-text-token="body-md" class="font-body text-body-md text-light-on-surface-variant text-pretty">
              {lead}
            </p>"""
    return f"""
          <div class="flex flex-col gap-gutter-sm max-w-2xl mb-gutter-xl">
            <span data-design-text-token="label-md" class="font-label text-label-md text-light-primary">{eyebrow}</span>
            <h2 data-design-text-token="headline-lg" class="font-headline text-headline-lg-mobile md:text-headline-lg text-light-on-surface text-balance">{h2}</h2>{lead_html}
          </div>"""


def feature_cards(cards: list) -> str:
    """cards = [(title, body, icon)]"""
    out = []
    for title, body, icon in cards:
        out.append(f"""
            <div class="p-gutter-lg rounded-xl bg-light-surface-container-lowest border border-light-outline-variant flex flex-col gap-gutter-sm">
              <div class="flex items-center gap-gutter-sm">
                <span class="material-symbols-outlined text-[22px] text-light-primary" aria-hidden="true">{icon}</span>
                <h3 data-design-text-token="title-lg" class="font-title text-title-lg text-light-on-surface">{title}</h3>
              </div>
              <p data-design-text-token="body-sm" class="font-body text-body-sm text-light-on-surface-variant">{body}</p>
            </div>""")
    return "\n".join(out)


def steps(items: list) -> str:
    """items = [(n, title, body)] -- a numbered how-to list."""
    out = []
    for n, title, body in items:
        out.append(f"""
            <li class="flex flex-col gap-gutter-xs p-gutter-lg rounded-xl bg-light-surface-container-lowest border border-light-outline-variant">
              <span data-design-text-token="label-sm" class="font-label text-label-sm text-light-primary">STEP {n}</span>
              <h3 data-design-text-token="title-lg" class="font-title text-title-lg text-light-on-surface">{title}</h3>
              <p data-design-text-token="body-sm" class="font-body text-body-sm text-light-on-surface-variant">{body}</p>
            </li>""")
    return "\n".join(out)


def faq_block(items: list) -> str:
    """items = [(q, a)] -- rendered as native details/summary, no JS needed."""
    out = []
    for q, a in items:
        out.append(f"""
              <details class="group p-gutter-lg rounded-xl bg-light-surface-container-lowest border border-light-outline-variant">
                <summary class="flex items-start justify-between gap-gutter-md cursor-pointer font-title text-title-md text-light-on-surface">
                  <span>{q}</span>
                  <span class="material-symbols-outlined text-[20px] text-light-primary shrink-0" aria-hidden="true">expand_more</span>
                </summary>
                <p data-design-text-token="body-sm" class="font-body text-body-sm text-light-on-surface-variant mt-gutter-sm">{a}</p>
              </details>""")
    return "\n".join(out)


def table(headers: list, rows: list, highlight: int = -1) -> str:
    th = "".join(
        f"""
                  <th scope="col" class="p-gutter-md font-label text-label-md text-light-on-surface-variant">{h}</th>"""
        for h in headers)
    trs = []
    for r in rows:
        cells = []
        for i, c in enumerate(r):
            if i == 0:
                cells.append(f"""
                  <th scope="row" class="p-gutter-md font-title text-title-md text-light-on-surface align-top">{c}</th>""")
            elif i == highlight:
                cells.append(f"""
                  <td class="p-gutter-md font-body text-body-sm text-light-on-surface bg-light-secondary-container/20 align-top">{c}</td>""")
            else:
                cells.append(f"""
                  <td class="p-gutter-md font-body text-body-sm text-light-on-surface-variant align-top">{c}</td>""")
        trs.append("<tr>" + "".join(cells) + "</tr>")
    return f"""
          <div class="overflow-x-auto rounded-xl border border-light-outline-variant bg-light-surface-container-lowest shadow-sm">
            <table class="w-full text-left border-collapse min-w-[680px]">
              <thead>
                <tr class="border-b border-light-outline-variant bg-light-surface-container-low">{th}
                </tr>
              </thead>
              <tbody class="divide-y divide-light-outline-variant">
                {"".join(trs)}
              </tbody>
            </table>
          </div>"""


def cta(title: str, body: str, primary: str, secondary: str,
        primary_href: str = "#download", secondary_href: str = "/faq/") -> str:
    return f"""
      <section class="max-w-[1200px] mx-auto px-gutter-md md:px-gutter-lg py-section">
        <div class="rounded-xl bg-light-surface-container-low border border-light-outline-variant p-gutter-xl flex flex-col md:flex-row items-start md:items-center justify-between gap-gutter-lg">
          <div class="flex items-center gap-gutter-md">
            <img src="assets/img/mascot-scarf.png" alt="MeowStash scarf cat greeting" class="w-16 h-16 object-contain shrink-0">
            <div class="flex flex-col gap-gutter-xs">
              <h2 data-design-text-token="headline-sm" class="font-headline text-headline-sm text-light-on-surface">{title}</h2>
              <p data-design-text-token="body-md" class="font-body text-body-md text-light-on-surface-variant">{body}</p>
            </div>
          </div>
          <div class="flex flex-wrap gap-gutter-sm">
            <a href="{secondary_href}" class="inline-flex items-center justify-center min-h-[44px] px-gutter-lg py-2.5 rounded-full bg-light-surface-container-lowest text-light-on-surface border border-light-outline-variant hover:bg-light-surface-container font-label text-label-lg transition-colors duration-state-change">
              <span data-design-text-token="label-lg">{secondary}</span>
            </a>
            <a href="{primary_href}" class="inline-flex items-center justify-center min-h-[44px] px-gutter-lg py-2.5 rounded-full bg-light-primary text-light-on-primary hover:bg-light-primary-container font-label text-label-lg transition-colors duration-state-change">
              <span data-design-text-token="label-lg">{primary}</span>
            </a>
          </div>
        </div>
      </section>"""


# =========================================================================
# 1. /guides/  -- "How to Organize 50,000+ iPhone Photos"
# =========================================================================
GUIDES = page(hero(
    eyebrow="iPhone &amp; iPad Guide",
    h1="How to Organize 50,000+ iPhone Photos Without Lag",
    lead=("A step-by-step batch workflow for sorting a massive camera roll into "
          "albums fast. MeowStash indexes your library locally in lightweight "
          "batches, so even a 50,000 photo library stays responsive — on iPhone "
          "and on iPad in compatibility mode."),
    primary="Download on the App Store",
    secondary="Read the FAQ",
    img="screen-sort.png",
    alt="MeowStash swiping photos into albums on iPhone",
) + f"""
      <section class="bg-light-surface-container-low border-b border-light-outline-variant py-section">
        <div class="max-w-[1200px] mx-auto px-gutter-md md:px-gutter-lg">{h2block(
            "THE WORKFLOW",
            "How to sort a large photo library into albums quickly",
            "Sorting tens of thousands of photos one at a time does not scale. "
            "These six steps are how MeowStash keeps the work fast and "
            "reversible.")}
          <ol class="grid grid-cols-1 md:grid-cols-2 gap-gutter-lg">{steps([
              (1, "Open a batch, not the whole library",
               "MeowStash streams the library in lightweight batches instead of "
               "loading every thumbnail at once, so the grid stays responsive "
               "even at 50,000+ photos."),
              (2, "Sort one album at a time",
               "Pick the album you are filling — Travel, Family, Friends — and "
               "swipe photos into it. One album at a time keeps the decision "
               "simple and the pace fast."),
              (3, "Use the batch review queue",
               "Queue decisions as you go and confirm them in one intentional "
               "step, instead of committing each photo separately."),
              (4, "Star favorites as you swipe",
               "One tap marks the shots worth keeping, so you can find them "
               "again without hunting through the library later."),
              (5, "Undo anything immediately",
               "Every swipe and every album move can be reversed instantly, so "
               "you can experiment without fear on a 50,000 photo library."),
              (6, "Confirm once, then move on",
               "When the queue is confirmed, MeowStash writes to the native "
               "iOS Photo Library. Files are referenced in place — never copied — "
               "so organizing a huge library costs you no extra storage."),
          ])}
          </ol>
        </div>
      </section>

      <section class="py-section">
        <div class="max-w-[1200px] mx-auto px-gutter-md md:px-gutter-lg">{h2block(
            "WHY IT STAYS FAST",
            "How MeowStash handles large photo libraries",
            "Sorting speed comes from how the app touches your library — not "
            "from how fast your device is.")}
          <div class="grid grid-cols-1 md:grid-cols-3 gap-gutter-lg">{feature_cards([
              ("Batched local indexing",
               "The library is indexed in small local batches, so memory stays "
               "flat and scrolling never stalls on huge collections.",
               "bolt"),
              ("Native Photo Library writes",
               "Photos are referenced in the iOS Photo Library you already have. "
               "No copy, no app sandbox, no duplicate storage.",
               "folder"),
              ("No cloud round-trips",
               "Nothing is uploaded. Sorting a 50,000 photo library works "
               "fully offline, in airplane mode, with no waiting on a server.",
               "cloud_off"),
          ])}
          </div>
        </div>
      </section>

      <section class="bg-light-surface-container-low border-y border-light-outline-variant py-section">
        <div class="max-w-[1200px] mx-auto px-gutter-md md:px-gutter-lg">{h2block(
            "FAQ",
            "Large library questions, answered")}
          <div class="flex flex-col gap-gutter-md">{faq_block([
              ("How many photos can MeowStash handle?",
               "MeowStash is designed for large libraries and is tested with "
               "50,000+ photo collections. Because it indexes in lightweight "
               "batches, performance stays stable as your library grows."),
              ("Will organizing 50,000 photos take up extra storage?",
               "No. MeowStash never copies your photos into its own sandbox. "
               "It references the files already in your native iOS Photo "
               "Library, so sorting a huge library adds zero duplicate storage."),
              ("Does sorting a large library work without internet?",
               "Yes. All indexing and sorting happens on your device. You can "
               "sort a 50,000 photo library in airplane mode — no upload, no "
               "server, no waiting."),
              ("Can I use MeowStash on an iPad?",
               "Yes. MeowStash runs on iPad in compatibility mode, so you can "
               "continue sorting a large library on a bigger screen when you "
               "need to review many shots at once."),
              ("What if I sort a photo into the wrong album?",
               "Undo it immediately. Every swipe and album move is reversible "
               "in one step, so a mistake on a 50,000 photo library costs you "
               "nothing."),
          ])}
          </div>
        </div>
      </section>
""" + cta(
    "Ready to sort your camera roll?",
    "MeowStash is free to download, with a free daily quota. No account, no cloud.",
    "Get iOS App",
    "Compare MeowStash",
    secondary_href="/compare/",
) + """
""")

# =========================================================================
# 2. /compare/  -- "MeowStash vs Swipewipe & Slidebox"
# =========================================================================
COMPARE = page(hero(
    eyebrow="Side-by-Side Comparison",
    h1="MeowStash vs. Swipewipe &amp; Slidebox: Photo Organizer Compared",
    lead=("An objective comparison on album sorting, undo safety, storage "
          "footprint and pricing transparency. MeowStash sorts photos into "
          "albums on-device, keeps every decision reversible, and never "
          "copies your files."),
    primary="Download on the App Store",
    secondary="See all features",
    img="mascot-waving.png",
    secondary_href="/features/",
    alt="MeowStash cat peeking over a blue photo folder",
) + f"""
      <section class="bg-light-surface-container-low border-b border-light-outline-variant py-section">
        <div class="max-w-[1200px] mx-auto px-gutter-md md:px-gutter-lg">{h2block(
            "SIDE-BY-SIDE COMPARISON",
            "Why MeowStash instead of a basic swipe cleaner",
            "Most photo cleaners do one thing: keep or delete. MeowStash is "
            "built for the harder job of filing a library into albums you "
            "actually use.")}
          {table(
              ["Dimension", "Typical Photo Cleaners", "Apple Photos (Built-in)",
               "MeowStash"],
              [
                  ["Core Capability",
                   "Only supports keep or delete; lacks structured album sorting",
                   "Great library browser, but multi-step batch album filing is slow",
                   "Dual-engine: fast one-handed album sorting + safe clutter cleanup"],
                  ["Album Sorting",
                   "No album workflow at all",
                   "Manual, one photo at a time",
                   "Swipe directly into Travel, Family, Friends or custom albums"],
                  ["Privacy &amp; Network",
                   "Often uploads thumbnails or accounts to a server",
                   "Local, but no dedicated organiser",
                   "100% on-device, no account, no server uploads"],
                  ["Deletion Safety",
                   "Deletes immediately and often permanently",
                   "Uses the 30-day Recently Deleted album",
                   "Instant Undo on every action, plus 30-day Recently Deleted fallback"],
                  ["Storage Footprint",
                   "Varies; some duplicate your files",
                   "No duplication",
                   "Zero duplication — files are referenced in the native library"],
                  ["Large Libraries",
                   "Commonly lags past a few thousand photos",
                   "Handles large libraries, but slowly for filing",
                   "Batched local indexing, tested with 50,000+ photos"],
                  ["Pricing",
                   "Often subscription-only, with a forced paywall",
                   "Free, but not an organiser",
                   "Free download with a free daily quota; optional Plus subscription. No lifetime purchase"],
                  ["iPad",
                   "Varies by app",
                   "Yes",
                   "Yes — iPad compatibility mode"],
              ],
              highlight=3)}
        </div>
      </section>

      <section class="py-section">
        <div class="max-w-[1200px] mx-auto px-gutter-md md:px-gutter-lg">{h2block(
            "THE SHORT VERSION",
            "MeowStash vs Swipewipe vs Slidebox")}
          <div class="grid grid-cols-1 md:grid-cols-3 gap-gutter-lg">{feature_cards([
              ("Pick MeowStash if",
               "You want photos filed into albums by swiping, with every "
               "decision reversible and nothing leaving your device.",
               "pets"),
              ("Pick Apple Photos if",
               "You want Apple's own library browser and Recently Deleted "
               "safety, and are content filing photos manually.",
               "photo_library"),
              ("Pick a cleaner if",
               "Your only goal is deleting a large batch of near-duplicates "
               "and you never sort into albums.",
               "delete"),
          ])}
          </div>
        </div>
      </section>

      <section class="bg-light-surface-container-low border-y border-light-outline-variant py-section">
        <div class="max-w-[1200px] mx-auto px-gutter-md md:px-gutter-lg">{h2block(
            "FAQ",
            "Comparison questions, answered")}
          <div class="flex flex-col gap-gutter-md">{faq_block([
              ("Is MeowStash free to download?",
               "Yes. MeowStash is free to download from the App Store and "
               "includes a free daily quota for sorting. MeowStash Plus is an "
               "optional subscription that raises the quota. There is no "
               "lifetime purchase."),
              ("Does MeowStash work offline?",
               "Yes. Everything happens on your device, so comparison criteria "
               "like privacy hold whether you are on Wi-Fi or in airplane mode."),
              ("Will MeowStash slow down my phone or fill up storage?",
               "No. Photos are referenced in the native iOS Photo Library, "
               "never copied, so MeowStash adds no duplicate storage and no "
               "background upload traffic."),
              ("Can I try MeowStash on an iPad?",
               "Yes. MeowStash runs on iPad in compatibility mode, which is "
               "useful when you want to review many shots at once."),
          ])}
          </div>
        </div>
      </section>
""" + cta(
    "Try the app this comparison describes",
    "Free to download, with a free daily quota. No account, no cloud, no duplicate storage.",
    "Get iOS App",
    "Read the FAQ",
) + """
""")

# =========================================================================
# 3. /privacy-on-device/ -- "100% On-Device Privacy"
# =========================================================================
PRIVACY = page(hero(
    eyebrow="Privacy Whitepaper",
    h1="100% On-Device Photo Organization: No Cloud, No Uploads",
    lead=("How MeowStash indexes and sorts your iPhone photo library entirely "
          "on-device. No account, no server, no thumbnails uploaded — and no "
          "duplicate files, so your storage footprint never grows."),
    primary="Download on the App Store",
    secondary="Read the FAQ",
    img="mascot-beret.png",
    secondary_href="/faq/",
    alt="MeowStash cat wearing a blue beret",
) + f"""
      <section class="bg-light-surface-container-low border-b border-light-outline-variant py-section">
        <div class="max-w-[1200px] mx-auto px-gutter-md md:px-gutter-lg">{h2block(
            "THE ARCHITECTURE",
            "How on-device photo sorting actually works",
            "An iOS photo organizer only needs local access to the Photo "
            "Library. MeowStash asks for that and nothing else.")}
          <div class="grid grid-cols-1 md:grid-cols-3 gap-gutter-lg">{feature_cards([
              ("No account, ever",
               "There is no sign-up, no email, no password and no user ID. "
               "Nothing to leak because there is no identity to leak.",
               "person_off"),
              ("No server, no upload",
               "MeowStash has no backend that receives your photos. Indexing "
               "and sorting run inside the app on your iPhone or iPad.",
               "cloud_off"),
              ("No duplicate storage",
               "Sorted photos are referenced in the native iOS Photo Library. "
               "Your library stays exactly one copy, so free up space means "
               "real space saved.",
               "folder"),
          ])}
          </div>
        </div>
      </section>

      <section class="py-section">
        <div class="max-w-[1200px] mx-auto px-gutter-md md:px-gutter-lg">{h2block(
            "WHAT THIS MEANS IN PRACTICE",
            "What on-device privacy changes for you")}
          <div class="grid grid-cols-1 md:grid-cols-2 gap-gutter-lg">{feature_cards([
              ("Sort without Wi-Fi",
               "Airplane mode is fine. A photo organizer that uploads "
               "thumbnails cannot work offline; MeowStash can, because the "
               "work never leaves the device.",
               "wifi_off"),
              ("Works without iCloud",
               "MeowStash does not depend on iCloud Photo Library. Whether it "
               "is on or off, your albums are sorted locally.",
               "cloud"),
              ("Your photos stay yours",
               "No analytics upload, no content-based profiling, no third "
               "party SDK receiving your photo library.",
               "verified_user"),
              ("Nothing to sync back",
               "Because there is no account, there is no server copy that can "
               "drift out of date or be exposed in a breach.",
               "shield"),
          ])}
          </div>
        </div>
      </section>

      <section class="bg-light-surface-container-low border-y border-light-outline-variant py-section">
        <div class="max-w-[1200px] mx-auto px-gutter-md md:px-gutter-lg">{h2block(
            "FAQ",
            "Privacy questions, answered")}
          <div class="flex flex-col gap-gutter-md">{faq_block([
              ("Does MeowStash upload my photos to a server?",
               "No. Sorting runs entirely on your device. MeowStash does not "
               "upload photos, thumbnails, or metadata to any backend."),
              ("Do I need an account to use MeowStash?",
               "No. There is no sign-up and no account at all. Install the app "
               "and start sorting."),
              ("Does MeowStash need iCloud to work?",
               "No. MeowStash reads and writes the local iOS Photo Library "
               "directly, so it works with iCloud Photo Library switched on "
               "or off."),
              ("Does sorting photos duplicate my files and use more storage?",
               "No. MeowStash references photos already in your Photo Library "
               "instead of copying them into an app sandbox, so organizing a "
               "library costs you zero extra storage."),
              ("Can I sort photos on an iPad?",
               "Yes. MeowStash runs on iPad in compatibility mode, and the "
               "same on-device privacy model applies there."),
          ])}
          </div>
        </div>
      </section>
""" + cta(
    "Sort photos without giving up your privacy",
    "Free to download with a free daily quota. No account, no cloud, no duplicate storage.",
    "Get iOS App",
    "See all features",
    secondary_href="/features/",
) + """
""")

for name, content in (("guides.html", GUIDES),
                      ("compare.html", COMPARE),
                      ("privacy-on-device.html", PRIVACY)):
    (PAGES / name).write_text(content, encoding="utf-8")
    print(f"  wrote src/pages/{name}  ({len(content)} bytes)")
