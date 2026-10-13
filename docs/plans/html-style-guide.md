# HTML export style/design guidelines system — outline

Status: **outline only.** This is the plan for a document, not the document.

## Why

Two audiences:
1. **Humans** — so the export's look is a deliberate system, not accumulated
   one-off CSS.
2. **Any AI working on the project** — so a change to a heading or a table is
   made against stated rules, and the next agent does not have to reverse-
   engineer intent from a 2,200-line userscript.

This is the same argument as `INVARIANTS.md`, but for *appearance* instead of
behaviour.

## Proposed document: `docs/STYLE.md`

Sections, in order:

1. **Design principles** — e.g. "reading document first, UI second", "large type
   is intentional", "light and dark are equal citizens", "never invent a
   hierarchy the source does not have" (the h3 lesson).
2. **Type** — the scale table, units rule (`rem` only), what each slider may
   change. Points at `docs/plans/type-system.md` for the current proposal.
3. **Colour** — the token list (`--text-primary`, `--text-secondary`, …), what
   each is *for*, and — important — what `--text-secondary` must **not** be used
   for (content headings). Records the h3 fix.
4. **Spacing & layout** — content max-width, section rhythm, the `.answer`
   padding rules.
5. **Component rules** — for each: question block, answer, headings, tables,
   code (inline vs block), blockquote, citations, TOC, dividers. Each entry
   states *what it looks like* and *why*.
6. **Print** — the rules that differ, and which screen rules must not leak.
7. **Theming** — light/dark parity rule and the toggle (if approved).
8. **Change process** — how to propose a style change (screenshot + measured
   numbers + light **and** dark), and where the decision is recorded.

## Rules worth encoding immediately

- Every visual change is verified in **light and dark** export.
- Headings never carry their own `color` unless there is a stated reason;
  they inherit `--text-primary`.
- `--text-secondary` is for metadata, labels and secondary UI only.
- No size in the export is declared in `em` or `px` — `rem` only, so the master
  slider stays authoritative.
- Table `tr` may break inside a page but never `table`.
- Anything that changes default output gets a screenshot before and after.

## What I need from you

1. Is `docs/STYLE.md` the right home, or do you want it as part of
   `TECHNICAL.md`?
2. Anything you consider a *rule* that I have not listed — particularly the
   visual character you want kept ("large fonts" is already in).
3. Should `STYLE.md` be public (it is genuinely useful to forkers) or private to
   the dev repo?
