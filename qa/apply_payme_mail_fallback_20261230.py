#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Give the PayMe email CTA a guaranteed visible result (30 Dec 2026).

Kevin: clicking the email button did nothing — his mail app did not launch. A
mailto: is only a request to the OS: a sandboxed preview pane, an Electron
webview or a machine with no mail handler swallows it silently. So the click
now ALWAYS produces a visible result:

  * it still tries the mailto (top document / new tab) as before;
  * if the window still has focus ~900ms later — i.e. no mail app took over —
    a fallback opens right under the button: recipient, the pre-filled subject
    and body as selectable text, and a "copy" button.

Both anchors get their own fallback (tile + tooltip). Copy text is built from the
same bilingual mailto payload (data-mailto-zh / data-mailto-en).

Run from the repo root:  python3 qa/apply_payme_mail_fallback_20261230.py
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "embed" / "index.html"
BAK = ROOT / "embed" / "index.html.bak-pre-payme-mail-fallback-20261230"

html = SRC.read_text(encoding="utf-8")
orig = html


def must(hay, needle, what):
    n = hay.count(needle)
    if n != 1:
        raise SystemExit(f"anchor {what!r}: found {n} times, expected 1")
    return hay.index(needle)


if not BAK.exists():
    BAK.write_text(orig, encoding="utf-8")

# ── 1 · CSS ──────────────────────────────────────────────────────────────────
anchor_css = ".helpmail-tile{margin-top:10px;position:relative;z-index:2}"
html = must_replace = html.replace(
    anchor_css,
    anchor_css + "\n"
    ".mailfall{margin:10px 0 0;padding:10px 12px;border:1px solid var(--line-2);border-radius:4px}\n"
    ".mailfall p{margin:0 0 6px;font-size:var(--t-cap);line-height:1.5;color:var(--ink-2)}\n"
    ".mailtext{display:block;width:100%;min-height:60px;max-height:60px;resize:none;font:inherit;font-size:12px;line-height:1.45;\n"
    "          color:var(--ink-2);background:none;border:1px solid var(--line);border-radius:3px;padding:6px}\n"
    ".helpmail-copy{margin-top:8px;min-height:44px;padding:8px 14px;border:1px solid var(--navy);\n"
    "               border-radius:3px;background:none;color:var(--navy);font-size:var(--t-cap);\n"
    "               font-weight:700;cursor:pointer}\n"
    ".helpmail-copy:hover,.helpmail-copy:focus-visible{background:var(--navy);color:var(--white)}",
    1,
)

# ── 2 · fallback blocks (tile and tooltip) ───────────────────────────────────
FB = (
    '<div class="mailfall{cloak}" data-for="{id}" hidden>\n'
    '{ind}<p data-i18n-html="s3.rcpt.payme.fallback">Email app did not open? Send to <b>Hkinfo@hollows.org</b>:</p>\n'
    '{ind}<textarea class="mailtext" readonly rows="3"></textarea>\n'
    '{ind}<button type="button" class="helpmail-copy" data-mail-copy="{id}" data-i18n="s3.rcpt.payme.copy">Copy email text</button>\n'
    '{ind2}</div>\n'
)

# tile button: locate by its unique id, insert right after its closing </a>
i = must(html, 'id="payme-email-tile"', "tile CTA id")
end = html.index("</a>\n", i) + len("</a>\n")
fb_tile = FB.format(id="payme-email-tile", ind=" " * 12, ind2=" " * 12, cloak=" mailfall-abs")
html = html[:end] + fb_tile + html[end:]

# tooltip button closes at 18-space indent, just before the hint paragraph
tip_hint = '                  <p class="helpmail-hint" data-i18n="s3.rcpt.payme.hint">'
j = must(html, tip_hint, "tooltip hint")
fb_tip = FB.format(id="payme-email", ind=" " * 18, ind2=" " * 16, cloak="")
html = html[:j] + fb_tip + html[j:]

# ── 3 · i18n keys ────────────────────────────────────────────────────────────
html = html.replace(
    '      "s3.rcpt.payme.hint": "如電郵程式沒有開啟，請直接電郵至 Hkinfo@hollows.org。",\n',
    '      "s3.rcpt.payme.hint": "如電郵程式沒有開啟，請直接電郵至 Hkinfo@hollows.org。",\n'
    '      "s3.rcpt.payme.fallback": "電郵程式沒有開啟？請發送至 <b>Hkinfo@hollows.org</b>：",\n'
    '      "s3.rcpt.payme.copy": "複製電郵內容",\n'
    '      "s3.rcpt.payme.copied": "已複製",\n',
    1,
)
html = html.replace(
    '      "s3.rcpt.payme.hint": "If your email app does not open, write to Hkinfo@hollows.org.",\n',
    '      "s3.rcpt.payme.hint": "If your email app does not open, write to Hkinfo@hollows.org.",\n'
    '      "s3.rcpt.payme.fallback": "Email app did not open? Send to <b>Hkinfo@hollows.org</b>:",\n'
    '      "s3.rcpt.payme.copy": "Copy email text",\n'
    '      "s3.rcpt.payme.copied": "Copied",\n',
    1,
)

