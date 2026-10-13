# 0007 — Uniform block spacing inside answers with the owl selector

**Status:** Accepted (2026-10-11)

## Context

Brave's own spacing between block elements in an answer, captured from
`getComputedStyle` on a live conversation:

| From to | Brave |
|---|---|
| paragraph to paragraph | 24px |
| paragraph to list | 12px |
| list to paragraph | 24px (from the paragraph's top margin) |
| heading to content | 16px (heading's bottom margin) |
| list item to list item | 8px (via padding-top on each li) |

Our export used a mixed model:

- `<p>` had `margin-bottom: 1.5rem` (24px).
- `<ul>`, `<ol>`, `<pre>`, `<table>` had no margin (zeroed by the reset).
- Result: asymmetric spacing — space above a list, none below.

## Decision

Unify with a single directional rule. Every block element gets the same
top margin from its previous sibling. This is the lobotomized owl pattern
(`* + *`):

```css
p { margin-bottom: 0; }
.answer > * + * { margin-top: 1.5rem; }
```

1.5rem (24px) matches Brave's paragraph-to-paragraph spacing.

## Consequence

- Every pair of adjacent siblings inside `.answer` gets 24px.
- Brave's 12px for paragraph-to-list is not matched exactly; we use 24px for
consistency. The difference is small.
- List item internal spacing (Brave's 8px padding-top) is not adopted. Our
lists use default line-height spacing between items.
- New block elements added to answers get the same spacing automatically.
