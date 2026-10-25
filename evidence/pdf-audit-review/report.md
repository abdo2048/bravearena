# v1.5.9 PDF audit review

**Status:** uncommitted, unpublished draft. No release was authorized or made.  
**Review date:** 2026-10-16  
**Source:** `releases/Ask Brave Chat Exporter-1.5.9.user.js`

## Executive summary

The nine-point PDF audit is implemented and has passed the final headless browser suite in Chromium 156.0.8078.4 and Firefox 157.0. The final controlled matrix covers both PDF profiles, background graphics on/off, selectable text, contents destinations, repeated table headers, pagination, and page-edge rails. A Firefox and Chromium comparison was also made on the supplied PDFs; because those files do not establish identical print settings or profiles, they do **not** support a general browser recommendation.

The Reading profile now keeps the short code caption and its panel together. The heading/table pagination fix keeps the heading with the first table fragment while leaving large tables fragmentable. All eight controlled PDFs have no detected page-edge rails, no Chat URL leakage, and no tested control, replacement, private-use, or presentation-ligature characters in extracted text.

**Color policy decision:** you approved keeping `print-color-adjust: economy`. The browser’s Background graphics setting controls decorative fills, while text and rules remain readable with fills off. A native interactive print dialog was not tested; headless printing cannot establish exactly how a user’s Save/Cancel action appears in each browser.

## Nine-point audit

