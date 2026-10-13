# 0002 — Tap the clipboard write side, not the read side

**Status:** Accepted (2026-09)

## Context

The v1.2 exporter reads the clipboard: click the Copy button on a message,
then call `navigator.clipboard.readText()`. This works in Chrome for short
conversations.

It fails in Firefox for two reasons:

1. `navigator.clipboard.readText()` requires transient user activation. The
   first `await` inside the export loop consumes that activation, so only
   the first read succeeds. Every subsequent read throws
   `NotAllowedError: Clipboard read request was blocked due to lack of
   user activation`.
2. When the tab loses focus (e.g. the download dialog opens), activation is
   cleared entirely.

Attempts to work around this by chunking reads (3 per user gesture, then a
retry ladder) still hit the wall because the fundamental constraint is that
each read needs its own activation.

## Decision

Stop reading the clipboard. Instead, patch the *write* side so that
whatever the page writes is captured before Firefox has a chance to reject
the write:

- Patch `navigator.clipboard.writeText` to record the text.
- Patch `navigator.clipboard.write` (ClipboardItem) similarly.
- Patch `document.execCommand('copy')` for the older path.
- Swallow the promise rejection the original write returns — Brave's own
  Copy button doesn't `.catch()`, so the rejection surfaces as console
  noise; the swallow is cosmetic and safe.

The script then clicks each Copy button and waits for the captured text to
appear in `__ABX_CLIP`.

## Consequence

- Firefox works. No user-activation dependency.
- Chrome and Tampermonkey continue to work unchanged.
- The clipboard is never read, so no permission prompts and no reading
  whatever else the user happened to have on their clipboard.
- The fallback for a missing copy button is DOM text extraction, not a
  clipboard read.
