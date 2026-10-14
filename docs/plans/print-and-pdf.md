# Print review + PDF export — findings and decisions

Status: **decisions taken, implementation not started.**

Owner decisions (2026-10-14):
- **All print fixes in the old §2 confirmed.**
- **PDF: approach (A)** — print-styled document + `window.print()`.
- **Two PDF modes**, owner's proposal: a *reading* PDF and a *print* PDF.
- HTML/PDF checkbox split — owner asked me to pick the better workflow.

New evidence: `tools/pdf_probe.py` (what actually survives into a generated
PDF), and web research on print typography and PDF outlines.

## 1. Print CSS — what is already right

Do not touch: light-mode hard reset; `thead { display: table-header-group }`
for repeating headers; `tr { break-inside: avoid }` (and *not* on the table
itself); `h1, h2, h3 { break-after: avoid }`; `a[href]::after` URL expansion
suppressed inside citations; `print-color-adjust: exact` on cells and code.

## 2. Fixes confirmed by the owner

| # | Fix | Note |
|---|---|---|
| 2.1 | Add `h4` to the orphan rule | `h1, h2, h3` only today |
| 2.2 | `.separator` hidden in print — confirm intent | Questions still carry `Q1:` labels, so this is survivable; keep hidden |
| 2.3 | `overflow-wrap: anywhere` on generated link URLs | Long URLs currently blow out a line |
| 2.4 | **Declare `@page` margins** | Browsers differ and can clip |
| 2.5 | **Light code style in print** | Dark code blocks eat toner and some printers drop the fill |
| 2.6 | Long-question gap from `page-break-inside: avoid` | Acceptable; note only |
| 2.7 | Print type math | Now handled properly in `type-system.md` §5 |

Also: the comment `/* Answer — keep v1.2 spacing, do not shrink fonts */` must
go. It contradicts print typography practice and the owner's decision.

## 3. The two PDF modes — good idea, with one correction

The owner proposed:
1. **PDF for screen reading** — like the HTML, sidebar removed, sidebar contents
   become PDF bookmarks.
2. **PDF optimised for printing** — sidebar removed, resources maybe removed,
   other cleanup.

This is the right shape. **But the bookmark half of mode 1 does not work the
way it was imagined**, and I verified rather than guessed.

### 3.1 PDF bookmarks from headings: not available in the real pipeline

`tools/pdf_probe.py` results on a real export (3 internal links: `Q1`,
`alpha-section`, `beta-section`):

| | links | GoTo actions | outline | tagged |
|---|---|---|---|---|
| `page.pdf()` — what "Save as PDF" does | **0** | **0** | **no** | **no** |
| `page.pdf(tagged, outline)` — CDP only | 0 | 0 | **yes** | **yes** |

Two conclusions:

- **Internal links do not survive** into a generated PDF at all — not in this
  pipeline. So a clickable TOC inside the PDF is not achievable this way.
- **Bookmarks/outline only exist via the CDP flags** `tagged` and `outline`,
  which a userscript cannot reach. Chrome's actual Save-as-PDF has no
  "create bookmarks from headings" option; Chromium issue 40038778 has been
  open since 2017, and as of Feb 2025 `generateDocumentOutline` is still
  experimental/CDP-only while `generateTaggedPDF` is the one that shipped.

So: **the sidebar contents cannot become real PDF bookmarks** through the
user's print dialog. I am not going to plan around a feature the browser does
not expose.

### 3.2 What I propose instead: a printed contents page

Since links and bookmarks are both unavailable, do what print documents have
always done — **put a contents list at the top of the document itself**, in the
print output only. It lists the questions and headings in order, styled
invisibly on screen (it only appears in `@media print` / the PDF).

- It is visible in every reader, every printer, every device.
- It needs no browser feature, so it works identically in Chrome, Firefox and
  Edge.
- For the **reading** PDF it replaces the sidebar; for the **print** PDF it is
  just page 1.

This is the honest equivalent of the owner's idea. The *intent* — navigable
PDF — is right; only the mechanism changes.

### 3.3 On "embedding code in the PDF that optimises it for printing"

The owner asked whether a PDF can carry code that reshapes it when printed.

**Short answer: no, not in any way worth building on.** PDF supports JavaScript,
but it is disabled by default in most viewers (including Chrome's), and it
cannot reflow a PDF for print — PDF is a fixed page layout, there is nothing to
reflow. Print optimisation has to happen **before** the PDF is created.

That is exactly what the two-mode design achieves: two different print
treatments, each baked at generation time. Which is better than a "smart PDF"
anyway — it works everywhere.

### 3.4 The two modes, defined

| | **PDF for reading** | **PDF for printing** |
|---|---|---|
| Sidebar | hidden | hidden |
| Contents | printed contents page (§3.2) | printed contents page |
| Type | screen scale | **print scale** (`type-system.md` §5.2) |
| Sources / resources | **kept** (it is for reading) | **dropped** — saves paper, and citations are mostly URLs |
| Code blocks | keep dark look? — see §4 | light, per fix 2.5 |
| Link URLs after text | keep | keep |
| Backgrounds | keep colours | flatten to white |

Both go through the same `window.print()`; they differ only in which stylesheet
block is active.

## 4. One inconsistency I need the owner to settle

Fix 2.5 says "light code in print". But the **reading** PDF is meant for a
screen, where the dark code block is part of the design. If print always forces
light code, the reading PDF loses it.

My proposal: **the reading PDF keeps the dark code blocks** (it is a screen
document that happens to be a PDF), and **the printing PDF uses light code**
(2.5 applies there). That matches the purpose of each mode.

This is the one place where "confirm all fixes" and "two PDF modes" meet and
need a ruling.

## 5. Workflow: HTML / PDF checkbox

Owner asked me to pick. **Recommendation: split, and make PDF its own action.**

Today one checkbox says `HTML / PDF`, which is misleading — HTML is a file
download, PDF is a print dialog. They are different verbs.

```
Export formats
  [x] Markdown      [x] HTML

PDF                          ( buttons, not checkboxes )
  [ PDF for reading ]  [ PDF for printing ]
```

Reasoning:
- Checkboxes = "files to download" (can be combined in one action).
- PDF buttons = "open the print dialog" (a separate action, cannot be batched
  with downloads). Making them buttons tells the truth about what happens.
- Two buttons match the two modes in §3.4 directly — no hidden state.
- If no HTML/Markdown is checked, Download should still work for PDF-only
  (it opens the print dialog instead of saving files).

## 6. Decisions needed

1. **The code-in-reading-PDF question** in §4 — my proposal is dark code in the
   reading PDF, light code in the printing PDF.
2. Confirm the **printed contents page** replaces the bookmark idea (§3.2).
3. Confirm the **checkbox/button split** in §5.
