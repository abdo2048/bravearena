# Type system — screen scale, master slider, and a separate print scale

Status: **decisions taken, implementation not started.**

Owner decisions (2026-10-14):
- **Option A** — adopt the new scale as the real defaults, not plumbing-only.
- **Inline code = 0.8rem** (not 0.78rem).
- **Remove `clamp()`** wherever it blocks the master slider.
- **Add a Code slider.**
- **Print gets its own type math** — reading from paper is not reading on screen.
  Screen scale stays as designed; a print-only override is injected for
  `@media print`.

Evidence: `tools/measure_type.py` against a real v1.5.6 export at 1400px.

## 1. Measured baseline (v1.5.6 defaults, 1400px)

| Element | Computed | vs body | Unit today | Font |
|---|---|---|---|---|
| body / paragraph | **18px** | 1.000 | `rem` + `clamp` | Inter |
| h1 (doc title) | 43.2px | 2.400 | `rem` + `clamp` | Inter |
| h2 | 22px | 1.222 | `rem` flat | Inter |
| h3 | 18px | 1.000 | `rem` flat | Inter |
| h4 | 18px | 1.000 | **no rule** | Inter |
| question | 24.8px | 1.378 | `rem` + `clamp` | Inter |
| inline code | 15.3px | 0.850 | **`em`** | JetBrains Mono |
| code block | 14.4px | 0.800 | `rem` | JetBrains Mono |
| table / TOC link / meta | 14.4px | 0.800 | `rem` | Inter |

## 2. Defects this fixes

1. **No working master slider.** `buildFontOverridesCSS()` writes **px** for
   answers and questions but **rem** for headings. Once the user touches the
   Questions or Answers slider, those sizes are pinned in px and stop following
   the Base slider. Everything must be `rem`.
2. **Inline code vs code block is inverted and unrelated.** Inline is `em`
   (parent-relative), code block is `rem` (root-relative). Result: inline code
   is *larger* than the code block. And because JetBrains Mono has a much
   bigger x-height than Inter, inline code at 15.3px reads *larger* than the
   18px body beside it — which matches exactly what the owner reported.
3. **h4 has no rule** — inherits body size, so h3 and h4 are the same size.
4. **Not a scale.** h3 == body, h2 only 1.22× body.
5. **`clamp()`** on base/h1/question means those values are partly viewport-
   derived. The owner has approved removing it so the master slider is
   authoritative.

## 3. Screen scale (approved)

All values `rem` at root 16px. Body stays **18px** — the large-type character
is deliberate and must be kept.

| Category | Today | New | Rem |
|---|---|---|---|
| body | 18px | **18px** | 1.125rem |
| h1 | 43.2px | **38.4px** | 2.4rem |
| h2 | 22px | **24px** | 1.5rem |
| h3 | 18px | **20px** | 1.25rem |
| h4 | 18px | **17px** | 1.0625rem |
| question | 24.8px | **22.4px** | 1.4rem |
| code block | 14.4px | **13.6px** | 0.85rem |
| inline code | 15.3px | **12.8px** | 0.8rem |
| tables / TOC / meta | 14.4px | **14.4px** | 0.9rem |

Ratios to body: h1 2.13, h2 1.33, h3 1.11, h4 0.94, question 1.24, code block
0.76, inline 0.71. Inline code now sits **below** body and **below** code block,
which is the correct relationship.

**This changes default output** (h1 43.2→38.4, h2 22→24, h3 18→20, question
24.8→22.4). The owner chose this deliberately (Option A).

### 3.1 One correction I want to make to my own proposal

§3 as written **shrink the two most prominent elements** — h1 43.2→38.4px and
question 24.8→22.4px. That works against a standing constraint: *the owner
likes large fonts and wants to keep that character.* The defects that actually
needed fixing were h3 == body, missing h4, and the code sizes. Shrinking h1 and
the question is not a fix, it is a change of character, and I should not have
folded it into the same round.

There is also a knock-on: if h2 rises to 24px while the question falls to
22.4px, **the question becomes smaller than h2** — but the question is the
structural spine of the export (Q1, Q2, …) and is currently louder than h2. The
scale in §3 would quietly invert that.

**Recommended scale instead** — fixes the defects, keeps the character:

| Category | v1.5.6 | §3 as drafted | **Recommended** | Rem |
|---|---|---|---|---|
| body | 18px | 18px | **18px** | 1.125rem |
| h1 | 43.2px | ~~38.4px~~ | **43.2px** (unchanged) | 2.7rem |
| question | 24.8px | ~~22.4px~~ | **25.6px** (slightly up) | 1.6rem |
| h2 | 22px | 24px | **23.2px** | 1.45rem |
| h3 | 18px | 20px | **20px** | 1.25rem |
| h4 | (none) 18px | 17px | **17px** | 1.0625rem |
| code block | 14.4px | 13.6px | **13.6px** | 0.85rem |
| inline code | 15.3px | 12.8px | **12.8px** | 0.8rem |

Ratios to body: h1 2.40, question 1.42, h2 1.29, h3 1.11, h4 0.94, code block
0.76, inline 0.71 — a clean ladder, question still clearly above h2, and
nothing the owner cares about got smaller.

