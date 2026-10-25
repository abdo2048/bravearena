# Print review + PDF export — findings and decisions

Status (2026-10-22): **The v1.5.7 build established the light print profile, 0.5in `@page` margins, and selected 0.92 code scale (ADR 0019); v1.5.7 was not publicly released. The unshipped v1.5.8 draft introduced the corrected combined format selector, persistent Reading / Print-friendly profile, print-only clickable contents, CSP-safe preview, and table-pagination fix. Final local v1.5.9 carries those route mechanics and the owner-approved HTML-like Reading PDF styling in §3.5; Print-friendly PDF and downloaded HTML → Ctrl+P remain unchanged. The candidate-specific srcdoc/CSP test passed in Chromium and Firefox on 2026-10-19, but it is not a complete visual/browser-manager matrix for every Reading font/surface and native print path. The project owner separately reports final v1.5.9 works and all tests passed; see `docs/TEST-STATUS.md`. No commit, push, or publication was performed.**

Owner decisions (2026-10-14; workflow corrected on 2026-10-15):
- **All print fixes in the old §2 confirmed.**
- **PDF: approach (A)** — print-styled document + `window.print()`.
- **Two PDF profiles**, owner's proposal: a *reading* profile and a *print-friendly* profile.
- **Workflow correction:** PDF is selectable alongside Markdown and HTML checkboxes, allowing multiple outputs in one action; retain the profile choice. Do not split PDF into separate buttons.

New evidence: `tools/pdf_probe.py` (what actually survives into a generated
PDF), and web research on print typography and PDF outlines.

## 1. Print CSS — what is already right

Keep: the light-mode hard reset; `thead { display: table-header-group }` for repeating headers;
`tr { break-inside: avoid }` for row integrity; `h1`–`h4` orphan avoidance; URL expansion suppressed
inside citations; and the approved `print-color-adjust: economy` policy on cells/code. Browser print
settings can still suppress backgrounds; CSS cannot force them. The v1.5.8 pagination correction adds
`break-inside: avoid` / `page-break-inside: avoid` to both `table` and `.table-wrapper` as a page-boundary
hint. Do not remove the direct `table` rule: sandboxed PDF documents do not run the interactive
wrapper-generation script.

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

**Historical v1.5.7 status:** fixes 2.1–2.5 and 2.7 were implemented. The CSS requested `@page { margin: 0.5in; }`, wrapped long link URLs, hid `.separator` and floating controls, used light Nord code tokens, and kept the `h1`–`h4` orphan rule. Fix 2.6 remains an accepted pagination behavior (long questions may leave extra space). A two-page generated PDF was visually inspected; the code-size decision is recorded in `type-system.md` §5.

**Generated v1.5.8 draft:** adds the combined format checkboxes, profile radio group, print-only clickable contents page, sandboxed preview, and the table/table-wrapper break-avoid rules. The uploaded Firefox PDF's page-9 orphan was reproduced; the fix moved the table to page 10 with the repeated heading followed by a row. The updated multi-page Firefox test passes.

## 3. The two PDF modes — good idea, with one correction

The owner proposed:
1. **PDF for screen reading** — like the HTML, sidebar removed, sidebar contents
   become PDF bookmarks.
2. **PDF optimised for printing** — sidebar removed, resources maybe removed,
   other cleanup.

This is the right shape. **But the bookmark half of mode 1 does not work the
way it was imagined**, and I verified rather than guessed.

### 3.1 PDF bookmarks vs. internal links

The earlier `tools/pdf_probe.py` result of zero PDF links tested the v1.5.7-style
output, where the only TOC was the screen sidebar and print CSS hid it. It did
**not** test a print-visible contents list. That result was incorrectly generalized
to all internal links and is superseded by the current end-to-end output.

Bookmarks/outlines from headings are still not exposed through the user's browser
print dialog; the CDP-only `tagged` / `outline` controls are unavailable to a
userscript. But **clickable internal links do survive** when the visible print
contents page links to real document anchors:

| current output | PDF link annotations | internal destinations | verification |
|---|---:|---:|---|
| Chromium A4 fixture | 16 | 14 | `test_pdf_workflow.py`; question `Q1` and `2-google-reader-api-vs-fever-api` resolve |
| Firefox A4 fixture | 39 | 31 | `test_firefox_print.py`; internal annotations are at least as numerous as the 14 printed-contents entries |

