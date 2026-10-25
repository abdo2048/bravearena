# 0021 — Correct the combined PDF workflow and make print contents navigable

**Status:** Accepted for the unshipped v1.5.8 draft, 2026-10-15. This supersedes the separate-PDF-action recommendation in ADR 0020 §4 after the user clarified that separate buttons were inconvenient and failed in real use. No commit, publication, or release is authorized by this decision.

## Context

The earlier draft presented PDF through separate Reading and Print-friendly buttons. The user asked to select PDF alongside the Markdown and HTML checkboxes so one action can include multiple outputs, while retaining the profile choice. The user also requires clickable contents entries in HTML/PDF, a clean print title without export metadata or the zoom-sensitive header line, the label **Chat URL** with the full URL preserved, and a shared code default of `0.78rem` while retaining the `0.92` print coefficient.

Source inspection in `evidence/divider-analysis/state.json` found the captured Markdown table header `| | **Google Reader API** | **Fever API** |`: both labels are strong-marked. That markup should remain intact, but nested strong text must not be heavier than neighboring table headers. The regression fixture preserves both strong labels and adds a plain sibling header for a direct 600-weight comparison.

## Decision

### 1. One combined format selector

Use one accessible **Export formats** checkbox group for Markdown, HTML, and PDF. Any single format or combination may be selected in one action. Selecting PDF reveals an accessible Reading / Print-friendly radio group; retain the user's profile choice for later exports. If all formats are unchecked, explain the requirement and keep the dialog open.

Markdown and HTML are file downloads. PDF opens a sandboxed browser print preview, from which the user chooses Save as PDF. It is not a direct file download. The Reading profile retains sources and reader colors; Print-friendly suppresses sources and flattens large fills to white.

### 2. Keep the actual preview path CSP-safe

Create the preview from the opener in a sandboxed same-origin iframe, with scripts forbidden by both sandbox and restrictive document CSP. Readiness and the print call are handled by the opener. Answer-provided script markup must remain inert. Validate the real flow without stubbing `window.print()` under a restrictive parent CSP in Chromium and Firefox.

### 3. Make the print contents page styled and clickable

Generate a screen-hidden `<nav class="printed-contents">` containing real links to each question and rendered section heading. Show it in print with a page break after it. Keep the contents in both PDF profiles. Verify that each HTML `href` resolves and inspect actual PDF link annotations/destinations in Chromium and Firefox.

This requirement is satisfied by internal anchor links, not PDF outline/bookmark generation. Browser-generated outlines remain unavailable through the userscript print dialog. The earlier zero-link probe examined an older print output with only the sidebar hidden by print CSS; it is not evidence against the current visible contents page.

### 4. Print presentation and URL

- Hide export date/capture metadata in print; print the title as solid, crisp selectable text; remove the header border/line.
- Display the URL label as **Chat URL** and preserve the complete current URL, including query parameters and fragment.
- Do not add an expiry date, duration, or generic expiry warning.
- Keep link targets printable without changing their actual `href` values.

### 5. Type and table-header defaults

- Use `0.78rem` for the shared inline/block code default: 12.48px at a 16px base.
- Retain the selected `0.92` print coefficient. Print-friendly code computes to 11.4816px (about 11.48px / 8.61pt) at default settings; Master and Code sliders remain effective.
- Keep the captured strong markup in table headers, but make `thead th strong` inherit its parent weight so all header labels are consistently 600.
- Preserve the approved light/dark Nord code surfaces and targeted Slate/Indigo contrast fixes; do not redesign the page palette.

## Verification

The uncommitted v1.5.8 draft was exercised with:

- `tests/test_pdf_workflow.py` — combined Markdown + HTML + PDF selection, both profiles, Chat URL in both file outputs, HTML anchors, Chromium PDF destinations, extractable print title/hidden metadata, table-header weights, and multi-page A4 pagination.
- `tests/test_pdf_popup_csp.py` — no-stub actual preview under restrictive parent CSP in Chromium and Firefox; inert script markup, live contents targets, URL query/fragment, title/meta styling, and no browser errors.
- `tests/test_firefox_print.py` — Firefox A4 print, repeated headers with rows, hidden metadata, Chat URL label, and internal PDF link annotations.
- `tests/test_font_sliders.py` and `tests/test_nord_theme.py` — current code-size defaults and light/dark/mobile/print regressions.

The current suite passes. The print contents page was visually inspected in both Chromium and Firefox PDF renders. Manual Firefox GUI and userscript-manager checks, physical printers, Edge, and other PDF viewers are not certified here.
