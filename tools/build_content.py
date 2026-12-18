#!/usr/bin/env python3
"""Build the Markdown content pages.

Each content page lives in content/<section>/<slug>/index.<lang>.md and
is turned into a standalone HTML page at /<section>/<slug>/ (English) or
/zh-cn/<section>/<slug>/ (Chinese).

The page shell -- header, footer, fonts, styles -- is reused from
src/pages/home.html, so a content page looks like the rest of the site
without anybody having to re-implement the design system.

The English and the Chinese file are independent.  The older pages carry
their translations in a JSON table that is indexed by the order of the
text nodes in the markup, which means adding a sentence to one page
means renumbering every translation after it.  Content pages do not
work that way: each language is its own file.
"""

import html
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from markdown_lite import render, split_front_matter  # noqa: E402

CONTENT = ROOT / "content"
SRC = ROOT / "src"


def _shell() -> tuple:
    """Return (head, header, footer) taken from the home page."""
    page = (SRC / "pages" / "home.html").read_text(encoding="utf-8")
    head = re.search(r"<head>.*?</head>", page, re.S)
    header = re.search(r"<header\b.*?</header>", page, re.S)
    footer = re.search(r"<footer\b.*?</footer>", page, re.S)
    if not (head and header and footer):
        raise SystemExit("could not find the shell in src/pages/home.html")
    return (head.group(0), header.group(0), footer.group(0))


def _classes() -> dict:
    """The Tailwind classes the content body uses.

    Kept in one place so the Markdown does not have to spell out the
    design system on every element.
    """
    return {
        "h2": "font-display text-2xl md:text-3xl text-light-on-surface mt-12 mb-4 text-balance",
        "h3": "font-display text-xl text-light-on-surface mt-8 mb-3",
        "h4": "font-label text-lg text-light-on-surface mt-6 mb-2",
        "p": "font-body text-body-lg text-light-on-surface-variant leading-relaxed mt-4",
        "ul": "font-body text-body-lg text-light-on-surface-variant leading-relaxed mt-4 space-y-2 list-disc pl-6",
        "ol": "font-body text-body-lg text-light-on-surface-variant leading-relaxed mt-4 space-y-2 list-decimal pl-6",
        "li": "",
        "blockquote": "font-body text-body-lg text-light-on-surface-variant border-l-4 border-light-primary pl-5 my-6 italic",
        "table": "w-full text-left font-body text-body-md text-light-on-surface-variant mt-6 border-collapse",
        "code": "font-mono text-sm bg-light-surface-container-high px-1.5 py-0.5 rounded",
        "pre": "font-mono text-sm bg-light-surface-container-lowest border border-light-outline-variant rounded-lg p-4 mt-6 overflow-x-auto text-light-on-surface",
    }


def _style_html(body: str, cls: dict) -> str:
    """Give the rendered Markdown the site's design classes.

    The renderer emits bare tags, so the classes are attached here
    instead of in the Markdown, which keeps the source readable and
    means a design change is one edit here rather than in every file.
    """
    body = re.sub(r"<h2>", '<h2 class="%s">' % cls["h2"], body)
    body = re.sub(r"<h3>", '<h3 class="%s">' % cls["h3"], body)
    body = re.sub(r"<h4>", '<h4 class="%s">' % cls["h4"], body)
    body = re.sub(r"<p>", '<p class="%s">' % cls["p"], body)
    body = re.sub(r"<ul>", '<ul class="%s">' % cls["ul"], body)
    body = re.sub(r"<ol>", '<ol class="%s">' % cls["ol"], body)
    body = re.sub(r"<li>", "<li>", body)
    body = re.sub(r"<blockquote>", '<blockquote class="%s">' % cls["blockquote"], body)
    body = re.sub(r"<table>", '<div class="overflow-x-auto my-6 rounded-xl border border-light-outline-variant"><table class="%s">' % cls["table"], body)
    body = body.replace("</table>", "</table></div>")
    body = re.sub(r"<pre>", '<pre class="%s">' % cls["pre"], body)
    body = re.sub(r"<code>(?!.*class=)", '<code class="%s">' % cls["code"], body)
    # table cells
    body = re.sub(r"<th>", '<th class="border-b border-light-outline-variant px-3 py-2 font-label text-light-on-surface">', body)
    body = re.sub(r"<td>", '<td class="border-b border-light-outline-variant px-3 py-2 align-top">', body)
    body = re.sub(r"<figure>", '<figure class="my-8">', body)
    body = re.sub(
        r"<figcaption>",
        '<figcaption class="mt-3 text-center font-label text-label-md text-light-on-surface-variant">',
        body)
    body = re.sub(
        r"<img ",
        '<img class="mx-auto w-full max-w-[300px] rounded-xl border border-light-outline-variant" ',
        body)
    body = re.sub(r"<a href=", '<a class="text-light-primary underline underline-offset-2" href=', body)
    def _phone_fig(m):
        block = m.group(0)
        if "screen-" in block and "phone-shot" not in block:
            return block.replace('<figure class="my-8">', '<figure class="my-8 phone-shot">', 1)
        return block
    body = re.sub(r'<figure class="my-8">.*?</figure>', _phone_fig, body, flags=re.S)
    return body


