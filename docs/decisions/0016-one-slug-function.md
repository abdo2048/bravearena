# 0016 — One slug function, and the TOC reuses the ids the renderer assigned

**Status:** Accepted (2026-10-13).

## Context

Public issue: the exported HTML's TOC highlighter skipped headings. `docs/STATE.md` had it
POSTPONED with the hypothesis "headings inside non-direct children of `.answer`, or ids
regenerated after render", plus a warning that ADR 0013's `padding-top` made headings ~40px
taller than the scrollspy assumed. Neither was the cause.

The scrollspy builds its section list with
`document.getElementById(href.slice(1))` and then `.filter(el => el)`. In a real export,
**4 of 9 heading links resolved to nothing** and were silently discarded:

| TOC href | actual heading id |
|---|---|
| `#optional-auto-install-skip-web-ui` | `optional-auto-install-skip-web-ui-` |
| `#1-what-is-the-google-reader-api` | `1-what-is-the-google-reader-api-` |

Cause: two slug algorithms.

```js
// heading renderer — RENDERED inline HTML, no trim
text.toLowerCase().replace(/[^\w]+/g, '-')
// TOC — raw markdown text, trimmed
text.toLowerCase().trim().replace(/[^\w\s-]/g,'').replace(/[\s_-]+/g,'-').replace(/^-+|-+$/g,'')
```

Running both verbatim over real titles: **5 of 7 broke.** Anything ending in `) ? : .` picked
up a trailing hyphen. Anything with inline markup broke badly, because the renderer slugged
the *rendered* HTML — `` The `code` heading `` became `the-code-code-code-heading` — and
apostrophes became entities, giving `it-39-s-a-heading`. Identical headings also collided on
one id.

## Decision

1. One function, `abxSlug()`, fed **plain text** in both places. Rendered HTML is converted
   with `abxHtmlToText()` — tags stripped first, entities decoded second, so a decoded
   `&lt;` cannot be mistaken for a tag.
2. The renderer records `{msg, text, id}` in `__abxTocHeadings`; `generateTOCHTML()` reuses
   those ids verbatim instead of recomputing. State is reset per export by
   `abxResetSlugs()`.
3. Duplicate ids get a `-2`, `-3` suffix via `abxUniqueSlug()`.
4. `slugify()` and `extractH2Headers()` are deleted. Nothing re-parses markdown for headings.

## Consequences

- Verified end-to-end (`tests/test_export_integrity.py`) on a conversation planted with nine
  deliberately awkward headings. Baseline 1.5.5: **6 dead links, 1 duplicate id.** v1.5.6:
  **0 dead, 0 duplicates**, `duplicate-name` / `duplicate-name-2`.
- The scrollspy needs no change; it was correct and was being starved.
- h1/h3/h4 ids are still un-deduped. Only h2 reaches the TOC, so this is not user-visible
  today; noted in `docs/NOTES.md`.
- General lesson: a `.filter(Boolean)` over a lookup hides the exact class of bug it is
  guarding against. Prefer logging the miss.

## Evidence

`tests/test_export_integrity.py`; `evidence/sheets.works-export-sample.html` (the export the
original report came from).
