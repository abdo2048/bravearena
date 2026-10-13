# 0011 — Auto mode: full clipboard re-capture on partial API coverage

**Status:** Accepted (2026-10-12)

## Context

A user exported a fresh 3-question conversation with Auto selected. The
console showed `[ABX] Export mode: api | messages: 6` — the API path was
used — yet only the newest turn had API-captured markdown; the two older
turns fell back to `extractDomAnswers()`, which clones the answer node and
reads `textContent`. The exported `.md` was a mess:

- Tables flattened to single lines (`AgentWhat it gives youPrice…`).
- No headings, no bold, no code fences — `textContent` carries none of
  that structure.
- The same conversation exported fine immediately after, on the same page
  load, with "Clipboard only" — which clicks Brave's own Copy buttons and
  receives genuine markdown.

### Root cause

`buildConversationFromApiState()` assembles turns by aligning API turns
under the last `domQs.length - apiTurns.length` DOM questions. When API
coverage is **partial** (Brave streams each follow-up under a new
conversation id; the 15-minute merge may only see the most recent
sub-conversation), the older turns silently get DOM `textContent`
answers:

```js
conversation.push({ type: 'user', content: domQs[i], index: i + 1 });
if (answerText) {           // ← DOM textContent answer
    conversation.push({ type: 'assistant', content: answerText, index: i + 1 });
}
```

A second, cosmetic bug: the export dialog's status line checks
`__ABX.convs[urlId]` while the export itself uses
`abxRelevantConversations()` (which also matches by first question), so
the dialog can say "⚠️ No API data captured yet" while Auto still uses the
API path — or vice versa.

### Why not per-turn clipboard fallback

Filling only the missing turns from the clipboard would produce one file
where some answers are clean markdown and others (or the same answers'
sources) come from two different capture paths with different
fidelities. Mixed-source output is harder to reason about for users and
for bug reports. Uniform beats partial.

## Decision

Auto mode's rule becomes **all-or-nothing**:

1. Build the API conversation as today.
2. Compute API coverage: `apiTurns.length` vs `domQs.length`.
3. If coverage is partial (`apiTurns < domQs`), **discard the built
   conversation and run the full clipboard path** (click every Copy
   button, `attachApiSources()` as usual). Log it:

   ```
   [ABX] Auto: API coverage partial (2/3 turns) — re-capturing via clipboard
   ```

4. In the overlay, show a step line so the user understands the extra
   seconds ("API coverage partial — re-capturing via clipboard…").
5. Fix the dialog status check to use the same
   `abxRelevantConversations()` view the export uses, so the pre-flight
   message and the actual path agree.

"API only" keeps today's behavior (alert and stop). "Clipboard only"
keeps today's behavior. Only Auto's fallback changes.

## Consequence

- On the reproduction from the bug report, Auto now produces the same
  clean output that "Clipboard only" produced, without the user having
  to know about capture paths.
- Auto exports of fully-captured conversations are unchanged.
- The exported header's `Method:` line keeps saying which path actually
  produced the content (it already reports `usedMode`), so post-hoc
  diagnosis stays possible.
- Fresh conversations opened *and exported in the same session* may
  intentionally pay a few extra seconds (button-click re-capture) in
  exchange for clean output. This is the accepted trade.
