# Ask Brave Chat Exporter — State

**Snapshot:** 2026-10-12
**Current version:** v1.5.5
**Last shipped release:** v1.5.4
**Previous shipped release:** v1.5.3

This file orients a fresh session. Where it points at another file, read
that target — this document deliberately does not restate it.

---

## Read these first

1. **`build/Ask Brave Chat Exporter-1.5.5.user.js`** — canonical source
   (built by `build/patch-v1.5.5.js` from the 1.5.4 base; `build/old/`
   holds the backup).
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

## What v1.5.3 shipped

| Change | Reason |
|---|---|
| Delayed `URL.revokeObjectURL` (60 s) | Firefox's Save dialog needs the blob alive after `a.click()` (Issue #8) |
| `abxRelevantConversations()` | Prevents cross-thread turn mixing (Issue #9) |
| Button survival guard + font fix | SPA re-renders were wiping the button; `<button>` doesn't inherit `font-family` from `<html>` (Issue #10) |
| Greasemonkey detection | Honest warning instead of a broken bridge; GM is partial support |
| "Show more" strip on questions | Brave's truncation affordance was leaking into exports |
| List-indent CSS fix | Universal reset zeroed `<ol>`/`<ul>` padding; markers collapsed left (ADR 0006) |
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

## What's next — field observations (2026-10-12, v1.5.5 on TM + Firefox)

1. **Cross-conversation export works** — exporting a second conversation from the sidebar without a page refresh captured correctly, no dropped questions, no Auto warning. Keep in the regression checklist.
2. **Scroll-position TOC highlighter still skips headings.** POSTPONED — do not iterate CSS/JS on this without diagnosing why (the replacement spy was rAF-throttled and measures `offsetTop`, so a skip means our model of the page is wrong: likely headings inside non-direct children of `.answer`, or ids regenerated after render). Route: write a `tools/` capture script for heading positions + link ids on the exported file, diagnose, then fix once with evidence. **Note after the ADR 0013 finding:** the new `divider-mirror-css` adds `padding-top: 2.5rem` to h2/h3/h4, so headings are ~40px taller than the current spy assumes — the fix round must account for this.
3. **Missing `---` before some h2s in exports** — **RESOLVED (ADR 0013, supersedes 0012).** The line is NOT from `<hr>` — Brave styles `.llm-output .heading` with `border-top: 1px solid #e4e4e5` by default, and switches it *off* only for first-heading / heading-after-heading / `hr`-immediately-before cases. The page has 9 headings and only 2 `<hr>`s. The export now mirrors this exactly (the `h2-border-remove` patch entry): h1–h4 inside `.answer` get the 1px border + 40px rhythm except in the same three exception cases, using `:is(h1,h2,h3,h4)` — i.e. `:first-child`, `+ h*` sibling, and `hr + h*`. Source evidence: `uploads from user/ai analyze for line or border/`. `hr-capture.js` had a blind spot (didn't check the heading's own computed border-top); it needs that field added (backlog).

## What's next (v1.5.5 — built, not yet shipped)

Built via `node build/patch-v1.5.5.js`, not yet published. Changes and
the issues they map to:

| Change | Reason |
|---|---|
| Remove the orphan-`**` strip in `inline_entity` | The strip itself damaged legitimate bold (ADR 0009; supersedes 0008) |
| Remove synthetic first-column bold in tables | Double-bold on tables that were already bold; fidelity (ADR 0010) |
| Remove header capitalization | Headers export as written (ADR 0010) |
| Remove synthetic h2 border; style real `<hr>` | The line belonged to the markdown, not the heading (ADR 0010) |
| Code blocks wrap, no horizontal scroll | Item 7 — exports read like text, no side-scrolling |
| Scroll-position TOC highlighter | IntersectionObserver skipped headings when sections were tall (item 5) |
| Auto mode: full clipboard re-capture on partial API coverage | Partial API coverage used to silently use DOM textContent for missing turns — the "mess" export of 2026-10-11 (ADR 0011). Coverage is judged by `conversation.apiTurnCount`, which `buildConversationFromApiState()` now reports, not by message count — a DOM-filled conversation would otherwise look complete |
| Dialog status line uses the same conversation view as export | Pre-flight message and actual path must agree (item 8 follow-up) |

### Testing checklist for v1.5.5

- [ ] Re-run the original "mess" scenario: new conversation, 3 questions, Auto → exports cleanly (clipboard path, `Method: Clipboard-write capture (sources from API)` header) with a `[ABX] Auto: API coverage partial` console line
- [ ] `node build/verify-1.5.5.js` passes (replays the scenario headlessly)
- [ ] API-only export on a fully-captured conversation still uses the API path (no console partial line, no extra seconds)
- [ ] Dialog status line agrees with the export log in both API-captured and non-captured states
- [ ] Tables: previously-bold first columns still bold; previously-plain ones plain; headers keep original case
- [ ] No synthetic border under any h2; real markdown `---` still renders as a line in Brave's divider color
- [ ] Long code blocks wrap; no horizontal scrollbar in the code block
- [ ] Scroll the TOC over a long answer: every heading gets highlighted in turn, including previously-skipped ones
- [ ] Grep a fresh export for `<span class="inline-entity">` content — orphan `**` may reappear (accepted, ADR 0009), no legitimate bold may be missing
- [ ] Firefox + Tampermonkey, Chromium + Tampermonkey, Firefox + Greasemonkey (banner still shows; clipboard path still works)

---

## How to build v1.5.5 from v1.5.4

```
node build/patch-v1.5.5.js "build/Ask Brave Chat Exporter-1.5.4.user.js"
```

The patcher verifies the input is 1.5.4 and applies eight patches. If it
fails, it prints the exact marker that didn't match and writes a `.debug.js`
copy of the patched source. See `docs/playbooks/release.md` for the full
release process.

---

## Testing checklist

Before shipping any future version, verify:

- [ ] Firefox + Tampermonkey — page loads, button visible, font normal
- [ ] Firefox + Tampermonkey — Export → API capture shows N turns
- [ ] Firefox + Tampermonkey — Markdown + HTML download with correct names
- [ ] Firefox + Violentmonkey — same
- [ ] Firefox + Greasemonkey — page loads (no `Permission denied`), button visible, console warning appears
- [ ] Firefox + Greasemonkey — clipboard capture works
- [ ] Three-thread test — no cross-thread contamination
- [ ] Reopened old conversation — exports correctly
- [ ] Live follow-up — exports correctly
- [ ] Font on Export button matches v1.5.2
- [ ] HTML export — numbered list is indented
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
12. Any CSS reset must restore `ol, ul` padding (ADR 0006).

---

## Session log

**2026-10-12:** v1.5.5 built (not shipped). Eight patches: ADR 0009
reversal, table fidelity (ADR 0010), Auto-mode clipboard fallback
(ADR 0011), wrap code blocks, scroll-position TOC highlighter, dialog
status sync. Docs synced: playbooks/release.md created; ADR 0008
recovered with superseded note; STATE.md and README changelog updated.
Remaining: publish v1.5.5, close the open issues, then the typography
redesign round (font-scale system + master slider, own ADR to follow).

**2026-10-10:** v1.5.3 shipped. Migration to full project structure.
List-indent CSS bug fixed. Greasemonkey documented as partial.

**2026-09-25:** Adopted diagnostic-first approach. Callout question format
decided. Front-matter blank-line fix.

**2026-09-24:** First checkpoint. API + clipboard pipelines verified. Print
CSS overhauled. Question color and spacing fixed.