Firefox encodes its internal destinations as direct `/Dest` arrays; Chromium uses
named destinations. The tests inspect actual annotations/destinations, not only
HTML `href` values. **Clickable contents links are preserved in the generated PDF;
PDF bookmarks remain unsupported.**

### 3.2 Current solution: a styled, clickable contents page

The exporter puts a styled list of question and section links at the top of the
print output. It is generated as real anchor links, hidden on screen, and shown
under `@media print`; its page-break keeps the contents together before the body.

- Entries link to the corresponding question or section in both HTML and PDF.
- The same page appears in the Reading and Print-friendly profiles.
- It requires no browser outline feature; exact pagination can still differ across
  print engines, and PDF page numbers are omitted because layout is not known in advance.

This preserves the owner's navigability requirement without relying on PDF bookmarks.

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
| Type | screen scale | **print scale** (`type-system.md` — Print scale) |
| Sources / shopping | **kept** (available cited Sources and shopping results in the local candidate) | **hidden** — saves paper and reduces clutter |
| Code blocks | light-theme code treatment; retain the reading background | light/white toner-friendly surface; same syntax tokens |
| Link URLs after text | keep | keep |
| Backgrounds | light accent fills requested; browser may omit them | flatten fills to white |

Both direct PDF profiles use the same sandboxed preview and browser print-dialog route;
profile-specific rules control type scale, visibility, and fills. This is distinct from
opening a downloaded HTML file and using Ctrl+P, described next.

### 3.5 Current route distinction in the local 1.5.9 candidate (2026-10-21)

- **Downloaded HTML → Ctrl+P:** the standalone `.html` file uses its embedded `@media print`
  stylesheet. The saved Sources/shopping choices are baked into that file's print rules and are
  remembered for later exports; they do not change its screen view. This route has no PDF-profile
  radio selection and uses the HTML print stylesheet's print-scale type.
- **Reading PDF:** the exporter opens the sandboxed browser print preview. Reading keeps screen-scale
  type, available cited Sources, shopping results, and HTML-like light-reader surfaces. It uses the
  HTML `--font-base` / `--font-mono` stacks where those fonts are available, with ligatures suppressed;
  the page ground, header/content cards, and roomier line spacing are restored for a reader-document
  feel. Because custom variable fonts previously caused glyph-to-Unicode mapping problems in
  Firefox/Cairo PDF output, this profile-specific font choice still needs browser validation.
- **Print-friendly PDF:** the same preview route, with print-scale type, cited Sources and shopping
  hidden, large fills flattened to white, and system sans/monospace fonts.
- Both direct PDF profiles hide screen-only controls/navigation and the screen TOC sidebar; a
  print-only Contents page takes its place. All routes force a light print palette. Downloaded HTML →
  Ctrl+P stays on the standalone file's embedded stylesheet and system font stacks; it is not changed
  by the Reading-PDF styling.
- The stylesheet requests `print-color-adjust: economy`; browser print preferences have priority.
  Enable **Background graphics** to request CSS accent fills where available, but browsers may still
  suppress them. The Reading-only update does not change this approved color policy or the paper/HTML
  print routes.

## 4. Code appearance across themes and PDF modes — resolved

The earlier proposal to keep dark code in the reading PDF and invert it only for printing is withdrawn.
The owner chose a light code-block treatment in the light theme, matching inline code, so light-theme HTML
and reading-PDF code should remain visually consistent. Print mode may flatten that light surface to white
with a subtle border to save toner; syntax text must remain readable on the resulting ground.

Dark-theme HTML uses Nord0 `#2E3440` for both inline and block code with the dark syntax palette. Print always
uses a light profile, independent of the saved HTML theme. In v1.5.7, the one shared print profile used the
Nord5 surface and selected 0.92 code coefficient; the generated v1.5.8 draft adds the separate toner-flat
white profile described below.

## 5. Workflow: combined Markdown / HTML / PDF selection

**Current decision (2026-10-15):** PDF is a selectable format beside Markdown and
HTML, so a single action can produce multiple outputs. Preserve the two-profile
choice in a subordinate radio group revealed when PDF is checked.

```
Export formats
  [x] Markdown      [x] HTML      [ ] PDF

PDF profile (shown when PDF is checked)
  ( ) Reading       ( ) Print-friendly
```

