# 0018 — Nord-derived code theme, approved type defaults, and targeted contrast fixes

**Status:** Accepted 2026-10-14. Scope approved by the owner: code theme + targeted fixes; preserve the existing Slate/Indigo page palette otherwise.

## Context

v1.5.6 has no code tokenizer: Markdown fenced blocks are rendered without Highlight.js token spans, so CSS alone cannot provide syntax colors. Its code surfaces also differ between inline and block code and between light and dark themes. The type defaults still disagree with the owner-approved measured scale, and the export has two small theme defects: white text on the dark table-header fill is only 2.98:1, and `.print-tip` contains a literal indigo wash rather than a theme token.

The owner approved Nord5 (`#E5E9F0`) for light code surfaces, Nord0 (`#2E3440`) for dark code surfaces, syntax highlighting derived from Nord, and only the targeted table-header and print-tip fixes. A wider Nord page recolor is not approved.

## Decision

### 1. Highlighting and offline exports

- Add a pinned `highlight.js@11.11.1` userscript `@require` from cdnjs. The script runs Highlight.js only while producing the export; the exported HTML contains escaped/tokenized code and its own CSS, not a Highlight.js runtime dependency.
- Use the prebuilt browser distribution (common language set). Highlight explicitly declared, recognized languages only; do not auto-detect. Unsupported or absent languages remain escaped, readable plain code.
- Keep language classes sanitized and map common aliases such as `yml` → `yaml`, `sh`/`shell` → `bash`, and `js` → `javascript`.
- Include the Highlight.js license notice in `docs/THIRD_PARTY_NOTICES.md`. Do not copy the Nord Highlight.js stylesheet or the separately published `nord-highlightjs` package; the token mapping below is written for this exporter.

### 2. Code surfaces and syntax colors

| Mode | Inline + block surface | Base foreground |
|---|---:|---:|
| Light | Nord5 `#E5E9F0` | Nord0 `#2E3440` |
| Dark | Nord0 `#2E3440` | Nord4 `#D8DEE9` |

Use a Nord-derived semantic Highlight.js mapping. Adjust low-contrast candidates while keeping their Nord hue families. WCAG contrast is measured for 12px normal code text against the selected surface; every syntax foreground must be at least 4.5:1, aiming near 5:1 where feasible. Diff additions/deletions use the same accessible green/red token colors and add no tinted background.

| Token role | Light foreground | Light ratio on Nord5 | Dark foreground | Dark ratio on Nord0 |
|---|---:|---:|---:|---:|
| Base | `#2E3440` | 10.26:1 | `#D8DEE9` | 9.25:1 |
| Comment | `#586275` | 5.04:1 | `#9AA6B2` | 5.04:1 |
| Keyword | `#3B5E85` | 5.52:1 | `#8EA6C5` | 5.00:1 |
| Attribute / variable | `#466582` | 5.01:1 | `#81A1C1` | 4.64:1 |
| Function | `#0C6E7B` | 4.88:1 | `#88C0D0` | 6.24:1 |
| Type / built-in | `#1C7473` | 4.54:1 | `#8FBCBB` | 5.99:1 |
| String / addition | `#51693C` | 5.02:1 | `#A3BE8C` | 6.13:1 |
| Number / symbol | `#7E5A79` | 4.76:1 | `#BC9AB5` | 5.01:1 |
| Tag / deletion | `#9D4E58` | 4.71:1 | `#D3939A` | 5.00:1 |
| Operator / meta | `#8D563F` | 4.88:1 | `#D59580` | 5.02:1 |
| Constant / bullet | `#7A6012` | 4.91:1 | `#EBCB8B` | 8.00:1 |

Inline code uses only the base foreground. Fenced code gets syntax token colors. Preserve the current wrapping rules so long code does not create page-wide horizontal scrolling.

### 3. Targeted page-color fixes; no general recolor

- Keep the current table-header background (`var(--primary)`) in both modes and preserve the light foreground (`white`). In dark mode only, use `#0F172A` as the table-header foreground; this is 5.99:1 against `#818CF8` versus the current 2.98:1. Do not change the table layout or the saturated Indigo fill in this scoped fix.
- Replace `.print-tip`'s literal fill with `--bg-primary-soft`: light `rgba(79,70,229,0.08)` and dark `rgba(129,140,248,0.12)`. Keep the current border, text, and surrounding page palette.
- Do not alter the h1 gradient, canvas/surface colors, sidebar, typography palette, shadows, or any other Slate/Indigo page colors in this scope.

### 4. Type defaults and controls

Use root/master 16px, body 16px, h1/h2/h3/h4 24/22/20/18px, question 16px bold, and inline/block code 12px JetBrains Mono. All content roles use `rem`-based tokens. The existing Base, Questions, Answers, and Headings controls continue to work and persist; add one Code multiplier controlling inline and block code together. Its default is 1.00× and its setting persists across exports.

### 5. Print profile

- Print is always light regardless of OS preference or the saved theme. Use the light Nord-derived syntax colors and Nord5 code surface.
- Apply a 0.78 factor to ordinary text, which gives a 12.48px (about 9.36pt) default body at the 16px master setting; the master and role controls still apply.
- Use a code-specific factor of 0.92 as an **implementation candidate** (12px screen code → 11.04px / 8.28pt). It is not considered locked until a real PDF has been generated and visually checked. The Code slider remains effective in print; do not add a print slider.
- Repeat table headers, avoid row splits where possible, and hide TOC/theme controls in print.

### 6. Reader theme control

Add the previously approved floating three-state theme toggle: Auto (OS preference), Light, and Dark. Persist the selected mode in `localStorage`. The default Auto mode preserves existing behavior. Hide the control in print and force the print palette to light.

## Consequences

- Exports are self-contained for syntax coloring and remain readable offline; unknown languages degrade to plain code.
- Code syntax has a checked contrast floor on Nord5 and Nord0. The user’s page palette remains Slate/Indigo except for the explicitly approved dark table-header foreground and theme-aware callout fill.
- The new Code slider and type defaults are compatible with the existing saved-settings mechanism.
- The code print coefficient remains subject to actual-PDF verification; do not claim that check is complete until it is performed.
- The proposed page-wide Nord palette, separate PDF modes, printed contents page, and unrelated export-dialog cleanups are outside this ADR’s implementation scope.

## Third-party sources

- Highlight.js 11.11.1, BSD-3-Clause: <https://github.com/highlightjs/highlight.js/blob/11.11.1/LICENSE>
- Nord palette, MIT: <https://github.com/nordtheme/nord/blob/develop/license>
- Nord color reference: <https://www.nordtheme.com/docs/colors-and-palettes>
