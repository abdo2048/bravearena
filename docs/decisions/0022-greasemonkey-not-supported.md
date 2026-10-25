# 0022 — Greasemonkey is not a supported target

**Status:** Accepted by the owner, 2026-10-17. This supersedes ADR 0004's support decision; the technical findings in ADR 0004 remain historical evidence.

## Context

The owner has decided to drop Greasemonkey support. Maintaining a dedicated partial-support promise, banner, fallback explanation, and release checklist is not a project goal. Earlier experiments established that the API-capture bridge did not work in the tested Greasemonkey/Firefox environment, but the project does not need to keep investing in that manager.

Violentmonkey has been tried and appears to work. The exact manager/browser/version combinations for either intended manager have not yet been established as a complete compatibility matrix. Historical documentation saying “Full” must not be read as blanket certification.

## Decision

- Greasemonkey is **unsupported**. Do not advertise it as full or partial support, require it in release tests, or pursue a Greasemonkey-specific bridge.
- Tampermonkey and Violentmonkey remain the intended manager targets. State compatibility only for manager/browser/version combinations actually tested; do not infer full cross-browser support from one successful smoke test.
- Keep generic capture fallbacks where they are useful for non-manager-specific cases. Their presence is not a promise that Greasemonkey works.
- Do not identify a manager solely by whether `window.fetch` can be reassigned. If API capture is unavailable, report the capture limitation generically rather than naming a manager without reliable identification.

## Consequences and migration

- Update current user-facing documentation, project invariants, diagnostics, support checklists, and issue templates. Preserve ADR 0004 and older ADRs as historical records; do not rewrite them.
- The checked-in userscript still contains the old Greasemonkey-specific warning/banner. This documentation decision does not silently change that script. Replace it with a generic capture warning in a separate, tested userscript patch before describing runtime messaging as updated.
- Record the exact browser, manager, and version for each real-manager smoke test. Browser automation that injects the script directly is not a substitute for a userscript-manager test.
