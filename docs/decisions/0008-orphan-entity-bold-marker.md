# 0008 — Strip Brave's orphan `**` entity marker (capture-time only)

**Status:** Superseded by 0011 (2026-10-12). Originally Accepted (2026-10-11).

> [!note] This decision was reversed the day after it shipped. See
> **0011 — Remove the orphan-`**` capture-time strip** for why, and for the
> removal instructions. This file is kept for the reasoning record only.

## Context

Brave's `inline_entity` feature renders certain words with a dashed
underline. Clicking them opens a right-side panel with more context. In
the DOM the word is wrapped in a `<span class="inline-entity">`.

The markdown Brave emits via its Copy button — and by extension the
`text_delta` events we capture from the stream — sometimes includes a bare
`**` before the entity name, with no closing `**`. Example from one
reported case:

```
**Ponytail is moderately effective for debugging and problem-solving, ...
```

The single opening `**` has no closer. Later legit bolds in the same
paragraph (`**over-engineering**`, `**redundant code**`) then pair badly:
the paragraph ends up with an odd number of `**` markers, and most
markdown readers render the whole span between the orphan `**` and the
next `**` as bold — badly wrong output.

## Important — the bug is intermittent

Follow-up observation from a different conversation. In the same answer:

- Entity `(ituff/cfrss)` mid-sentence. Markdown shows `(ituff/cfrss)`, no
  `**`.
- Entity `CFRSS` at the start of a paragraph. Markdown shows `**CFRSS**`
  as legit bold, no orphan.
- Table cell entities (the Project column). Markdown plain text, no `**`.
- Entity `Ponytail` at the very start of an answer. Markdown `**Ponytail`
  with an orphan `**`.

The pattern is not fully characterised. It appears only in some contexts,
and we cannot reproduce it on demand.

## Decision

Fix at **capture time** only. In `abxHandleEvent`, when an `inline_entity`
event fires, check whether `turn.answerMd` currently ends with `**`. If it
does, strip those two characters before appending the entity name.

```js
case 'inline_entity':
    if (typeof evt.name === 'string') {
        var tail = turn.answerMd;
        if (tail.length >= 2 && tail.slice(-2) === '**') {
            turn.answerMd = tail.slice(0, -2);
        }
        turn.answerMd += evt.name;
        turn.sawText = true;
    }
    break;
```

This is safe:
- Only fires when the specific pattern is present.
- If Brave does not emit `**`, it is a no-op.
- Cannot strip `**` that is not immediately before an entity.

Do **not** add a generation-time heuristic. An earlier proposal to scan
paragraphs for odd `**` counts and strip a leading `**` was rejected
because the bug is intermittent. A blanket heuristic risks breaking
legitimate unclosed-bold text in the rare paragraphs that use it.

## Consequence

- The API path is protected: orphan `**` before an entity is removed
  exactly when we know an entity is coming.
- The clipboard path is **not** protected.
- If Brave fixes the bug on their side, this becomes a no-op.
