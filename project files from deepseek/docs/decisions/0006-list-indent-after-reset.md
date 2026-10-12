# 0006 — Restore list indent after the universal CSS reset

**Status:** Accepted (2026-10-10). Updated (2026-10-10): scoped to `.answer`.

## Context

The exported HTML's stylesheet begins with a universal reset:

```css
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
```

This is standard practice for a consistent baseline. It has one unintended
consequence: `<ol>` and `<ul>` rely on their browser-default left padding
to make space for their markers. Browsers draw the numbers (or bullets) in
that padding space. Setting `padding: 0` doesn't remove the markers — it
moves them left, onto or behind the text.

The result, visible in v1.2 through v1.5.2 exports, is a numbered list that
looks flush-left with the numbers jammed against the text. Markdown readers
(StackEdit, Obsidian) apply their own CSS and don't have this problem, so
the bug only shows up when the exported HTML is opened directly.

## Decision

Restore the padding for lists right after the reset:

```
ol, ul { padding-inline-start: 1.5em; }
```

`padding-inline-start` is used instead of `padding-left` so the indent is
on the correct side for RTL content.

## Update (2026-10-10) — scope the rule to `.answer`

The v1.5.3 rule applied to *every* `<ol>` and `<ul>` on the page, including
the sidebar's TOC `<ul>`. That added ~24px of left padding to the sidebar
list, pushing the links right and creating a horizontal scrollbar when the
link titles were long. Scoped to `.answer` so only lists inside answers are
affected:

```
.answer ol, .answer ul { padding-inline-start: 1.5em; }
```

## Consequence

- Numbered and bulleted lists inside answers render with correct indent.
- The reset still zeroes margin and padding everywhere else.
- The TOC sidebar is unaffected.
- Future CSS resets in the codebase must remember this pattern — and scope
it to the answer content, not the whole document.

</BDS:create_file>

<BDS:create_file fileName="docs/decisions/0007-block-spacing-owl.md">
```markdown
# 0007 — Uniform block spacing inside answers with the owl selector

**Status:** Accepted (2026-10-10)

## Context

The exported HTML's answer content mixed spacing models. `<p>` had
`margin-bottom: 1.5rem`; `<ul>`, `<ol>`, `<pre>`, and `<table>` had no
margin after the reset. That produced the following rhythm:

| From → To | Space |
|---|---|
| paragraph → paragraph | 1.5rem |
| paragraph → list | 1.5rem (from the paragraph's margin-bottom) |
| list → paragraph | **0** |
| list → list | **0** |
| table → paragraph | **0** |
| code block → paragraph | **0** |

The asymmetry was visible on any answer that mixed prose and lists — space
above the list, none below. Readers noticed it, and it made the export look
less polished than the source conversation.

## Decision

Replace the ad-hoc margin-bottom with a single directional rule: every
block element gets the same *top* margin from its previous sibling.

```css
p { margin-bottom: 0; }
.answer > * + * { margin-top: 1rem; }

The `> * + *` selector is known informally as the "lobotomized owl"
(Heid) — the asterisks in a row resemble `o o`, and the `+` looks like an
owl's nose. It matches every element that has a previous sibling, which is
exactly the set of elements that need a top margin.

## Consequence

- Every pair of adjacent siblings inside `.answer` gets 1rem of space.
- `<ul>`, `<ol>`, `<pre>`, `<table>`, `<blockquote>`, and `<p>` all rhythm
alike.
- Nothing relies on margin-bottom, so margin collapsing is not a factor.
- Headings inside the answer (h2, h3) still have their own margins; the owl
selector sets a floor of 1rem, and headings can add more via their own
`margin-top` if needed.
- New block elements added to answers get the same spacing automatically.

</BDS:create_file>

