# 0032 — Inset the Reading-PDF Contents page

**Status:** Accepted (2026-10-25), at the owner's explicit request to inspect and correct Reading-PDF content padding locally.

## Context

The owner’s screenshot points to the print-only Contents page: its text and rows sit flush against the `#f8fafc` page ground. The 12-page example PDF confirms the Contents heading and question labels begin at the printable-area edge, x = 36 pt, which is the existing 0.5in `@page` margin.

The CSS explains the difference. `.printed-contents` is a direct `<body>` child, before and outside `.container` / `.main-content`. Its shared print rule sets `padding: 0 0 0.45rem`; the heading has no top/inline padding and each list row has only vertical padding. Thus the Contents page does not receive the Reading profile’s `.main-content` outer padding of `1.25rem 1.4rem`, unlike the conversation pages. The other surfaced content components inspected already have their own padding (reader/content cards, question callouts, blockquotes, citations, code panels, shopping blocks/cards, and table cells).

## Decision

In the Reading branch of `buildPrintCSS()`, add the print-only override:

```css
.printed-contents {
  padding: 1.25rem 1.4rem 0.45rem !important;
}
```

This supplies the same top and side gutter as `.main-content` while retaining the Contents section's existing bottom padding. It leaves the background transparent, preserves the `#f8fafc` page ground and the printer-safe 0.5in page margin, and does not change font sizes, row rhythm, link targets, or the page break. The Contents items and separators move inward together with the nav's content box.

Do not emit the override for Print-friendly PDF or standalone HTML printing. Do not add padding to components that already have it, change the global margin, or combine this correction with unrelated density/table-width changes.

## Verification

`tests/test_reading_content_padding.py` extracts the candidate’s actual `buildPrintCSS()` and prints A4 Reading and Print-friendly fixtures in headless Firefox with 0.5in margins. It asserts the Reading Contents begins 1.4rem inside the printable area (52.8 pt at the default 16px base, versus the original 36 pt edge), that the title also receives the 1.25rem top inset, and that Print-friendly/standalone styles do not receive the Reading override. Existing Reading-table pagination regressions must continue to pass.
