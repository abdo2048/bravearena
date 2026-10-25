# Type system — measured screen defaults, sliders, and print scale

Status (2026-10-22): **Type-size controls and the core print scale originated in the unpublished v1.5.7 build; the v1.5.8 draft refined semibold 600 questions, the selectable PDF workflow, and the owner-updated shared code default of `0.78rem`. Final local v1.5.9 carries these approved settings. The project owner reports the final script works and all tests passed; exact test matrix is not recorded (see `docs/TEST-STATUS.md`). v1.5.9 is prepared for manual review and is not yet public.**

## What “don’t invent the default scale” means

Use Brave’s measured sizes for the roles that Brave actually has, instead of picking arbitrary starting values. That gives us a grounded default, and a simpler slider model: set the export’s body/master size to **16px**, express the other roles in `rem`, then let the master slider scale them all and the role sliders adjust their own groups. Save those settings for subsequent exports.

Brave’s answer content does not supply a complete document-heading ladder. **h1 and h4 are our document choices**, not measurements: the owner chose an even 2px ladder between h1–h4. Matching Brave therefore anchors the defaults; it does not mean every value is copied from a Brave element.

## Brave measurements and the correction from 2026-10-14

Measured live at a 1400px viewport (`tools/measure_brave_type.py`; `runtime.getPropertyValue`): Brave’s browser root is 20px, while answer paragraphs render at 16px. For our export, the meaningful parity target is the **16px answer body**, not Brave’s 20px app root.

| Brave answer role | Measured size | Details |
|---|---:|---|
| body / paragraph | 16px | 24px line-height, weight 400 |
| h2 | 22px | 28px line-height, weight 600 |
| h3 | 20px | 26px line-height, weight 600 |
| question bubble text | 16px | the bubble treatment distinguishes it |
| inline code | 14px | DM Mono; visible code surface is `#f2f2f3` |
| code block code | 14px | same computed size as inline code |
| table header/cell | 14.4px | header weight 600 |

**Correction to the earlier measurement note:** the `pre` itself is transparent, but that did **not** mean the visible code block was transparent. The nested `.llm-output code` receives `--color-neutral-10` → `#f2f2f3`; the visible code block surface is therefore light grey, matching inline code. The uploaded `github`/`github-dark` Highlight.js stylesheets and the live page confirm the syntax palette separately. See `print-and-pdf.md` for the theme decision and contrast results.

The owner’s earlier JetBrains Mono comparison selected **12px**. The current v1.5.8 draft supersedes that earlier size: the user explicitly set a shared **`0.78rem`** default for inline and block code, which computes to **12.48px** at the 16px master size. Keep the practical, font-specific sizing approach rather than copying Brave’s 14px number while using a different mono font.

## Approved screen defaults

Root/master default is **16px**. Sizes below are the defaults at that master setting; all values are `rem` so they scale together.

| role | default | `rem` | decision / source |
|---|---:|---:|---|
| body / answer | **16px** | `1rem` | Brave parity |
| h1 | **24px** | `1.5rem` | owner-approved document ladder |
| h2 | **22px** | `1.375rem` | measured from Brave |
| h3 | **20px** | `1.25rem` | measured from Brave |
| h4 | **18px** | `1.125rem` | owner-approved document ladder |
| question | **16px, semibold (600)** | `1rem` | Owner-approved size and weight; 700 made long questions harder to read |
| inline code | **12.48px** | `0.78rem` | current owner-approved default; supersedes the earlier 12px trial |
| code block | **12.48px** | `0.78rem` | same as inline code; one Code slider controls both |
| table | **14.4px** | `0.9rem` | measured from Brave |
| TOC link | **14px** | `0.875rem` | retained plan default |

The h1–h4 values form a consistent 24 / 22 / 20 / 18px ladder. The question is not enlarged: its existing shape, label, border/background, and semibold 600 weight are enough to make it identifiable without the heaviness of 700.

The **Code slider controls inline and block code together**. Brave uses the same code size for both; one control also fixes our current inline/block mismatch and does not leave inline code without a setting. The current shared default is `0.78rem` (12.48px at the 16px master size); both sizes follow the master and Code controls, and settings persist for future exports.

## Slider model

- **Master** sets the root size (default 16px). All content sizes use `rem`, never a mix of fixed `px`, `em`, and `rem` that can detach a role from the master.
- Role controls are multipliers with 1.00× defaults: **Questions**, **Answers**, **Headings**, and **Code**. Code covers both inline and block code. The existing type dialog and role grouping stay otherwise unchanged.
- Save master and role-slider choices for the user’s next export.
- Remove the `clamp()`/pixel overrides that prevent the master from controlling all roles.

### Measured defects in v1.5.6 (historical baseline)

