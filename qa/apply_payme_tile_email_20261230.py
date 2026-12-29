#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Put the PayMe receipt email button on the TILE, not only inside the tooltip (30 Dec 2026).

Kevin: donors who scan the PayMe QR should be able to click email without first
opening the ?. The PayMe tile (and its phone note) now carries the same
mailto:Hkinfo@hollows.org button as the tooltip — same pre-filled bilingual
subject/body (data-mailto-zh / data-mailto-en reused verbatim), same JS click
handler (the [data-mailto-zh] loop wires every instance), unique id
#payme-email-tile so the tooltip's #payme-email keeps its own name.

Placement matters: the button is a SIBLING after `.payhelp`, not a child of it —
`.helppop` is positioned against `.payhelp`, so a button inside would move the
panel's anchor (100%) down by the button's height and push the panel past the
frame on a phone. Mobile's collapse rule keeps the sibling visible, and on a
desktop the button sits above the tile's stretched link (z-index 2).

Run from the repo root:  python3 qa/apply_payme_tile_email_20261230.py
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "embed" / "index.html"
BAK = ROOT / "embed" / "index.html.bak-pre-payme-tile-email-20261230"

html = SRC.read_text(encoding="utf-8")
orig = html


def must(hay, needle, what):
    n = hay.count(needle)
    if n != 1:
        raise SystemExit(f"anchor {what!r}: found {n} times, expected 1")
    return hay.index(needle)


if not BAK.exists():
    BAK.write_text(orig, encoding="utf-8")

m_zh = re.search(r'data-mailto-zh="([^"]+)"', html)
m_en = re.search(r'data-mailto-en="([^"]+)"', html)
assert m_zh and m_en, "mailto data attributes not found"
MAILTO_ZH, MAILTO_EN = m_zh.group(1), m_en.group(1)

# 1 · the tile button, right after the PayMe .payhelp block (sibling, not child)
CLOSE = "            </div>\n          </div>\n        </div>\n        <div class=\"tile tile-b\">"
i = must(html, CLOSE, "payme tile close stack")
TILE_BTN = (
    "            <!-- 30 Dec: the same email request sits ON the tile/phone note,\n"
    "                 so a donor who scans the QR can email without opening the ?. -->\n"
    f'            <a class="helpmail helpmail-tile" id="payme-email-tile" href="{MAILTO_EN}"\n'
    f'               data-mailto-zh="{MAILTO_ZH}" data-mailto-en="{MAILTO_EN}"\n'
    '               data-i18n="s3.rcpt.payme.cta">Request receipt by email</a>\n'
)
html = html[:i] + "            </div>\n" + TILE_BTN + html[i + len("            </div>\n"):]

# 2 · CSS: mobile keeps the sibling visible; desktop stacks it above the stretched link
html = must_replace = html.replace(
    ".tile-a > *:not(.tile-a-txt),.tile-a-txt > *:not(.payhelp),.tile-b{display:none}",
    ".tile-a > *:not(.tile-a-txt),.tile-a-txt > *:not(.payhelp):not(.helpmail-tile),.tile-b{display:none}",
    1,
)
CSS_ANCHOR = ".helpmail-hint{margin:6px 0 0;font-size:var(--t-cap);line-height:1.5;color:var(--muted)}"
assert html.count(CSS_ANCHOR) == 1
html = html.replace(
    CSS_ANCHOR,
    CSS_ANCHOR + "\n.helpmail-tile{margin-top:10px;position:relative;z-index:1}  /* z1: above the tile link overlay (z1, earlier in DOM) but BELOW .payhelp (z2) so the open tooltip covers it */",
    1,
)

SRC.write_text(html, encoding="utf-8")

assert html != orig
assert html.count('id="payme-email-tile"') == 1
assert html.count('id="payme-email"') == 1
assert html.count("mailto:Hkinfo@hollows.org?") == 6   # 2 anchors x (href + zh + en)
print("applied: PayMe tile email button ->", SRC)
