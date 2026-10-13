# 0001 — The stream is NDJSON, not SSE

**Status:** Accepted (2026-09)

## Context

The first implementation of the API capture path assumed the response from
`/api/tap/v1/stream` was Server-Sent Events — `data: {...}` framed, one
event per `\n\n` block. This is what the browser's EventSource API expects,
and what most streaming endpoints use.

Live captures of Brave's stream showed something else. The body begins with
`{"type":"text_start"}`, not `data: {`. There are no `data:` prefixes
anywhere. Events are separated by a single `\n`, not `\n\n`.

The SSE-style parser was silently discarding every frame: `__ABX.chunks`
would increment (because the parse function was called on every `\n\n`
block), but `__ABX.convs` stayed empty because no line inside any block
started with `data:`.

## Decision

Parse the stream as newline-delimited JSON:

1. Split the buffer on `\n` (after normalising `\r\n` → `\n` and `\r` → `\n`).
2. Strip an optional `data:` prefix from each line, in case Brave ever
   changes format back to SSE.
3. Skip empty lines and `[DONE]` markers.
4. `JSON.parse` each remaining line as one complete event.

## Consequence

- The parser accepts both NDJSON and SSE. NDJSON is the fast path.
- The `__ABX.chunks` counter increments per complete line, which matches the
  semantics it always intended (chunks of the stream, not chunks of the
  SSE framing).
- This is the single most important fact about the capture pipeline. Any
  future reader should treat "it's NDJSON" as a premise, not a guess.
