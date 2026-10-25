# ADR 0024 — Pin the Marked userscript dependency for v1.5.9

**Status:** Accepted — 2026-10-21
**Decision owner:** Project owner

## Context

The userscript previously loaded Marked from a floating jsDelivr URL. Local export tests used Marked 15.0.12. A floating dependency can change independently of this repository and make the same script behave differently over time.

## Decision

Pin the userscript `@require` to `https://cdn.jsdelivr.net/npm/marked@15.0.12/marked.min.js` for the v1.5.9 release candidate. Keep the existing Highlight.js pin. Do not bundle a separate copy of Marked in this release.

## Consequences

- Users receive the version used by the local test harness instead of whichever Marked version is current at install time.
- Pinning reduces dependency drift; it does **not** sanitize exported HTML or make user-authored HTML safe.
- Any future dependency update needs a separate review and regression run.
