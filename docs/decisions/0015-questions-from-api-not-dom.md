# 0015 — Questions come from the API; the DOM bubble is a rendering, not a source

**Status:** Accepted (2026-10-13).

## Context

Every export took its question text from the DOM:
`conversation.push({ type: 'user', content: domQs[i], ... })`. The banner even said so —
"API capture (**DOM questions** + live answers)". Meanwhile the script already captured the
authoritative text at `turn.question = evt.query` from the stream's `user` event.

Reading questions off the DOM created two defects:

1. **Public issue #11 — "Show More" text.** Brave clamps long questions with
   `.user-bubble-text.line-clamp-4` and adds a `.user-bubble-toggle` `<button>` labelled
   "Show more" *inside* `.user-bubble`. Verified on a live long question:
   `.user-bubble` `textContent` = 622 chars, `.user-bubble-text` = 612 — the 10 extra
   characters are exactly `" Show more"`. So the truncation was only ever visual, and the
   only real defect was the affordance label leaking into the export.
2. **A silent data-loss bug.** `extractDomQuestions()` stripped that label;
   `abxRelevantConversations()` did not, and then compared the two with `===`. On a long
   first question with no usable `?conversation=` match, the comparison failed, the function
   returned `[]`, and **every captured answer and citation was discarded** into clipboard
   fallback with no warning. Measured on the live page:
   `extractDomQuestions()` → `…solutions?` vs `abxRelevantConversations()` →
   `…solutions? Show more`, equal = false.

## Decision

1. Prefer `turn.question`; fall back to the DOM only when the API has none.
2. One normaliser, `abxNormQuestion()`, used by *both* the DOM reader and the matcher.
3. Matching is prefix-tolerant, not `===`, so a future Brave UI label cannot invalidate it.
4. Unmatched captured conversations produce a `console.warn` instead of vanishing.

## Consequences

- Issue #11 is fixed at the source rather than by string surgery.
- The #9/#11 interaction is structurally impossible, not merely patched.
- Multi-line questions were never affected: both sides already collapsed `\s+`. Verified.
- `__unknown__` conversations still cannot be matched (they have no question), but they are
  now reported rather than dropped silently. The underlying question — why the conversation
  id sometimes fails to parse — remains open; see `docs/NOTES.md`.
