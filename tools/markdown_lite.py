#!/usr/bin/env python3
"""A small Markdown renderer for the content pages.

The site has no Python dependencies and the content pages only need a
handful of block types, so a full Markdown library would be one more
thing the build has to install.  This supports exactly what the guides
use:

  # h1 (only as the page title, taken from front matter instead)
  ## h2      ### h3      #### h4
  paragraphs
  - bullet lists        1. ordered lists
  > blockquotes
  ``` fenced code blocks
  | tables |
  **bold**  *italic*  `code`  [links](url)  ![alt](img "caption")
  --- horizontal rules
  <!-- comments -->

An image on its own line becomes a <figure>, and the optional quoted title
becomes the <figcaption>.  Inline images in a sentence stay a plain <img>.
The classes and the <picture> webp source are attached by build_content.py,
so the markdown only carries the src, the alt and the caption.

Raw HTML is passed through, which is how the content can use the site's
own Tailwind component classes.
"""

import re
from html import escape


def _inline(text: str) -> str:
    """Inline emphasis, code, links and images.  Code spans and images
    are stashed first so that markdown inside them is left alone."""
    placeholders: list[str] = []

    def stash(m):
        placeholders.append("<code>%s</code>" % escape(m.group(1)))
        return f"\x00{len(placeholders) - 1}\x00"

    text = re.sub(r"`([^`]+)`", stash, text)

    def stash_img(m):
        alt = m.group(1) or ""
        src = m.group(2)
        if not re.match(r"^(https?:|/|\./)", src):
            return m.group(0)
        placeholders.append(
            '<img src="%s" alt="%s">' % (escape(src), escape(alt)))
        return f"\x00{len(placeholders) - 1}\x00"

    text = re.sub(r'!\[([^\]]*)\]\(([^\s)]+)(?:\s+"([^"]*)")?\)', stash_img, text)

    text = escape(text)
    # [label](url) -- only http(s), relative and mailto targets are kept
    text = re.sub(
        r"\[([^\]]+)\]\(([^)\s]+)\)",
        lambda m: ('<a href="%s">%s</a>' % (m.group(2), m.group(1)))
        if re.match(r"^(https?:|mailto:|/|\./|#)", m.group(2))
        else m.group(0),
        text,
    )
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", text)

    for i, ph in enumerate(placeholders):
        text = text.replace(f"\x00{i}\x00", ph)
    return text


def render(md: str) -> str:
    """Render Markdown to an HTML fragment."""
    lines = md.replace("\r\n", "\n").split("\n")
    out = []
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        if stripped.startswith("<!--"):
            i += 1
            continue

        # fenced code block
        if stripped.startswith("```"):
            lang = stripped[3:].strip()
            i += 1
            buf = []
            while i < n and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            cls = ' class="language-%s"' % escape(lang) if lang else ""
            out.append("<pre><code%s>%s</code></pre>"
                       % (cls, escape("\n".join(buf))))
            continue

        # horizontal rule
        if re.match(r"^(-{3,}|\*{3,})$", stripped):
            out.append("<hr>")
            i += 1
            continue

        # headings
        m = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if m:
            level = len(m.group(1))
            out.append("<h%d>%s</h%d>" % (level, _inline(m.group(2)), level))
            i += 1
            continue

        # image on its own line -> figure (+ caption from the title)
        mi = re.fullmatch(r'!\[([^\]]*)\]\(([^\s)]+)(?:\s+"([^"]*)")?\)', stripped)
        if mi and re.match(r"^(https?:|/|\./)", mi.group(2)):
            alt, src, cap = mi.group(1), mi.group(2), mi.group(3)
            fig = '<figure><img src="%s" alt="%s">' % (escape(src), escape(alt))
            if cap:
                fig += "<figcaption>%s</figcaption>" % _inline(cap)
            fig += "</figure>"
            out.append(fig)
            i += 1
            continue

        # table
        if "|" in stripped and i + 1 < n and re.match(
                r"^\s*\|?[\s:\-|]+\|[\s:\-|]*$", lines[i + 1]):
            head = _row(stripped)
            i += 2
            rows = []
            while i < n and "|" in lines[i] and lines[i].strip():
                rows.append(_row(lines[i].strip()))
                i += 1
            html = ["<table><thead><tr>"]
            html += ["<th>%s</th>" % _inline(c) for c in head]
            html.append("</tr></thead><tbody>")
            for r in rows:
                html.append("<tr>" + "".join(
                    "<td>%s</td>" % _inline(c) for c in r) + "</tr>")
            html.append("</tbody></table>")
            out.append("".join(html))
            continue

        # blockquote
        if stripped.startswith(">"):
            buf = []
            while i < n and lines[i].strip().startswith(">"):
                buf.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            out.append("<blockquote>%s</blockquote>"
                       % render("\n".join(buf)))
            continue

        # unordered list
        if re.match(r"^\s*[-*+]\s+", line):
            items = []
            while i < n and re.match(r"^\s*[-*+]\s+", lines[i]):
                items.append(re.sub(r"^\s*[-*+]\s+", "", lines[i]))
                i += 1
            out.append("<ul>" + "".join(
                "<li>%s</li>" % _inline(x) for x in items) + "</ul>")
            continue

        # ordered list
        if re.match(r"^\s*\d+\.\s+", line):
            items = []
            while i < n and re.match(r"^\s*\d+\.\s+", lines[i]):
                items.append(re.sub(r"^\s*\d+\.\s+", "", lines[i]))
                i += 1
            out.append("<ol>" + "".join(
                "<li>%s</li>" % _inline(x) for x in items) + "</ol>")
            continue

        # raw HTML block
        if stripped.startswith("<"):
            buf = []
            while i < n and lines[i].strip():
                buf.append(lines[i])
                i += 1
            out.append("\n".join(buf))
            continue

        # paragraph
        buf = []
        while i < n and lines[i].strip() and not re.match(
                r"^\s*(#{1,6}\s|[-*+]\s|\d+\.\s|>|\||```|<!--|!\[)",
                lines[i]):
            buf.append(lines[i].strip())
            i += 1
        out.append("<p>%s</p>" % _inline(" ".join(buf)))

    return "\n".join(out)


def _row(line: str) -> list:
    cells = line.strip().strip("|").split("|")
    return [c.strip() for c in cells]


FRONT_MATTER = re.compile(r"^---\n(.*?)\n---\n", re.S)


def split_front_matter(text: str) -> tuple:
    """Return (front_matter_dict, body)."""
    m = FRONT_MATTER.match(text)
    if not m:
        return {}, text
    meta = {}
    for line in m.group(1).split("\n"):
        if ":" not in line:
            continue
        key, _, value = line.partition(":")
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        meta[key] = value
    return meta, text[m.end():]


if __name__ == "__main__":
    import sys
    print(render(sys.stdin.read()))
