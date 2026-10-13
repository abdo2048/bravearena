# Type system plan — consistent scale + master slider

Status: **awaiting owner review.** Nothing here is implemented.

Evidence gathered with `tools/measure_type.py` against a real v1.5.6 export at
1400px viewport. Re-run it if you doubt any number here.

## 1. What exists today (measured, defaults, 1400px)

| Element | Computed | Ratio vs body | Unit used | Font |
|---|---|---|---|---|
| html (root) | 16px | — | px | (browser default) |
| body / paragraph | **18px** | 1.000 | `rem` (`--text-scale-base`, `clamp`) | Inter |
| h1 (doc title) | 43.2px | 2.400 | `rem` (`clamp`) | Inter |
| h2 | 22px | 1.222 | `rem` (flat) | Inter |
| h3 | 18px | 1.000 | `rem` (flat) | Inter |
| h4 | 18px | 1.000 | **no rule at all** | Inter |
| question | 24.8px | 1.378 | `rem` (`clamp`) | Inter |
| **inline code** | **15.3px** | **0.850** | **`em`** | JetBrains Mono |
| **code block** | **14.4px** | **0.800** | **`rem`** | JetBrains Mono |
| table cell/header | 14.4px | 0.800 | `rem` | Inter |
| blockquote | 18px | 1.000 | `rem` | Inter |
| TOC title | 17.6px | 0.978 | `rem` | Inter |
| TOC link | 14.4px | 0.800 | `rem` | Inter |
| sources list | — | — | — | **NOT FOUND in fixture** |

## 2. Four defects in that table

### 2.1 Units are mixed: `rem` vs `em` vs `px` — this is why there is no master slider

- Headings and body use **`rem`** → they follow the Base slider, which sets
  `html { font-size }`.
- Inline code uses **`em`** → it follows its *parent*, not the root.
- The font-override builder emits **`px`** for answers and questions
  (`baseline * userFs.answerScale`), but **`rem`** for headings.

Consequence, and this is the real bug: **once the user touches the Questions or
Answers slider, those sizes are pinned in `px` and stop following the Base
slider.** Move Base from 16→22 and headings scale, but question text does not.
The sliders therefore cannot work as a system, which is exactly the master-
slider behaviour you asked for.

### 2.2 Inline code vs code block is inverted, and they are unrelated

You asked whether inline code size is independent of code block. **Yes —
completely independent:**

```css
pre                { font-size: 0.9rem; }   /* rem → root-relative: 14.4px */
:not(pre) > code   { font-size: 0.85em;  }   /* em  → parent-relative: 15.3px */
```

So code block is `rem`-based and inline code is `em`-based. Neither knows about
the other. That is why they drifted apart:

- inline code **15.3px** is *larger* than code block **14.4px**
- both are mono, so the larger one looks even larger next to Inter body copy

Your report that inline code "appears larger than the normal text beside it" is
**correct in appearance even though 15.3px < 18px**. Two reasons:
JetBrains Mono has a much larger x-height and wider advance than Inter, so at
the same px it reads bigger; and the grey pill (`#e2e8f0`) plus padding draws
the eye. Measured pill background is `rgb(226,232,240)` with `0.15em 0.3em`
padding — that visual mass matters.

**Proposed fix:** inline code goes *down* and code block goes down one step, and
both become `rem`-based so they scale together.

| | today | proposed | note |
|---|---|---|---|
| inline code | 0.85em ≈ 15.3px | **0.78rem ≈ 12.5px** | noticeably smaller, still legible |
| code block | 0.9rem = 14.4px | **0.85rem ≈ 13.6px** | "one degree smaller", as you suggested |

If 12.5px feels too small in review, the alternative is `0.8rem` (12.8px) — the
point is inline code must sit **below** body and **at or below** code block.

### 2.3 h4 has no rule at all

`h4` inherits body size (18px) and only differs by weight. Measured: h3 18px,
h4 18px — **no scale separation between h3 and h4**. Needs its own token.

### 2.4 The scale is not a scale

Measured ratios to body: h1 2.40, h2 1.22, h3 1.00, h4 1.00. h3 == body size
and h2 is only 1.22×. There is no consistent progression. Also note `clamp()`
is used for base/h1/question but *not* for h2/h3 — so h2/h3 do not respond to
viewport the way the rest does. Inconsistent by accident.

## 3. Proposed system

### 3.1 Principle: one root, one unit, one multiplier per category

- **Everything is `rem`.** Delete every `em` and every `px` size from content
  styles. `rem` alone lets one root value move the whole document.
- **Master slider** sets `html { font-size: Npx }`. Because everything is `rem`,
  this scales all content proportionally *for free*.
- **Per-category sliders** set multipliers on that category's token, in `rem`,
  so they compose with the master instead of fighting it.

