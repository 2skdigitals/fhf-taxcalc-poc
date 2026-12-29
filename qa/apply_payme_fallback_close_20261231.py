#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Add a close (✕) button to the PayMe email fallback block (31 Dec 2026).

Kevin: the fallback content block (電郵程式沒有開啟？請發送至 Hkinfo@hollows.org …
text + 複製電郵內容) needs its own dismiss control. Both instances (tile overlay
and tooltip) get a 44px ✕ in the top-right corner; clicking it hides the block
(same reset as opening a tooltip already does).

Run from the repo root:  python3 qa/apply_payme_fallback_close_20261231.py
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "embed" / "index.html"
BAK = ROOT / "embed" / "index.html.bak-pre-payme-fallback-close-20261231"

html = SRC.read_text(encoding="utf-8")
orig = html
if not BAK.exists():
    BAK.write_text(orig, encoding="utf-8")


def sub(old, new, what):
    global html
    assert html.count(old) == 1, (what, html.count(old))
    html = html.replace(old, new, 1)


# ── 1 · CSS: the block becomes positioned; ✕ top-right, 44px hit target ──────
sub(".mailfall{margin:10px 0 0;padding:10px 12px;border:1px solid var(--line-2);border-radius:4px}",
    ".mailfall{position:relative;margin:10px 0 0;padding:10px 12px;border:1px solid var(--line-2);border-radius:4px}\n"
    ".mailfall-x{position:absolute;top:4px;right:4px;display:inline-flex;align-items:center;justify-content:center;\n"
    "            width:44px;height:44px;border:0;border-radius:3px;background:none;color:var(--ink-2);\n"
    "            font-size:16px;line-height:1;cursor:pointer}\n"
    ".mailfall-x:hover,.mailfall-x:focus-visible{background:var(--line)}",
    "mailfall css")

# ── 2 · HTML: the ✕ inside both fallback blocks ──────────────────────────────
for fid, ind in (("payme-email-tile", " " * 12), ("payme-email", " " * 16)):
    old = f'<div class="mailfall{ " mailfall-abs" if fid.endswith("tile") else ""}" data-for="{fid}" hidden>\n'
    assert html.count(old) == 1, (fid, html.count(old))
    new = old + (
        f'{ind}  <button type="button" class="mailfall-x" data-mail-close aria-label="Close the email text"\n'
        f'{ind}          data-i18n-aria="s3.rcpt.payme.fallback.close">&#10005;</button>\n'
    )
    html = html.replace(old, new, 1)

# ── 3 · i18n aria label ──────────────────────────────────────────────────────
sub('      "s3.rcpt.payme.copied": "已複製",\n',
    '      "s3.rcpt.payme.copied": "已複製",\n'
    '      "s3.rcpt.payme.fallback.close": "關閉電郵內容",\n', "zh close key")
sub('      "s3.rcpt.payme.copied": "Copied",\n',
    '      "s3.rcpt.payme.copied": "Copied",\n'
    '      "s3.rcpt.payme.fallback.close": "Close the email text",\n', "en close key")

# ── 4 · JS: close handler ────────────────────────────────────────────────────
anchor = '  $$("[data-mail-copy]").forEach(function (b2) {'
assert html.count(anchor) == 1
html = html.replace(anchor,
    '  $$("[data-mail-close]").forEach(function (x) {\n'
    '    x.addEventListener("click", function () {\n'
    '      var fb = x.closest(".mailfall");\n'
    '      if (fb) { fb.hidden = true; scheduleHeight(); }\n'
    '    });\n'
    '  });\n'
    + anchor, 1)

SRC.write_text(html, encoding="utf-8")
assert html != orig
assert html.count('class="mailfall-x"') == 2
print("applied: fallback close button ->", SRC)
