#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bring PayMe back as a third payment rail, beside AlipayHK (19 Dec 2026).

Denise asked for the PayMe QR in the calculator iframe again, laid out like the
AlipayHK one, and for the same receipt-application tooltip on the PayMe rail.
Her PayMe receipt screenshots arrive later, so the tooltip's steps reuse the
AlipayHK crops and sentences as a placeholder (the intro/outro say so).

What this script does, once, re-runnably:
  1. assets/logos/payme-qr.png — the 264px tight crop of the PayMe donation QR
     (source assets/logos/payme.png; the code decodes to
     https://qr.payme.hsbc.com.hk/2/J9idwVdAVdVPhjocykRTAB);
  2. a PayMe mobile rail row (r-payme) + a PayMe desktop tile (tile-q-payme)
     cloned from the AlipayHK tile, with its own help popover ids
     (#payme-help / #payme-help-panel) behind the SAME [data-help] loop;
  3. CSS: the mobile collapse becomes an explicit flex order (AlipayHK row →
     its note → PayMe row → its note → card row); the desktop grid becomes
     two QR tiles + the card tile (card spans the row below 1100px; three
     columns from 1100px); the PayMe help panel opens leftwards so it cannot
     run past the right edge of a narrow frame;
  4. i18n keys for PayMe in BOTH language tables.

Run from the repo root:  python3 qa/apply_payme_return_20261219.py
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "embed" / "index.html"
BAK = ROOT / "embed" / "index.html.bak-pre-payme-return-20261219"

html = SRC.read_text(encoding="utf-8")
orig = html


def must(hay, needle, what):
    n = hay.count(needle)
    if n != 1:
        raise SystemExit(f"anchor {what!r}: found {n} times, expected 1")
    return hay.index(needle)


def sub(text, old, new, what):
    must(text, old, what)
    return text.replace(old, new, 1)


# ── 0 · back up the pre-change file once ─────────────────────────────────────
if not BAK.exists():
    BAK.write_text(orig, encoding="utf-8")

# ── 1 · CSS ──────────────────────────────────────────────────────────────────
# rails: PayMe accent (PayMe red, the same rule the Nov-21 build carried)
html = sub(
    html,
    ".rails a.r-alipay{border-left:3px solid #1677FF;padding-left:14px}\n"
    ".rails a.r-card{border-left:3px solid var(--navy);padding-left:14px}",
    ".rails a.r-alipay{border-left:3px solid #1677FF;padding-left:14px}\n"
    ".rails a.r-payme{border-left:3px solid #E2001A;padding-left:14px}\n"
    ".rails a.r-card{border-left:3px solid var(--navy);padding-left:14px}",
    "rail accent rules",
)

# pair width: two QR tiles + a card need more room than one QR tile + a card
html = sub(
    html,
    ":root{--pairw:760px;--pairgap:24px}",
    ":root{--pairw:860px;--pairgap:24px}",
    "pair width token",
)

# mobile collapse → explicit flex order so each wallet row keeps its own note
html = sub(
    html,
    "@media (max-width:719.98px){\n"
    "  .paygrid{display:block}\n"
    "  .tile-a > *:not(.tile-a-txt),.tile-a-txt > *:not(.payhelp),.tile-b{display:none}\n"
    "}",
    "@media (max-width:719.98px){\n"
    "  .rails{display:flex;flex-direction:column}\n"
    "  .paygrid{display:contents}\n"
    "  /* 19 Dec: each wallet row is followed by its own receipt note, so the\n"
    "     order is explicit — the grid children become flex items (display:contents) */\n"
    "  .r-alipay{order:1}.tile-q-alipay{order:2}\n"
    "  .r-payme{order:3}.tile-q-payme{order:4}\n"
    "  .r-card{order:5}\n"
    "  .tile-a > *:not(.tile-a-txt),.tile-a-txt > *:not(.payhelp),.tile-b{display:none}\n"
    "}",
    "mobile collapse block",
)

# desktop: 720–1099 = two QR tiles side by side, card spans the row below;
#           ≥1100 = three columns (two QR tiles + card)
html = sub(
    html,
    "@media (min-width:720px) and (max-width:899px){\n"
    "  .tile-a{gap:var(--s5);padding:18px}\n"
    "  .tile-a .tile-qr{width:160px;height:160px}\n"
    "  .tile-b{padding:18px}\n"
    "}",
    "@media (min-width:720px) and (max-width:899px){\n"
    "  .tile-a{gap:var(--s5);padding:18px}\n"
    "  .tile-a .tile-qr{width:160px;height:160px}\n"
    "  .tile-b{padding:18px}\n"
    "}\n"
    "/* 19 Dec: PayMe returns as a third rail. Below 1100px the two QR tiles share a\n"
    "   row and the card tile spans the row beneath; from 1100px the pair becomes a\n"
    "   three-tile row inside a wider pair (1160px). */\n"
    "@media (min-width:720px) and (max-width:1099.98px){\n"
    "  .paygrid{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}\n"
    "  /* the card tile spans the row beneath the two QR tiles as ONE compact row\n"
    "     (glyph | name | destination) — stacked vertically it would add ~200px to a\n"
    "     block whose declared height is sized by the phone */\n"
    "  .tile-b{grid-column:1 / -1;flex-direction:row;align-items:center;gap:var(--s5);padding:18px 22px}\n"
    "  .tile-b .tile-glyph svg{width:46px;height:33px}\n"
    "  .tile-b .tile-link{margin-top:0}\n"
    "  .tile-b .tile-foot{margin:0 0 0 auto;padding-top:0;border-top:0;gap:12px}\n"
    "}\n"
    "@media (min-width:1100px){\n"
    "  :root{--pairw:1160px}\n"
    "  .paygrid{grid-template-columns:minmax(0,1.35fr) minmax(0,1.35fr) minmax(0,1fr)}\n"
    "}\n"
    "@media (min-width:1100px) and (max-width:1279.98px){\n"
    "  .tile-a{gap:var(--s5);padding:18px}\n"
    "  .tile-a .tile-qr{width:160px;height:160px}\n"
    "  .tile-b{padding:18px}\n"
    "}",
    "720-899 band rule",
)

# the mobile note keeps its rail colour per wallet
html = sub(
    html,
    ".rails .payhelp{border-left:3px solid #1677FF}",
    ".rails .payhelp{border-left:3px solid #1677FF}\n"
    ".rails .payhelp-payme{border-left-color:#E2001A}",
    "mobile note rail rule",
)

# help panel: the PayMe trigger sits in the middle tile, so its panel is
# right-anchored (opens leftwards) everywhere it shares the reference geometry
html = sub(
    html,
    "#payhelp .helppop{max-height:clamp(200px,calc(100vh - 300px),340px)}",
    "#payhelp .helppop,#payhelp-payme .helppop{max-height:clamp(200px,calc(100vh - 300px),340px)}\n"
    "/* the PayMe trigger is the SECOND rail on a phone, ~60px lower than the AlipayHK\n"
    "   one, so the same cap ends past the declared payment frame (690zh / 800en).\n"
    "   Bound it by the space that is actually left below it on a narrow frame. */\n"
    "#payhelp-payme .helppop{max-height:clamp(180px,calc(100vh - 490px),340px)}",
    "payhelp panel max-height",
)
html = sub(
    html,
    "@media(min-width:641px){\n"
    "  /* left-anchored, not right: this trigger lives at the left edge of the\n"
    "     payment block, so a right-anchored panel would open away from it */\n"
    "  #payhelp .helppop{left:0;right:auto}\n"
    "}",
    "@media(min-width:641px){\n"
    "  /* left-anchored, not right: this trigger lives at the left edge of the\n"
    "     payment block, so a right-anchored panel would open away from it */\n"
    "  #payhelp .helppop{left:0;right:auto}\n"
    "  /* the PayMe trigger sits in the middle tile: opening leftwards keeps the\n"
    "     panel inside a 720px frame, where a left-anchored 420px panel would not */\n"
    "  #payhelp-payme .helppop{left:auto;right:0}\n"
    "}",
    "641 breakpoint anchor",
)
html = sub(
    html,
    "  #payhelp .helppop{top:0;bottom:auto;left:0;right:auto;\n"
    "                    width:min(420px,calc(100vw - 32px));max-width:420px;\n"
    "                    /* a floor, because a host frame shorter than 340px would make\n"
    "                       the subtraction negative and collapse the panel to nothing */\n"
    "                    max-height:clamp(240px,calc(100vh - 340px),380px)}",
    "  #payhelp .helppop,#payhelp-payme .helppop{top:0;bottom:auto;\n"
    "                    width:min(420px,calc(100vw - 32px));max-width:420px;\n"
    "                    /* a floor, because a host frame shorter than 340px would make\n"
    "                       the subtraction negative and collapse the panel to nothing */\n"
    "                    max-height:clamp(240px,calc(100vh - 340px),380px)}\n"
    "  #payhelp .helppop{left:0;right:auto}\n"
    "  #payhelp-payme .helppop{left:auto;right:0}",
    "720 breakpoint payhelp panel",
)
# the note's dot takes the rail colour
html = sub(
    html,
    "  .payhelp-dot{display:inline-block;width:6px;height:6px;border-radius:50%;\n"
    "               background:#1677FF;margin-right:6px;vertical-align:middle}",
    "  .payhelp-dot{display:inline-block;width:6px;height:6px;border-radius:50%;\n"
    "               background:#1677FF;margin-right:6px;vertical-align:middle}\n"
    "  .payhelp-payme .payhelp-dot{background:#E2001A}",
    "payhelp dot",
)

# ── 2 · HTML: PayMe row + PayMe tile ─────────────────────────────────────────
PAYME_URL = "https://qr.payme.hsbc.com.hk/2/J9idwVdAVdVPhjocykRTAB"

# 2a · the PayMe mobile row goes directly after the AlipayHK row
RAILS_AT = must(html, '    <div class="rails">\n', "rails open")
alipay_row_end = html.index("      </a>\n", html.index('data-rail="alipay" class="r-alipay"', RAILS_AT)) + len("      </a>\n")
payme_row = (
    f'      <a href="{PAYME_URL}" target="_top" rel="noopener" data-rail="payme" class="r-payme">\n'
    '        <span class="nm">PayMe</span>\n'
    '        <span class="sub" data-i18n="s3.payme.sub">Open PayMe and give</span>\n'
    '        <span class="go" aria-hidden="true">↗</span>\n'
    '      </a>\n'
)
html = html[:alipay_row_end] + payme_row + html[alipay_row_end:]

# 2b · mark the existing AlipayHK tile as a QR tile (class hooks for the
#      mobile order + the PayMe clone)
html = sub(
    html,
    '        <div class="tile tile-a">\n'
    '          <img class="tile-qr" loading="eager" src="../assets/logos/alipayhk-qr.png"',
    '        <div class="tile tile-a tile-q tile-q-alipay">\n'
    '          <img class="tile-qr" loading="eager" src="../assets/logos/alipayhk-qr.png"',
    "alipay tile open",
)

# 2c · lift the AlipayHK help block (comment + #payhelp) and rewrite its ids and
#      keys into a PayMe clone; the step content reuses the AlipayHK crops and
#      sentences on purpose (placeholder until Denise sends PayMe screenshots)
PH_START = must(
    html,
    "            <!-- Phase 1: the receipt route for an AlipayHK gift.",
    "payhelp comment start",
)
PH_CLOSE = (
    "              </div>\n"
    "            </div>\n"
    "          </div>\n"
    "        </div>\n"
    '        <div class="tile tile-b">'
)
ph_end = must(html, PH_CLOSE, "payhelp closing stack")
alipay_ph = html[PH_START:ph_end + len("              </div>\n            </div>\n")]
c0 = alipay_ph.index("-->") + 3
payme_ph = (
    "            <!-- PayMe receipt route (19 Dec 2026). Same disclosure as the AlipayHK\n"
    "                 note — .helpbtn + .helppop, aria-expanded, role=\"dialog\", Escape\n"
    "                 closes, focus returns — cloned with PayMe ids so the one\n"
    "                 [data-help] loop wires both. Denise's PayMe receipt screenshots\n"
    "                 arrive later: the steps reuse the AlipayHK crops and sentences as\n"
    "                 a placeholder, and the intro/outro say so. -->" + alipay_ph[c0:]
)
for old, new, what in (
    ('<div class="payhelp" id="payhelp">', '<div class="payhelp payhelp-payme" id="payhelp-payme">', "payhelp div"),
    ('id="alipay-help"', 'id="payme-help"', "help button id"),
    ('aria-controls="alipay-help-panel"', 'aria-controls="payme-help-panel"', "aria-controls"),
    ('data-help="alipay-help-panel"', 'data-help="payme-help-panel"', "data-help"),
    ('id="alipay-help-panel"', 'id="payme-help-panel"', "panel id"),
    ('aria-labelledby="alipay-help-title"', 'aria-labelledby="payme-help-title"', "panel labelledby"),
    ('id="alipay-help-title" data-i18n="s3.rcpt.title">Getting a receipt from AlipayHK</h3>',
     'id="payme-help-title" data-i18n="s3.rcpt.payme.title">Getting a receipt from PayMe</h3>', "title"),
    ('<p data-i18n="s3.rcpt.intro">Two ways. The first is easiest: tick the box while you give.</p>',
     '<p data-i18n="s3.rcpt.payme.intro">AlipayHK steps and screens are shown for now; PayMe captures will follow.</p>', "intro"),
    ('aria-labelledby="alipay-o1-h"', 'aria-labelledby="payme-o1-h"', "o1 labelledby"),
    ('id="alipay-o1-h"', 'id="payme-o1-h"', "o1 id"),
    ('aria-labelledby="alipay-o2-h"', 'aria-labelledby="payme-o2-h"', "o2 labelledby"),
    ('id="alipay-o2-h"', 'id="payme-o2-h"', "o2 id"),
    ('data-i18n="s3.receipt.line">Need a receipt? Apply inside AlipayHK.',
     'data-i18n="s3.receipt.line.payme">Need a receipt? Apply inside PayMe.', "receipt line"),
    ('data-i18n-aria="s3.receipt.btn"', 'data-i18n-aria="s3.receipt.btn.payme"', "receipt btn aria"),
    ('data-i18n="s3.rcpt.outro">The app is shown in Chinese; the buttons sit in the same place on your screen.',
     'data-i18n="s3.rcpt.payme.outro">Screens show AlipayHK; they will be replaced with PayMe captures.', "outro"),
):
    payme_ph = sub(payme_ph, old, new, "payme help " + what)

payme_tile = (
    "        <!-- PayMe returns as a third rail (19 Dec 2026): same tile shape as\n"
    "             AlipayHK — the tight 264px crop of the PayMe donation QR (the code\n"
    "             decodes to qr.payme.hsbc.com.hk), the name and the scan line, plus\n"
    "             the receipt note and its popover. -->\n"
    '        <div class="tile tile-a tile-q tile-q-payme">\n'
    '          <img class="tile-qr" loading="eager" src="../assets/logos/payme-qr.png" width="264" height="264"\n'
    '               alt="PayMe donation QR code for The Fred Hollows Foundation" data-i18n-alt="s3.qr.alt.payme">\n'
    '          <div class="tile-a-txt">\n'
    f'            <a class="tile-link" href="{PAYME_URL}" target="_top" rel="noopener" data-rail="payme">\n'
    '              <b class="tile-nm">PayMe</b>\n'
    '            </a>\n'
    '            <span class="tile-sub" data-i18n="s3.scan">Scan with your phone</span>\n'
    + payme_ph +
    "          </div>\n"
    "        </div>\n"
)
# insert the PayMe tile after the AlipayHK tile, before the card tile
# (indices moved when the row/class edits landed, so re-locate)
tile_b_at = must(html, '        <div class="tile tile-b">', "card tile open")
html = html[:tile_b_at] + payme_tile + html[tile_b_at:]

# ── 3 · i18n: zh-HK and en ───────────────────────────────────────────────────
ZADDS = (
    '      "s3.qr.alt.payme": "PayMe 捐款二維碼（護瞳行動）",\n'
    '      "s3.payme.sub": "開啟 PayMe 完成捐款",\n'
    '      "s3.receipt.line.payme": "需要收據？可於 PayMe 內申請。",\n'
    '      "s3.receipt.btn.payme": "如何在 PayMe 內申請收據",\n'
    '      "s3.rcpt.payme.title": "在 PayMe 索取捐款收據",\n'
    '      "s3.rcpt.payme.intro": "暫用 AlipayHK 流程及截圖作示範，PayMe 截圖稍後補上。",\n'
    '      "s3.rcpt.payme.outro": "截圖為 AlipayHK 介面，待 PayMe 截圖提供後更新。",\n'
)
EADDS = (
    '      "s3.qr.alt.payme": "PayMe donation QR code for The Fred Hollows Foundation",\n'
    '      "s3.payme.sub": "Open PayMe and give",\n'
    '      "s3.receipt.line.payme": "Need a receipt? Apply inside PayMe.",\n'
    '      "s3.receipt.btn.payme": "How to apply for a receipt in PayMe",\n'
    '      "s3.rcpt.payme.title": "Getting a receipt from PayMe",\n'
    '      "s3.rcpt.payme.intro": "AlipayHK steps and screens are shown for now; PayMe captures will follow.",\n'
    '      "s3.rcpt.payme.outro": "Screens show AlipayHK; they will be replaced with PayMe captures.",\n'
)

html = sub(
    html,
    '      "s3.qr.alt.alipay": "AlipayHK 捐款二維碼（護瞳行動）",\n',
    '      "s3.qr.alt.alipay": "AlipayHK 捐款二維碼（護瞳行動）",\n' + ZADDS,
    "zh alt/alipay block",
)
html = sub(
    html,
    '      "s3.lede": "以手機掃描 AlipayHK 二維碼，或於護瞳行動網站以信用卡付款。",',
    '      "s3.lede": "以手機掃描 PayMe 或 AlipayHK 二維碼，或於護瞳行動網站以信用卡付款。",',
    "zh lede",
)
html = sub(
    html,
    '      "s3.qr.alt.alipay": "AlipayHK donation QR code for The Fred Hollows Foundation",\n',
    '      "s3.qr.alt.alipay": "AlipayHK donation QR code for The Fred Hollows Foundation",\n' + EADDS,
    "en alt/alipay block",
)
html = sub(
    html,
    '      "s3.lede": "Scan the AlipayHK code with your phone, or pay by credit card on the Foundation\'s donation page.",',
    '      "s3.lede": "Scan the PayMe or AlipayHK code with your phone, or pay by credit card on the Foundation\'s donation page.",',
    "en lede",
)

# the default (no-JS) lede text in the markup follows the same copy
html = sub(
    html,
    '<p class="lede" data-i18n="s3.lede">Scan the code with your phone, or open the app on this device.</p>',
    '<p class="lede" data-i18n="s3.lede">Scan the PayMe or AlipayHK code with your phone, or pay by credit card on the Foundation\'s donation page.</p>',
    "lede markup",
)

SRC.write_text(html, encoding="utf-8")

# ── 4 · self-check ───────────────────────────────────────────────────────────
assert html != orig
assert html.count('data-rail="payme"') == 2, html.count('data-rail="payme"')
assert html.count('id="payme-help"') == 1 and html.count('id="payme-help-panel"') == 1
assert html.count('id="payhelp-payme"') == 1
assert html.count("payme-qr.png") == 1
assert html.count('"s3.payme.sub"') == 3   # 2 tables + the markup attribute
assert html.count('"s3.rcpt.payme.title"') == 3
print("applied: PayMe rail + tile + tooltip + i18n ->", SRC)