| role | current computed size at 1400px | issue |
|---|---:|---|
| body | 18px | does not match the chosen 16px default |
| h1 | 43.2px | no agreed document ladder |
| h2 | 22px | already matches Brave |
| h3 | 18px | too close to body; should be 20px |
| h4 | 18px | no explicit rule |
| question | 24.8px | owner chooses 16px semibold (600) with current visual treatment |
| inline code | 15.3px | `em`-based and visually too large |
| code block | 14.4px | differs from inline code; currently no shared control |
| table / TOC | 14.4px | table matches Brave; TOC remains 14px |

In v1.5.6, `buildFontOverridesCSS()` emitted `px` for some answer/question sizes but `rem` for headings. v1.5.7 rebases the overrides on the root and multipliers; the obsolete `keep v1.2 spacing, do not shrink fonts` comment was removed. The actual `letter-spacing:-.33px` rule was retained.

## Print scale

The owner approved a **12.5px (about 9.4pt) print body default**, adjustable through the master slider, and confirmed the Code slider must affect print. Keep the same hierarchy in print; the print version must not silently ignore the user’s saved sizes.

Use **`PRINT_FACTOR = 0.78`** for body and ordinary text roles. At the default master size of 16px, body is `16 × .78 = 12.48px`, approximately 9.36pt.

| role | screen default | print default | approximate print pt |
|---|---:|---:|---:|
| body | 16px | 12.48px | 9.36pt |
| h1 | 24px | 18.72px | 14.04pt |
| h2 | 22px | 17.16px | 12.87pt |
| h3 | 20px | 15.60px | 11.70pt |
| h4 | 18px | 14.04px | 10.53pt |
| question | 16px semibold (600) | 12.48px semibold (600) | 9.36pt |
| table | 14.4px | 11.23px | 8.42pt |
| inline + block code | 12.48px | **11.48px** (0.92 screen coefficient) | **8.61pt** |

**Print code decision (v1.5.7):** a two-page PDF produced from the real export pipeline was rendered and visually reviewed at 1.5×. With a 0.5in page margin, body text measured 12.48px and code 11.04px; code remained legible, headings and long code wrapped without clipping, and the light Nord5 surface was preserved. The **0.92 coefficient is selected** for v1.5.7. It remains tied to the shared Code slider and master size; it is not a frozen pixel value, and there is no separate print slider. This is a Chromium fixture-PDF review, not a guarantee across every printer or PDF viewer.

**Current v1.5.8 draft default:** the user explicitly changed both inline and block code to `0.78rem` (12.48px at the 16px base). The selected 0.92 print coefficient is retained, so default print code is 12.48 × 0.92 = **11.4816px** (about 8.61pt), with both Code and Master sliders still applying. The updated theme and PDF regressions measure 12.48px on screen and 11.48px in the print-friendly profile.

Print is CSS-driven (`@media print`); Chromium’s DevTools `page.pdf()` scale is not exposed to a userscript. The master slider remains the print-body adjuster; do not add another control now. The generated print stylesheet requests `@page { margin: 0.5in; }`; the broader two-PDF-mode workflow remains documented in `print-and-pdf.md` and is not part of v1.5.7.

## Implementation / regression results — v1.5.7

1. **Implemented:** body and role sizes use the root/rem token system; obsolete fixed-size overrides and the inline-code `em` mismatch are removed.
2. **Implemented and measured:** 16 / 24 / 22 / 20 / 18 / bold 16 / 12 / 12px defaults; Code controls inline and block code together.
3. **Verified:** each of the five settings is read on a subsequent export; `test_font_sliders.py` checks the dialog controls independently.
4. **Verified:** `test_nord_theme.py` checks light and dark desktop output plus both themes at 375px; no horizontal overflow. The visual review screenshots also confirmed the existing page layout is retained.
5. **Verified for the v1.5.7 print implementation:** Code slider and master affect print; body is 12.48px and code 11.04px at defaults. A real Chromium PDF was visually reviewed; the 0.92 coefficient was selected. See §5.
6. **Regression checks:** `test_font_sliders.py` and `test_nord_theme.py` pass on v1.5.7. Broader browser/printer interoperability remains a manual release check.

## Current v1.5.8 draft update — 2026-10-15

The user superseded the earlier 12px code trial with a shared `0.78rem` default. Current computed values are 12.48px inline and block code at a 16px Master setting; the Reading profile retains 12.48px and Print-friendly applies the selected 0.92 coefficient for 11.4816px (reported as 11.48px by browser CSS). The Code slider still scales both code forms together and affects print. `test_font_sliders.py`, `test_nord_theme.py`, and `test_pdf_workflow.py` all pass against the current draft.
