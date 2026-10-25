# Light/dark theme consistency review — Nord-inspired proposal

**Status (2026-10-22):** The Nord code theme and targeted contrast fixes originated in the unpublished v1.5.7 build and are retained in final local v1.5.9, together with refinements from the unpublished v1.5.8 draft. The shared code default is `0.78rem` (12.48px at a 16px base). The project owner reports the final script works and all tests passed; exact matrix is not recorded (see `docs/TEST-STATUS.md`). No general UI palette change is approved; the existing Slate/Indigo page palette remains in place.

## What was reviewed

- Current v1.5.6 inline CSS in `releases/Ask Brave Chat Exporter-1.5.6.user.js`.
- Owner-provided screenshots of the Ask Brave answer and exported HTML.
- The exported answer screenshot’s saturated indigo table header against Brave’s neutral table treatment.
- Nord’s named palette colors, the Nord Highlight.js theme, and a Nord Light editor-theme port.

## Current palette (v1.5.6)

| Role | Light | Dark |
|---|---|---|
| page canvas | `#f8fafc` | `#0f172a` |
| main/sidebar surfaces | `#ffffff` | `#1e293b` |
| body text | `#0f172a` | `#f1f5f9` |
| secondary text | `#475569` | `#cbd5e1` |
| primary / action | `#4f46e5` | `#818cf8` |
| secondary accent | `#0ea5e9` (also used in dark) | not overridden |
| code block | `#1e293b` (dark on light) | `#0B111F` |
| inline code | `#e2e8f0` | `#334155` |
| borders | `#e2e8f0` | `#334155` |

The base Slate-like neutrals already form a coherent light/dark pair. The largest mismatch is not the page layout; it is that high-saturation indigo/cyan accents are layered over those muted neutrals, and some components reuse an accent as a fill even when its foreground is wrong for that fill.

## Confirmed Nord direction for code

Nord’s palette names `nord0` as `#2E3440` and `nord5` as `#E5E9F0`; Nord’s light surfaces also include `nord6` `#ECEFF4`. The Nord Highlight.js port uses the dark Nord0 surface. A Nord Light editor-theme port uses a Nord5 light surface and light-background-adjusted syntax colors. References:

- Nord palette: <https://www.nordtheme.com/>
- Nord Highlight.js port: <https://github.com/nordtheme/highlightjs>
- Nord Light editor-theme port: <https://github.com/nord-light/vscode>

Implementation direction (color-only; no layout change):

- **Light HTML:** inline code and code blocks share `#E5E9F0` (Nord5). This differs from the existing inline `#e2e8f0` by only about **1.01:1** surface contrast, so it is a near-identical refinement rather than a visible redesign.
- **Dark HTML:** inline code and code blocks share `#2E3440` (Nord0), with the Nord dark syntax palette. This is distinct from the current dark content surface and gives the code component one coherent surface.
- Inline code uses a single base foreground; only fenced blocks get syntax-token colors.
- For the light token mapping, use a Nord Light palette (Nord hues darkened for a light ground) and map its semantic groups to Highlight.js classes. Nord5 itself is a surface color, not a standalone syntax-token palette; the standard Nord Highlight.js theme is the Nord0/dark variant.
- CSS does not tokenize raw code. Bundle the highlighter and supported grammars, embed highlighted spans + CSS in exports, and leave unknown-language code plain/readable. No runtime CDN dependency.

### Contrast spot-checks for code (12px normal-size text)

These ratios are WCAG relative-luminance calculations against the proposed code backgrounds, not visual approval. Use **4.5:1 as the minimum** and aim nearer 5:1 where possible; check actual rendered token classes and diff backgrounds as well.

| Palette / token | Foreground | Background | Contrast |
|---|---:|---:|---:|
| Nord dark base text | `#D8DEE9` | `#2E3440` | 9.25:1 |
| Nord dark blue | `#5E81AC` | `#2E3440` | **3.10:1 — adjust** |
| Nord dark red | `#BF616A` | `#2E3440` | **3.05:1 — adjust** |
| Nord dark orange | `#D08770` | `#2E3440` | **4.39:1 — slightly adjust** |
| Nord dark purple | `#B48EAD` | `#2E3440` | **4.41:1 — slightly adjust** |
| Nord dark cyan / teal | `#88C0D0` / `#8FBCBB` | `#2E3440` | 6.24:1 / 5.99:1 |
| Nord Light base text | `#2E3440` | `#E5E9F0` | 10.26:1 |
| Nord Light keyword | `#3B5E85` | `#E5E9F0` | 5.52:1 |
| Nord Light comment | `#5F6A7E` | `#E5E9F0` | **4.48:1 — slightly adjust** |
| Nord Light green/string | `#577140` | `#E5E9F0` | **4.49:1 — slightly adjust** |

This supports the owner’s approach: **reuse Nord; tune only the handful of token colors that are too low-contrast**, rather than inventing a separate syntax system. Some published Nord colors are intentionally soft and do not meet 4.5:1 at small code sizes without adjustment.

### Implemented token mapping in v1.5.7

The exported HTML maps Highlight.js token classes to these accessible Nord-derived shades. The automated test checks every configured token against the actual surface at 4.5:1 or better.

