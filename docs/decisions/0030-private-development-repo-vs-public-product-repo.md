# ADR 0030 — Separate the private development repo from the public product repo

**Status:** Accepted — 2026-10-24 (repository roles clarified by project owner)  
**Decision owner:** Project owner  
**Supersedes:** Repository-destination ambiguity in older handoffs and the local-workspace boundary descriptions in ADRs 0026–0027. Their historical context remains unchanged; this ADR does not supersede their public-content/editorial rules.

## Context

Earlier handoff text incorrectly treated `abdo2048/bravearena` as the downloaded public repository. The project owner clarified that `bravearena` is the private development repository where future AI-assisted work should happen, while `abdo2048/Ask-Brave-Chat-Exporter` is the separate public product repository.

The Arena workspace is a local packaging wrapper with `private_development/` and `public_repo/` directories; it is not itself the public product repository. The prior confusion led some instructions to send the five public files to the wrong destination.

## Decision

- `abdo2048/bravearena` is the **private development repository** and the place for future AI-assisted development.
- `abdo2048/Ask-Brave-Chat-Exporter` is the **public product repository**.
- In the Arena workspace, `private_development/` holds the development-tree payload. For a private sync, copy its **contents** to the root of the `bravearena` clone; do not nest the files under another `private_development/` directory.
- Keep the whole `public_repo/` handoff package as a separate private staging directory at the root of `bravearena` so a future AI session can inspect the reviewed public files, release attachment, checksums, and owner instructions.
- For a public update, copy only the **contents** of `public_repo/Ask-Brave-Chat-Exporter/`—exactly five files—to the root of the public `Ask-Brave-Chat-Exporter` clone. Never copy the enclosing folder or the private development tree to the public repository.
- `public_repo/For User Only/` may remain in private `bravearena` as release-preparation material. It must never be copied to or committed in the public product repository. Its versioned `.js` is attached to the public GitHub Release separately.
- Do not copy the Arena wrapper's `.git`, Arena session metadata, external user uploads, or raw user data into `bravearena`. Omit `archive/chat-logs/` from a new private sync and review `evidence/` before including any specific sanitized fixture. Detailed guidance is in `docs/playbooks/private-development-repo.md`.
- This repository-layout decision grants no permission for the assistant to commit, push, upload, publish, or modify either remote. Those actions remain owner-managed.

## Consequences

- Future AI agents start at the root of private `bravearena` and read `AGENTS.md`.
- Private development history and the exact release handoff remain available in the private repository without exposing them in the public product repository.
- The existing v1.5.9 public release/tag remains unchanged; the v1.5.10 public release steps remain separate and owner-managed.
- ADRs 0026–0027 remain append-only historical records. Current file-transfer instructions are maintained in `docs/playbooks/private-development-repo.md` and `docs/playbooks/public-repo.md`.