```
--text-scale-base     : 1.125rem          (18px at root 16)
--text-scale-h1       : 2.4rem
--text-scale-h2       : 1.5rem
--text-scale-h3       : 1.25rem
--text-scale-h4       : 1.0625rem         (NEW)
--text-scale-question : 1.4rem
--text-scale-code     : 0.85rem           (NEW — code block)
--text-scale-code-in  : 0.78rem           (NEW — inline code)
--text-scale-small    : 0.9rem            (NEW — tables, TOC links, meta)
```

Then sliders only ever multiply:

```js
// master:  html { font-size: ${master}px !important; }
// answers: --text-scale-base: ${1.125 * answerScale}rem
// headings:--text-scale-h1: ${2.4 * headingScale}rem   (etc.)
// code:    --text-scale-code: ${0.85 * codeScale}rem   (etc.)
```

Because the result is `rem`, moving the master rescales the *result* too. The
current code's mistake is writing `px` — that breaks the chain.

### 3.2 Proposed default scale (ratio ≈ 1.25, deliberately conservative)

You said you like large fonts and want to keep that character. So this is **not**
a shrink-to-conventional-web-type plan. Body stays 18px.

| Category | Today | Proposed | Rationale |
|---|---|---|---|
| body | 18px | **18px** (unchanged) | keep the character |
| h1 | 43.2px | **38.4px** (2.4rem) | slightly tighter; 2.4× body is still large |
| h2 | 22px | **24px** (1.5rem) | h2 was too close to body |
| h3 | 18px | **20px** (1.25rem) | h3 == body today; must separate |
| h4 | 18px | **17px** (1.0625rem) | NEW — distinct step below h3 |
| question | 24.8px | **22.4px** (1.4rem) | still clearly the loudest voice after h1 |
| code block | 14.4px | **13.6px** | one degree smaller, as you asked |
| inline code | 15.3px | **12.5px** | must sit below body and at/below code block |
| tables/TOC/meta | 14.4px | **14.4px** (0.9rem) | fine as is |

Resulting ratios to body: h1 2.13, h2 1.33, h3 1.11, h4 0.94, question 1.24,
code block 0.76, inline 0.69.

**This changes default output** — h2 22→24, h3 18→20, h1 43.2→38.4. That is a
visible change. Two options, your call:

- **(A)** Adopt the scale as the new default. Cleaner, but default output shifts.
- **(B)** Keep today's defaults exactly, and only fix the *mechanism* (rem
  everywhere, master slider works). Then the new scale becomes an opt-in preset
  later. Zero visual change on export.

Given your "no drastic design changes without agreement" rule, **(B) is the
safer first step** and I recommend it: fix the plumbing, ship no visual change,
then apply the scale as a separate reviewed step.

### 3.3 Slider layout in the dialog

```
Master size        [========|=====]  18px      ← owns html font-size
  Questions        [=====|========]  1.00×
  Answers          [=====|========]  1.00×
  Headings         [=====|========]  1.00×
  Code             [=====|========]  1.00×     ← NEW
  [Reset to defaults]
```

Rules:
- Master is absolute (`px`), the rest are multipliers (unitless `×`).
- Master must be visibly the parent: indent the four under it.
- Changing master must **not** touch the multipliers, and vice versa.
- All values persist, as they do today.

### 3.4 What I need from you

1. **Option A or B** in §3.2 — new defaults now, or plumbing first with no visual
   change. (I recommend B.)
2. **Inline code target**: 12.5px (0.78rem) or a little larger at 12.8px
   (0.8rem)? I'd like your eye on a sample — I can render both side by side.
3. Should the **question** keep its `clamp()` (responsive) or become a flat size
   like the headings? Mixed behaviour is what caused part of this drift.
4. Do you want a **Code slider**, or should code simply track the Answers
   multiplier? Adding a slider adds control; not adding it keeps the dialog
   smaller.

## 4. Notes for whoever implements this

- `buildFontOverridesCSS()` must stop emitting `px` entirely. Every rule it
  emits should be `rem`.
- `baseline = baseSet ? userFs.base : 16` is wrong: the root default is 16px but
  content defaults are `clamp()`-based, so the arithmetic does not match what
  the user sees. With everything in `rem` this whole `baseline` idea disappears.
- `--text-scale-base: clamp(1rem, 1vw + 0.8rem, 1.125rem)` uses `vw`. If master
  slider sets `html` font-size, a `clamp()` containing `rem` and `vw` will
  partially fight it. Decide: `clamp()` for responsiveness, or flat `rem` for
  predictability. Do not keep both.
- Inline code must move from `em` to `rem`. It will then scale with the root
  rather than with its parent's size. That is intentional — it makes the master
  slider authoritative.
- Any change here must be checked in **light and dark** export, and the four
  tests re-run (`tests/README.md`).
