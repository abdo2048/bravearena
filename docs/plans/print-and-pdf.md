# Print review + direct PDF export — findings

Status: **awaiting owner review.** Nothing here is implemented.

Evidence: the `buildPrintCSS()` block in the userscript, and
`tools/capture_ui.py` (`shots/print-full.png`, print-media emulation).

## 1. Print CSS — what is already right

These are correct and should not be touched:

- Hard reset to light (`background:#fff`, `color:#0f172a`, `color-scheme:light`)
  so a dark-mode reader does not get white-on-white output.
- `thead { display: table-header-group }` — header row repeats across pages.
- `tr { break-inside: avoid }` — rows stay intact. **And** the comment warning
  against `break-inside: avoid` on the table itself is right: a tall table would
  be pushed to its own page leaving a gap.
- `h1, h2, h3 { break-after: avoid }` — no orphan headings.
- `a[href]::after { content: " (" attr(href) ")" }` for real links, suppressed
  inside `.citations-block` (where the URL is already the visible text).
- `-webkit-print-color-adjust: exact` on table cells and code blocks.

## 2. Findings worth fixing

| # | Finding | Severity | Proposed |
|---|---|---|---|
| 2.1 | `h4` is **not** in the orphan rule (`h1, h2, h3` only) | Low | add `h4` |
| 2.2 | `.separator` is hidden in print — intentional? The `───────` divider between questions disappears entirely, so consecutive questions may be hard to tell apart on paper | Low | Confirm intent; if intentional, questions still have `Q1:`/`Q2:` labels so it is survivable |
| 2.3 | Long URLs in `a::after` can blow out a line. No `word-break` on the generated content | Low | `overflow-wrap: anywhere` on `a::after` |
| 2.4 | No `@page` margins — relies on browser defaults, which differ across Chrome/Firefox and can clip | Medium | Declare `@page { margin: 18mm }` or similar |
| 2.5 | Code blocks keep their **dark** background in print ("keep their dark look in print too"). On paper that is heavy ink and some printers drop it | Medium | Consider a light code style for print, or at least a toggle |
| 2.6 | `page-break-inside: avoid` on `.question` — a very long question (the 612-char one from issue #11) could leave a large gap | Low | Acceptable trade; note only |
| 2.7 | `--text-scale-*` and the user font overrides are `@media print`-agnostic — good, sizes carry into print. But `px` overrides (see `type-system.md`) mean the master slider is inconsistent in print too | Medium | Fixed by the type system work |

## 3. Direct PDF export from the menu

You asked whether the dialog should offer PDF directly rather than making the
user press Ctrl+P in the opened HTML. **Yes, it is feasible, with one honest
constraint.**

**The constraint:** a userscript cannot silently write a PDF. Browsers expose no
API to render to PDF without the print dialog (no `saveAsPDF` permission-free
call). So "export to PDF" can never be a silent one-click download.

**What is achievable**, in increasing fidelity:

| Approach | How | Quality | Friction |
|---|---|---|---|
| (A) "Print / Save as PDF" button | Build the HTML in a hidden iframe with print CSS, call `iframe.contentWindow.print()` | **Best** — it is the browser's own PDF engine | One dialog: user still picks "Save as PDF" |
| (B) Client-side lib (jsPDF / html2pdf.js) | Render to canvas, emit PDF bytes | Poor: breaks long documents, loses text selection, huge dependency | Silent |
| (C) `window.print()` on the export page | Same as A but after opening the file | Same as A | Same |

**Recommendation: (A).** The button says "Save as PDF (opens print dialog)".
That is one click plus one dialog, and the output is exactly what Ctrl+P gives
today — so it is a convenience, not a new format. It also avoids a large
dependency in a userscript that currently has one (`marked`).

Note the existing caveat already in the public README: Chrome's "Background
graphics" checkbox changes whether the PDF is text-based. A PDF button cannot
control that checkbox; it should be documented in the tooltip.

**Decision needed:** is (A) good enough, or did you want a truly silent
download? If the latter, (B) is the only way and I would push back — the
quality loss is significant for long conversations.

## 4. What I need from you

1. Confirm or reject the print fixes in §2 (especially 2.4 `@page` margins and
   2.5 dark code in print).
2. PDF: approach (A), or do you want me to investigate (B) despite the quality
   cost?
3. If PDF gets a button, should **HTML / PDF** stay as one checkbox (current) or
   split into "HTML" and "PDF (print)"?
