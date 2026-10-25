# ADR 0025 — Provide a stable raw userscript install and update URL

**Status:** Accepted — 2026-10-21
**Decision owner:** Project owner

## Context

The earlier GitHub instructions used a versioned release asset. The owner requested a stable raw-script URL for installation and updates, and later clarified that published script filenames should omit `.user` and end in `.js`. The `.js` URL is stable for metadata-based updates, but a direct click-to-install prompt may vary by browser and userscript-manager behavior.

## Decision

- Keep a stable public root alias at `Ask-Brave-Chat-Exporter.js` and replace its contents with the latest released script whenever a release is published.
- Use `https://raw.githubusercontent.com/abdo2048/Ask-Brave-Chat-Exporter/main/Ask-Brave-Chat-Exporter.js` as the README link, `@updateURL`, and `@downloadURL`.
- Keep a separate versioned `.js` script attached to each GitHub release.
- The README must tell users to use the manager's **Install from URL** or import/paste flow if opening the raw `.js` link does not show an install prompt.
- Test installation and update flows with the intended managers before claiming they are verified.

## Consequences

- The stable URL does not need a versioned path change each release; the script's `@version` must still increase for an update to be detected.
- The `.js` extension may not trigger the same direct-install behavior as the conventional `.user.js` suffix in every manager/browser. Users may need the manager's URL/import flow.
- The stable alias is only current after the public repository is updated. A locally staged file is not a public release.
- Existing installations whose metadata still points to the previous `.user.js` alias will not follow the renamed `.js` URL; those users need to reinstall from the new link unless that old endpoint is separately retained.
- The current manager flow has not been tested in this workspace.
