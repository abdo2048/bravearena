# Glossary

Domain vocabulary. Use these terms exactly — if a term you need is missing, add it rather
than inventing a synonym.

## Ask Brave internals

| Term | Meaning |
|---|---|
| **Ask Brave** | The AI answer product at `search.brave.com/ask`. A SvelteKit SPA. |
| **conversation** | One chat thread. Identified by a 40-hex-char id in `?conversation=`. |
| **turn** | One question + one answer inside a conversation. Indexed from 0. |
| **TAP** | Brave's internal name for the Ask pipeline; visible in its API paths (`/api/tap/v1/…`). |
| **stream** | `POST /api/tap/v1/stream` — the NDJSON event stream carrying one answer. |
| **state** | `GET /api/tap/v1/get_current_state?id=…&symmetric_key=…` — the full replayable conversation. Both `id` and `symmetric_key` are needed; the key lives in the URL fragment. |
| **NDJSON** | Newline-delimited JSON. One event per line. **Not** SSE — split on `\n`. |
| **`text_delta`** | Stream event carrying a chunk of answer text. |
| **`inline_entity`** | Stream event naming a word Brave underlines; arrives *separately* from the text and must be injected back in. |
| **`augment_with_inline_citation`** | Stream event carrying one citation (`url`, `title`, `snippet`, `favicon`). Citations never arrive inside the answer text. |
| **`ctx.convId`** | The conversation id we derive from the *stream URL*. Authoritative; `evt.conversation` is not reliable. |
| **`.llm-output`** | Brave's container for a rendered answer. Its stylesheet is the source of truth for the divider model (ADR 0013). |
| **`.user-bubble`** | The question bubble. Contains `.user-bubble-text` (full text, visually clamped by `line-clamp-4`) and, for long questions, a `.user-bubble-toggle` button labelled "Show more". |
| **`.tap-round`** | One rendered Q+A round in the DOM. |
| **Show more** | Brave's expand affordance. A UI control, not part of the question. Strip it. |

## This script

| Term | Meaning |
|---|---|
| **`__ABX`** | `window.__braveExporterData` — the captured-state store. `{ convs, lastSeenAt, chunks }`. |
| **`__unknown__`** | The bucket captures land in when the conversation id could not be parsed. Such turns have no question and can never be matched. Currently warned about, not recovered. |
| **API mode** | Export built from captured stream/state data. Preferred. |
| **clipboard mode** | Fallback: the script triggers the page's own Copy button and reads the *write* side of the clipboard. Used when API coverage is incomplete. |
| **Auto mode** | The default. Uses API data when coverage is complete, otherwise re-captures via clipboard (ADR 0011). |
| **coverage** | `conversation.apiTurnCount` vs the number of DOM questions. Judged by turn count, not message count. |
| **clipboard-write tap** | Wrapping `clipboard.writeText` / `.write` / `execCommand('copy')` to observe what the page copies. We never *read* the clipboard — Firefox gives no user activation for `readText`. |
| **slug** | A URL-safe anchor id derived from heading text. **One function: `abxSlug()`.** Two of them was the bug (ADR 0016). |
| **divider model** | Brave's rule for the line before an answer heading: CSS `border-top` by default, with three exceptions (ADR 0013). |
| **type token** | A `--text-scale-*` CSS custom property. The only place heading sizes may be defined (ADR 0017). |
| **patch entry** | One `{label, find, replace}` object in `patcher/patch-vX.data.json`. The unit of change. |

## Process

| Term | Meaning |
|---|---|
| **ADR** | Architecture Decision Record, in `docs/decisions/`. Append-only; supersede, never edit. |
| **invariant** | A rule in `docs/INVARIANTS.md` that every change must preserve. |
| **handoff** | `docs/handoff/<date>.md` — where a session stopped, including what it did **not** verify. |
| **evidence** | A saved artifact in `evidence/` that an ADR cites. Do not delete. |
| **planted conversation** | Test fixture state injected into `__ABX` and the DOM instead of creating a real conversation, because Ask Brave bot-checks automated submissions. |
