# Tests

The suite mixes live-page browser tests and offline export/print regressions. The live tests load
`https://search.brave.com/ask`, inject the userscript at `document-start` (the same phase
`@run-at document-start` uses), drive the export dialog, and inspect real downloads. The offline
tests plant a captured conversation and exercise the same exporter without relying on the CAPTCHA.

A bug that is invisible to code review is usually trivial to catch by running it. Every fix
in this repo has one of these behind it.

`test_copy_labels.mjs` is a Node-only check of all 34 distinct labels in the supplied 49-entry Brave language list, the candidate array and `findCopyButton()` lookup, both exact host-wide Brave Search matches, and the pinned Marked version. It uses minimal DOM stubs, not a live Brave page.

`test_visible_answers.mjs` is a Node-only, offline 15-case simulation for selecting the currently
visible regenerated answer and attaching Sources only when the answer match is unambiguous. It includes
a multiline-question matching case and does not exercise Brave's live DOM, clipboard, network stream, or a userscript manager.

`test_question_text.mjs` is an 11-case synthetic-DOM/Markdown regression for the local v1.5.11 question-text
fix. It checks preservation of raw line breaks/tabs/indentation, structural removal of Brave controls,
retention of user-authored “Show more” / “Show less” text, clone non-mutation, normalized matching keys,
and quoted Markdown line output. It does not test a live Brave page or browser rendering.

`test_pdf_preview_timeout.mjs` is an offline mocked-browser regression for the local v1.5.11 preview-timeout
fix. It simulates the 20-second iframe-load timer firing while the native print dialog is open and asserts that
a validated preview has already cancelled that timer. The user's installed raw script hash matched the
pre-fix local source; this test exercises the guarded correction, but does not certify Firefox's native print
dialog or Tampermonkey behavior.

`test_reading_table_pagination.py` extracts the candidate's actual `wrapHeadingTablePairs()` and
`buildPrintCSS()` functions and prints a synthetic A4 fixture in headless Firefox with 0.5in margins and
backgrounds enabled. It compares a control with the new class/rule removed (the seven-row table splits)
against the candidate (the table stays with its heading/header on one page). It also asserts that a 45-row
table and an oversized seven-row table fragment across pages with every repeated header accompanied by data,
and that every row appears once. It checks the 8-row threshold and confirms the new rule is absent
from Print-friendly and standalone-HTML profiles. This validates the targeted browser behavior; it does not
certify the user's native Tampermonkey print route or reproduce the exact supplied orphan in the headless baseline.

`test_reading_content_padding.py` extracts the candidate's actual `buildPrintCSS()` and prints A4 Reading and
Print-friendly Contents fixtures in headless Firefox with 0.5in margins. It compares Reading against a
no-gutter control and inspects PDF text coordinates: Reading moves the title and question rows 1.4rem inward
and the title 1.25rem down; Print-friendly stays at the original 36pt page-margin edge. The script also checks
that standalone HTML receives no Reading-only gutter rule. Set `ABX_KEEP_READING_CONTENT_PADDING_DIR` to
retain the three comparison PDFs. This is browser-print validation, not native Firefox/Tampermonkey GUI certification.

`test_shopping_diagnostics.mjs` is an offline simulation for passive fetch/XHR `/run_tool` capture, signed
request-to-event association, replay/ambiguity handling, answer-position projection including inline
entities, and full shopping-result/offer rendering in Markdown and HTML/PDF HTML. Shopping fixtures
assert the query-free “Shopping results” heading, concise price–domain–title entries, a three-column
Markdown table (including a three-item fixture row) and matching HTML/PDF grid, clean Markdown links, primary price/domain as plain text,
only the product title linked in each primary entry, product-specific URL selection over generic category
routes, exact URL deduplication with www-alias preference, suppression of secondary prices that reuse the
primary offer destination, and retention of Brave-reported offers at alternate destinations. Exact
URL/price/currency duplicates also collapse. Price disclosures state that Brave-reported values may be
cached and are not verified against current retailer listings. Markdown shopping tables are checked for
exactly one blank line before following answer content, including when the captured answer has excess
blank lines. The test
also checks the opt-in downloaded-HTML print rule; the Reading-only HTML-like light surfaces/font stacks;
the Print-friendly system-font/hide rules; and the approved `economy` print-color policy, with no synthetic
answer divider. The standalone downloaded-HTML route remains separate. It exercises the allowlisted local
diagnostics preview/copy flow, uses synthetic payloads, and makes no Brave API request.

