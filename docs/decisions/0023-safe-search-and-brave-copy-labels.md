# ADR 0023 — Match Brave Safe Search and recognize the supplied Copy labels

**Status:** Accepted — 2026-10-21
**Decision owner:** Project owner

## Context

Some Brave users open Ask Brave on `safe.search.brave.com` rather than `search.brave.com`. Brave's Copy-button `aria-label` also varies by display language. The supplied language table contains 49 locale entries and 34 distinct exact labels; the script already had several legacy labels that should remain supported.

## Decision

- Match both `https://search.brave.com/ask*` and `https://safe.search.brave.com/ask*`.
- Add every distinct Copy label from the supplied table to the exact-label candidate list, retaining existing fallbacks and aliases.
- Keep Brave's language-independent button-class check first, then exact localized labels inside the correct footer, then the existing conservative fallback.
- Test each supplied distinct label against the local `findCopyButton` function. This is string/DOM-stub coverage, not a live test of every Brave localization.

## Consequences

- Safe Search users can load the script without changing sites.
- The script recognizes 49 supplied locale entries through 38 unique fallback strings; repeated translations do not create duplicate candidates.
- New or changed Brave labels still need an issue report and a fixture update. Do not claim a live browser test in every language.
