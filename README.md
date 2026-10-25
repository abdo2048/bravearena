# Ask Brave Chat Exporter — private development project

This tree is the **development project** for the private GitHub repository [`abdo2048/bravearena`](https://github.com/abdo2048/bravearena). The separate public product repository is [`abdo2048/Ask-Brave-Chat-Exporter`](https://github.com/abdo2048/Ask-Brave-Chat-Exporter).

## Where the files go

In the Arena workspace, the project tree is under `private_development/`, while its sibling `public_repo/` folder holds the release handoff. When syncing to the private `bravearena` repository:

1. Copy the **contents** of `private_development/` into the root of the downloaded `bravearena` clone. Do not nest this tree under a `private_development/` directory.
2. Copy the whole sibling `public_repo/` folder into `bravearena/` as a separate **private staging** directory. It contains exactly two subfolders: `Ask-Brave-Chat-Exporter/` and `For User Only/`.
3. Keep the downloaded clone's own `.git` metadata. Do not copy the outer Arena workspace or `/home/user/arena/.git`.

The private repo is where future AI-assisted development should happen. Read `AGENTS.md` there first.

## Public release boundary

`bravearena` is not the public product repository. To prepare the public repository, copy only the **contents** of `bravearena/public_repo/Ask-Brave-Chat-Exporter/` into the root of the public `Ask-Brave-Chat-Exporter` clone. Those are the five public files (README, CHANGELOG, TECHNICAL, LICENSE, and stable `.js`). Never copy the enclosing folder, `For User Only/`, private development files, or this workspace into the public repository. The versioned `.js` in `For User Only/Release Assets/` is attached to the public GitHub Release separately and is not committed to the public repository.

Detailed, version-specific steps are in `docs/playbooks/private-development-repo.md`, `docs/playbooks/public-repo.md`, and `public_repo/For User Only/GITHUB-RELEASE-v1.5.10.md`.

## Current release work

- Public v1.5.9 remains the latest published release. New release v1.5.10 is staged locally with the Search-to-Ask fix and version bump.
- Candidate: `dev/Ask Brave Chat Exporter-1.5.10-shopping-diagnostics.js`; finalized versioned script: `release-staging/Ask Brave Chat Exporter-1.5.10.js`; stable alias: `release-staging/Ask-Brave-Chat-Exporter.js`.
- Public-ready files and release materials are in the sibling `public_repo/` staging folder.
- No commit, push, Greasy Fork update, GitHub release, upload, or issue reply has been performed from this workspace.

## Development history and evidence

- `docs/DEVELOPMENT-CHANGELOG.md` retains the version-by-version engineering history.
- `docs/STATE.md`, `docs/NOTES.md`, `docs/handoff/`, `docs/decisions/`, and `docs/TEST-STATUS.md` preserve project-specific context and test provenance.
- `dev/`, `patcher/`, `releases/`, `release-staging/`, `review/`, `tests/`, and `tools/` are project files useful for future development and reproducible builds.
- `archive/` contains both useful historical builds and old chat-workspace transcripts; the private-repo upload guide says which material to omit.
- `evidence/` contains mixed generated and user-derived review material. Do not upload it wholesale; include only reviewed, sanitized fixtures needed for a specific task.
- User uploads kept outside the workspace remain outside the project and are not moved or modified.