**This needs the owner's ruling** — it differs from the Option A scale he
approved. If he prefers the drafted §3 numbers, they stand.

## 4. Slider model

```
Master size      [========|=====]  18px     ← sets html font-size, absolute
  Questions      [=====|========]  1.00×
  Answers        [=====|========]  1.00×
  Headings       [=====|========]  1.00×
  Code           [=====|========]  1.00×    ← NEW
  [Reset to defaults]
```

- Master sets `html { font-size: Npx }` — because content is `rem`, everything
  scales for free.
- Every category multiplier emits **`rem`**, never `px`, so it composes with
  master instead of fighting it.
- Master never touches multipliers; multipliers never touch master.
- Code slider moves **both** inline code and code block together (one category).

Implementation rule: `buildFontOverridesCSS()` must stop emitting `px`
entirely, and `baseline = baseSet ? userFs.base : 16` disappears — it cannot
work once sizes are `rem`.

## 5. Print scale (NEW — owner's suggestion, research-backed)

The owner's instinct is correct and it is standard practice: **type is set
smaller and tighter on paper than on screen.** Sources agree:

- Butterick, *Practical Typography*: "Smaller on paper; bigger on screen."
  Print body **10–12pt**; web body **15–25px**. Also: "As you reduce point
  size, also reduce line spacing and line length." [3]
- Print body **9–11pt** (books), measure **45–75 characters** (~66 ideal),
  leading **120–145%** [1]. Practical Typography's key rules: 10–12pt print,
  leading 120–145%, 45–90 chars [2].
- "Don't judge font size on a screen… review font size on a printed proof." [7]

Our current print CSS has a comment: `/* Answer — keep v1.2 spacing, do not
shrink fonts */`. That is the opposite of best practice and is now wrong.

### 5.1 Why screen type fails on paper

- Screen body 18px ≈ **13.5pt** — above the 10–12pt print range.
- Screen leading is **1.7** (170%) — print wants **120–145%**. At 170% on paper
  the text drifts apart and wastes pages.
- Screen measure is controlled by a wide container; print measure is set by the
  paper, and A4 with default margins gives roughly 90+ characters at our size —
  longer than the 45–75 ideal.

So printing the screen scale wastes paper *and* reads worse. The owner's
"inject an override for printing only" is exactly right.

### 5.2 Proposed print scale (`@media print` only)

| Category | Screen | Print | Print pt |
|---|---|---|---|
| body | 18px | **12.5px** | ≈9.4pt |
| h1 | 38.4px | **28px** | ≈21pt |
| h2 | 24px | **19px** | ≈14.3pt |
| h3 | 20px | **15.5px** | ≈11.6pt |
| h4 | 17px | **13px** | ≈9.8pt |
| question | 22.4px | **15px** | ≈11.3pt |
| code block | 13.6px | **10.5px** | ≈7.9pt |
| inline code | 12.8px | **10px** | ≈7.5pt |
| leading (body) | 1.7 | **1.38** | 138% |
| measure | container | **`max-width: 68ch`** | ≈66 char ideal |

Notes:
- Body at ~9.4pt is at the low end of the book range but this is a *technical
  document with headings and code*, not a novel — and the owner likes large
  type, so I have biased upward within the print range rather than going to
  10pt. If a proof looks too small, raise body to 13.5px (≈10.1pt).
- Leading 1.38 sits mid-range of 120–145%. Wider measure would want more.
- `max-width: 68ch` on `.answer` in print keeps measure near the 66-char ideal
  regardless of paper size — this is the single biggest readability win on paper.
- Code goes smaller than body in print because mono runs wide and paper is
  narrow. `white-space: pre-wrap` already wraps, so nothing overflows.
- **Indent or space, not both** [1] — our paragraphs use space only. Keep it.

### 5.3 What the sliders do in print

The master slider should still work, proportionally. Simplest consistent rule:
**print values derive from screen values by one print factor**, so whatever the
user sets on screen, print stays in sync but tighter.

```js
const PRINT_FACTOR = 0.694;   // 12.5 / 18
// print size = screen size (in rem) * PRINT_FACTOR, emitted inside @media print
```

Then a user who drags Master to 22px gets print body ≈ 15.3px (≈11.5pt) — still
inside the print range. That keeps one mental model instead of two independent
scales that can drift.

## 6. Decisions still needed

1. **Print body target**: 12.5px (≈9.4pt, my default) or 13.5px (≈10.1pt, more
   conservative)? I can render both to a PDF and compare.
2. Should the **Code slider** affect print too (via the same factor)? I assume
   yes for consistency.

## 7. Implementation notes

- Delete every `em` and `px` content size. `rem` only.
- `--text-scale-*` tokens carry the screen values; `@media print` re-declares
  the same tokens at print values. No second naming scheme.
- `clamp()` goes away per the owner's decision. If mobile needs a size
  adjustment later, it must come from the same tokens (e.g. a `@media
  (max-width: 640px)` token block), not from a third unit system.
- Any change here is checked in **light and dark** export, and the tests re-run.