<BDS:create_file fileName="docs/STATE.md">
```markdown
# Ask Brave Chat Exporter — State

**Snapshot:** 2026-10-10 (late)
**Current version:** v1.5.4
**Last shipped release:** v1.5.3
**Previous shipped release:** v1.2.0

This file orients a fresh session. Where it points at another file, read
that target — this document deliberately does not restate it.

---

## Read these first

1. **`Ask Brave Chat Exporter-1.5.4.user.js`** — canonical source.
2. **`docs/TECHNICAL.md`** — how the capture pipeline works.
3. **`GLOSSARY.md`** — domain vocabulary.
4. **`docs/diagnostics.md`** — user-run snippets.
5. **`README.md`** — user-facing docs.

---

## Mission

A userscript that captures Ask Brave conversations and exports them to
Markdown and HTML. It runs **passively** — never forges requests, only reads
responses the page already fetched, and taps the page's own clipboard writes.

---

## What v1.5.4 shipped

Fixes on top of v1.5.3:

| Change | Reason |
|---|---|
| List-indent rule scoped to `.answer` | The v1.5.3 rule added padding to the TOC sidebar `<ul>`, causing horizontal scroll and pushed-left links (ADR 0006 update) |
| Uniform block spacing (owl selector) | Paragraphs had 1.5rem bottom margin, lists/tables/code had none — asymmetric rhythm (ADR 0007) |
| Sidebar auto-scroll on active link | The current section's TOC link stayed off-screen when the active section changed |
| Sidebar: tighter padding, hidden horizontal overflow, wraps long titles | Chrome horizontal scrollbar; title overflow past the highlight rectangle; excess whitespace above "Contents" |
| Greasemonkey UI warning banner | Console warning alone was not visible to users |

## What v1.5.3 shipped

| Change | Reason |
|---|---|
| Delayed `URL.revokeObjectURL` (60 s) | Firefox's Save dialog needs the blob alive after `a.click()` (#8) |
| `abxRelevantConversations()` | Prevented cross-thread turn mixing (#9) |
| Button survival guard + font fix | SPA re-renders were wiping the button; `<button>` doesn't inherit `font-family` from `<html>` (#10) |
| Greasemonkey detection (console) | Honest warning instead of a broken bridge; GM is partial support |
| "Show more" strip on questions | Brave's truncation affordance was leaking into exports |
| List-indent CSS fix | Universal reset zeroed `<ol>`/`<ul>` padding (ADR 0006) |
| Callout question format | `> [!question] Q1` replaced the emoji divider (ADR 0003) |
| YAML front-matter blank line | Reader compatibility |

## Userscript manager support

| Manager | Support | Reason |
|---|---|---|
| Tampermonkey | ✅ Full | Runs in page context under `@grant none` |
| Violentmonkey | ✅ Full | Same as Tampermonkey |
| Greasemonkey 4+ | ⚠️ Partial | Sandbox + Brave CSP blocks the bridge; clipboard/DOM fallback only |

See `docs/decisions/0004-greasemonkey-partial-support.md`.

---

## What's next (v1.5.5 candidates)

Ordered by size:

1. **Session-scoped bulk export.** Small. Iterates `__ABX.convs` and exports each in turn. Doesn't reach unopened threads.
2. **Resources toggle** (`none` / `cited` / `all`). Small. `CONFIG.INCLUDE_RESOURCES` exists; the UI doesn't.
3. **Options panel consolidation.** Medium. Group font sizes, mode, sources-in-print, resources toggle.
4. **Full sidebar bulk export.** Larger. Requires reverse-engineering the sidebar's own data source.
5. **Greasemonkey bridge via `blob:` script.** Deferred. Only attempt with real browser testing.

---

## How to build v1.5.4 from v1.5.3

node build/patch-v1.5.4.js "Ask Brave Chat Exporter-1.5.3.user.js" "Ask Brave Chat Exporter-1.5.4.user.js"

```

The patcher verifies the input is 1.5.3 and applies eight changes. If it
fails, it prints the exact marker that didn't match and writes a `.debug.js`
copy of the patched source.

---

## Testing checklist

- [ ] Firefox + Tampermonkey — page loads, button visible, font normal
- [ ] Firefox + Tampermonkey — Export → API capture shows N turns
- [ ] Firefox + Tampermonkey — Markdown + HTML download with correct names
- [ ] Firefox + Violentmonkey — same
- [ ] Firefox + Greasemonkey — page loads, red banner appears, dismissable, clipboard capture works
- [ ] Three-thread test — no cross-thread contamination
- [ ] Reopened old conversation — exports correctly
- [ ] Live follow-up — exports correctly
- [ ] **HTML export — numbered/bulleted list has equal space above and below**
- [ ] **HTML export — sidebar scrolls to reveal active link while main content scrolls**
- [ ] **HTML export (Chrome) — no horizontal scrollbar in sidebar**
- [ ] **HTML export — long question title wraps inside the highlight rectangle**
- [ ] HTML export — no blank pages in print preview

---

## Architecture in one paragraph

Three passive interceptors install at `document-start`: a `window.fetch`
wrapper (taps `/api/tap/v1/stream` and `/get_current_state` via
`ReadableStream.tee()`), an `XMLHttpRequest` wrapper (backup), and a
clipboard-write tap. Intercepted data reduces into `window.__ABX`. At export
time, `buildConversationFromApiState()` merges turns and pairs them with DOM
questions; `attachApiSources()` attaches API sources to clipboard-sourced
content. Full details: `docs/TECHNICAL.md`.

---

## The rules

1. Verify DOM structure before editing selectors.
2. Screenshot before editing print CSS.
3. Key events by `ctx.convId` (stream URL), not `evt.conversation`.
4. Split the stream on `\n` — NDJSON, not SSE.
5. Inject `inline_entity` names into the answer.
6. Save the previous `.user.js` before shipping a new version.
7. Use `ReadableStream.tee()` — not `res.clone()` — for streaming responses.
8. Tap the clipboard write side; never read it.
9. Keep table rows intact — `tr { break-inside: avoid }`, never the table.
10. Verify the running version via `@version`.
11. When a patcher replaces a string that appears inside code the patcher
    itself is inserting, replace before insert.
12. Any CSS reset must restore `ol, ul` padding — **and scope it to `.answer`**
    so the TOC sidebar is not affected (ADR 0006 update).
13. Block spacing in answers is unified by the owl selector; do not re-add
    `margin-bottom` to individual elements (ADR 0007).

---

## Session log

**2026-10-10 (late):** v1.5.4. Fixed list margins, sidebar auto-scroll,
sidebar styling, added Greasemonkey UI banner. ADR 0006 updated with a
scoping note. ADR 0007 added for the owl selector.

**2026-10-10:** v1.5.3 shipped. Project structure migrated. List-indent CSS
bug fixed (later refined). Greasemonkey documented as partial.

**2026-09-25:** Adopted diagnostic-first approach. Callout question format
decided. Front-matter blank-line fix.

**2026-09-24:** First checkpoint.