## Setup

```bash
pip install playwright pypdf selenium
python3 -m playwright install chromium firefox
# Browsers need a handful of system libs. On Debian/Ubuntu:
#   sudo playwright install-deps chromium firefox
```

`test_firefox_print.py` uses Selenium Manager for geckodriver and the installed Firefox binary; set
`ABX_FIREFOX_BINARY=/path/to/firefox` if it is not found automatically.

The tests need `marked` at `/home/user/marked.min.js` and the pinned Highlight.js browser
bundle at `/home/user/highlight.min.js` (Playwright has no userscript-manager `@require`
support). The published v1.5.10 script and local v1.5.11 question-text candidate pin Marked 15.0.12 and Highlight.js 11.11.1, matching these test assets.
Pinning controls dependency drift; it does not sanitize or secure downloaded HTML.

```bash
curl -sL https://cdn.jsdelivr.net/npm/marked@15.0.12/marked.min.js -o /home/user/marked.min.js
curl -sL https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.11.1/highlight.min.js -o /home/user/highlight.min.js
```

The offline tests use a planted conversation and the real userscript to produce an HTML export.
`test_nord_theme.py` checks light/dark desktop and mobile appearance, component contrast, theme
persistence, print tokens, and a PDF smoke test. `test_pdf_workflow.py` checks the combined
Markdown/HTML/PDF format selector and its persistence (including the PDF checkbox), both Reading and
Print-friendly profiles, a no-stub combined Markdown + HTML + PDF preview under inherited CSP, Chat URL
preservation, clickable contents anchors in HTML and Chromium PDF, exact TOC-top reset, and multi-page
table pagination.

`test_pdf_srcdoc_csp.py` is the route-specific regression for the v1.5.10 candidate: it
requires `frame.srcdoc`, excludes `blob:` from the parent frame policy, and checks the no-stub preview
in Chromium and Firefox. Its planted Brave fixture includes a `.tap-round`, assistant answer, and mock
Copy button so the current visible-answer collector can capture an answer and verify its citation source.
It verifies same-origin readable `about:srcdoc`, inert answer scripts, Contents fragment target IDs, an
ordinary answer link, both HTML-only print controls, and synthetic regional shopping records/offers
in HTML and the Chromium standalone-PDF text. It also checks that the next answer heading immediately
follows the shopping block with Brave’s CSS border-top divider intact in downloaded HTML and the PDF
srcdoc. It checks the action footer remains visible at a short viewport, Capture method collapses like Font
size, the shopping checkbox appears directly below the cited-sources control and defaults off, and both
print controls appear only when HTML is selected. Real downloaded HTML is inspected in screen and print
media: citations and shopping remain on screen, while each print setting independently controls its own
content in downloaded-HTML print output. The direct-PDF matrix checks Reading and Print-friendly with
both HTML-only settings varied; Reading keeps shopping, Print-friendly hides it. Chromium also prints a
Print-friendly preview to confirm the shopping cards/offers are absent from PDF text.

Live srcdoc href resolution/click results are DOM diagnostics only: an inherited base URL in the embedded
document does not prove how the browser encodes Contents links during native PDF printing. Chromium
prints a standalone copy of the captured HTML for supplemental annotation checks, not as proof of native
nested-frame printing. The owner's supplied Chrome PDFs were independently audited and all TOC link
annotations resolved to named destinations. The test also checks that `afterprint` does not disable
manual Close, the Close button is visible, and the standalone PDF copy has no CSS-generated URL suffix
while preserving its ordinary external-link annotation. The URL/offer-dedup candidate passed this regression in Chromium and Firefox on 2026-10-19. A rerun
attempt against the finalized staged script on 2026-10-22 could not start because Python Playwright was
missing at import; no test assertion ran, so this is an environment/setup issue rather than a product
failure. Install the test dependencies above to rerun. The page-injection/standalone-PDF harness does not
certify native nested-frame print annotations or manager behavior. Set `ABX_KEEP_SRCDOC_PDF` to retain
the standalone PDF.

`test_pdf_popup_csp.py` and the earlier `test_pdf_workflow.py` run documented the superseded Blob-route
draft. Their results are historical and are not evidence for the current srcdoc-based candidate.

