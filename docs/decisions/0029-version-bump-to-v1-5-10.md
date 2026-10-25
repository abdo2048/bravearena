# ADR 0029 — Bump the Search-to-Ask fix to v1.5.10

**Status:** Accepted — 2026-10-24  
**Decision owner:** Project owner  
**Supersedes:** The no-version-bump / update-existing-v1.5.9 release portion of ADR 0028. ADR 0028's exact host-match and button-visibility decisions remain in force.

## Context

After ADR 0028, the owner prepared a local v1.5.9 correction using the two exact host-wide Search matches. While preparing the corresponding Greasy Fork update, the owner saw Greasy Fork's warning that code changed without an increased `@version` and that existing installs might not receive it. The owner did not save that edit. The owner reports that 16 users had installed the current v1.5.9 script and wants Greasy Fork and GitHub to use the same version number.

The owner had already reported testing the two-host Search-to-Ask runtime correction, including direct Ask, Back/Forward, older sidebar and new conversations, correct answers/Sources, and no duplicate button. Those reports predate the metadata version bump; no separate test of the v1.5.10 file or manager update prompt has been reported.

## Decision

- Retain exactly `https://search.brave.com/*` and `https://safe.search.brave.com/*`; do not use a wildcard for all Brave subdomains.
- Keep the Export button visible on search-result pages before Ask opens. Do not add route polling or Ask-only visibility gating.
- Bump the userscript `@version` and the local diagnostics script-version constant to `1.5.10` so userscript managers can recognize the update.
- Prepare a new GitHub tag/release `v1.5.10`, targeting `main` with previous tag `v1.5.9`. Leave the published v1.5.9 tag/release and its asset unchanged.
- Preserve all v1.5.9 exporter behavior, including answer/Sources matching, shopping rendering, and the shopping-Markdown spacing fix. No unrelated runtime changes.
- All Greasy Fork and GitHub actions remain owner-managed; local preparation is not permission to publish.

## Verification provenance

The project owner reports manual testing of the runtime correction on both supported hosts before the version bump. Assistant-run v1.5.10 offline/static tests are recorded separately in `docs/TEST-STATUS.md`; they do not test the actual Greasy Fork update prompt or live SPA navigation.

## Consequences

- Existing installs can be offered a higher script version, subject to the owner's Greasy Fork and GitHub update actions.
- v1.5.10 is a new release, not an in-place edit of v1.5.9.
- The v1.5.9 no-bump handoff remains preserved privately as historical work; the active handoff and attachment are for v1.5.10 only.
