# Export dialog — UI/UX findings and proposed fixes

Status: **awaiting owner review.** Nothing here is implemented.

Evidence: `tools/capture_ui.py` screenshots in `/home/user/shots/`
(`dialog.png`, `dialog-fonts.png`), plus the dialog CSS at the end of the
userscript.

## 1. The radio-button spacing bug you noticed — confirmed, cause found

The CSS styles **checkboxes only**:

```css
.export-dialog-checkbox-label input[type="checkbox"] {
    margin-right: 8px; width: 18px; height: 18px; accent-color: #4f46e5;
}
```

There is **no rule for `input[type="radio"]`**. Radios therefore get the browser
default margin, which is effectively zero — so the circle sits hard against its
text. That is exactly the "sticked and near too much to the text" you saw.

**Fix:** one line — widen the selector to
`input[type="checkbox"], input[type="radio"]`.

Note the capture-method radios *do* have `gap: 20px` between the three options
via `.export-dialog-checkboxes`, so the gap between options is fine; it is the
gap between a radio and its own label text that is missing.

## 2. Other findings in the dialog

| # | Finding | Severity | Proposed |
|---|---|---|---|
| 2.1 | Checkbox and radio share one class name (`export-dialog-checkbox-label`) — misleading to read, and why the CSS author forgot radios | Low | Rename to `.export-dialog-option` |
| 2.2 | "Export formats" and "Capture method" look identical (both rows of circles/boxes) but behave differently (checkbox vs radio) | Medium | Visual separation: radios could be a segmented control |
| 2.3 | No group label association: `<label class="export-dialog-label">` is a bare label, not tied to its controls (`for`/`aria-labelledby`) | Medium | Accessibility fix |
| 2.4 | `sourceStatus` line at top uses `var(--text-secondary, #888)` but the dialog is injected into Brave's page, which has its own `--text-secondary`. Colour will be Brave's, not ours | Low | Use literal colours in the dialog |
| 2.5 | Font sliders hidden behind `<details>` — good default, but the summary text "⚙️ Font size (applies to HTML/PDF, saved for next time)" is long for a toggle | Low | Shorten to "⚙️ Font size" + title tooltip |
| 2.6 | No keyboard focus styling on the dialog inputs beyond `:focus` on the text input | Low | `:focus-visible` outlines everywhere |
| 2.7 | Dialog has no explicit dark-mode handling of its own (relies on Brave's page styles leaking in) | Medium | Since we add a theme toggle to exports (§3), consider matching |

## 3. Theme toggle in the exported HTML — good idea, and cheap

You asked whether the exported HTML could carry its own light/dark switch
instead of depending on `prefers-color-scheme`. **Yes, and it is a small change
with one design decision.**

Today the export has exactly one theme switch, which is the OS setting:

```css
@media (prefers-color-scheme: dark) { :root { --text-primary: #f1f5f9; ... } }
```

**Proposed:** a small fixed control (top-right, next to the TOC toggle) that
sets `data-theme="dark"` / `data-theme="light"` / `data-theme="auto"` on
`<html>`, persisted in `localStorage`. CSS becomes:

```css
@media (prefers-color-scheme: dark) {
    html:not([data-theme="light"]) { ...dark tokens... }
}
html[data-theme="dark"] { ...dark tokens... }
```

That gives: default follows the OS (unchanged behaviour), but the reader can
override. **This is additive — default output is unchanged**, so it does not
violate the "no drastic design changes" rule.

Decisions needed from you:
1. **Placement** — floating button, or a small control in the header?
2. **Should the toggle state persist** in `localStorage`, or reset each time the
   file is opened? Persisting is friendlier but means the file "remembers"
   across documents, which may surprise someone reading two exports.
3. **Print must ignore it** — print CSS already forces light mode; the toggle
   must not change printed output. Already true, needs a test.

## 4. What I need from you

1. Approve the radio-button one-liner and the dialog cleanups in §2 (or tell me
   which to drop).
2. The three theme-toggle decisions in §3.
3. Whether to add a **Code** font slider (see `type-system.md` §3.4).