def _enhance_images(body: str) -> str:
    """Attach width/height and a WebP <picture> source to the article images.

    The markdown only carries ![alt](/assets/img/x.png "caption").  The
    intrinsic size comes from the PNG header so the browser can reserve
    the box before the image loads, and the WebP twin is used when the
    build already produced one (tools/make_webp.py does that for every
    raster in assets/img).
    """
    import struct

    def repl(m: "re.Match") -> str:
        tag = m.group(0)
        srcm = re.search(r'src="([^"]+)"', tag)
        if not srcm:
            return tag
        src = srcm.group(1)
        if not src.startswith("/assets/"):
            return tag
        local = ROOT / src.lstrip("/")
        extra = ""
        if local.exists():
            try:
                with open(local, "rb") as fh:
                    head = fh.read(24)
                if head[:8] == b"\x89PNG\r\n\x1a\n":
                    w, h = struct.unpack(">II", head[16:24])
                    extra = ' width="%d" height="%d"' % (w, h)
            except OSError:
                pass
        img = tag[:-1] + extra + ">"
        webp = local.with_suffix(".webp")
        if webp.exists():
            webp_img = img.replace('src="%s"' % src, 'src="%s.webp"' % src[:-4])
            return ('<picture><source srcset="%s.webp" type="image/webp">%s</picture>'
                    % (src[:-4], webp_img))
        return img

    return re.sub(r"<img [^>]*>", repl, body)