To exercise Firefox's A4 pagination path, run `test_pdf_workflow.py` with `ABX_PDF_WORKFLOW_DIR` and
pass its `pagination-fixture.html` to `test_firefox_print.py`. Firefox prints A4 portrait with 0.5in
margins and backgrounds on; checks include repeated headers with rows, title/metadata/Chat-URL
visibility, copy-safe text, internal destinations, the heading + first table row staying together,
and the absence of page-edge rails. Set `ABX_KEEP_FIREFOX_PDF` to retain the PDF.

`test_pdf_audit_matrix.py` runs the captured Reading and Print-friendly Blob HTML through Chromium
and Firefox, with background graphics on and off (eight PDFs total). It checks A4 size, body/code font
sizes, 14 unique PDF destinations, no Chat URL leakage, copy-safe text, compact contents, repeated
table headers, heading/table grouping, code-label/panel grouping, and page-edge rails. It also records
visual page captures and compares like-for-like pagination/type metrics across engines. Run it after
`test_pdf_workflow.py`.
These are browser API/headless print tests, not native print-dialog tests.

The controlled matrix currently uses Chromium 156.0.8078.4 and Firefox 157.0. Reading is 12pt body /
9.36pt code; Print-friendly is 9.36pt body / 8.61pt code. Like-for-like page counts, body/code sizes,
table pagination, and code-label/panel page placement match across these tested engines (the Reading
code group is kept intact on page 3). The supplied PDFs remain an uncontrolled comparison because
their profiles and print settings differ; do not infer a general browser recommendation from those files.

To retain review artifacts, set `ABX_KEEP_PDF=/path/review.pdf`, `ABX_VISUAL_DIR=/path/screenshots`,
`ABX_DIALOG_VISUAL_DIR=/path/dialog-screenshots`, or `ABX_PDF_WORKFLOW_DIR=/path/review-dir`.
Adjust the local asset paths in the test files if your layout differs.

## Running

```bash
# Current local v1.5.11 candidate and private versioned staging artifact
CAND="dev/Ask Brave Chat Exporter-1.5.11-question-text-pdf-timeout-reading-table.js"
STAGE="release-staging/Ask Brave Chat Exporter-1.5.11.js"
node tests/test_question_text.mjs "$CAND"
node tests/test_copy_labels.mjs "$CAND"
node tests/test_visible_answers.mjs "$CAND"
node tests/test_shopping_diagnostics.mjs "$CAND"
node tests/test_pdf_preview_timeout.mjs "$CAND"
node --check < "$CAND"
node tests/test_question_text.mjs "$STAGE"
node tests/test_visible_answers.mjs "$STAGE"
node tests/test_pdf_preview_timeout.mjs "$STAGE"
node --check < "$STAGE"
python3 tests/test_reading_table_pagination.py "$STAGE" # Selenium + Firefox required
python3 tests/test_reading_content_padding.py "$STAGE" # Firefox PDF text-position check

# Previously published v1.5.10 package: answer-version/source matching and syntax
node tests/test_visible_answers.mjs "release-staging/Ask Brave Chat Exporter-1.5.10.js"
node --check < "release-staging/Ask Brave Chat Exporter-1.5.10.js"

# Local v1.5.10 shopping + diagnostics candidate and staged public artifacts
node tests/test_copy_labels.mjs "dev/Ask Brave Chat Exporter-1.5.10-shopping-diagnostics.js"
node tests/test_shopping_diagnostics.mjs "dev/Ask Brave Chat Exporter-1.5.10-shopping-diagnostics.js"
node tests/test_visible_answers.mjs "dev/Ask Brave Chat Exporter-1.5.10-shopping-diagnostics.js"
node --check < "release-staging/Ask Brave Chat Exporter-1.5.10.js"

# Browser regressions for the staged public candidate (requires the Setup dependencies above)
python3 tests/test_button_injection.py "release-staging/Ask Brave Chat Exporter-1.5.10.js"
python3 tests/test_export_integrity.py "release-staging/Ask Brave Chat Exporter-1.5.10.js"
python3 tests/test_font_sliders.py "release-staging/Ask Brave Chat Exporter-1.5.10.js"
python3 tests/test_h3_color.py "release-staging/Ask Brave Chat Exporter-1.5.10.js"
python3 tests/test_nord_theme.py "release-staging/Ask Brave Chat Exporter-1.5.10.js"
python3 tests/test_pdf_srcdoc_csp.py "release-staging/Ask Brave Chat Exporter-1.5.10.js"

# Historical Blob-route draft only (not the current srcdoc-based candidate):
python3 tests/test_pdf_popup_csp.py "review/Ask Brave Chat Exporter-1.5.9.pre-visible-answer-integration.user.js"
```

