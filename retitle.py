#!/usr/bin/env python3
"""
Rework the title layer of the home and FAQ pages.

The English source and the Chinese translation table are index-aligned:
entry i of i18n/zh/<page>.json is the translation of visible text node i of
the page.  This script edits both at once, so the two languages can never
drift.

Replacements are addressed by TEXT NODE INDEX (as computed by the same
walker gen_zh.py uses), not by search order -- so a string that also occurs
in a <meta> tag cannot be hit by mistake.

Run:  python retitle.py
"""

import json
import re
from pathlib import Path

ROOT = Path(__file__).parent
PAGES = ROOT / "src" / "pages"
I18N = ROOT / "i18n" / "zh"

TAG_RE = re.compile(
    r"<!--.*?-->"
    r"|<(/?)([a-zA-Z][\w:-]*)((?:\"[^\"]*\"|'[^']*'|[^>\"'])*)>",
    re.S,
)
ICON_RE = re.compile(r"^[a-z_]+$")

# page -> {text node index: (new english, new chinese)}
CHANGES = {
    "home": {
        8: ("iPhone Photo Organizer: Sort Photos into Albums by Swiping",
            "iPhone 照片整理 App：滑动即可把照片归入相册"),
        18: ("How to organize iPhone photos into albums",
             "如何整理 iPhone 照片，分类进相册"),
        62: ("iPhone photo organizer questions, answered",
             "iPhone 照片整理常见问题解答"),
        72: ("Ready to tidy up your camera roll?",
             "准备好整理你的相机胶卷了吗？"),
    },
    "faq": {
        9: ("iPhone Photo Organizer FAQ: Privacy, Storage &amp; Safety Answers",
            "iPhone 照片整理 FAQ：隐私、空间与安全保障解答"),
        21: ("Why MeowStash instead of a basic swipe cleaner?",
             "为什么选择 MeowStash，而不是基础滑动清理工具？"),
        48: ("Frequently Asked Questions",
             "常见问题"),
        105: ("Explore detailed guides &amp; technical documentation",
              "查看详细指南与技术文档"),
    },
}


def text_nodes(src: str):
    """Yield (index, start, end) for each visible text node."""
    b0 = src.find("<body")
    depth_skip = 0
    pos = b0
    idx = 0
    for m in TAG_RE.finditer(src, b0):
        text = src[pos:m.start()]
        if depth_skip == 0 and text.strip() and not ICON_RE.match(" ".join(text.split())):
            yield idx, pos, m.start()
            idx += 1
        pos = m.end()

        if m.group(1) is None and m.group(2) is None:
            continue
        closing, tag = m.group(1), m.group(2).lower()
        if tag in ("script", "style"):
            if not closing:
                depth_skip += 1
            elif depth_skip:
                depth_skip -= 1

    tail = src[pos:]
    if depth_skip == 0 and tail.strip():
        yield idx, pos, len(src)


def main() -> None:
    for page, changes in CHANGES.items():
        src = PAGES / f"{page}.html"
        html = src.read_text(encoding="utf-8")
        zh = json.loads((I18N / f"{page}.json").read_text(encoding="utf-8"))

        nodes = {i: (s, e) for i, s, e in text_nodes(html)}

        # replace from the END backwards so earlier offsets stay valid
        for idx in sorted(changes, reverse=True):
            if idx not in nodes:
                raise SystemExit(f"{page}: no text node at index {idx}")
            new_en, new_zh = changes[idx]
            start, end = nodes[idx]
            old = html[start:end]
            lead = old[: len(old) - len(old.lstrip())]
            trail = old[len(old.rstrip()):]
            html = html[:start] + lead + new_en + trail + html[end:]
            zh[idx] = new_zh
            print(f"  {page}[{idx}] {old.strip()[:46]!r} -> {new_en[:46]!r}")

        src.write_text(html, encoding="utf-8")
        (I18N / f"{page}.json").write_text(
            json.dumps(zh, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
