#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PayMe receipt tooltip: the real PayMe screenshot + an email request button (29 Dec 2026).

Kevin: PayMe gives ONLY the payment confirmation screen, with the transaction code
at the very bottom — that screenshot is the only receipt evidence, and the donor
must email it to the Foundation (Hkinfo@hollows.org) to get a receipt. So:

  1. the PayMe panel's two copied AlipayHK flows are replaced by ONE two-step flow
     using Denise's PayMe confirmation screenshot (cropped 400px WebP):
       payme-receipt-step-1.webp   logo → amount → date
       payme-receipt-step-2.webp   the transaction code above the barcode
  2. a `mailto:Hkinfo@hollows.org` button inside the panel, with a pre-filled
     subject and body (requesting a donation receipt; the donor fills in name,
     amount, date, receipt name and attaches the screenshot);
  3. the mailto is bilingual: data-mailto-zh / data-mailto-en pre-encoded hrefs,
     swapped in applyLang() exactly like the data-src-zh crop swap;
  4. copy for PayMe in both i18n tables.

Run from the repo root:  python3 qa/apply_payme_receipt_email_20261229.py
"""
import pathlib
from urllib.parse import quote, unquote

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "embed" / "index.html"
BAK = ROOT / "embed" / "index.html.bak-pre-payme-email-20261229"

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


if not BAK.exists():
    BAK.write_text(orig, encoding="utf-8")

# ── mailto payloads (per language; recipient fixed) ──────────────────────────
TO = "Hkinfo@hollows.org"
ZH_SUBJECT = "捐款收據申請 — PayMe 捐款（護瞳行動）"
ZH_BODY = (
    "你好，\n\n"
    "本人透過 PayMe 捐款予護瞳行動（The Fred Hollows Foundation），現申請捐款收據。"
    "PayMe 付款確認畫面截圖已附於本電郵。\n\n"
    "交易編號（截圖底部）：\n"
    "捐款金額：HK$\n"
    "捐款日期：\n"
    "捐款人姓名：\n"
    "收據抬頭（英文姓名）：\n"
    "聯絡電郵：\n\n"
    "謝謝。"
)
EN_SUBJECT = "Donation receipt request — PayMe gift (The Fred Hollows Foundation)"
EN_BODY = (
    "Hello,\n\n"
    "I made a donation to The Fred Hollows Foundation via PayMe and would like to "
    "request a donation receipt. The PayMe payment confirmation screenshot is attached "
    "to this email.\n\n"
    "Transaction code (bottom of the screenshot):\n"
    "Donation amount: HK$\n"
    "Donation date:\n"
    "Donor name:\n"
    "Name on receipt (English):\n"
    "Contact email:\n\n"
    "Thank you."
)


def mailto(subject, body):
    return f"mailto:{TO}?subject={quote(subject)}&body={quote(body)}"


def attr(url):
    return url.replace("&", "&amp;")


MAILTO_ZH = attr(mailto(ZH_SUBJECT, ZH_BODY))
MAILTO_EN = attr(mailto(EN_SUBJECT, EN_BODY))

# ── 1 · CSS: the email button ────────────────────────────────────────────────
html = sub(
    html,
    ".houtro{margin:var(--s4) 0 0;font-size:var(--t-cap);line-height:1.55;color:var(--muted)}",
    ".houtro{margin:var(--s4) 0 0;font-size:var(--t-cap);line-height:1.55;color:var(--muted)}\n"
    "/* 29 Dec: the PayMe receipt request is an email — a mailto: anchor styled as a\n"
    "   quiet navy-outline button (44px target, same hairline language as the panel) */\n"
    ".helpmail{margin:var(--s4) 0 0;display:inline-flex;align-items:center;justify-content:center;\n"
    "          min-height:44px;padding:10px 16px;border:1px solid var(--navy);border-radius:3px;\n"
    "          font-size:var(--t-cap);font-weight:700;color:var(--navy);text-decoration:none;\n"
    "          transition:background-color 140ms var(--ease),color 140ms var(--ease)}\n"
    ".helpmail:hover,.helpmail:focus-visible{background:var(--navy);color:var(--white)}\n"
    ".helpmail-hint{margin:6px 0 0;font-size:var(--t-cap);line-height:1.5;color:var(--muted)}",
    "houtro rule",
)

# ── 2 · HTML: replace the copied AlipayHK flows with the PayMe flow ──────────
PANEL_START = must(
    html,
    '                <p data-i18n="s3.rcpt.payme.intro">AlipayHK steps and screens are shown for now; PayMe captures will follow.</p>',
    "payme intro",
)
OUTRO_START = must(
    html,
    '                <p class="houtro" data-i18n="s3.rcpt.payme.outro">Screens show AlipayHK; they will be replaced with PayMe captures.</p>',
    "payme outro",
)
assert OUTRO_START > PANEL_START
outro_end = OUTRO_START + len(
    '                <p class="houtro" data-i18n="s3.rcpt.payme.outro">Screens show AlipayHK; they will be replaced with PayMe captures.</p>'
)

NEW_PANEL = (
    '                <p data-i18n="s3.rcpt.payme.intro">PayMe shows only this confirmation screen after payment — there is no other record. Take a screenshot and email the Foundation to request your receipt.</p>\n'
    '\n'
    '                <div class="hsec" data-opt="1" role="group" aria-labelledby="payme-o1-h">\n'
    '                  <h4 class="hsec-h" id="payme-o1-h" data-i18n="s3.rcpt.payme.head">After you give</h4>\n'
    '                  <ol class="hsteps">\n'
    '                    <li>\n'
    '                      <span class="n" data-i18n="s3.rcpt.o1.s1t">Step 1</span>\n'
    '                      <img loading="eager" src="../assets/help/payme-receipt-step-1.webp?v=20261229b" width="750" height="490"\n'
    '                           alt="PayMe payment confirmation screen: the Foundation\'s logo, a line saying you have transferred to The Fred Hollows Foundation, HK$150, the gift label and the date and time" data-i18n-alt="s3.rcpt.payme.alt1">\n'
    '                      <p data-i18n="s3.rcpt.payme.s1">When the payment completes, PayMe shows this confirmation: the amount, the date and the gift name.</p>\n'
    '                    </li>\n'
    '\n'
    '                    <li>\n'
    '                      <span class="n" data-i18n="s3.rcpt.o1.s2t">Step 2</span>\n'
    '                      <img loading="lazy" src="../assets/help/payme-receipt-step-2.webp?v=20261229b" width="750" height="180"\n'
    '                           alt="The bottom of the PayMe confirmation: a transaction code sitting above a barcode" data-i18n-alt="s3.rcpt.payme.alt2">\n'
    '                      <p data-i18n="s3.rcpt.payme.s2">The transaction code at the very bottom, above the barcode, is the only record PayMe gives — screenshot the whole screen.</p>\n'
    '                    </li>\n'
    '                  </ol>\n'
    '                  <!-- 29 Dec: the donor must email the screenshot to the Foundation.\n'
    '                       mailto: with a pre-filled subject and body per language —\n'
    '                       data-mailto-zh / data-mailto-en are swapped in applyLang(). -->\n'
    f'                  <a class="helpmail" id="payme-email" href="{MAILTO_EN}"\n'
    f'                     data-mailto-zh="{MAILTO_ZH}" data-mailto-en="{MAILTO_EN}"\n'
    '                     data-i18n="s3.rcpt.payme.cta">Request receipt by email</a>\n'
    '                  <p class="helpmail-hint" data-i18n="s3.rcpt.payme.hint">If your email app does not open, write to Hkinfo@hollows.org.</p>\n'
    '                </div>\n'
    '\n'
    '                <p class="houtro" data-i18n="s3.rcpt.payme.outro">Attach the screenshot to your email and give the donor\'s name, the name for the receipt (in English) and a contact email.</p>'
)
html = html[:PANEL_START] + NEW_PANEL + html[outro_end:]

# the mobile/desktop note line now teaches the email route
html = sub(
    html,
    '<span data-i18n="s3.receipt.line.payme">Need a receipt? Apply inside PayMe.</span>',
    '<span data-i18n="s3.receipt.line.payme">Need a receipt? Email the Foundation your screenshot.</span>',
    "payme note line",
)

# ── 3 · JS: swap the mailto per language ─────────────────────────────────────
ANCHOR = (
    "    $$(\"[data-src-zh]\").forEach(function(e){\n"
    "      var k = (L === \"en\") ? \"en\" : \"zh\";\n"
    "      var s = e.getAttribute(\"data-src-\" + k);\n"
    "      var d = (e.getAttribute(\"data-wh-\" + k) || \"\").split(\"x\");\n"
    "      if (s && e.getAttribute(\"src\") !== s) e.setAttribute(\"src\", s);\n"
    "      if (d.length === 2) { e.setAttribute(\"width\", d[0]); e.setAttribute(\"height\", d[1]); }\n"
    "    });"
)
html = sub(
    html,
    ANCHOR,
    ANCHOR + "\n"
    "    /* 29 Dec: the PayMe receipt request is a mailto: whose subject and body follow\n"
    "       the frame's language (pre-encoded in data-mailto-zh / data-mailto-en). */\n"
    "    $$(\"[data-mailto-zh]\").forEach(function(e){\n"
    "      var k = (L === \"en\") ? \"en\" : \"zh\";\n"
    "      var h = e.getAttribute(\"data-mailto-\" + k);\n"
    "      if (h) e.setAttribute(\"href\", h);\n"
    "    });",
    "applyLang crop loop",
)

# the click handler: inside a host frame a mailto can be silently swallowed
BOOT = "  /* ---------- boot ---------- */"
handler = (
    "  $$(\"[data-mailto-zh]\").forEach(function (a) {\n"
    "    a.addEventListener(\"click\", function (e) {\n"
    "      var href = a.getAttribute(\"href\");\n"
    "      if (!href) return;\n"
    "      e.preventDefault();\n"
    "      if (window.top === window) { window.location.href = href; return; }\n"
    "      try { window.top.location.href = href; }\n"
    "      catch (err) {\n"
    "        try { window.open(href, \"_blank\"); }\n"
    "        catch (e2) { window.location.href = href; }\n"
    "      }\n"
    "    });\n"
    "  });\n\n"
)
html = sub(html, BOOT, handler + BOOT, "boot anchor for the mailto click handler")

# ── 4 · i18n (zh-HK and en) ──────────────────────────────────────────────────
ZH_OLD = (
    '      "s3.receipt.line.payme": "需要收據？可於 PayMe 內申請。",\n'
    '      "s3.receipt.btn.payme": "如何在 PayMe 內申請收據",\n'
    '      "s3.rcpt.payme.title": "在 PayMe 索取捐款收據",\n'
    '      "s3.rcpt.payme.intro": "暫用 AlipayHK 流程及截圖作示範，PayMe 截圖稍後補上。",\n'
    '      "s3.rcpt.payme.outro": "截圖為 AlipayHK 介面，待 PayMe 截圖提供後更新。",\n'
)
ZH_NEW = (
    '      "s3.receipt.line.payme": "需要收據？截圖後電郵至護瞳行動。",\n'
    '      "s3.receipt.btn.payme": "如何以 PayMe 捐款索取收據",\n'
    '      "s3.rcpt.payme.title": "在 PayMe 索取捐款收據",\n'
    '      "s3.rcpt.payme.intro": "PayMe 付款後只會顯示確認畫面，沒有其他紀錄。請截圖並電郵至護瞳行動申請收據。",\n'
    '      "s3.rcpt.payme.head": "付款後",\n'
    '      "s3.rcpt.payme.s1": "付款完成後，PayMe 顯示確認畫面：金額、日期及捐款名稱。",\n'
    '      "s3.rcpt.payme.alt1": "PayMe 付款確認畫面：護瞳行動標誌、「您已過數給 The Fred Hollows Foundation」、金額 HK$150、護瞳行動捐款及日期時間",\n'
    '      "s3.rcpt.payme.s2": "畫面最底部的交易編號（條碼上方）是 PayMe 提供的唯一紀錄，請截圖整個畫面。",\n'
    '      "s3.rcpt.payme.alt2": "PayMe 確認畫面底部：一串交易編號置於條碼上方",\n'
    '      "s3.rcpt.payme.cta": "以電郵申請收據",\n'
    '      "s3.rcpt.payme.hint": "如電郵程式沒有開啟，請直接電郵至 Hkinfo@hollows.org。",\n'
    '      "s3.rcpt.payme.outro": "電郵請附上該截圖，並註明捐款人姓名、收據抬頭（英文姓名）及聯絡電郵。",\n'
)
EN_OLD = (
    '      "s3.receipt.line.payme": "Need a receipt? Apply inside PayMe.",\n'
    '      "s3.receipt.btn.payme": "How to apply for a receipt in PayMe",\n'
    '      "s3.rcpt.payme.title": "Getting a receipt from PayMe",\n'
    '      "s3.rcpt.payme.intro": "AlipayHK steps and screens are shown for now; PayMe captures will follow.",\n'
    '      "s3.rcpt.payme.outro": "Screens show AlipayHK; they will be replaced with PayMe captures.",\n'
)
EN_NEW = (
    '      "s3.receipt.line.payme": "Need a receipt? Email the Foundation your screenshot.",\n'
    '      "s3.receipt.btn.payme": "How to request a receipt for a PayMe gift",\n'
    '      "s3.rcpt.payme.title": "Getting a receipt from PayMe",\n'
    '      "s3.rcpt.payme.intro": "PayMe shows only this confirmation screen after payment \\u2014 there is no other record. Take a screenshot and email the Foundation to request your receipt.",\n'
    '      "s3.rcpt.payme.head": "After you give",\n'
    '      "s3.rcpt.payme.s1": "When the payment completes, PayMe shows this confirmation: the amount, the date and the gift name.",\n'
    '      "s3.rcpt.payme.alt1": "PayMe payment confirmation screen: the Foundation\'s logo, a line saying you have transferred to The Fred Hollows Foundation, HK$150, the gift label and the date and time",\n'
    '      "s3.rcpt.payme.s2": "The transaction code at the very bottom, above the barcode, is the only record PayMe gives \\u2014 screenshot the whole screen.",\n'
    '      "s3.rcpt.payme.alt2": "The bottom of the PayMe confirmation: a transaction code sitting above a barcode",\n'
    '      "s3.rcpt.payme.cta": "Request receipt by email",\n'
    '      "s3.rcpt.payme.hint": "If your email app does not open, write to Hkinfo@hollows.org.",\n'
    '      "s3.rcpt.payme.outro": "Attach the screenshot to your email and give the donor\'s name, the name for the receipt (in English) and a contact email.",\n'
)
html = sub(html, ZH_OLD, ZH_NEW, "zh payme keys")
html = sub(html, EN_OLD, EN_NEW, "en payme keys")

SRC.write_text(html, encoding="utf-8")

# ── self-check ───────────────────────────────────────────────────────────────
assert html != orig
assert html.count('id="payme-email"') == 1
assert html.count("mailto:Hkinfo@hollows.org?") == 3   # href (default en) + data-mailto-zh + data-mailto-en
assert html.count("../assets/help/payme-receipt-step-1.webp") == 1
assert html.count("../assets/help/payme-receipt-step-2.webp") == 1
# the PayMe panel now has ONE flow: the AlipayHK panel is the only one with data-opt="2"
assert html.count('data-opt="2"') == 1, html.count('data-opt="2"')
assert "payme-receipt-step" in html and "PayMe captures will follow" not in html
print("applied: PayMe receipt screenshot + mailto button ->", SRC)
