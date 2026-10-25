# Ask Brave Chat Exporter — Technical Reference

This document is for developers who want to fork, extend, or build on top of the userscript. It documents how Ask Brave works, how the script captures and reconstructs conversations, and what pitfalls to avoid.

**Last updated:** 2026-10-21 (v1.5.9 release candidate; staged locally, not yet published)

---

## Table of contents

1. [Architecture overview](#1-architecture-overview)
2. [Ask Brave internals](#2-ask-brave-internals)
3. [Capture pipeline](#3-capture-pipeline)
4. [Event grammar](#4-event-grammar)
5. [Conversation reconstruction](#5-conversation-reconstruction)
6. [DOM structure reference](#6-dom-structure-reference)
7. [Print / pagination rules](#7-print--pagination-rules)
8. [Gotchas and edge cases](#8-gotchas-and-edge-cases)
9. [Testing checklist](#9-testing-checklist)

---

## 1. Architecture overview

The script is a single userscript that runs at `document-start` on `search.brave.com/ask*` and `safe.search.brave.com/ask*`. It installs interceptors before the page's own JavaScript executes:

| Interceptor | Purpose |
|---|---|
| `window.fetch` wrapper | Taps streaming and state responses |
| `XMLHttpRequest` wrapper | Backup for browsers/contexts where fetch isn't used |
| Clipboard write tap | Captures text from `clipboard.writeText`, `.write`, and `execCommand('copy')` |

Intercepted data is reduced into an in-memory conversation store with turns, answer text, citations, and matching shopping result records. At export time, the script captures each visible assistant answer through Brave's Copy button, then matches it to API candidates by normalized question and whitespace-normalized answer text. It selects the currently shown version after regeneration. Captured answer text and cited Sources are used only for a verified, unambiguous match; Auto keeps unmatched visible text without unverified Sources, while API only stops if any visible answer fails verification.

### v1.5.9 candidate implementation notes

- The userscript matches both standard Ask Brave and Safe Search.
- Copy-button matching includes the supplied 49 locale entries (34 distinct exact labels) plus retained aliases; this is covered with local DOM stubs, not live testing of every locale.
- Marked is pinned to 15.0.12 to avoid floating-version changes. Pinning is not HTML sanitization.
- Standalone downloaded HTML is not sanitized and may be unsafe when its content is untrusted. The sandboxed print-preview CSP does not protect downloaded HTML.

---

## 2. Ask Brave internals

### 2.1 Endpoints used

| Endpoint | Method | Purpose |
|---|---|---|
| `/api/tap/v1/new` | GET | Create conversation, returns id |
| `/api/tap/v1/stream` | GET | **Main answer stream (NDJSON, not SSE)** |
| `/api/tap/v1/stream_multimodal` | POST | Image-mode answers |
| `/api/tap/v1/run_tool` | POST | Shopping result responses are captured passively and joined to matching signed shopping events; other tool results are not exported |
| `/api/tap/v1/get_current_state` | GET | Full conversation replay on page load |
| `/api/tap/v1/has_current_state` | POST | Check which conversation ids have server state |

Shopping requests carry signed conversation/query information. The script never forges a request: it observes the page's existing fetch/XHR traffic, matches the response to the shopping event, and stores only the result data in page memory. It does not scrape retailer pages or verify current prices. Other auxiliary tool results remain out of scope.

### 2.2 The stream is NDJSON, not SSE

This is the single most important fact:

```
{"type":"text_start"}
{"type":"text_delta","delta":"\n\n"}
{"type":"text_stop","text":"\n\n"}
{"type":"rag","queries":[…],"urls":[…]}
```

Each line is a complete JSON object. No `data:` prefix. Split on `\n` (after normalizing `\r\n`), `JSON.parse` each line.

The parser is tolerant of SSE-format streams too (strips `data: ` if present) in case Brave changes format in the future.

### 2.3 Conversation id mismatch

Brave emits certain events — `inline_entity`, some `augment_with_*` — with their own `conversation` field pointing to a per-turn sub-conversation id, **different from the URL's `?conversation=` param**. Also, on follow-up questions, the URL bar may change to the newest sub-conversation id while the earlier turns stay under the original.

**Rule:** key every event by the **stream URL's `id=` param** (not by `evt.conversation`). The current candidate prefers the direct URL conversation when it has data; otherwise it can match a stored conversation by the first normalized question. Visible-answer candidates older than 12 hours are ignored.

### 2.4 Questions are not in the live stream

The live `/stream` response contains no `user` event. The question text only appears via `get_current_state` (which fires on page load for existing conversations). For live-asked questions, the DOM (`.message.user .user-bubble`) is the only source.

**Rule:** questions always come from DOM. The API's `turn.question` field is a bonus for replayed turns.

---

## 3. Capture pipeline

### 3.1 Fetch wrapper

```js
window.fetch = function (input, init) {
  const url = …;
  const isStream = url.indexOf('/api/tap/v1/stream') !== -1;
  const isState  = url.indexOf('/api/tap/v1/get_current_state') !== -1;
  if (!isStream && !isState) return origFetch(input, init);

  return origFetch(input, init).then(res => {
    if (isStream && res.body && res.body.tee) {
      const [pageSide, sniffSide] = res.body.tee();
      // Read sniffSide, return new Response(pageSide)
    }
    if (isState) res.clone().json().then(handleState);
    return res;
  });
};
```

**Why `tee()` instead of `clone()`:** Firefox's `Response.clone()` starves the clone branch when the original is being consumed by the page. `ReadableStream.tee()` gives two fully independent streams. We hand one back to the page (rebuilding the `Response` with stripped `content-encoding` headers) and read the other ourselves.

### 3.2 Clipboard write tap

Firefox blocks `clipboard.readText()` outside user-activation. Since the first `await` in a loop consumes activation, we can only reliably read one message per click.

The fix inverts the flow: instead of reading, we **observe writes**.

```js
const origWriteText = navigator.clipboard.writeText;
navigator.clipboard.writeText = function (text) {
  __ABX_CLIP.text = String(text);
  __ABX_CLIP.at = Date.now();
  const p = origWriteText.apply(this, arguments);
  return (p && p.catch) ? p.catch(() => {}) : p;
};
```

`execCommand('copy')` and `clipboard.write()` (with `ClipboardItem`) are patched similarly. The rejection swallow is intentional — Firefox throws `NotAllowedError` for synthetic clicks, but the page doesn't handle it, so it surfaces as console noise.

---

## 4. Event grammar

### 4.1 Types that carry answer content

| Event | Field | Action |
|---|---|---|
| `text_delta` | `delta` (string) | Append to `answerMd` |
| `text_stop` | `text` (full block) | Use only if no deltas arrived |
| **`inline_entity`** | `name` (string) | **Append to `answerMd`** — this is the visible text of entity chips |

**Critical:** `inline_entity` is not metadata. Its `name` field IS the rendered text ("Google Chrome", "Signal", "Threema"). Omitting it loses content in table cells and headings.

### 4.2 Types that carry sources

| Event | Fields | Action |
|---|---|---|
| `augment_with_inline_citation` | `url`, `title`, `snippet`, `favicon` | Add to `citationsById` (dedupe by URL) |

One URL can fire multiple events (one per cited passage). Dedupe by URL; first-seen title wins.

### 4.3 Types that carry auxiliary data

| Event | Fields | Action |
|---|---|---|
| `augment_with_news` | `query` | Record augmentation |
| `augment_with_discussions` | `query` | Record augmentation |
| `augment_with_videos` | `query` | Record augmentation |
| `augment_with_web` | `query` | Record augmentation |
| `augment_with_images` | `query` | Record augmentation |
| `augment_with_shopping` | `query`, signed tool-use metadata, matching `service_response.results[]` | Associate the result list with its answer-position block; render static read-only product cards and source-reported offer links |
| `tool_use` | `name`, `arguments` | Record augmentation |
| `rag` | `queries[]`, `urls[]` | Record context URLs (not cited) |
| `followups` | `followups[]` | Record suggestions |
| `usage` | token counts | Record |

### 4.4 Types to ignore

`text_start`, `thinking_summary`, `reasoning_progress`, `debug_labels`, `search`, `videos`.

---

## 5. Conversation reconstruction

### 5.1 Event → turn mapping

The stream handler builds a `ctx` object from the stream URL:

```js
const m = url.match(/[?&]id=([a-f0-9]+)/i);
const convId = m ? m[1] : '__unknown__';
const conv = __ABX.convs[convId];
const index = conv ? conv.turns.length : 0;
const ctx = { convId, index };
```

Every event dispatched with this `ctx` lands in the corresponding stored turn. For a live stream without an id, the candidate derives a `live:<normalized-first-question>` key and uses the rendered user-bubble count to choose the current turn index. When a new stream replaces an existing answer at that index, the prior answer and citation state are archived in `abxVersions` before the current slot is cleared.

### 5.2 Conversation and answer-version selection

On follow-ups, the URL conversation id may change. `abxRelevantConversations()` prefers a data-bearing direct URL bucket; otherwise it can match stored data by the first normalized question. The 12-hour freshness check is applied when searching answer candidates. This behavior still needs targeted testing for reopened conversations, multiple threads, follow-ups, and similar first questions.

### 5.3 Visible answer → API candidate matching

```text
domQuestions = extractDomQuestions()
visibleAnswers = click each assistant Copy button (DOM text fallback if unavailable)
for each non-empty answer at index i:
  candidates = stored current + archived versions for the normalized question
  match = candidate whose answer equals visible text after whitespace normalization
  if candidate citation URL sets conflict, treat the match as ambiguous
```

No punctuation or Markdown is stripped when comparing answer text. If no unique match exists, Auto keeps the visible answer and omits unverified Sources. API only rejects the whole export unless every non-empty visible answer matches. Clipboard only keeps the visible copied text but may still include Sources for a verified match.

### 5.4 Questions, answer text, and Sources

Questions are taken from the live DOM. The answer version is taken from Brave's visible Copy output; captured API text may replace that copy only after a match. Formal Sources are attached only from the matched API turn and remain separate from other enrichment metadata. If matching candidates have different citation URL sets, the exporter fails closed and attaches no Sources for that answer.

---

## 6. DOM structure reference

### 6.1 One turn

```html
<div class="tap-round">
  <div class="message user">
    <div class="user-bubble-wrapper">
      <div class="user-bubble">Question text</div>
      <div class="user-message-actions">
        <button class="user-message-action" aria-label="Copy">
      </div>
    </div>
  </div>
  <div class="message"></div>                       <!-- spacer -->
  <div class="message assistant llm-output">        <!-- ANSWER -->
    … rendered markdown …
  </div>
  <div class="message augment">
    <button class="logo-row-button" aria-label="View all">
    <button class="header-button" aria-label="Tools">
    <button class="enrichment-carousel-button-left" aria-label="Previous">
    <button class="enrichment-carousel-button-right" aria-label="Next">
    <button class="enrichment-button" aria-label="View all">
  </div>
  <div class="divider"></div>
  <div class="tap-round-footer">
    <button class="tap-round-footer-action" aria-label="Copy">
    <button class="tap-round-footer-action" aria-label="Good response">
    <button class="tap-round-footer-action" aria-label="Bad response">
  </div>
</div>
```

### 6.2 Correct selectors

| Target | Selector |
|---|---|
| Question text | `.message.user .user-bubble` |
| Question copy button | `button.user-message-action[aria-label="Copy"]` |
| Answer content | `.message.assistant` |
| Answer copy button | `button.tap-round-footer-action[aria-label="Copy"]` |
| All turns | `.tap-round` |

**Warning:** `.tap-round` wraps BOTH question and answer. A naive `querySelector('button[aria-label="Copy"]')` inside `.tap-round` will return the *question's* button, not the answer's. Always specify the class.

---

## 7. Print / pagination rules

These are the rules baked into `buildPrintCSS()`:

| Rule | Purpose |
|---|---|
| `.toc-sidebar, .copy-btn, .table-menu-btn, .overlay, .print-tip { display: none }` | Hide interactive UI |
| `.container { display: block }` | Flatten grid layout |
| `.question blockquote { background: #f1f5f9 !important; color: #0f172a !important }` | Force light mode with literal colors (variables don't cascade reliably in print) |
| `table { width: 100% !important; table-layout: fixed !important }` | Prevent right-side clipping when user reduces margins |
| `thead { display: table-header-group }` | Repeat table headers on every page |
| `tr { break-inside: avoid }` | Keep each row intact |
| `h1, h2, h3 { break-after: avoid }` | Don't orphan headings at page bottom |
| Ordinary answer links | Keep their real anchors/targets; no CSS-generated ` (URL)` suffix is appended in the current candidate |

**Anti-rule (do not add):**
```css
/* ❌ This creates blank pages before any table taller than a page */
.table-outer { break-inside: avoid }
```

---

## 8. Gotchas and edge cases

### 8.1 `evt.conversation` is unreliable
Use `ctx.convId` (from the stream URL) instead.

### 8.2 `inline_entity` must be appended to the answer
Missing this causes empty table cells and missing headings.

### 8.3 NDJSON split
Split on `\n`, not `\n\n`. SSE-style `\n\n` frames don't appear.

### 8.4 Firefox `clone()` starves streams
Use `res.body.tee()` instead. Strip `content-encoding` and `content-length` from the rebuilt response headers.

### 8.5 `get_current_state` shape
Returns `[ [timeline events], [event log] ]`. The event log (index 1) is the one to feed into the reducer.

### 8.6 `symmetric_key` rotates
Every page load gets a new `symmetric_key`. Don't cache or hardcode.

### 8.7 Chrome "Background graphics" affects PDF textuality
In some Chrome versions, ticking this checkbox causes image-based PDF output. The script sets `-webkit-print-color-adjust: exact` on `th`, `td`, and `pre`, which appears to tip Chrome toward vector output. If this regresses, the workaround is to print from Firefox.

### 8.8 Multiple Tampermonkey versions
When testing patches, make sure the NEW version is the one enabled. The old script can be enabled side-by-side and will run before or after yours depending on load order.

---

## 9. Testing checklist

Before shipping any change:

- [ ] Fresh conversation, one turn → export both formats, verify content and sources
- [ ] Fresh conversation, three turns → verify all three questions and answers
- [ ] Reopened old conversation → verify API capture works or falls back cleanly
- [ ] Follow-up question in existing conversation → verify cross-conversation merge
- [ ] Firefox → clipboard-write capture works without console errors
- [ ] Chrome → API capture works without console errors
- [ ] HTML export → hover a table, verify three-dot menu appears
- [ ] HTML export → press Escape after opening menu, verify it closes
- [ ] HTML export → Ctrl+P, verify no blank pages, headers repeat, sources render
- [ ] HTML export with sources-in-print unchecked → verify sources absent in print preview
- [ ] Markdown export → verify `**Sources**` section after each answer

---

*End of technical reference.*

---

## 10. v1.5.6 addendum — things that were wrong before

Added 2026-10-13. Each of these was a real, reproduced defect.

### 10.1 `document-start` means the DOM does not exist yet

`@run-at document-start` runs the script **before the parser creates `<head>` or `<body>`**.
Any unguarded `document.head.appendChild(...)` / `document.body.appendChild(...)` at that
point throws. Because `init()` injected the dialog CSS *before* creating the Export button,
that throw aborted `init()` and the button was never created **nor scheduled** — which
presented as "Export button only appears on refresh" (public issue #10) and looked random
because it depends on a race with the parser.

Rule: **all early DOM writes go through `abxAppendToDoc(node, preferHead)`**, which falls
back to `<html>` and retries on `readystatechange` / `DOMContentLoaded`. And optional
cosmetic setup must be wrapped so it cannot take down a primary feature.

Measured at document-start on a real page: `document.head === null`,
`document.body === null`, `document.documentElement` may also be null under some injectors.

### 10.2 One slug function, one source of ids

The heading renderer and the TOC used to compute anchor ids with two different algorithms,
so any heading ending in `) ? : .` — or containing `` `code` `` or `**bold**` — got an id the
TOC could not link to. The scrollspy's `.filter(el => el)` then silently dropped those
sections, which is why the TOC highlighter "skipped headings".

Now the renderer records `{msg, text, id}` into `__abxTocHeadings` and `generateTOCHTML()`
reuses those ids verbatim. Nothing recomputes a slug, and nothing re-parses the markdown for
headings (`extractH2Headers()` is gone).

### 10.3 Historical v1.5.6 question-source note

The v1.5.6 draft preferred the API question when it was available. The current v1.5.9 candidate
uses the visible DOM question as the matching key because it captures and exports the currently
shown answer version. Older historical notes in this document describe earlier drafts and do not
override the current v1.5.9 candidate addendum above.

## v1.5.9 candidate — visible-answer verification

Brave can retain multiple answer versions for one question after regeneration. The exporter copies each
visible answer, compares it with captured API candidates for the same normalized question, and uses API
text/cited Sources only when the answer match is unique and its citation URL set is consistent. Auto keeps
unmatched visible text without unverified Sources; API only stops if any visible answer cannot be
verified; Clipboard only uses the visible copied text while still allowing verified Sources. The Copy
buttons may change clipboard contents, and longer conversations can take longer to check.

The v1.5.9 local release candidate also captures matching `/run_tool` shopping responses. It joins signed request metadata to the matching `augment_with_shopping` event, then places static product results at the recorded answer position. URL selection/deduplication and nested-offer exclusions are applied before rendering. Shopping remains separate from formal Sources. Markdown insertion collapses the captured whitespace after each shopping table to one blank line before following answer text. Prices are source-reported and may be cached; retailer pages are not fetched. The release candidate is staged locally but has not been published.
