#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Swap the PayMe receipt crops to the higher-resolution PayMe capture (31 Dec 2026).

Kevin sent the full-screen PayMe confirmation (735x1600: status bar down to the
barcode). The two tooltip crops are re-cut from it at native width (719px, no
downscale), so on retina the text stays sharp; the copy/alt mention the
「要收據」 label and HK$1.00 instead of the old shot's HK$150 / 護瞳行動捐款.

Run from the repo root:  python3 qa/apply_payme_sharper_capture_20261231.py
"""
import pathlib
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC_IMG = pathlib.Path("/Users/cya822/.hermes/cache/documents/files/dust-camp-shop.jpg")
SRC = ROOT / "embed" / "index.html"
BAK = ROOT / "embed" / "index.html.bak-pre-payme-sharper-20261231"

html = SRC.read_text(encoding="utf-8")
orig = html
if not BAK.exists():
    BAK.write_text(orig, encoding="utf-8")

# ── 1 · crops, native width (band map: logo 261-369 … date 599-619; code 1392-1412, barcode 1432-1493)
im = Image.open(SRC_IMG).convert("RGB")
assert im.size == (735, 1600), im.size
c1 = im.crop((8, 235, 727, 640))    # logo → amount → 要收據 → date
c1.save(ROOT / "assets/help/payme-receipt-step-1.webp", "WEBP", quality=90, method=6)
c2 = im.crop((8, 1360, 727, 1510))  # transaction code + barcode
c2.save(ROOT / "assets/help/payme-receipt-step-2.webp", "WEBP", quality=90, method=6)
W1, H1, W2, H2 = c1.width, c1.height, c2.width, c2.height
print("crops", (W1, H1), (W2, H2))


def sub(old, new, what):
    global html
    assert html.count(old) == 1, (what, html.count(old))
    html = html.replace(old, new, 1)


# ── 2 · markup: new dims + cache-bust + alt text
sub('src="../assets/help/payme-receipt-step-1.webp?v=20261229b" width="750" height="490"',
    f'src="../assets/help/payme-receipt-step-1.webp?v=20261231" width="{W1}" height="{H1}"', "step1 attrs")
sub('src="../assets/help/payme-receipt-step-2.webp?v=20261229b" width="750" height="180"',
    f'src="../assets/help/payme-receipt-step-2.webp?v=20261231" width="{W2}" height="{H2}"', "step2 attrs")
sub('alt="PayMe payment confirmation screen: the Foundation\'s logo, a line saying you have transferred to The Fred Hollows Foundation, HK$150, the gift label and the date and time"',
    'alt="PayMe payment confirmation screen: the Foundation\'s logo, a line saying you have transferred to The Fred Hollows Foundation, HK$1.00, the receipt label and the date and time"',
    "en alt1")

# ── 3 · i18n copy: the sample is now HK$1.00 with a 要收據 label
sub('      "s3.rcpt.payme.s1": "付款完成後，PayMe 顯示確認畫面：金額、日期及捐款名稱。",\n',
    '      "s3.rcpt.payme.s1": "付款完成後，PayMe 顯示確認畫面：金額、日期及備註。",\n', "zh s1")
sub('      "s3.rcpt.payme.alt1": "PayMe 付款確認畫面：護瞳行動標誌、「您已過數給 The Fred Hollows Foundation」、金額 HK$150、護瞳行動捐款及日期時間",\n',
    '      "s3.rcpt.payme.alt1": "PayMe 付款確認畫面：護瞳行動標誌、「您已過數給 The Fred Hollows Foundation」、金額 HK$1.00、標籤「要收據」及日期時間",\n', "zh alt1")
sub('      "s3.rcpt.payme.s1": "When the payment completes, PayMe shows this confirmation: the amount, the date and the gift name.",\n',
    '      "s3.rcpt.payme.s1": "When the payment completes, PayMe shows this confirmation: the amount, the date and the note.",\n', "en s1")
sub('      "s3.rcpt.payme.alt1": "PayMe payment confirmation screen: the Foundation\'s logo, a line saying you have transferred to The Fred Hollows Foundation, HK$150, the gift label and the date and time",\n',
    '      "s3.rcpt.payme.alt1": "PayMe payment confirmation screen: the Foundation\'s logo, a line saying you have transferred to The Fred Hollows Foundation, HK$1.00, the receipt label and the date and time",\n', "en alt1")

SRC.write_text(html, encoding="utf-8")
assert html != orig
assert html.count("v=20261231") == 2
print("applied: sharper PayMe capture ->", SRC)
