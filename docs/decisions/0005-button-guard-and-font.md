# 0005 — Button guard uses `<html>`, so the font must be set explicitly

**Status:** Decision still Accepted. **Context superseded by ADR 0014 (2026-10-13)** — the
cause recorded below ("SPA navigation replaces `<body>`'s children") is wrong. The button
was never removed; it was never created, because `document.head` is null at
`document-start` and the resulting throw aborted `init()`. The Decision below — attach to
`<html>`, set the font explicitly — remains correct and is still in force. Kept unedited
because ADRs are append-only.

## Context

Brave Ask is a SvelteKit SPA. The first navigation from an empty `/ask`
page to `/ask?q=…&conversation=<id>` replaces `<body>`'s children. The
Export button was attached to `document.body`, so it disappeared whenever
that navigation happened. A full page refresh re-ran `init()` and the
button came back, which is why the bug looked like "button only appears on
refresh".

Two possible fixes:

1. Keep the button on `<body>` and re-inject it whenever a mutation removes
   it.
2. Move the button to `<html>` (which Svelte does not replace) and re-inject
   as a safety net.

Fix 1 fails because between the removal and the re-injection the button
briefly doesn't exist, and any code that grabs it by ID at the wrong moment
fails. Fix 2 is simpler and the button never leaves the DOM.

Fix 2 has a side effect: `<button>` elements don't inherit `font-family`
from their parent by default. Under `<body>` they inherited from body's
computed font. Under `<html>` there's no font to inherit, so the button
renders in the browser default — Times New Roman in Firefox.

## Decision

Attach the button to `document.documentElement`. On every move or
re-injection, call `setFont(button)` which reads
`getComputedStyle(document.body).fontFamily` and applies it explicitly to
the button. The read happens once per button instance and is cached with a
`__abxFontOn` flag.

## Consequence

- The button survives SPA re-renders.
- The button renders in the correct font.
- Any future code that creates additional buttons under `<html>` must use
  the same font trick.
