# Embed snippets — one iframe per language

> **19 Dec 2026 — PayMe returns as the third rail (preview build).** Staging for review:
> `https://2skdigitals.github.io/fhf-taxcalc-poc/staging/embed/` (zh) and `…/staging/embed/?lang=en` (en).
> The production paths below still serve the 25 Nov build until the client promotes this one; when they do,
> the heights become **2100** (zh) / **2275** (en) — the payment block now carries two QR tiles and two
> receipt tooltips, and the payment block's own frame is 690 / 800. The PayMe tooltip (29 Dec) shows
> PayMe's confirmation screenshot and a mailto:Hkinfo@hollows.org request button.

**NEW URLS (27 Nov 2026) — two individual paths, no campaign name in the address:**

| Page | src | Height |
|---|---|---|
| Chinese | `https://2skdigitals.github.io/fh-taxcalculator-zh/` | 2100 |
| English | `https://2skdigitals.github.io/fh-taxcalculator-en/` | 2275 |

Both verified live (390px, tooltip open, images decode, calculator computes). The
language is the path, not a query parameter, so nothing else has to be appended.
The old `/fhf-taxcalc-poc/embed/…` URLs still resolve while the swap is pending;
they are retired once both pages point at the new paths.

**One frame replaces the three part-frames on the English page.** The bare `/embed/` URL already renders the
calculator, the result, the payment panel and the receipt block in sequence, so there is nothing to assemble on
their side.

Verified live 23 Nov 2026: `/embed/` → `lang=zh-Hant-HK`, three content sections (calculator, result, payment);
`/embed/?lang=en` → `lang=en`, three sections. Both return 200. **Phase 1 has no receipt block** — it returns
with PayMe, and `?part=receipt` currently renders an empty 60px frame.

---

## Chinese page — `/zh-Hant-HK/campaigns/charitable-tax-deduction/`

Already correct today. No change needed. For reference:

```html
<iframe
  src="https://2skdigitals.github.io/fh-taxcalculator-zh/"
  title="慈善捐款扣稅計算機"
  style="border:0;width:100%;height:2100px;display:block"
  loading="lazy"></iframe>
```

## English page — `/en-HK/campaigns/charitable-tax-deduction/`

Replace the **three** existing frames (`?part=calc&lang=en`, `?part=pay&lang=en`, `?part=receipt&lang=en`) with
this **one**:

```html
<iframe
  src="https://2skdigitals.github.io/fh-taxcalculator-en/"
  title="Tax deduction calculator"
  style="border:0;width:100%;height:2275px;display:block"
  loading="lazy"></iframe>
```

---

## Heights

| Frame | Height to set | Measured content |
|---|---|---|
| Chinese, calculator → payment | **2100** | 2037 |
| English, calculator → payment | **2275** | 2208 |

Both sizes carry slack, so nothing clips if a string wraps differently at their column width. **These numbers
are current as of 25 Nov 2026**, measured by `qa/sweep_heights.py` after the disclaimer left the widget for the
client's own Rich Text Editor block — that pass removed 170px from every block at desktop widths and up to 336px at
320px, so any height issued before it is stale (2225 / 2550 → **2010 / 2130**). English is still ~120px taller than
Chinese at its peak: set the column for the language you are embedding, never reuse the other.
**The English page's `height=2200` still fits** (peak 2062) — 2130 is the exact number if they want to trim it, and
2225 on the Chinese page is safe the same way.

## Why one frame rather than three

- The donor sees one continuous flow — choose amount, see the result, pay, claim the receipt — instead of three
  panels that each restart the page's vertical rhythm.
- One scroll position, one focus order, one `page_view` context for the events.
- Two fewer iframes to size, lazy-load and keep in step when a block's copy changes.

The three-part split remains available if they ever want the blocks separated again: `?part=calc`, `?part=pay`,
`?part=receipt`, with heights 1495 / 690 / 60 (zh) and 1610 / 800 / 60 (en) — the receipt block is 745 / 855
when it returns in phase 2.