| Semantic token | Light on Nord5 | Dark on Nord0 |
|---|---:|---:|
| Base text | `#2E3440` | `#D8DEE9` |
| Comment | `#586275` | `#9AA6B2` |
| Keyword | `#3B5E85` | `#8EA6C5` |
| Attribute / variable | `#466582` | `#81A1C1` |
| Function | `#0C6E7B` | `#88C0D0` |
| Type | `#1C7473` | `#8FBCBB` |
| String / addition | `#51693C` | `#A3BE8C` |
| Number | `#7E5A79` | `#BC9AB5` |
| Name / deletion | `#9D4E58` | `#D3939A` |
| Operator | `#8D563F` | `#D59580` |
| Constant | `#7A6012` | `#EBCB8B` |

## Consistency issues in the current overall UI

### 1. Table header: highest-priority contrast defect

The CSS uses `thead { background: var(--primary); color: white; }` for both themes. The light combination `#4f46e5` + white is **6.29:1**, but the dark combination `#818cf8` + white is only **2.98:1**. It is not safe to use one primary token as both a text/link color and a colored fill with white text.

The screenshot also shows the export’s saturated purple table header as the strongest stylistic departure from Ask Brave’s quieter table. **Implemented in v1.5.7 (narrow scope):** the header keeps the existing Indigo fill in both themes. Light mode retains white text on `#4f46e5`; dark mode uses `#0f172a` ink on the existing `#818cf8` fill via `--text-table-head`, restoring readable contrast without recoloring the table or the page.

### 2. Primary and accent are not a paired theme system

Light primary `#4f46e5` and dark primary `#818cf8` work as text accents on their page backgrounds (6.29:1 and 5.98:1 respectively), but are indigo rather than Nord’s blue-gray Frost family. `--accent: #0ea5e9` is **not changed in dark mode** and is used with primary in the title gradient. Its contrast against a white header surface is only **2.77:1**. After the heading size becomes 24px, this is still below the 3:1 large-text threshold.

Recommendation: use theme-specific, muted Nord-inspired link/action accents and keep foreground-vs-fill roles separate. Good light candidates include `#3B5E85` (5.83:1 on `#ECEFF4`) or `#4B6C8C` (4.77:1); dark candidates include `#81A1C1` (4.64:1 on Nord0) or `#88C0D0` (6.24:1 on Nord0). These are candidates, not approved replacements. The h1 could use one accessible theme-aware color instead of the current purple-to-cyan gradient.

### 3. Hard-coded indigo survives outside the theme tokens

`.print-tip` previously used `rgba(79,70,229,0.08)` directly. **Implemented in v1.5.7:** it now uses `--bg-primary-soft`, with distinct light and dark values. The print tip itself is hidden in print.

### 4. Light surfaces have weaker separation than the dark surfaces

Current light page `#f8fafc` vs white cards is only **1.05:1**. Current dark page `#0f172a` vs surface `#1e293b` is **1.22:1**. A Nord-inspired light canvas `#ECEFF4` with white content surfaces gives **1.15:1**; a Nord5 sidebar/surface gives **1.22:1** against white. This is an optional way to make light surfaces read as layers more clearly. It is more visible than the code-only change and should be shown as a screenshot proposal before implementation.

## Scope and implementation status

**v1.5.7 — implemented and tested:** Nord5 `#E5E9F0` light and Nord0 `#2E3440` dark surfaces for inline and block code; Nord-derived Highlight.js token mappings with only low-contrast shades adjusted; dark table-header foreground correction; theme-aware print-tip fill. The unchanged Slate/Indigo page palette and layout were preserved.

Desktop screenshots were reviewed in both themes, and 375px mobile screenshots were checked in both themes. The print profile is always light and the generated PDF was visually reviewed; see `print-and-pdf.md` and `type-system.md`.

**Stage 2 — optional Nord UI palette refresh:** remains unapproved and unimplemented. It would be a wider token-only refresh (for example, light canvas `#ECEFF4`, white answer cards, Nord5 sidebar/surfaces, Nord4 borders; dark canvas Nord0, surfaces Nord1/Nord2, Nord Frost accents). Any such change still needs a separate proposal and owner approval; spacing, shadows, layouts, type hierarchy, and component behavior are not part of this change.

## Other checks still open

- **Third-party provenance:** v1.5.7 pins Highlight.js 11.11.1 through the userscript `@require`; its BSD-3-Clause license and the Nord palette’s MIT license were checked. No Highlight.js source is copied into the repository or exported HTML. If either artifact is vendored later, carry its required notice; do **not** add a root `LICENSE` that conflicts with the project’s CC0 setting.
- **Print code size:** selected 0.92 after a real generated PDF was visually reviewed. The Code slider still affects print; see `type-system.md` §5.
- **Mobile/print code wrapping:** verified by the light/dark 375px screenshots and the two-page generated PDF; no horizontal overflow or clipping.
- **Preserved type/layout constraints:** 16px body, 24/22/20/18px heading ladder, bold 16px question, persisted sliders, and existing Slate/Indigo component layout.
- The header label is **Chat URL**; preserve the complete current URL including its query and `#fragment`. Do not include an expiry date, duration, or generic expiry warning.
