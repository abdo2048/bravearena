# 0009 — Remove the orphan-`**` capture-time strip

**Status:** Accepted (2026-10-12) — supersedes 0008.

## Context

ADR 0008 added a capture-time fix: when an `inline_entity` event fires,
check whether `turn.answerMd` ends with `**` and, if it does, strip those
two characters before appending the entity name. The intent was to remove
Brave's orphan `**` marker, which appeared in the "Ponytail" conversation
and broke bold pairing for the rest of the paragraph.

Following that fix, the user reviewed a different export
("is ponytails good for debugging and solv...(8).html") and found the
opposite damage: real bold markers were being stripped. Paragraphs now
show `**word` where the strip had removed the **opening or closing half**
of a legitimate bold pair, leaving the surviving half to mis-pair with
the next bold in the paragraph. Exported text such as:

```
...removed "**" before the words and the words has after it "**"
```

means the strip fired even when the trailing `**` was a legitimate bold
opening that happened to sit directly in front of an entity name.

## Why reverse

- Bug frequency is low — a few occurrences, not a pattern.
- The cost of a bad strip is high — it corrupts *legitimate* bold text
  (removes real markdown, leaving orphan markers in the other direction).
- Brave is likely to fix the orphan marker on their side; upstream fixes
  make our strip purely redundant risk.
- We do not try to fix things that don't happen often. That's the
  project's standing rule for upstream quirks.

## Decision

Remove the strip. In `abxHandleEvent`, the `inline_entity` case goes back
to appending the name unconditionally:

```js
case 'inline_entity':
    if (typeof evt.name === 'string') {
        turn.answerMd += evt.name;
        turn.sawText = true;
    }
    break;
```

## Consequence

- Occasional orphan `**` markers will reappear in some answers; a
  paragraph containing one may render with the wrong bold scope.
- No legitimate bold is ever damaged by our code.
- There is no clipboard-path equivalent of the old fix, so the two capture
  paths now behave identically — which also simplifies reasoning about
  output differences between them.
- If the frequency rises again, the correct next step is a
  **characterisation first** (how many occurrences, in which contexts),
  not a heuristic. Capture evidence via the style of diagnostics in
  `docs/diagnostics.md` before writing any new fix.
