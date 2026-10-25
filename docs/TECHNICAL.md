# Ask Brave Chat Exporter — Technical Reference

This document is for developers who want to fork, extend, or build on top of the userscript. It documents how Ask Brave works, how the script captures and reconstructs conversations, and what pitfalls to avoid.

**Last updated:** 2026-10-24 (local v1.5.11 question-text candidate; published baseline v1.5.10)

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
10. [v1.5.11 local addendum — raw question text](#v1511-local-addendum)
11. [Historical addenda — v1.5.6 through v1.5.10](#historical-release-addenda)

---

## 1. Architecture overview

The current userscript runs at `document-start` on every path of the two exact hosts `search.brave.com` and `safe.search.brave.com`. This allows it to start before Brave's same-document transition from Search results into Ask; the Export button is intentionally visible on Search pages and uses the Ask conversation currently shown in that tab. It observes page traffic and installs its fetch, XHR, and clipboard-write taps before the page's own JavaScript executes:

| Interceptor | Purpose |
|---|---|
| `window.fetch` wrapper | Taps streaming and state responses |
| `XMLHttpRequest` wrapper | Backup for browsers/contexts where fetch isn't used |
| Clipboard write tap | Captures text from `clipboard.writeText`, `.write`, and `execCommand('copy')` |

Intercepted data is reduced into a `window.__ABX` object:

```js
{
  convs: {
    "<conversation-id>": {
      turns: [ { index, question, answerMd, citationsById, augmentations, ragUrls, followups, usage } ],
      updatedAt: 1732…
    }
  },
  lastSeenAt: 1732…,
  chunks: 42
}
```

At export time, `abxBuildVisibleConversation()` reads raw question text from the DOM, obtains each visible assistant answer through Brave's Copy button (with the existing fallback), then matches that answer to captured API candidates by normalized question and whitespace-normalized answer text. This selects the answer version currently displayed after regeneration. A verified, unambiguous match supplies captured answer text and formal Sources; Auto retains unmatched visible text without unverified Sources, API only fails closed when a non-empty visible answer cannot be verified, and Clipboard uses visible copied text while retaining Sources only for verified matches. The user-question body is never replaced by its normalized matching key.

---

## 2. Ask Brave internals

### 2.1 Endpoints used

| Endpoint | Method | Purpose |
|---|---|---|
| `/api/tap/v1/new` | GET | Create conversation, returns id |
| `/api/tap/v1/stream` | GET | **Main answer stream (NDJSON, not SSE)** |
| `/api/tap/v1/stream_multimodal` | POST | Image-mode answers |
| `/api/tap/v1/run_tool` | POST | Auxiliary tool results (news, videos, etc.) |
| `/api/tap/v1/get_current_state` | GET | Full conversation replay on page load |
| `/api/tap/v1/has_current_state` | POST | Check which conversation ids have server state |

All requests carry a per-conversation `symmetric_key` and per-request `nonce` + `sig` (HMAC). The script never forges these — it only clones responses the page already fetched.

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

**Rule:** key every event by the **stream URL's `id=` param** (not by `evt.conversation`). At export, `abxRelevantConversations()` prefers a data-bearing bucket matching the direct URL conversation id; if it has no data, it may match a stored bucket by the first normalized question. Visible-answer candidates older than 12 hours are ignored. Do not merge arbitrary buckets solely by recency.

### 2.4 Questions are not in the live stream

The live `/stream` response contains no `user` event. For live-asked questions, the DOM (`.message.user .user-bubble`) is the only source. `extractDomQuestions()` returns raw question text from the visible bubble; `abxReadQuestionText()` clones the bubble, removes button/role controls, prefers `.user-bubble-text`, and reconstructs line breaks from text nodes, `<br>`, and block elements. CRLF/CR becomes LF; ordinary spaces, tabs, and line breaks remain intact. The clone is read without mutating Brave's DOM.

**Rule:** raw DOM question text is the exported body. `abxNormQuestion()` is lossy and is used only for conversation identity and matching keys. Captured API `turn.question` is a replay/matching aid, not a replacement export body. Remove “Show more” / “Show less” controls structurally; never remove those words from the question with a suffix regex. See ADR 0031 and `tests/test_question_text.mjs`.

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

The current fetch and XHR wrappers also passively observe same-origin `/api/tap/v1/run_tool` requests for `augment_with_shopping`, associating a response only when its request/signature metadata matches. Requests and responses pass through unchanged; the script does not issue extra requests or scrape retailer pages.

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
| `augment_with_shopping` | `query` | Record augmentation |
| `tool_use` | `name`, `arguments` | Record augmentation |
| `rag` | `queries[]`, `urls[]` | Record context URLs (not cited) |
| `followups` | `followups[]` | Record suggestions |
| `usage` | token counts | Record |

### 4.4 Types to ignore

`text_start`, `thinking_summary`, `reasoning_progress`, `debug_labels`, `search`, `videos`.

---

## 5. Conversation reconstruction

### 5.1 Event → turn mapping

The stream handler keys events by the stream URL's `id=` parameter, not an event's per-turn `conversation` field. A live stream has no `id=` question identity, so `abxLiveCtx()` uses the first normalized visible question for a `live:<question>` bucket and the current question-bubble position for the turn index. When a stream replaces an existing answer at that index, `abxRefreshLiveCtx()` archives the previous answer and its metadata before clearing the slot for the new response.

### 5.2 Conversation and answer-version selection

`abxRelevantConversations()` prefers a data-bearing direct URL conversation bucket; if the direct bucket is absent or empty, it can select a stored bucket by matching the first normalized question. It excludes the `__unknown__` bucket. `abxVisibleCandidates()` considers current and archived answer versions for the normalized question, with a 12-hour freshness bound.

### 5.3 Visible answer → API candidate matching

```text
domQuestions = extractDomQuestions()  // raw visible question bodies
visibleAnswers = copyAIAnswers()      // Brave's visible Copy output
for each non-empty answer at index i:
  candidates = current + archived API versions for normalized question i
  match = candidate whose answer equals visible text after whitespace normalization
  if matching candidates have conflicting citation URL sets, treat as ambiguous
```

No punctuation or Markdown is stripped when comparing answers. If no unique match exists, Auto keeps the visible answer and omits unverified Sources. API only fails closed unless every non-empty visible answer matches. Clipboard keeps the copied visible answer, but formal Sources are still limited to a verified match.

### 5.4 Questions, answer text, Sources, and shopping

The question body comes from the live DOM and is preserved raw, including meaningful newlines and indentation; normalized text is only for identity/matching. The answer body is the visible Copy output unless a verified match supplies the captured API text. Formal Sources are attached from the matched API turn and remain separate from enrichment metadata. Shopping result blocks are associated with the matching answer and projected onto the visible/captured answer text only when the normalized answer match is clear; they are laid out in three columns, not capped at three products.

---

## 6. DOM structure reference

### 6.1 One turn

```html
<div class="tap-round">
  <div class="message user">
    <div class="user-bubble-wrapper">
      <div class="user-bubble">
        <div class="user-bubble-text">Question text</div>
        <!-- Brave may place Show more / Show less controls in the bubble. -->
      </div>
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
| Question bubble | `.message.user .user-bubble` |
| Preferred question text | `.user-bubble-text` inside the bubble; extracted from a clone after structural control removal |
| Question copy button | `button.user-message-action[aria-label="Copy"]` |
| Answer content | `.message.assistant` |
| Answer copy button | `button.tap-round-footer-action[aria-label="Copy"]` |
| All turns | `.tap-round` |

**Warning:** `.tap-round` wraps BOTH question and answer. A naive `querySelector('button[aria-label="Copy"]')` inside `.tap-round` will return the *question's* button, not the answer's. Always specify the class. Question extraction clones the bubble, removes buttons and role-based controls (including nested Show more/Show less UI), then reads `.user-bubble-text`; it never strips those words from the text itself.

---

## 7. Print / pagination rules

These are the current Reading-PDF rules in `buildPrintCSS()`:

| Rule | Purpose |
|---|---|
| `.table-heading-group { break-inside: auto }` | Let long heading/table groups fragment; headings stay with the first table fragment where possible |
| Reading-only `.table-heading-group--short-table { break-inside: avoid-page }` | Keep heading + table groups with 1–8 body rows together when they fit; oversized groups may still fragment |
| Heading `break-after: avoid-page`; following table `break-before: avoid-page` | Keep a table heading with its first table fragment where possible |
| `.table-outer`, `.table-wrapper`, and `table { break-inside: auto }` | Allow multi-page tables to fragment rather than moving an oversized table wholesale |
| `thead { display: table-header-group; break-after: avoid-page }` | Intentionally repeat column headings on later pages and keep them with following rows |
| `tbody` and `tbody tr:first-child { break-before: avoid-page }` | Prevent a header-only start when a following row can be kept with it |
| `tr { break-inside: avoid }` | Keep each ordinary table row together when it fits |
| `h1, h2, h3, h4 { break-after: avoid-page }` | Keep headings with their following content where possible |
| Reading-only `.printed-contents` padding | Inset the print Contents nav from the `#f8fafc` page ground to match the reader gutter; no override in Print-friendly or standalone CSS |

The print Contents nav is a direct `<body>` child, outside `.main-content`. Its shared print style had only bottom padding, so its title and rows began at the 0.5in page edge. The v1.5.11 follow-up adds `padding: 1.25rem 1.4rem 0.45rem` in the Reading branch only; see ADR 0032 and `tests/test_reading_content_padding.py`. Other shaded Reading components already receive interior padding and were left unchanged.

The repeated table header is intentional. The supplied 4-page Reading PDF confirms an orphan: its page-2 header has no following data row, then the header repeats above page-3 data. The supplied 3-page Print-friendly PDF keeps the page-2 header with a data row and repeats the header on a continued page. The guarded v1.5.11 candidate now adds a Reading-only keep-together class to heading/table groups with 1–8 body rows; larger tables remain fragmentable and retain repeating `thead` headers. This class is emitted only inside `@media print` and no new rule is emitted for Print-friendly or standalone HTML printing. Firefox 150.0.3 headless testing passed with a forced boundary for the short-table group, a 45-row long-table fixture, and an oversized seven-row group; the same regression was rerun successfully in Firefox 153.5.0 ESR. Both long and oversized groups remain fragmentable with repeated headers and rows. The supplied HTML's 7-row group prints together on page 3. The exact header-only page from the supplied PDF was not reproduced by the headless baseline, so the owner subsequently reported that the requested Firefox 150.0.3/Tampermonkey 5.5.0 native validation passed; see `docs/TEST-STATUS.md` for provenance and limits. Preserve the repeating `thead`; no global header suppression or table-wide `break-inside: avoid` is allowed.

**Anti-rule (do not add):**
```css
/* ❌ Can move an oversized table as a unit and create blank pages. */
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

- [ ] Fresh conversation, one turn → export Markdown, standalone HTML, and PDF formats; verify content and Sources
- [ ] Long question with blank lines, tabs, indentation, fences, and literal “Show more” / “Show less” → verify raw body survives and UI controls do not appear
- [ ] Collapsed and expanded question → verify identical exported question body
- [ ] Reading PDF table continues across pages → verify repeated headers have a following row and are not stranded alone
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

<a id="v1511-local-addendum"></a>
## v1.5.11 local addendum — raw question text and PDF follow-up

The published v1.5.10 script is preserved as the immutable input for the local v1.5.11 candidate. The guarded patch preserves meaningful question line breaks, tabs, and indentation while using normalized text only for conversation identity/matching; Brave's Show more/Show less controls are excluded structurally from a clone. It also clears the PDF *load* timeout once the isolated iframe document is validated, before font readiness and `window.print()`. Reading-only print refinements include a keep-together rule for heading/table groups with 1–8 body rows and, per ADR 0032, the missing top/side gutter on the print-only Contents nav. Search-to-Ask host matches, shopping logic/spacing, Sources matching, Print-friendly output, and standalone-HTML print CSS remain unchanged.

- Current candidate: `dev/Ask Brave Chat Exporter-1.5.11-question-text-pdf-timeout-reading-table.js` — 194,086 bytes; SHA-256 `14ff380efc8087e9aef44613c13996dcc6fbd0e025420f11fbe31745a6d9aa66`.
- Local versioned artifact: `release-staging/Ask Brave Chat Exporter-1.5.11.js` — byte-identical; private staging, not a public upload or published release.
- Superseded table-pagination-only candidate/stage: `archive/release-history/v1.5.11-question-text-pdf-timeout-reading-table-only/` — both SHA-256 `cf1f2a2de495af5e82be93abb00e32ee90f8154cedb7536bd53dd77e7d459698`. Superseded timeout-only pair: `archive/release-history/v1.5.11-question-text-pdf-timeout-only/` — both SHA-256 `bed1c8d05a0b8d099c6f988c083446893008a2144c0c8eeb9eb44a4e823263b6`; earlier question-text-only pair: `archive/release-history/v1.5.11-question-text-only/` — both SHA-256 `45c124d77969dfbbac916ff2dd89989d3c7187840ecb73fce488270623fb285b`.
- Guarded build files: `patcher/gen-question-text-v1.5.11.py`, `patcher/question-text-v1.5.11.data.json`, and `patcher/apply-question-text-v1.5.11.js` (twelve exact-source patch entries).
- Assistant-run offline tests: question text/Markdown 11/11, answer/Sources 15/15, shopping/diagnostics 6/6, copy-label/metadata, timeout lifecycle mock, JavaScript syntax, patcher validation, Python generator/test compilation all pass.
- `tests/test_reading_table_pagination.py` passes in headless Firefox 150.0.3 and was rerun successfully in Firefox 153.5.0 ESR with A4 portrait, 0.5in margins, backgrounds on. It evaluates the candidate's actual wrapper and print-CSS functions. A 7-row table placed at a forced boundary stays with its heading/header; a 45-row table fragments across pages with repeated headers on pages 2–6, each accompanied by data, and all rows present once. The test includes the eight-row threshold and verifies no rule in Print-friendly/standalone profiles.
- `tests/test_reading_content_padding.py` passes in headless Firefox 153.5.0 ESR under the same A4/0.5in/background-on settings. It compares a no-gutter control, Reading, and Print-friendly PDFs using PDF text coordinates: the Contents starts at x=36pt in the control and Print-friendly profile, versus x=52.8pt in Reading; the Reading title moves down 15pt. The test checks that standalone CSS has no Reading-only rule. This assistant-run headless check is distinct from the owner's 2026-10-25 report that the requested Firefox 150.0.3/Tampermonkey 5.5.0 native validation passed; the exact post-check settings were not restated.
- The supplied HTML printed with the candidate's generated Reading CSS and short-table class as four pages; its seven-row group is together on page 3. With the same CSS without the class, the table spans pages 2–3; both headers contain data. Headless baseline did not reproduce the exact header-only page in the supplied PDF, so the target behavior is validated but owner confirmation in the native Firefox/Tampermonkey route is still needed.
- The owner reports manual Brave testing of the earlier pre-bump question-fix candidate: collapsed and expanded questions export identically; Sources, HTML, Reading PDF, and Print-friendly PDF work. Do not represent that as testing the exact version-bumped v1.5.11 file.
- The owner-supplied active script reports `@version 1.5.11` and its raw hash exactly matches the pre-timeout question-text candidate. `tests/test_pdf_preview_timeout.mjs` passes a mocked long-print-wait case and fails on the archived timeout-only predecessor. The owner reports the updated timeout fix works; exact post-fix conditions were not detailed.
- The dimming overlay is controlled by `startExport()` and remains while it awaits the print flow; it reflects a pending export and is not the load-timeout cause. The timer correction does not shorten overlay duration while Firefox's print call is active.

The GitHub release page lists v1.5.10 as published on 2026-10-24. No remote GitHub or Greasy Fork action was performed by the assistant. See ADR 0031 and `docs/TEST-STATUS.md` for test provenance.

---

<a id="historical-release-addenda"></a>
## Historical addenda — v1.5.6 through v1.5.10

These release notes preserve the implementation context that followed the original v1.5.2 technical
reference. They are concise historical summaries; the private development changelog, ADRs, and test-status
record remain the source for complete provenance. Superseded behavior must not be treated as current.

### v1.5.6 — internal, unpublished

Fixed document-start button initialization, question pairing for long prompts, TOC anchor reuse, and
font-slider targeting. The historical build preferred an API question for replayed turns and used the DOM
as a fallback; ADR 0031 now clarifies the current raw-DOM-body and matching-only normalization contract.

### v1.5.7 — superseded, unpublished

Added the approved type defaults/role sliders, Nord code surfaces and syntax highlighting, persisted
Auto/Light/Dark theme control, targeted contrast fixes, and print typography/pagination refinements.

### v1.5.8 — superseded draft, unpublished

Added combined Markdown/HTML/PDF selection, a CSP-safe PDF preview, clickable Contents links, profile-specific
Reading and Print-friendly styling, and print layout refinements. The pagination decision intentionally uses
repeated `<thead>` headers, fragmentable long tables, row-level keep-together rules, and a heading kept with
the first table fragment; a table-wide `break-inside: avoid` is prohibited. See ADR 0020 and the current
Section 7 rules above.

### v1.5.9 — published 2026-10-22

The exporter selects the answer version visibly copied from Brave, verifies it against current/archived API
candidates, and attaches formal Sources only when the answer match is unambiguous. Shopping results are
captured passively from Brave's existing `/run_tool` traffic and rendered at their answer positions, separate
from Sources. The three-column layout is not a three-product cap; the exporter does not scrape retailer
pages or verify prices. Markdown shopping spacing, Safe Search, localized Copy labels, and pinned Markdown
rendering dependencies were carried forward.

### v1.5.10 — published 2026-10-24

Added the exact host-wide Search matches `https://search.brave.com/*` and
`https://safe.search.brave.com/*` and bumped both userscript and diagnostics versions so managers can offer
the update. Search-result page visibility is intentional to support same-document Search-to-Ask navigation.
No polling, Ask-only gating, wildcard hosts, or route watcher was added. The v1.5.10 public artifact is the
immutable input to the local v1.5.11 question-text candidate.

---

*End of technical reference.*
