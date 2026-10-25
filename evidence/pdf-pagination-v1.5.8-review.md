# Firefox PDF pagination review — generated v1.5.8 draft

**Reviewed:** 2026-10-15 (Africa/Cairo)  
**Status:** validation evidence for an unshipped draft; no commit or publication.

## Owner-supplied before case

The supplied Firefox PDF is 10 portrait A4 pages (596 × 842 pt), created by Firefox 150.0.3. It uses A4, default margins, and background graphics. On page 9, the `Solution / How it works / Paywall?` header appears alone at the bottom; page 10 repeats the header and starts the table rows.

The supplied exported HTML was printed again with Firefox 157 through Selenium WebDriver using portrait A4, 1.27 cm (0.5 in) margins, background printing enabled, and no shrink-to-fit. The reproduction was also 10 pages and put the header alone on page 9, confirming the reported defect.

## Pagination correction

The draft adds modern and legacy avoid-break hints to the header/body transition, rows, the `<table>`, and `.table-wrapper`. The direct `<table>` rule is required for the sandboxed PDF actions: the sandbox does not run the interactive script that wraps tables in `.table-wrapper`.

Applying the v1.5.8 table rules to the same supplied HTML produced 10 A4 pages. Page 9 no longer contains the table header; page 10 begins with the repeated header followed by data rows. The two pages were rendered and visually inspected. This particular document did not gain a page.

## Draft regression checks

- `tests/test_nord_theme.py` — **PASS**: light/dark desktop and 375 px mobile, type defaults (question 600), palette/contrast roles, theme persistence, print-light tokens, 0.5 in margins, and table/wrapper break rules.
- `tests/test_pdf_workflow.py` — **PASS**: approved dialog refinements, PDF-only actions, sandboxed reading/printing profiles, print contents page, exact TOC `scrollTop = 0`, and a multi-page table PDF in Chromium.
- `tests/test_firefox_print.py` — **PASS**: 75-row table exported by the v1.5.8 draft, printed in Firefox 157 with A4, 0.5 in margins, and backgrounds enabled. The PDF is 7 pages; repeated headers appear on pages 5, 6, and 7, each followed by at least one row.

The sandboxed PDF test confirms that the table exists but its interactive `.table-wrapper` count is zero; the direct `table { break-inside: avoid; page-break-inside: avoid; }` rule computes as `avoid` in both PDF profiles.

## Contrast figures rechecked

WCAG relative-luminance calculations:

| Foreground on background | Ratio |
|---|---:|
| `#A5B4FC` on `#334155` (dark citation/active-TOC/question/menu text) | 5.19:1 |
| `#0F172A` on `#818CF8` (dark foreground on primary fill) | 5.98:1 |
| `#0C6E7B` on `#FFFFFF` (light h1 gradient endpoint) | 5.95:1 |
| `#88C0D0` on `#1E293B` (dark h1 gradient endpoint) | 7.31:1 |
| `#818CF8` on `#1E293B` (dark h1 gradient start) | 4.90:1 |

The existing Slate/Indigo page palette remains unchanged; the patch adds separate text-role tokens.

## Limits

Firefox verification used headless Firefox 157's WebDriver print command, not the owner's Firefox 150.0.3 GUI print dialog. It matched the supplied A4/margin/background settings and reproduced the before-case, but does not certify the UI interaction in that exact Firefox build, other browsers, browser managers, or physical printers.
