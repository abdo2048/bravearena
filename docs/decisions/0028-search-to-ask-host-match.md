# ADR 0028 — Match Brave Search hosts for Search-to-Ask navigation

**Status:** Accepted — 2026-10-24  
**Decision owner:** Project owner

## Context

Public issue #10 reported that the Export button was missing when a user started on Brave Search results and used a follow-up to enter Ask, including on v1.5.9; direct `/ask` worked. The v1.5.9 metadata matched only `/ask*`. When Brave changes the view through same-document SPA navigation, the userscript does not get a new match/start event for the destination route. In the owner's test, a `window` marker persisted across the transition, confirming that the document was reused.

## Decision

Use exactly these two userscript matches:

```text
// @match        https://search.brave.com/*
// @match        https://safe.search.brave.com/*
```

The script may run and show the Export button on search-result pages before Ask opens; this visibility is intentional. Do not add route polling, Ask-only visibility gating, or a broad `https://*.brave.com/*` match. Preserve all existing capture/export behavior and the shopping-Markdown spacing fix. Keep `@version` at `1.5.9`; stage the correction for the existing published v1.5.9 release rather than creating a version or tag.

## Verification provenance

The project owner reports testing both exact hosts and verifying the initial search answer and follow-up export, matched Sources where available, direct `/ask`, Back/Forward, an older sidebar conversation, New Conversation, no duplicate button, and Safe Search. These are owner-reported manual checks, not assistant-run browser tests. Assistant-run static tests and artifact checks are recorded separately in `docs/TEST-STATUS.md`.

## Consequences

- The userscript starts on both supported search hosts before a same-document Search-to-Ask transition, so a refresh is not needed to initialize it.
- The Export button is visible on search pages as well as Ask pages by design.
- Only the two named Brave Search hosts are covered; other `brave.com` subdomains are not.
- The correction changes metadata scope only; exporter capture, rendering, and export behavior are otherwise unchanged.
- No remote repository or release action is authorized or performed by this decision.
