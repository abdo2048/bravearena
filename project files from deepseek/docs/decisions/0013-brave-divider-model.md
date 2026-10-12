# 0013 — Brave draws a line before every answer heading via CSS; the `<hr>` is the exception case

**Status:** Accepted (2026-10-12) — supersedes 0012.

## Context

ADR 0012 concluded that the lines missing before some h2s were "upstream
variance": Brave's model simply didn't emit `---` for those headings.
That conclusion is **wrong**, and ADR 0012 must not stand. A parallel
analysis (`uploads from user/ai analyze for line or border/`) — headless
Chromium DOM dump (`rendered.html`), the raw `get_current_state` stream
(`state.json`, 241 events / 5 turns), and the page's actual stylesheet
(`app.css`) — established the real mechanism.

## What Brave actually does

The line before a heading is drawn by **CSS, not by `<hr>`**:

```css
.llm-output .heading{
  border-top:1px solid var(--color-divider-subtle);   /* #e4e4e5 */
  margin-top:var(--heading-separator-gap);            /* 2rem = 40px */
  padding-top:var(--heading-separator-gap);           /* 40px */
}
.llm-output.first .heading:first-child,
.llm-output .heading+.heading{ border-top:none; padding-top:0; }
.llm-output hr+.heading{ border-top:none !important; padding-top:0 !important; }
.llm-output hr{ background:var(--color-divider-subtle); height:1px;
                margin:var(--spacing-4xl) 0; border:0; }
```

Read plainly:

1. **Default:** every heading in an answer ("CFRSS", "Docker Compose",
   "Optional: Auto-install (skip web UI)"…) gets a 1px `#e4e4e5` top
   border with 40px rhythm.
2. **First heading** of a message and **heading directly after another
   heading** get no border and no padding (rule 2).
3. **When the model emits `---`**, the `<hr>` becomes the line and
   Brave's CSS switches *the heading's* border off (rule 3) so you never
   get a doubled line.

The conversation in question has **9 headings and only 2 `<hr>`s** —
which is exactly why my "upstream variance" story was wrong: the 5
headings in the FreshRSS answer have no `<hr>` at all, yet the page
shows a line before each of them via `border-top`.

`hr-capture.js`'s blind spot: it probed `prevSiblings[0]` and pseudo-
element tricks, but Brave isn't using either — it's a plain
`border-top` on the heading itself, which the script never checked. The
`computed border-top` of the heading is the field I should have
captured.

## Why this matters for the exporter

Our export follows the *markdown* (`---` before a heading → draw a
line), not the *rendered page* (border before every heading except the
exceptions). The user's complaint was precisely this divergence — the
page they see and the HTML they get differ, through no fault of the
model. To reproduce Brave's look while keeping the markdown source
faithful, the heading CSS must implement the same four-rule model:

```css
/* Applies to headings inside answers only. */
.answer h1, .answer h2, .answer h3, .answer h4 {
  border-top: 1px solid var(--color-divider-subtle);
  margin-top: var(--heading-separator-gap);
  padding-top: var(--heading-separator-gap);
  margin-bottom: var(--spacing-xl);
}
.answer h1:first-child, .answer h2:first-child,
.answer h3:first-child, .answer h4:first-child,
.answer .heading + .heading {
  border-top: none; padding-top: 0; margin-top: 1.2rem;
}
.answer hr + h1, .answer hr + h2, .answer hr + h3, .answer hr + h4 {
  border-top: none !important; padding-top: 0 !important;
}
.answer hr {
  height: 1px; border: 0; background: var(--color-divider-subtle);
  margin: var(--spacing-4xl) 0;
}
```

Note the `.heading + .heading` case is what Brave guarantees will NOT
have a doubled line — the heading-after-heading case was already
excluded from the border path as an upstream guarantee. Mirroring it
cost nothing and keeps the visual rules verbatim.

## Decision

1. **Supersede 0012.** Its "no code change / upstream variance"
   conclusion fails on evidence — real mechanism is CSS, and it is
   implementable in our export.
2. **Adopt the divergence-mirror CSS** above in the userscript's HTML
   export (v1.5.6 or folded into the current build before publishing —
   the user prefers the latter given it's a visual-fidelity fix
   belonging to the same release).
3. **Update `tools/hr-capture.js`** to also record
   `computed border-top` of the heading element itself (field
   `heading.borderTop`) so this class of bug can't hide behind a
   pseudo-element check again.
4. The markdown export stays faithful to the source markdown (real
   `---` only). Fidelity principle (ADR 0010) applies to the *content*;
   the *theme* (ADR 0007 line of thinking) mirrors Brave's rendered
   look. Content fidelity and theme fidelity are both required — one
   for the text, one for the styling.

## Consequence

- Exports gain the every-heading 1px line (except first-heading,
  heading-after-heading, and hr-following cases) — matching Brave's
  page.
- The two `---`-emitting headings keep their `<hr>`-drawn line, and
  their headings' own `border-top` is suppressed (`hr + h2` rule), so
  no double line — same as Brave.
- No markdown change. No capture change.
- If Brave changes how it styles headings, this rule needs a re-check
  against their sheet — same cadence as any upstream style we mirror
  (style extractor exists for exactly this).