1. **Closing the print-preview tab.** The script registers `afterprint` on the Blob-backed document and closes the script-opened outer preview when that event fires. There is also a visible **Close preview** fallback for engines that return from `print()` before the preview closes. MDN documents `afterprint` as firing after printing has started or the print preview has closed; it does not report whether the user saved/printed or canceled. `Window.print()` returns `undefined` and is documented as blocking while its dialog is open, though the implementation keeps a fallback for early-return behavior. The real interactive dialog remains untested. [MDN: `Window.print()`](https://developer.mozilla.org/en-US/docs/Web/API/Window/print) · [MDN: `afterprint`](https://developer.mozilla.org/en-US/docs/Web/API/Window/afterprint_event)

2. **Supplied Firefox/Chrome PDFs and browser differences.** The supplied PDFs were measured for page count, A4 dimensions, all non-empty text-span font sizes, selectable-text anomalies, and long page-edge strokes. The 11-page Firefox/Chrome pair has similar all-span size distributions (median 8.61pt vs. 8.42pt; both mode 9.36pt). Other supplied files differ substantially in pages and size, consistent with profile/scale/settings differences. Those source PDFs were not printed under controlled identical settings, so their differences cannot be attributed to the browser engine alone. The controlled matrix below is the like-for-like comparison; it gives no basis for a broad “Chromium is better” or “Firefox is better” recommendation.

3. **Hide Chat URL only in print.** The full Chat URL—including query and fragment—is retained in the non-print HTML/Markdown path. The printed PDF hides the Chat URL line and has no Chat URL text or Chat URL link annotation. This was checked in the workflow test and the Firefox PDF.

4. **Compact, internal PDF contents.** The print contents page is a compact Word-like index: abbreviated question labels and nested section headings, not full question text. The PDF links target the Blob document’s own anchors. The controlled PDFs contain 14 unique internal destinations; Chromium/Firefox full-flow tests also verified working, non-dangling contents entries. The Chat page is not the destination. The Reading fixture retains an external citation link as content; that is separate from contents navigation and is not a Chat URL.

5. **Background graphics and color policy.** Both profiles were printed with backgrounds enabled and disabled in Chromium and Firefox. In Reading, code/question/table accent fills appear when backgrounds are on and are omitted when off. Dark text, question labels, table rules, and code outlines remain; the print table header uses dark text, so it remains readable without its fill. Print-friendly uses white surfaces and outlines and has no broad accent fills in either state. No meaning depends only on a fill color. The draft uses `print-color-adjust: economy`, not `exact`; this is consistent with allowing user print preferences to control backgrounds. The test used browser print APIs, not the native dialog’s checkbox. [MDN: `print-color-adjust`](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/print-color-adjust)

   **Approved policy:** keep the current `economy` behavior and let users choose backgrounds in the print dialog. Forcing `exact` was rejected in the API probe because Chromium preserved fills even when `print_background=False`; the native dialog behavior was not tested.

6. **Firefox text-copy workaround.** Print output switches to platform system fonts for body text and system monospace for code, with ligatures disabled. The supplied variable-font copy fixture reproduced U+0001/U+0002 markers; the fixed system-font/ligatures-off fixture extracted without those controls, private-use characters, or presentation ligatures. The final controlled PDFs also have zero tested copy-corruption markers. In the supplied Firefox PDFs, separate control/private-use markers were found (table below).

7. **Persist the PDF checkbox.** The PDF selection is persisted alongside Markdown and HTML. `test_pdf_workflow.py` reopens the dialog and verifies the final `[Markdown, HTML, PDF]` selection `[false, false, true]`.

8. **Page-edge/question-box and heading/table artifacts.** The supplied Firefox PDFs contain pale vertical table-side strokes near both printable edges; supplied Chrome PDFs do not. The print stylesheet removes the table’s left/right borders and the screen-card borders, and the final matrix finds zero long edge rails. The supplied PDF’s inner question outline was not reproduced; the current print rule explicitly removes the monospace/border/padding treatment from the question’s `pre` text while retaining a readable question label and left rule. The stranded heading was fixed by grouping only an immediately adjacent heading/table pair and keeping the table and runtime wrapper fragmentable (`break-inside: auto`); broad `avoid` rules on an oversized table/wrapper had stranded headings in earlier trials. The final matrix keeps each table heading with the first table fragment and keeps repeated headers with following rows. A separate Chromium split of the short code caption/panel was also found and corrected: the label and code are a print unit, and code panels avoid page breaks.

9. **Broader browser/profile/background/content/pagination checks.** The final eight-PDF matrix covered Chromium × Firefox, Reading × Print-friendly, and backgrounds on × off. It asserts A4, type sizes, compact contents, 14 unique internal destinations, Chat URL exclusion, text-copy markers, code-label/panel grouping, heading/table grouping, repeated table headers, and page-edge rails. Desktop light/dark and mobile HTML captures were reviewed; the 375px mobile fixture has no document-level horizontal overflow.

## Supplied-PDF comparison

Font sizes below are the median/mode across **all non-empty PDF text spans**, not a pure body-font measurement. Marker columns count the tested control characters and BMP private-use characters in extracted text. All five files are approximately A4.

| Supplied PDF | Pages | Page size (pt) | Median / mode span (pt) | Control / private-use markers | Long page-edge rails |
|---|---:|---:|---:|---:|---:|
| `Sheet Works And RSS CHROME.pdf` | 10 | 594.96 × 841.92 | 8.19 / 8.19 | 0 / 0 | 0 |
| `Sheet Works And RSS FIREFOX - READING PDF.pdf` | 17 | 596 × 842 | 10.80 / 12.00 | 180 / 71 | 10 strokes on 5 pages |
| `Sheets Works And RSS FIREFOX.pdf` | 11 | 596 × 842 | 8.61 / 9.36 | 163 / 20 | 8 strokes on 4 pages |
| `https___sheets.works_data-viz_how-many-c....pdf` | 11 | 596 × 842 | 8.43 / 9.36 | 72 / 113 | 8 strokes on 4 pages |
| `printChrome.pdf` | 11 | 594.96 × 841.92 | 8.42 / 9.36 | 0 / 0 | 0 |

The 11-page Firefox/Chrome examples are much closer in pagination and measured sizes than the 17-page Firefox Reading / 10-page Chrome examples. Because the supplied print settings/profile provenance is unknown, this is a comparison of the files, not a controlled engine benchmark.

## Controlled browser matrix

Print API settings: portrait A4, 0.5in margins; eight outputs total. Chromium and Firefox page dimensions differ by less than 1pt in each dimension.

| Profile | Browser | Backgrounds | Pages | Body / code (pt) | Code caption + panel | Table header pages (1-based) | Unique internal destinations | Edge rails |
|---|---|---|---:|---:|---:|---|---:|---:|
| Reading | Chromium 156.0.8078.4 | on | 8 | 12.00 / 9.36 | page 3, intact | 5–8; each header has a row | 14 | 0 |
| Reading | Chromium 156.0.8078.4 | off | 8 | 12.00 / 9.36 | page 3, intact | 5–8; each header has a row | 14 | 0 |
| Reading | Firefox 157.0 | on | 8 | 12.00 / 9.36 | page 3, intact | 5–8; each header has a row | 14 | 0 |
| Reading | Firefox 157.0 | off | 8 | 12.00 / 9.36 | page 3, intact | 5–8; each header has a row | 14 | 0 |
| Print-friendly | Chromium 156.0.8078.4 | on | 6 | 9.36 / 8.61 | page 2, intact | 4–6; each header has a row | 14 | 0 |
| Print-friendly | Chromium 156.0.8078.4 | off | 6 | 9.36 / 8.61 | page 2, intact | 4–6; each header has a row | 14 | 0 |
| Print-friendly | Firefox 157.0 | on | 6 | 9.36 / 8.61 | page 2, intact | 4–6; each header has a row | 14 | 0 |
| Print-friendly | Firefox 157.0 | off | 6 | 9.36 / 8.61 | page 2, intact | 4–6; each header has a row | 14 | 0 |

With Reading backgrounds on, measured vector fills appear for the Nord5 code surface, Reading table header, and question surface. With backgrounds off, those fills are absent while their text/rules/outlines remain. Print-friendly has no broad accent fills in either state. No Chat URL appears in printed text or annotations. Chromium’s Reading fixture has one external source-citation URL; Firefox has duplicate annotations for that citation; neither is a contents entry or a Chat URL. All eight PDFs have zero detected controls, U+FFFD replacements, private-use characters, Unicode presentation ligatures, or long edge rails.

## Regression run and artifacts

Final runs passed:

- `node --check releases/Ask Brave Chat Exporter-1.5.9.user.js`
- `tests/test_pdf_workflow.py` — combined formats, PDF preference persistence, profiles, dialog, A4 pagination, and no-stub PDF flow.
- `tests/test_pdf_audit_matrix.py` — all eight controlled PDFs and parity checks.
- `tests/test_pdf_popup_csp.py` — Chromium and Firefox Blob preview under restrictive CSP; malicious answer markup stayed inert, two contents links worked; Chromium capture had 2 internal destinations and 0 external links.
- `tests/test_firefox_print.py` — Firefox A4 PDF: 6 pages, 31 internal annotations for 14 contents entries, Chat URL hidden, no orphan heading, no edge rails.
- `tests/test_nord_theme.py` — PASS; light/dark desktop and mobile, contrast, PDF smoke test, and 375px overflow check.
- Python compilation for the updated PDF tests and patch generator.
- Rebuilt the draft from the 1.5.8 base using `patcher/gen-patch-v1.5.9.py` and `patcher/patch-v1.5.9.js`; generated output matched the current 1.5.9 draft byte-for-byte.

Evidence directory: `evidence/pdf-audit-review/`. Key files: `controlled-matrix/summary.json`, `supplied-pdf-comparison.json`, the eight matrix PDFs and page captures, `firefox-print-regression.pdf`, `chromium-blob-flow-final.pdf`, captured profile HTML, and light/dark/mobile screenshots.

## Remaining limitation

- **Native print UI:** Save/Cancel behavior and the actual Background graphics checkbox were not manually exercised in a visible browser dialog. The headless API results are not a substitute for that test.
- **Release state:** the source remains an uncommitted, unpublished draft; do not commit or publish without authorization.

### References

- [MDN `Window.print()`](https://developer.mozilla.org/en-US/docs/Web/API/Window/print)
- [MDN `afterprint`](https://developer.mozilla.org/en-US/docs/Web/API/Window/afterprint_event)
- [MDN `print-color-adjust`](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/print-color-adjust)
- [MDN `break-inside`](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/break-inside)
