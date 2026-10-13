# 0004 — Greasemonkey is partial support

**Status:** Accepted (2026-10-10)

## Context

Greasemonkey 4.x sandboxes userscripts even under `@grant none`. Three
mechanisms were attempted to install a `fetch` wrapper that would intercept
Brave's own stream requests. All three fail:

1. **`window.fetch = wrapped`** — Greasemonkey marks the sandbox's
   `window.fetch` read-only. Throws `TypeError: "fetch" is read-only`.
2. **`unsafeWindow.fetch = wrapped`** — the assignment succeeds, but when
   the page calls the function, the call crosses into the sandbox realm. The
   sandbox cannot read page-realm `Request` / `Response` objects (Firefox's
   Xray vision blocks property access). The page throws
   `Permission denied to access object` and stops working entirely.
3. **`exportFunction(wrapped, unsafeWindow, {defineAs: 'fetch'})`** — the
   documented Firefox API for bridging a sandbox function into the page
   realm. It succeeds at installing the wrapper, but the wrapper's body
   still executes in the sandbox realm, so the same Xray block fires when
   the wrapper tries to read the response.

The pattern that works (per the Monkey-patching async functions article)
requires installing the wrapper *inside the page realm* via
`unsafeWindow.eval()`. Brave's CSP is
`script-src 'self' 'wasm-unsafe-eval' blob: …` — no `unsafe-eval`. The eval
is blocked.

A diagnostic userscript on GM 4.14 / Firefox 150 confirmed:

| Property | Greasemonkey | Violentmonkey |
|---|---|---|
| `window.fetch` writable | ❌ | ✅ |
| `unsafeWindow.fetch` writable | ✅ | n/a |
| `wrappedJSObject.eval` works | ❌ CSP | n/a |
| Inline `<script>` works | ❌ CSP | ❌ CSP |

## Decision

Greasemonkey is documented as **partial support**. The script loads, the
Export button works, and clipboard/DOM capture produces usable output — but
API capture is disabled and sources are not captured. The script logs a
clear warning at startup.

Do not attempt another Greasemonkey bridge without a verified page-realm
injection path. Three approaches have been tried and all fail.

## Consequence

- Users on Greasemonkey get a functioning (but reduced) export.
- Users who want full features install Tampermonkey or Violentmonkey.
- The warning in the console tells the user exactly why.
- A v1.5.4 candidate exists: install the wrapper via a `blob:` script tag
  (CSP allows `blob:`). Not attempted — needs real browser testing and is
  considerably more complex than the current code.