The user may select one, two, or all three formats. Markdown and HTML download as
files; PDF opens the sandboxed browser print preview, where the user can choose
Save as PDF. The dialog rejects an empty selection and keeps the profile choice
persisted for the next export.

This corrects the earlier plan to split file formats from PDF actions. Separate
buttons were inconvenient and both failed in real use; the combined workflow is
implemented and tested with a real Markdown + PDF selection and no `window.print()`
stub. The PDF checkbox indicates the preview output while still allowing the
other downloads in the same action.

## 6. Confirmed choices and remaining validation

- The styled print-only contents page is present in both profiles. Its anchor links resolve in exported HTML and survive Chromium and Firefox PDF generation; bookmarks remain unsupported.
- The combined Markdown/HTML/PDF format checkboxes and conditional Reading / Print-friendly radio group are implemented in the v1.5.8 draft (§5). The real combined Markdown + PDF preview path is tested without stubbing `window.print()`.
- Light-theme HTML uses Nord5 for inline and block code; dark-theme HTML uses Nord0 for both. Both PDF profiles force light print tokens regardless of the saved theme; Reading preserves sources and color, Print-friendly suppresses sources and flattens fills to white.
- Repeated headers and row avoidance are tested with a multi-page Firefox fixture. The supplied prior-version export reproduced the header-only page; applying the v1.5.8 table and wrapper keep-together rules moves the table start to the next page. An exceptionally tall row may still split.
- Light/dark desktop and mobile exports, contrast roles, and the dialog were visually checked. Chromium tests verify both PDF profiles and clickable anchors; Firefox A4/0.5in/background-on output repeats headers with following rows and preserves internal link annotations.
- **The print code-size coefficient remains 0.92**, selected in v1.5.7. The current v1.5.8 draft base is `0.78rem` (12.48px at a 16px master), giving **11.48px** print code; the Code and Master sliders continue to affect it. See `type-system.md` §5.

---

## 8. RESOLVED 2026-10-14 — light/dark code themes, contents page, theme toggle

### Code themes: Nord5 light and Nord0 dark — owner’s chosen direction

The owner selected Nord-derived syntax themes rather than a custom GitHub palette:

- **Light HTML:** Nord5 `#E5E9F0` is the background for both inline code and code blocks.
- **Dark HTML:** Nord0 `#2E3440` is the background for both inline code and code blocks.
- Inline code uses one base text color; fenced code blocks get syntax token colors.

Nord0 and Nord5 are named colors in the Nord palette, not two separate official syntax styles. The standard
Nord Highlight.js port is the dark Nord0 style; for light syntax, use a Nord Light color mapping designed for
a light surface, then map its semantic token colors to Highlight.js classes. This is still reusing Nord—not
inventing another palette. Reference sources are in `theme-consistency.md`.

Nord5 is almost indistinguishable from the exporter’s current `#e2e8f0` inline-code ground (about 1.01:1
surface contrast), so using the exact Nord5 swatch for both light inline and block code should be a very small
change. Nord0 replaces the current dark block/inline mismatch with one coherent dark code surface.

### Corrected Brave measurement and syntax pipeline

**Correction to my earlier measurement:** `.llm-output pre` is transparent, but that is not the visible code
surface. The nested `.llm-output code` gets `--color-neutral-10` → `--color-primitive-neutral-95` →
**`#f2f2f3`**. Brave’s visible block and inline code therefore share a light-grey ground. My earlier claim
that the visible Brave code block was transparent was wrong because I stopped at the parent `pre`.

The owner’s downloaded GitHub CSS files and the live page confirmed that Brave uses Highlight.js token
classes across languages. The current exported sample, however, has a `language-yaml` class but no `.hljs-*`
token spans. CSS alone cannot highlight raw code. The future implementation needs a bundled Highlight.js
tokenizer plus supported language grammars, and should embed tokenized spans + theme CSS in each export so
it works offline. Unknown languages remain plain readable code. Keep mobile wrapping/overflow behavior.

### Contrast-check Nord tokens on the chosen grounds

All figures below are calculated WCAG contrast ratios for **12px normal-size code text** against Nord5 or
Nord0; they are not visual approval. Use 4.5:1 as the minimum, aim nearer 5:1 where feasible, and check
special diff/addition/deletion backgrounds too.

