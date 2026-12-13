#!/usr/bin/env python3
"""
Create the /best-photo-organizer/ long-tail landing page.

Same approach as make_longtail.py: reuse the exact header/footer shell from
src/pages/home.html so the new page is visually identical to the existing
ones.  Only the <main> content is new.

Competitor facts in this page are taken from the apps' own App Store
descriptions (iTunes lookup, December 2026):
  - Swipewipe (MWM): "swipe right to keep, left to delete"
  - Slidebox (Slidebox LLC): "sort photos into albums with a single tap",
    swipe to delete
Everything said about MeowStash is already stated elsewhere on the site.

Run:  python make_best_page.py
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
config_script = home[home.rfind("<script>"): home.find("</body>")]


def page(main: str) -> str:
    """Assemble a full page from the shared shell."""
    return (head + "\n" + body_open + header + "\n\n    <main id=\"top\" class=\"flex-1\">\n"
            + main + "\n    </main>\n\n" + footer + config_script + "\n</body></html>\n")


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
# /best-photo-organizer/ -- "Best Photo Organizer Apps for iPhone"
# =========================================================================
BEST = page(hero(
    eyebrow="Buyer's Guide",
    h1="Best Photo Organizer Apps for iPhone: How to Choose",
    lead=("Swipe cleaners, album organizers and Apple Photos all solve a "
          "different problem. This guide breaks down what each type does "
          "well, what to check before you download, and where MeowStash fits."),
    primary="Download on the App Store",
    secondary="See the full comparison",
    img="screen-sort.png",
    alt="MeowStash sorting iPhone photos into albums",
    secondary_href="/compare/",
) + f"""
      <section class="bg-light-surface-container-low border-b border-light-outline-variant py-section">
        <div class="max-w-[1200px] mx-auto px-gutter-md md:px-gutter-lg">{h2block(
            "THREE CATEGORIES",
            "There are three kinds of photo apps for iPhone",
            "Before comparing features, decide which job you are hiring the "
            "app for: freeing up storage, filing memories into albums, or "
            "both.")}
          <div class="grid grid-cols-1 md:grid-cols-3 gap-gutter-lg">{feature_cards([
              ("Swipe cleaners",
               "Apps like Swipewipe and Slidebox are built to clear clutter "
               "fast: swipe to keep, swipe to delete. Excellent at culling, "
               "lighter on album filing.",
               "delete"),
              ("Album organizers",
               "Built for the other half of the job: filing thousands of "
               "photos into albums you will actually open again. MeowStash "
               "belongs in this category.",
               "folder"),
              ("Apple Photos (built-in)",
               "A solid library browser with Recently Deleted safety, but "
               "filing into albums is still manual, one photo at a time.",
               "photo_library"),
          ])}
          </div>
        </div>
      </section>

      <section class="py-section">
        <div class="max-w-[1200px] mx-auto px-gutter-md md:px-gutter-lg">{h2block(
            "AT A GLANCE",
            "What each option is actually good at",
            "A quick, honest side-by-side. Feature details were checked "
            "against each app's App Store page in December 2026.")}
          {table(
              ["App or type", "Best at", "How you sort", "What to check"],
              [
                  ["Swipe cleaners (Swipewipe, Slidebox)",
                   "Freeing up storage quickly",
                   "Swipe to keep or delete; Slidebox also files photos into albums with a single tap",
                   "Where deleted photos end up, and what the subscription costs after the free tier"],
                  ["Album organizers (MeowStash)",
                   "Filing a large library into albums",
                   "Tap each photo into Travel, Family, Friends or your own albums, with a review queue before anything is written",
                   "That it works on-device and never copies your files"],
                  ["Apple Photos (built-in)",
                   "Browsing and sharing what you already have",
                   "Manual, one photo at a time",
                   "No batch workflow — filing thousands of photos takes a long time"],
              ],
              highlight=1)}
        </div>
      </section>

      <section class="bg-light-surface-container-low border-y border-light-outline-variant py-section">
        <div class="max-w-[1200px] mx-auto px-gutter-md md:px-gutter-lg">{h2block(
            "HOW TO CHOOSE",
            "Five questions to ask before you download")}
          <ol class="grid grid-cols-1 md:grid-cols-2 gap-gutter-lg">{steps([
              (1, "What is the actual goal?",
               "Deleting near-duplicates and filing memories into albums are "
               "two different jobs. Pick the app built for yours."),
              (2, "What happens to a photo you delete?",
               "Look for the 30-day Recently Deleted safety net instead of "
               "permanent deletion on the spot."),
              (3, "Does anything leave the device?",
               "If an app needs an account or uploads thumbnails to a "
               "server, your library is no longer private by default."),
              (4, "Will it duplicate my storage?",
               "Some tools copy photos into their own sandbox. An organizer "
               "should reference the files you already have."),
              (5, "What does it cost after the free tier?",
               "Free downloads usually hide daily quotas or subscriptions. "
               "Check the real price before you rely on the app."),
          ])}
          </ol>
        </div>
      </section>

      <section class="py-section">
        <div class="max-w-[1200px] mx-auto px-gutter-md md:px-gutter-lg">{h2block(
            "WHERE MEOWSTASH FITS",
            "Built for the filing job, not the deleting job",
            "MeowStash is the app in this guide made for sorting a messy "
            "camera roll into albums — with as little risk as possible.")}
          <div class="grid grid-cols-1 md:grid-cols-3 gap-gutter-lg">{feature_cards([
              ("Tap to file, with a review queue",
               "Every decision is queued and shown back to you before it is "
               "written, and any queued decision can be cancelled.",
               "checklist"),
              ("Nothing leaves your iPhone",
               "No account, no server, no uploads. Sorting works in "
               "airplane mode, with or without iCloud.",
               "cloud_off"),
              ("Zero extra storage",
               "Photos are referenced in the native iOS Photo Library, "
               "never copied, so organizing costs no duplicate storage.",
               "folder"),
          ])}
          </div>
        </div>
      </section>

      <section class="bg-light-surface-container-low border-y border-light-outline-variant py-section">
        <div class="max-w-[1200px] mx-auto px-gutter-md md:px-gutter-lg">{h2block(
            "FAQ",
            "Choosing a photo organizer, answered")}
          <div class="flex flex-col gap-gutter-md">{faq_block([
              ("What is the best photo organizer app for iPhone?",
               "It depends on the job. For deleting clutter fast, a swipe "
               "cleaner like Swipewipe or Slidebox is hard to beat. For "
               "filing a large library into albums, look for an organizer "
               "with a batch workflow. MeowStash is built for that second "
               "job, entirely on-device."),
              ("Are photo organizer apps safe to use?",
               "Check two things: whether deletions go through the 30-day "
               "Recently Deleted album, and whether a decision can be "
               "reviewed before it runs. MeowStash queues every decision "
               "and lets you cancel it before it is executed."),
              ("Do I need to pay for a photo organizer?",
               "Every app in this guide is free to download; the difference "
               "is what the free tier allows. MeowStash includes a free "
               "daily quota, with an optional Plus subscription at $3.99 "
               "per month, $9.99 per 3 months or $24.99 per year."),
              ("Does MeowStash upload my photos?",
               "No. Indexing and sorting happen on your iPhone. There is no "
               "account and no server that receives your photos, so the "
               "app works fully offline."),
          ])}
          </div>
        </div>
      </section>
""" + cta(
    "Ready to file your camera roll into albums?",
    "Free to download with a free daily quota. No account, no cloud.",
    "Get iOS App",
    "Compare apps",
    secondary_href="/compare/",
) + """
""")

out = PAGES / "best-photo-organizer.html"
out.write_text(BEST, encoding="utf-8")
print(f"  wrote src/pages/{out.name}  ({len(BEST)} bytes)")

# sanity: no stray unpaired tags from the shell copy
assert BEST.count("<main") == BEST.count("</main>")
assert BEST.startswith("<!DOCTYPE html>") or BEST.lstrip().startswith("<!DOCTYPE")
