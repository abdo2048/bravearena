# 0014 — The Export button was never created, not removed; `document-start` has no DOM

**Status:** Accepted (2026-10-13). Supersedes the *Context* of ADR 0005; ADR 0005's
*Decision* (attach the button to `<html>`, set its font explicitly) stands unchanged.

## Context

Public issue #10: "Export Button Only Appears on Refresh". ADR 0005 attributed it to the
SvelteKit SPA replacing `<body>`'s children on navigation, and shipped a MutationObserver
guard plus a move to `<html>`.

That diagnosis is wrong. Three independent pieces of evidence:

1. **The reporter's own diagnostic never logged a removal.** The snippet installed a
   `MutationObserver` watching for `#brave-export-btn` being removed. Across his runs on both
   1.5.2 and 1.5.5 it printed only `Button present at start: true|false` — never
   `Button REMOVED`. The button was not taken away; it was never there.
2. **Reproduced directly.** Injecting the real 1.5.5 script body into the real
   `https://search.brave.com/ask` at document-start, 3/3 runs:
   `headAtStart=false`, `bodyAtStart=false`,
   `pageerror: Cannot read properties of null (reading 'appendChild')`, `btn=false`.
   Injecting the identical code late (idle) produced `btn=true`. Same code, different
   timing — that is the definition of a race, not of a DOM-removal bug.
3. **ADR 0005's fix did not fix #10.** The reporter still had the bug on 1.5.5, which
   contains the guard. A fix that does not fix is evidence against the diagnosis.

The mechanism: `@run-at document-start` executes the script **before the parser creates
`<head>` or `<body>`**. `init()` called `injectDialogCSS()`, which ended in
`document.head.appendChild(style)`. That threw, `init()` aborted, and `createExportButton()`
was neither called nor registered on `DOMContentLoaded`. Whether it throws depends on when
the manager's injection lands relative to the parser — which is why it appeared and
disappeared with browser builds, cache state, and refreshes.

It was never Linux-, Firefox-, or Violentmonkey-specific, and it was present in 1.5.2 and
1.5.5 identically.

## Decision

1. All early DOM writes go through one helper:
   ```js
   function abxAppendToDoc(node, preferHead) { /* head|body -> html -> retry */ }
   ```
   A `<style>` under `<html>` applies document-wide. `appendChild` on an already-attached
   node moves it, so retries cannot duplicate.
2. `injectDialogCSS()` is idempotent (`id="abx-dialog-css"`).
3. **`init()` decouples the two.** CSS injection is wrapped in `try/catch` with a
   `console.warn`; button creation proceeds regardless. This is the structural fix: an
   optional cosmetic step must never be able to remove a primary feature.

## Consequences

- The button appears on first load. Verified 3/3 at document-start, 1/1 at idle, 0 page
  errors, dialog opens with CSS applied (`tests/test_button_injection.py`).
- ADR 0005's font trick is still required and still correct — the button really does live
  under `<html>`, where there is no font to inherit.
- New invariant: **no unguarded `document.head` / `document.body` access in the
  document-start path.** See `docs/INVARIANTS.md`.
- General lesson recorded for future sessions: when a guard is added for a suspected cause
  and the symptom persists, treat the diagnosis as disproved rather than adding a second
  guard.

## Evidence

`tests/test_button_injection.py`, and the diagnostic transcript in public issue #10.