The current local v1.5.11 candidate passes the 11-case question-text/Markdown simulation, 15-case visible-answer/Sources simulation, 6-case shopping/diagnostics simulation, copy-label/metadata checks, `test_pdf_preview_timeout.mjs`, and JavaScript syntax/guarded-patcher checks. Both `tests/test_reading_table_pagination.py` and `tests/test_reading_content_padding.py` pass in assistant-run headless Firefox 153.5.0 ESR (A4, 0.5in margins, backgrounds on); the pagination test also passed earlier in Firefox 150.0.3. The contents-padding regression measured the control at x=36pt, Reading at x=52.8pt/y=65pt, and Print-friendly at x=36pt; the CSS rule is absent from standalone output. Candidate and versioned local staging are byte-identical (194,086 bytes; SHA-256 `14ff380efc8087e9aef44613c13996dcc6fbd0e025420f11fbe31745a6d9aa66`). These headless checks do not certify the owner's native Firefox/Tampermonkey print route. The timeout regression is mocked; the exact supplied table orphan is still not reproduced in the headless baseline. The owner reports the timeout fix works, but exact post-fix conditions were not detailed; owner verification of the pagination and Contents-gutter changes remains pending. The project owner separately reports real-Brave testing of the earlier pre-bump question-fix candidate (collapsed/expanded equality, Sources, HTML, Reading PDF, and Print-friendly PDF); that is not a test of the exact updated v1.5.11 artifact. Earlier v1.5.10 browser/CSP results remain historical and are described in `docs/TEST-STATUS.md`; each test exits non-zero on failure.

| Test | Asserts | Catches |
|---|---|---|
| `test_button_injection.py` | Button exists, is visible, has CSS, and opens the dialog — 3× at document-start plus once at idle | ADR 0014 |
| `test_export_integrity.py` | Sidebar and printed-contents TOC links resolve to ids; no duplicate ids or page errors; checks redacted diagnostics preview, visible Cancel/Export footer, collapsed Capture method, and shopping links in downloaded HTML | ADR 0016; shopping/diagnostics integration |
| `test_copy_labels.mjs` | Every distinct supplied Brave Copy label matches through `findCopyButton`; checks matching `@version`/diagnostics metadata (v1.5.10 or v1.5.11), both exact host-wide Brave Search matches, and pinned Marked 15.0.12 dependency | Search-to-Ask, Safe Search, metadata, and localized-copy regressions |
| `test_shopping_diagnostics.mjs` | Offline passive `/run_tool` capture, signed correlation and ambiguity safety, answer offsets/inline entities, plain-text primary price/domain, title-only primary links, specific-URL selection, exact/www top-level dedup, removal of nested values at the primary destination, retained clickable alternate-destination prices, cached-price disclosure, Reading light-reader font/surface rules, Print-friendly and downloaded-HTML system-font routes, diagnostics allowlist/copy confirmation, concise dialog help, PDF-style order/reveal, stable scroll gutter, and local shopping-capture status | Shopping capture and Markdown-spacing regressions |
| `test_font_sliders.py` | Defaults match the approved type ladder; Base / Questions / Answers / Headings / Code each move only their intended roles | ADR 0017 / 0018 |
| `test_h3_color.py` | `.answer h3` matches `.answer h2` in light **and** dark; `.citations-block h3` stays muted | The `h3` muted-grey regression (patch 21) |
| `test_nord_theme.py` | Offline export: Nord5/Nord0 code, real token spans/plain fallback, syntax/UI contrast, preserved Slate/Indigo surfaces, 600-weight questions, two-state theme persistence, light print tokens, fragmentable table/wrapper rules, 0.5in `@page`, PDF smoke test, and 375px overflow | ADR 0018 / 0019 / 0020 |
| `test_pdf_workflow.py` | Combined format selector; combined Markdown + HTML + PDF without a print stub; both profiles; Reading HTML-like font/surface/spacing metrics and preserved Contents; Print-friendly system-font/paper rules; CSP-safe preview; preserved Chat URL; clickable anchors in HTML/Chromium PDF; print title/meta/text; dialog refinements; multi-page A4 table | ADR 0020 / 0021 |
| `test_question_text.mjs` | 11 synthetic-DOM/Markdown cases for raw line breaks, indentation, role/button removal, literal UI-like words, clone non-mutation, matching-only normalization, and Markdown quoting | v1.5.11 raw-question fix |
| `test_visible_answers.mjs` | 15 offline cases for selected regenerated versions, citation provenance, ambiguous matches, missing answers, clipboard/API-only modes, and multiline question matching | v1.5.9 answer-version fix retained; v1.5.11 multiline matching regression |
| `test_pdf_popup_csp.py` | Historical Blob-route no-stub preview under restrictive parent CSP; run only against the preserved superseded draft | ADR 0021 |
| `test_pdf_srcdoc_csp.py` | Current v1.5.10 srcdoc-only parent CSP; same-origin frame; inert scripts; diagnostic live Contents route; fixed visible dialog footer; collapsed Capture method; concise HTML/PDF help; PDF style cards before HTML print controls, auto-reveal in a short viewport, and reduced-motion scroll; local shopping-capture count; downloaded-HTML print matrix; title-only/source-reported offer-price links; shopping divider; Reading/Print-friendly visibility; manual Close; supplemental standalone PDF annotations. Candidate-specific run passed in Chromium and Firefox on 2026-10-19 against the pre-bump v1.5.9 code; not native nested-frame or manager certification | v1.5.10 retained srcdoc/CSP workflow |
| `test_firefox_print.py` | Selenium Firefox A4/0.5in/background-on print; repeated headers with rows, hidden Chat URL, copy-safe text, internal destinations, grouped heading/table, and no edge rails | ADR 0020 / 0021 |
| `test_reading_table_pagination.py` | Candidate functions in Firefox A4/0.5in/background-on print; short Reading table stays with heading/header, 8-row threshold, long-table fragmentation, repeated headers with data, all rows once; no rule outside Reading | v1.5.11 Reading-PDF orphan follow-up |
| `test_reading_content_padding.py` | Candidate `buildPrintCSS()` in Firefox A4/0.5in print; compares a no-gutter control with Reading and Print-friendly PDF coordinates, verifies the Reading-only top/side inset and no standalone leakage | ADR 0032; v1.5.11 Reading Contents gutter |
| `test_pdf_audit_matrix.py` | Chromium × Firefox × Reading/Print-friendly × background on/off; pagination, type, fills, anchors, code-panel grouping, copy text, and rails | PDF audit 1–9 |

