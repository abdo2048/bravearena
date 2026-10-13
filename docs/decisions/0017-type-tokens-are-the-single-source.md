# 0017 — Type tokens are the single source of heading sizes (plumbing only)

**Status:** Accepted (2026-10-13). **Deliberately changes no rendered size.**

## Context

The export dialog has four font controls. Two were dead.

ADR 0013 hardcoded `h2 { font-size: 1.375rem }` and `h3 { font-size: 1.125rem }` while
replacing the divider model. That orphaned `--text-scale-h2` — which then had **zero
consumers** — and left `--text-scale-h3` consumed only by `.question pre.question-text`.
So the "Heading size" slider resized the *question*, and did nothing at all to h2.

Measured on a real export with the Heading slider at 1.6×:

| element | default | ×1.6 | moved? |
|---|---|---|---|
| h1 | 43.2px | 56.32px | yes |
| h2 | 22px | 22px | **no** |
| h3 | 18px | 18px | **no** |
| question | 24.8px | 34.56px | **yes — wrong target** |

That last row is also the answer to "the question font feels a bit large": the quoted
question rendered at **24.8px/700** while `h2` was **22px/600**. A quotation outranked the
heading of the answer to it.

## Decision

Plumbing only, in this ADR:

1. `--text-scale-h2: 1.375rem` and `--text-scale-h3: 1.125rem` — the same values ADR 0013
   hardcoded, so nothing moves.
2. `h2` / `h3` read those tokens.
3. The question gets its own token, `--text-scale-question`, holding the value it already
   had.
4. The Heading slider emits `rem` multipliers of the design sizes (h1 2.7, h2 1.375,
   h3 1.125) rather than absolute `px`. `rem` because the Base slider owns the root
   font-size; `px !important` was how the two drifted apart.

Verified after the change: defaults identical to before (h2 22px, h3 18px, question 24.8px),
and the slider now moves h1/h2/h3 while leaving the question alone.

## Consequences

- All four dialog controls do what they say.
- The actual typography redesign — modular scale, the question dropping below body size,
  `max-width: 70ch` on `.answer` — is **not** in this ADR. It is scoped separately and needs
  the owner's sign-off, because it is a visible design change. Draft lives in
  `docs/NOTES.md` § Typography.
- h4 has no token yet; it inherits. Intentional until the redesign decides whether h4 should
  be distinguished from body text at all.
