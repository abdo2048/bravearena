# ADR 0026 — Separate private development from the public export

**Status:** Accepted — 2026-10-22
**Decision owner:** Project owner

## Context

The public-facing README and staged changelog mixed released information with unpublished drafts and internal status notes. The owner clarified that v1.2 (2025-12) and v1.5.2 are the existing public releases; v1.5.3–v1.5.8 were private development or temporary issue-test builds. The final v1.5.9 release is being prepared locally.

The owner also requested a clear distinction between testing performed in the assistant workspace and testing reported by the project owner, and a clean local folder for the files intended for public use.

## Decision

- Keep the existing private Git checkout metadata at `/home/user/arena/.git`.
- Keep all project development materials in `/home/user/arena/private_development/`: source and candidate scripts, unpublished builds, tests, patchers, evidence, internal notes, handoffs, and the complete development changelog.
- Keep `/home/user/arena/public_repo/` as a curated upload folder, not a separate Git clone. It contains only the agreed public root files and a separate versioned release asset.
- Never publish or push the parent folder. The owner uploads only the listed root files from `public_repo/`; the versioned asset is attached to the GitHub Release separately.
- The public changelog lists only actual public releases plus the new release being prepared: v1.2 (2025-12), v1.5.2, and v1.5.9. Unpublished intermediate versions remain in the private development changelog.
- Public materials receive an editorial/security pass before each release. They must not contain internal drafts, private test logs, local paths, candidate/not-published status labels, or unpublished version entries.
- Test records distinguish assistant-run results from project-owner-reported results. A check not independently run by the assistant is not a failure and must not be described as an owner test unless the owner reports it.

## Consequences

- The root `public_repo/` directory is the transfer boundary; it is not a safe replacement for the private parent Git repository.
- `private_development/docs/DEVELOPMENT-CHANGELOG.md` retains the full version history. `public_repo/CHANGELOG.md` contains only public-facing release summaries.
- The public v1.5.9 README may state that the owner reports the final script tested and all tests passed; internal `docs/TEST-STATUS.md` records provenance and the exact assistant-run checks separately.
- No commit, push, or publication is implied by staging files. The owner publishes manually.