`ABX_LATE=1` injects after load instead of at document-start. Use it to run the *older*
builds, which cannot reach the export dialog at document-start at all — that failure is
itself the ADR 0014 bug.

## Why tests plant conversations instead of creating them

Ask Brave serves a slider CAPTCHA ("Verifying you're not a bot") to automated submissions,
so a headless browser cannot start a real conversation. The tests instead plant the state the
script expects: `.message.user .user-bubble` elements in the DOM, and a conversation in
`window.__braveExporterData.convs`.

This is a real limitation, not a workaround to hide behind. Anything that depends on Brave's
*server* behaviour — the actual stream events, the real "Show more" toggle appearing — cannot
be covered here and needs a manual check. `tools/` holds the probe scripts for that.

## Reference numbers

Recorded so a future change that moves them gets noticed.

Historical `test_font_sliders.py` reference (Heading slider at 1.6×, 1400px viewport):

| element | v1.5.5 | v1.5.6 |
|---|---|---|
| h1 | 43.2 → 56.32px | 43.2 → 69.12px |
| h2 | 22 → **22px (dead)** | 22 → 35.2px |
| h3 | 18 → **18px (dead)** | 18 → 28.8px |
| question | 24.8 → **34.56px (wrong target)** | 24.8 → 24.8px |

`test_font_sliders.py`, current v1.5.10 defaults and role checks (1400px viewport):

| role | default | slider check |
|---|---:|---:|
| body / answer | 16px | Base 18px changes it; Answers 1.3× changes it independently |
| h1–h4 | 24 / 22 / 20 / 18px | Headings 1.5× changes all four |
| question | 16px semibold (600) | Questions 1.3× changes only question text |
| inline + block code | 12.48 / 12.48px (`0.78rem`) | Code 1.5× changes both to 18.72px together |

`test_export_integrity.py`, nine deliberately awkward headings:

| | v1.5.5 | v1.5.6 |
|---|---|---|
| dead TOC links | **6** | 0 |
| duplicate ids | **1** | 0 |
