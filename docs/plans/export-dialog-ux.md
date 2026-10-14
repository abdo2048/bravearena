# Export dialog — UI/UX decisions

Status: **decisions taken, implementation not started.**

Owner decisions (2026-10-14):
- **All §2 cleanups approved** (nothing dropped).
- **Theme toggle:** placement in the **header** of the export; state persists in
  **`localStorage`**; **print must ignore it**.
- **Code font slider: add it.**

## 1. Radio-button spacing — the bug the owner spotted

Cause found: the dialog CSS styles checkboxes only.

```css
.export-dialog-checkbox-label input[type="checkbox"] {
    margin-right: 8px; width: 18px; height: 18px; accent-color: #4f46e5;
}
```

There is **no rule for `input[type="radio"]`** — so radios get the browser
default margin (effectively zero) and sit hard against their label text.
That is the "sticked and near too much to the text" the owner reported.

**Fix:** widen the selector to `input[type="checkbox"], input[type="radio"]`.

## 2. Approved dialog cleanups

| # | Fix | Status |
|---|---|---|
| 2.1 | Rename `.export-dialog-checkbox-label` → `.export-dialog-option` (it wraps both checkboxes and radios, which is why the CSS author forgot radios) | approved |
| 2.2 | Visually distinguish "Export formats" (checkboxes) from "Capture method" (radios) — radios as a segmented control | approved |
| 2.3 | Associate group labels with their controls (`for` / `aria-labelledby`) | approved |
| 2.4 | `sourceStatus` uses `var(--text-secondary, #888)` but the dialog lives in Brave's page, which has its own token — use literal colours in the dialog | approved |
| 2.5 | Shorten the font block summary to "⚙️ Font size", tooltip for the rest | approved |
| 2.6 | `:focus-visible` outlines on all dialog inputs | approved |
| 2.7 | Give the dialog its own light/dark handling rather than inheriting Brave's page | approved |

## 3. Theme toggle in the export — decisions taken

| Question | Decision |
|---|---|
| Placement | **In the header** of the exported document |
| Persistence | **`localStorage`** |
| Print | **Must ignore it** — print is always light |

Design notes:
- Three states: `auto` (default, follows OS), `light`, `dark`.
- CSS: `html[data-theme="dark"]` repeats the dark token block; the
  `prefers-color-scheme` block applies only when `data-theme` is not overridden.
- **Default output is unchanged** — additive, so it does not conflict with the
  "no drastic design changes" rule.
- The toggle is hidden in print along with the other interactive UI.

**Gap found while checking consistency:** print CSS *restyles* `.header`, it
does not hide it. So a toggle placed in the header would print on paper unless
it is explicitly added to the hidden-in-print list. "Print must ignore it"
therefore means two separate things, both required:
1. the toggle control is `display:none` in `@media print`, and
2. print always forces the light tokens regardless of `data-theme`.

## 4. Code slider

Added to the font block, alongside Questions / Answers / Headings. It moves
**inline code and code block together** (one category, two tokens). See
`type-system.md` §4.

## 5. Format controls — see `print-and-pdf.md` §5

The `HTML / PDF` checkbox becomes: checkboxes for file downloads
(Markdown, HTML), and **two buttons** for the PDF modes (reading / printing),
since PDF is a print dialog rather than a file download.