| Nord token example | Foreground | Surface | Ratio |
|---|---:|---:|---:|
| Dark base text | `#D8DEE9` | Nord0 `#2E3440` | 9.25:1 |
| Dark blue | `#5E81AC` | Nord0 | **3.10:1 — adjust** |
| Dark red | `#BF616A` | Nord0 | **3.05:1 — adjust** |
| Dark orange | `#D08770` | Nord0 | **4.39:1 — slightly adjust** |
| Dark purple | `#B48EAD` | Nord0 | **4.41:1 — slightly adjust** |
| Dark teal/cyan | `#8FBCBB` / `#88C0D0` | Nord0 | 5.99:1 / 6.24:1 |
| Light base text | `#2E3440` | Nord5 `#E5E9F0` | 10.26:1 |
| Light keyword | `#3B5E85` | Nord5 | 5.52:1 |
| Light comment | `#5F6A7E` | Nord5 | **4.48:1 — slight darkening recommended** |
| Light green/string | `#577140` | Nord5 | **4.49:1 — slight darkening recommended** |

The plan is to retain Nord’s hue relationships and **adjust only the few small-text token colors that miss
contrast**, rather than redesigning the syntax system. A published Nord Light mapping exists, but its token
model is VS Code/TextMate rather than Highlight.js; map the color roles to the equivalent `.hljs-*` classes,
then verify them on real YAML, Bash, JavaScript/JSON, and unknown-language samples.

### Printing the Nord code style

These are the agreed design targets for the two-mode workflow now implemented in the generated v1.5.8 draft. v1.5.7 provided one light print profile (Nord5 code surface) without mode-selection controls or a printed contents page.

- **PDF for reading:** retain Nord5 light code surface and its light syntax colors.
- **PDF for printing:** may flatten the code surface to white with a subtle border to save toner. The Nord
  Light colors are dark enough to use on white too, but verify every token and any diff backgrounds.
- Print is always light regardless of the HTML theme. Nord0/dark code colors must never leak into print.
- Both PDF modes retain the printed contents page; page numbers remain omitted because pagination is not
  knowable before the browser lays out the document.

### Printed contents page — implemented and verified

The initial `tools/pdf_probe.py` run examined only the v1.5.7 screen sidebar, which print CSS hid; its zero
link result did not test a print-visible contents page. The v1.5.8 draft now generates a styled
`<nav class="printed-contents">` with actual anchor links to each question and h2 heading, then inserts a
page break after it. It remains hidden on screen and is shown under `@media print` in both profiles.

The generated Chromium PDF contains 14 internal destinations for the 14 contents entries; Firefox
preserves internal link annotations as well (the regression asserts at least the printed entry count).
Question and section links are also checked for live targets in the HTML. Page numbers remain omitted
because pagination is not knowable before browser layout; bookmarks/outlines remain unavailable through
the userscript print dialog.

### Theme toggle and print hide-list bug

The owner accepts a floating theme toggle. Keep it out of print and force the light print tokens regardless
of saved `data-theme`.

The print hide-list includes `.toc-toggle`, `.toc-toggle--floating`, and `.theme-toggle`, so interactive
controls do not appear in print. Print rules force light tokens regardless of saved `data-theme`. The
v1.5.8 draft also changes the persisted reader control to explicit Light ↔ Dark only (Auto is not a
selectable mode). `test_nord_theme.py` covers persistence and both print behaviors.

### Table pagination — owner agrees; v1.5.8 correction verified

Keep `thead { display: table-header-group }` so column headings repeat, and `break-inside: avoid` on rows
to reduce awkward splits. The supplied Firefox PDF revealed that `break-after: avoid` on the header alone
was not enough: its table header appeared at the foot of page 9, then repeated on page 10. Firefox tests
showed that `break-inside: avoid` / `page-break-inside: avoid` on the `table` and `.table-wrapper` moves
the table to the next page when its header/first row cannot fit together. Keep both selectors: the direct
`table` rule also applies in the PDF sandbox, where JavaScript does not create the wrapper. Long tables
still fragment and repeat headers; a row taller than a page may still split. Firefox A4/0.5in/background-on
tests verify the supplied case and a 75-row multi-page fixture with no orphan headers.
