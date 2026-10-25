# 0020 — Deliver the approved PDF workflow and targeted UI fixes

**Status:** Accepted for the unshipped v1.5.8 build (2026-10-15), at the owner’s explicit request to review the supplied PDF/export and implement the approved dialog/PDF plan. No commit or publication is authorized by this decision.

## Context

The owner-supplied Firefox PDF exposed a real pagination defect: on page 9, the repeated `Solution / How it works / Paywall?` table header is printed at the foot of the page with no body row; page 10 repeats the header and begins the rows. The v1.5.7 export repeats `<thead>` and keeps individual rows intact, but does not keep a table start with its first row.

This was reproduced from the supplied prior-version HTML using Firefox 157's WebDriver print command with portrait A4, 0.5in margins, and backgrounds enabled: the result remained 10 pages and orphaned the header on page 9. Applying the v1.5.8 table keep-together rules moved the whole table to page 10, left page 9 without a table header, and kept the same 10-page count. The visually inspected fixed page has the table header followed immediately by data rows.

The v1.5.7 export menu also still labels a single checkbox “HTML / PDF”; it has no independent PDF actions and omits all seven approved dialog refinements in `docs/plans/export-dialog-ux.md` §2. The plan in `docs/plans/print-and-pdf.md` §3–5 already specifies two PDF actions and a print-only contents page.

The review found additional small-text contrast failures caused by reusing the dark Indigo fill token as a foreground: `#818cf8` on the dark citation/selected-TOC surface `#334155` is 3.47:1. The same pair appears on the question label and table-menu hover. White on the dark Indigo fill `#818cf8` is 2.98:1 for hover/action controls. The light h1’s cyan gradient endpoint `#0ea5e9` is 2.77:1 on its white header surface. These are component-level defects, not a reason to replace the existing Slate/Indigo UI.

## Decision

### 1. Table pagination

- Keep repeating `<thead>` (`display: table-header-group`) and keep individual rows intact where possible.
- Add modern and legacy avoid-break hints to `<thead>`, `<tbody>`, the first body row, and `tr` elements. Also set `break-inside: avoid` / `page-break-inside: avoid` on both the table and `.table-wrapper`. Firefox honors the table-level hint at a page boundary and moves a table to the next page when its header/first row cannot start together. The direct `<table>` rule is required for the sandboxed PDF frame, where the interactive script does not create `.table-wrapper`.
- A table longer than one page is still allowed to fragment and repeat its header. The Firefox regression fixture has 75 rows; headers repeat on all three table pages and each header page has at least one row. A 100-row stress fixture also passed, with the expected extra page caused by moving the table start intact.

### 2. Targeted contrast roles; preserve the page palette

Keep the Slate/Indigo backgrounds, surfaces, primary fill, table layout, shadows, and general component structure. Add separate text-role tokens rather than brightening all Indigo fills:

| Role | Light | Dark | Use |
|---|---:|---:|---|
| `--text-accent` | `#4F46E5` | `#A5B4FC` | Text on accent-tinted neutral surfaces, including citation links, selected/hovered TOC links, question label, and table-menu hover |
| `--text-on-primary` | `#FFFFFF` | `#0F172A` | Foreground on the existing primary fill, including hover copy buttons and the mobile TOC button |
| `--accent` (h1 gradient endpoint) | `#0C6E7B` | `#88C0D0` | Nord-inspired, theme-aware cyan/teal with readable contrast on the existing light/dark header surfaces |

The dark active/citation text pair `#A5B4FC` on `#334155` is 5.19:1. The dark primary-fill foreground `#0F172A` on `#818CF8` is 5.98:1. The light and dark h1 gradient endpoints are each above 5:1 on the corresponding header surface. No full Nord UI theme or page-wide color replacement is approved.

### 3. Type and theme control

- The quoted question text remains 16px by default but changes from weight 700 to **600 semibold**, as the owner requested. The Q-number label is a separate element and retains its distinct styling.
- The floating theme control cycles only between **Light** and **Dark**. It persists the selected explicit mode in `localStorage`. On a first visit or an older saved `auto` value, the initial appearance follows the OS preference; `Auto` is not a selectable control mode. Printing remains light and hides the theme control.
- When the document returns to scroll position zero, set the TOC sidebar’s own `scrollTop` to exactly zero while keeping the first section active.

### 4. PDF actions and profiles

The dialog uses Markdown/HTML checkboxes for file downloads and two separate PDF buttons that open the browser print dialog (the user chooses Save to PDF):

- **PDF for reading:** screen-size type; retain sources and the light reader surfaces/code colors; hide the sidebar and interactive controls.
- **PDF for printing:** 0.78 ordinary-text factor and the selected 0.92 code factor; suppress sources; flatten fills to white and give code a light border.
- Both profiles include a print-only, plain-text contents page listing each question and its h2 headings. The plan’s probe showed that browser “Save as PDF” does not preserve internal links or provide heading bookmarks, so this contents list is intentionally not represented as clickable PDF navigation.
- The existing “Include sources when printing” setting continues to govern manual printing from a downloaded HTML file. The explicit PDF buttons use their documented profile defaults.
- PDF-only export is supported directly through either PDF button; Download remains a file-download action and requires Markdown and/or HTML to be selected.
- Keep the existing 0.5in page rule, light-only print tokens, hidden controls, and saved Base/role/Code settings. The PDF actions create an isolated sandboxed print document so answer-provided markup cannot run with the Brave page’s origin.

### 5. Approved export-dialog refinements

Implement all seven items from `docs/plans/export-dialog-ux.md` §2: checkbox/radio spacing, segmented capture-method radios, distinct format controls, accessible group/title labels, dialog-owned light/dark tokens, a literal/theme-scoped status color, concise “Font size” summary with a tooltip, and visible keyboard focus for every control.

## Consequences and verification limits

- No capture behavior, manager support, expiry language, share URL handling, or bulk-export scope changes.
- The project remains an unshipped generated build. No commit, tag, upload, or publication occurs without separate authorization.
- Verified in the unshipped draft: `test_nord_theme.py` passes light/dark desktop and mobile checks, component-level contrast, persistence/two-state behavior, print-light tokens, and 0.5in page margins; visual screenshots of both themes were reviewed. `test_pdf_workflow.py` passes the approved dialog checks, both sandboxed PDF profiles, exact TOC-top reset, and Chromium A4 multi-page pagination. The Firefox print fixture passes with A4, 0.5in margins, and backgrounds enabled; the supplied real export was separately reproduced and visually compared before/after the table rule.
- Firefox verification used headless Firefox 157 through WebDriver's print command, not the user's Firefox 150.0.3 GUI print dialog. This reproduces the same page size/margins/background setting and the page-9 orphan, but a final GUI check in the user's target Firefox/manager environment remains open. Edge, physical printers, and browser-manager compatibility are not certified.
- Contrast values were recomputed using WCAG relative luminance: dark text accent `#A5B4FC` on `#334155` = 5.19:1; dark on-primary `#0F172A` on `#818CF8` = 5.98:1; light h1 endpoint `#0C6E7B` on white = 5.95:1; dark h1 endpoint `#88C0D0` on `#1E293B` = 7.31:1. The dark h1 gradient's `#818CF8` start is 4.90:1 on `#1E293B`, also above 4.5:1.
