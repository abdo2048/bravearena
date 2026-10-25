# Invariants

Every change must preserve **all** of these. Confirm each one before saying a change is done.
When a bug is fixed, ask: *what rule would have prevented this?* — and add it here. That is
how debugging knowledge becomes permanent.

---

## Execution environment

- [ ] **The script runs at `@run-at document-start`. At that moment `document.head`,
      `document.body`, and sometimes `document.documentElement` are all `null`.** Never touch
      them unguarded in the early path — use `abxAppendToDoc(node, preferHead)`.
      This caused public issue #10. ADR 0014.
- [ ] **No optional step may be able to prevent the Export button from appearing.** Dialog
      CSS and button creation are independent; wrap cosmetic setup in `try/catch`.
- [ ] **No uncaught throw may escape the top level of the userscript IIFE.** `init()` is the
      last statement in it, so any earlier throw silently deletes every feature.
- [ ] `document-start` is **required** — the `fetch`/`XHR` wrappers must install before
      Brave's own bundle runs. Do not "fix" a timing problem by moving to `document-idle`.

## Managers and browsers

- [ ] Tampermonkey and Violentmonkey are the intended manager targets. Claim support only for
      exact browser/manager/version combinations actually tested and recorded in `docs/STATE.md`.
- [ ] Greasemonkey is **not supported** (ADR 0022). Do not add a manager-specific bridge or
      release gate; generic capture fallbacks are not a support promise.
- [ ] Firefox and Chromium. The reporting base is Firefox on Linux; do not assume a
      Chromium-only API.
- [ ] Mobile: the exported HTML must work on a phone, and the script should work in Firefox
      for Android + Tampermonkey.

## Exported HTML

- [ ] **Correct in BOTH light and dark mode.** Any colour you touch, check both. The dark
      block is `@media (prefers-color-scheme: dark)`.
- [ ] **Usable on a phone:** no horizontal page scroll, tables scroll inside `.table-wrapper`,
      code blocks wrap (`white-space: pre-wrap`).
- [ ] **Divider model matches Brave's (ADR 0013).** Every heading in an answer gets a 1px top
      border; the only exceptions are first-heading, heading-after-heading, and
      heading-after-`<hr>`. Do not simplify this — it was reverse-engineered from Brave's own
      stylesheet and the evidence is in `evidence/divider-analysis/`.
- [ ] **Every `href="#x"` in the TOC resolves to an `id="x"`, and no id is duplicated.**
      One slug function only (ADR 0016). `tests/test_export_integrity.py` enforces this.
- [ ] Table rows stay intact when printing: `tr { break-inside: avoid }`; keep long tables fragmentable and preserve repeated `thead` headers. The Reading-only v1.5.11 pagination exception may keep heading/table groups with at most eight body rows together; never apply `break-inside: avoid` to every table.
- [ ] Any CSS reset must restore `ol, ul` padding (ADR 0006).
- [ ] No blank pages in print preview.

## Capture

- [ ] **Passive only.** The script never forges a request; it only reads responses the page
      already fetched, and taps the page's own clipboard *writes*. Never read the clipboard.
- [ ] Split the NDJSON stream on `\n`, not `\n\n` (ADR 0001).
- [ ] Key events by `ctx.convId` (from the stream URL), not `evt.conversation`.
- [ ] Use `ReadableStream.tee()`, not `res.clone()`, for streaming responses.
- [ ] Inject `inline_entity` names into the answer text.
- [ ] **Sources belong to the selected visible answer version.** Match the copied answer to captured API text for the same normalized question; attach citations only when the answer match is unambiguous. Conflicting citation URL sets fail closed.
- [ ] **Keep raw question content separate from matching keys.** Never run `abxNormQuestion()` on question text placed in exported `conversation[].content`; remove Brave's Show more/Show less controls structurally from a clone, and normalize only at identity/comparison boundaries. ADR 0031; `tests/test_question_text.mjs`.
- [ ] **Never discard captured data silently.** If a conversation cannot be matched, warn.

## Type

- [ ] Heading sizes come from the `--text-scale-*` tokens, never hardcoded (ADR 0017).
- [ ] Every export-dialog font control must measurably change something.
      `tests/test_font_sliders.py` enforces this.

## Process

- [ ] **No drastic redesign without an ADR the owner has agreed to.**
- [ ] Never hand-edit a file in `releases/` — add a patch entry.
- [ ] Save the previous versioned `.js` script before shipping a new version.
- [ ] Verify the running version via `@version` before diagnosing anything.
- [ ] ADRs are append-only. Supersede, never edit.