def build_page(md_text: str, lang: str, meta: dict, shell: tuple, prev=None, next=None) -> str:
    head, header, footer = shell
    cls = _classes()

    title = meta.get("title", "")
    description = meta.get("description", "")
    if not title or not description:
        raise SystemExit("front matter needs title and description")

    body = render(md_text)
    body = _style_html(body, cls)
    body = _enhance_images(body)

    eyebrow = meta.get("eyebrow", "iPhone Guide" if lang == "en" else "iPhone 指南")

    lang_attr = "en" if lang == "en" else "zh-CN"
    back_label = "← Back to Blog" if lang == "en" else "← 返回博客"
    blog_label = "Blog" if lang == "en" else "博客"
    article_nav = (
        '<nav aria-label="Article" class="article-nav flex flex-wrap items-center gap-2 text-sm mb-8">'
        '<a href="/blog/">%s</a><span class="text-light-on-surface-variant">/</span>'
        '<span class="text-light-on-surface-variant">%s</span></nav>'
        % (back_label, html.escape(title)))
    prev_next = ""
    if prev or next:
        items = []
        if prev:
            items.append('<a href="/%s/%s/" class="article-nav">%s</a>' % (prev["section"], prev["slug"], html.escape(prev["meta"].get("title", ""))))
        if next:
            items.append('<a href="/%s/%s/" class="article-nav">%s</a>' % (next["section"], next["slug"], html.escape(next["meta"].get("title", ""))))
        prev_next = (
            '<nav aria-label="More articles" class="article-nav mt-12 pt-6 border-t border-light-outline-variant flex flex-col sm:flex-row justify-between gap-4">'
            '<a href="/blog/" class="article-nav">%s</a>%s</nav>'
            % (blog_label, "".join(items)))
    prose = (
        '%s<article class="article-body max-w-prose">\n%s\n</article>%s'
        % (article_nav, body, prev_next))

    head_out = head
    # The shell's head carries the home page's metadata; build.py replaces
    # it wholesale, so only the parts that must survive are kept here.
    head_out = re.sub(r"<title>.*?</title>", "<title>%s</title>" % html.escape(title),
                      head_out, flags=re.S)

    return """<!DOCTYPE html>
<html lang="%s" class="light">
<head>
%s
</head>
<body class="bg-light-surface text-light-on-surface antialiased selection:bg-light-secondary-container selection:text-light-on-secondary-container">
  <div class="min-h-[1024px] flex flex-col" data-stitch-vh="min-h-[1024px]===min-h-screen">
%s
    <main id="top" class="flex-1">
      <section class="relative overflow-hidden bg-light-surface border-b border-light-outline-variant">
        <div class="max-w-[1200px] mx-auto px-gutter-md md:px-gutter-lg py-gutter-xl md:py-section">
          <span data-component-id="badge-status" data-component-type="badge" data-component-variant="status" role="status" class="inline-flex items-center gap-gutter-xs px-3 py-1.5 rounded-full bg-light-secondary-container text-light-on-secondary-container">
            <span class="material-symbols-outlined text-[16px]" aria-hidden="true">photo_library</span>
            <span data-design-text-token="label-md" class="font-label text-label-md">%s</span>
          </span>
          <h1 data-component-id="typography-display" data-component-type="typography" data-component-variant="display" data-design-text-token="display-lg" class="font-display text-display-lg-mobile md:text-display-lg text-light-on-surface text-balance mt-4">%s</h1>
          <p data-design-text-token="body-lg" class="font-body text-body-lg text-light-on-surface-variant text-pretty max-w-prose mt-4">%s</p>
        </div>
      </section>
      <section class="bg-light-surface">
        <div class="max-w-[1200px] mx-auto px-gutter-md md:px-gutter-lg py-gutter-xl md:py-section">
%s
        </div>
      </section>
    </main>
%s
  </div>
</body>
</html>
""" % (lang_attr, head_out, header, html.escape(eyebrow),
       html.escape(title), html.escape(description), prose, footer)


def discover() -> list:
    """Find every content page.

    Returns a list of (section, slug, lang, path).
    """
    found = []
    if not CONTENT.exists():
        return found
    for md_path in sorted(CONTENT.rglob("index.*.md")):
        rel = md_path.relative_to(CONTENT)
        parts = list(rel.parts[:-1])
        name = md_path.name
        lang = name[len("index."):-len(".md")]
        if lang not in ("en", "zh-cn"):
            raise SystemExit("unknown content language in %s" % md_path)
        found.append((parts[0], "/".join(parts[1:]), lang, md_path))
    return found


def main() -> int:
    shell = _shell()
    pages = discover()
    if not pages:
        print("no content pages found")
        return 0

    groups = {}
    for section, slug, lang, path in pages:
        groups.setdefault(lang, []).append((section, slug, path))
    for lang in groups:
        groups[lang].sort(key=lambda x: x[1])
    for section, slug, lang, path in pages:
        meta, body = split_front_matter(path.read_text(encoding="utf-8"))
        ordered = groups[lang]
        idx = next(i for i, x in enumerate(ordered) if x[0] == section and x[1] == slug)
        def _neighbor(i):
            if i < 0 or i >= len(ordered):
                return None
            sec, sl, pth = ordered[i]
            m2, _ = split_front_matter(pth.read_text(encoding="utf-8"))
            return {"section": sec, "slug": sl, "meta": m2}
        out = build_page(body, lang, meta, shell, _neighbor(idx - 1), _neighbor(idx + 1))
        target = ROOT / "build" / "content" / lang / section / slug
        target.mkdir(parents=True, exist_ok=True)
        (target / "index.html").write_text(out, encoding="utf-8")
        print("  %-6s %s/%s" % (lang, section, slug))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
