# 0007 — Uniform block spacing inside answers with the owl selector

**Status:** Accepted (2026-10-11)

## Context

Brave's own spacing between block elements in an answer, captured from
`getComputedStyle` on a live conversation:

| From to | Brave |
|---|---|
| paragraph to paragraph | 24px |
| paragraph to list | 12px |
| list to paragraph | 24px (from the paragraph's top margin) |
| heading to content | 16px (heading's bottom margin) |
| list item to list item | 8px (via padding-top on each li) |

Our export used a mixed model:

- `<p>` had `margin-bottom: 1.5rem` (24px).
- `<ul>`, `<ol>`, `<pre>`, `<table>` had no margin (zeroed by the reset).
- Result: asymmetric spacing — space above a list, none below.

## Decision

Unify with a single directional rule. Every block element gets the same
top margin from its previous sibling. This is the lobotomized owl pattern
(`* + *`):

```css
p { margin-bottom: 0; }
.answer > * + * { margin-top: 1.5rem; }
```

1.5rem (24px) matches Brave's paragraph-to-paragraph spacing.

## Consequence

- Every pair of adjacent siblings inside `.answer` gets 24px.
- Brave's 12px for paragraph-to-list is not matched exactly; we use 24px for
consistency. The difference is small.
- List item internal spacing (Brave's 8px padding-top) is not adopted. Our
lists use default line-height spacing between items.
- New block elements added to answers get the same spacing automatically.

</BDS:create_file>

<BDS:create_file fileName="docs/decisions/0008-orphan-entity-bold-marker.md">
```markdown
# 0008 — Strip Brave's orphan `**` entity marker (capture-time only)

**Status:** Accepted (2026-10-11)

## Context

Brave's `inline_entity` feature renders certain words with a dashed
underline. Clicking them opens a right-side panel with more context. In
the DOM the word is wrapped in a `<span class="inline-entity">`.

The markdown Brave emits via its Copy button — and by extension the
`text_delta` events we capture from the stream — sometimes includes a bare
`**` before the entity name, with no closing `**`. Example from one
reported case:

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
- The clipboard path is **not** protected. If a user reports an orphan
`**` in a clipboard export, we will add a targeted fix then.
- If Brave fixes the bug on their side, this becomes a no-op.

</BDS:create_file>

<BDS:create_file fileName="build/README.md">
```markdown
# build/

Tooling for producing the shipped userscript from a base version.

## Files

| File | Purpose |
|---|---|
| `patch-v1.5.4.js` | Runner. Reads the data file, applies each replacement, validates the result. |
| `patch-v1.5.4.data.json` | The find/replace pairs. One entry per change. |

The split is deliberate. When the whole patcher was one file, a bad paste
or transfer could silently truncate it. The JSON file parses strictly, so
truncation fails loudly at parse time instead of producing a broken script.

## Usage

node patch-v1.5.4.js "Ask Brave Chat Exporter-1.5.3.user.js"
node patch-v1.5.4.js input.js output.js

```

If the runner finds a marker missing or ambiguous, it exits with the label
of the failing entry. To fix, open `patch-v1.5.4.data.json`, find the entry
by label, and verify the `find` string matches the input file exactly.

## Adding a new patch

1. Add a new object to `patch-v1.5.4.data.json`:
   ```json
   {
     "label": "short-identifier",
     "find": "exact string from the current userscript",
     "replace": "new string"
   }
```

2. Run the patcher. If your `find` string is ambiguous (appears twice), the
runner stops and names the label. Fix the marker to be more specific.
3. Verify with `Ask Brave Chat Exporter-1.5.4.user.js` in the target manager.

## Debugging a failure

The runner writes a `.debug.js` file next to the output when the patched
result does not parse as JavaScript. Open it and check the reported line.

If the failure is `Marker not found: X`, the input file has drifted from
what the data file expects. Compare the current userscript's surrounding
lines to the `find` string in the JSON entry. The difference is usually a
whitespace change.

