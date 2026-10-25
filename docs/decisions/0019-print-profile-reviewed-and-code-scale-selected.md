# 0019 — Select the 0.92 print-code coefficient after PDF review

**Status:** Accepted for v1.5.7 (2026-10-14), after completing the PDF review required by ADR 0018.

## Context

ADR 0018 approved a 0.78 print factor for ordinary text and left a code-specific factor near 0.92 as a candidate until a real PDF had been generated and visually reviewed. At the 12px screen-code default, 0.78 would produce 9.36px (about 7pt); 0.92 produces 11.04px (about 8.28pt). The shared Code slider must continue to influence print.

The approved print plan also called for explicit `@page` margins. The generated stylesheet had not declared any, so the first PDF preview placed content too close to the page edges.

## Evidence

On 2026-10-14, `tests/test_nord_theme.py` exported a fixture through the real HTML generator and Chromium rendered it to a two-page, text-based PDF. The PDF was retained temporarily and rasterized at 1.5× for visual review.

- Computed print body: **12.48px**; code: **11.04px**; code surface: Nord5 `#E5E9F0`.
- Long code wrapped within the content area. Code tokens, headings, and question/table content remained readable; no clipping or blank page was observed.
- The 0.92 coefficient looked legible at printed-page scale and was visibly preferable to the 0.78 code result implied by the ordinary-text factor.
- Light and dark desktop exports, plus light and dark 375px mobile exports, were checked; `scrollWidth` equaled `clientWidth` at 375px.
- A uniform **0.5in `@page` margin** produced comfortable whitespace on the rendered pages.

The offline test also checked that the Code slider and master-size variables remain in the print calculation, print uses the light palette despite a saved dark theme, and theme/TOC controls are hidden.

## Decision

1. **Select 0.92 as the v1.5.7 code print coefficient.** It is a relative coefficient, not a frozen pixel size; the shared Code and Base controls continue to affect it.
2. Declare `@page { margin: 0.5in; }` in the print stylesheet. Browser print-dialog settings may override CSS page margins.
3. Keep the existing 0.78 factor for ordinary text. Print is always light and uses the light Nord5 code profile, regardless of the saved HTML theme.
4. This decision does not add separate reading/printing PDF modes or a printed contents page; those remain planned follow-up workflow changes.

## Consequences and limits

- `test_nord_theme.py` checks the 0.5in page rule, print type sizes, light print tokens, PDF generation, theme persistence, and mobile overflow. The two-page fixture PDF was visually reviewed for this decision.
- The fixture's table fits on one page, so repeated table headers across a page boundary are not validated by this PDF. Add a table-spanning fixture before changing pagination rules.
- This is Chromium evidence, not cross-browser/printer certification. Re-review a PDF if print typography, code token colors, or page layout changes; physical printer output may differ.