# ── 4 · JS: click handler + fallback + copy ──────────────────────────────────
OLD_START = "  /* ---------- the PayMe receipt mailto ----------"
OLD_END = "  /* ---------- boot ---------- */"
a, b = must(html, OLD_START, "mailto handler start"), must(html, OLD_END, "boot anchor")
assert b > a
NEW_JS = (
    "  /* ---------- the PayMe receipt mailto ----------\n"
    "     A mailto: is only a request to the OS: a sandboxed preview pane, an\n"
    "     Electron webview or a machine with no mail handler swallows it silently.\n"
    "     So the click tries the mailto (top document, then a new tab), and if the\n"
    "     window still has focus 900ms later — no mail app took over — the fallback\n"
    "     opens under the button: recipient, the pre-filled text, and a copy button. */\n"
    "  function mailParts(href){\n"
    "    var q = href.split(\"?\")[1] || \"\";\n"
    "    var out = {to: href.replace(/^mailto:/i, \"\").split(\"?\")[0], subject: \"\", body: \"\"};\n"
    "    q.split(\"&\").forEach(function (kv) {\n"
    "      var i = kv.indexOf(\"=\"); if (i < 0) return;\n"
    "      var k = kv.slice(0, i), v = kv.slice(i + 1);\n"
    "      try { v = decodeURIComponent(v.replace(/\\+/g, \" \")); } catch (e) {}\n"
    "      if (k === \"subject\") out.subject = v;\n"
    "      if (k === \"body\") out.body = v;\n"
    "    });\n"
    "    return out;\n"
    "  }\n"
    "  $$(\"[data-mailto-zh]\").forEach(function (a) {\n"
    "    a.addEventListener(\"click\", function (e) {\n"
    "      var href = a.getAttribute(\"href\");\n"
    "      if (!href) return;\n"
    "      e.preventDefault();\n"
    "      var fb = document.querySelector('.mailfall[data-for=\"' + a.id + '\"]');\n"
    "      if (fb) {\n"
    "        var ta = fb.querySelector(\".mailtext\");\n"
    "        var p = mailParts(href);\n"
    "        if (ta) ta.value = \"To: \" + p.to + \"\\nSubject: \" + p.subject + \"\\n\\n\" + p.body;\n"
    "      }\n"
    "      try {\n"
    "        if (window.top === window) window.location.href = href;\n"
    "        else window.top.location.href = href;\n"
    "      } catch (err) {\n"
    "        try { window.open(href, \"_blank\"); } catch (e2) {}\n"
    "      }\n"
    "      if (fb) { fb.hidden = false; scheduleHeight(); }\n"
    "    });\n"
    "  });\n"
    "  $$(\"[data-mail-copy]\").forEach(function (b2) {\n"
    "    b2.addEventListener(\"click\", function () {\n"
    "      var fb = b2.closest(\".mailfall\");\n"
    "      var ta = fb ? fb.querySelector(\".mailtext\") : null;\n"
    "      if (!ta) return;\n"
    "      var done = function () {\n"
    "        b2.textContent = t(\"s3.rcpt.payme.copied\");\n"
    "        setTimeout(function () { b2.textContent = t(\"s3.rcpt.payme.copy\"); }, 1800);\n"
    "      };\n"
    "      ta.select();\n"
    "      if (navigator.clipboard && navigator.clipboard.writeText) {\n"
    "        navigator.clipboard.writeText(ta.value).then(done, function () {\n"
    "          try { document.execCommand(\"copy\"); } catch (e) {}\n"
    "          done();\n"
    "        });\n"
    "      } else {\n"
    "        try { document.execCommand(\"copy\"); } catch (e) {}\n"
    "        done();\n"
    "      }\n"
    "    });\n"
    "  });\n\n"
)
html = html[:a] + NEW_JS + html[b:]

SRC.write_text(html, encoding="utf-8")

assert html != orig
assert html.count('data-for="payme-email-tile"') == 1
assert html.count('data-for="payme-email"') == 1
assert html.count('data-mail-copy="payme-email-tile"') == 1
assert html.count('"s3.rcpt.payme.fallback"') == 4   # 2 tables + 2 markup blocks
assert html.count('"s3.rcpt.payme.copy"') == 4
print("applied: PayMe mail fallback ->", SRC)
