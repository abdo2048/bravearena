# Private development repository upload guide

**Destination:** the private development repository [`abdo2048/bravearena`](https://github.com/abdo2048/bravearena). This is the working repository for future AI-assisted development. It is distinct from the public product repository [`abdo2048/Ask-Brave-Chat-Exporter`](https://github.com/abdo2048/Ask-Brave-Chat-Exporter).

**Status:** local preparation only. No commit, push, or remote edit has been made from this workspace.

## Recommended repository layout

The Arena workspace is a wrapper around two project folders:

- `private_development/` is the development-tree payload.
- `public_repo/` is the public-release handoff package.

In `bravearena`, place the **contents** of `private_development/` at the repository root—not inside a nested `private_development/` folder. Copy the sibling `public_repo/` folder into the root as a private staging directory. Keep the downloaded/cloned `bravearena` repository's own `.git` metadata; do not copy `/home/user/arena/.git` or the outer Arena workspace as a whole.

The resulting private repository should have project instructions and source directories at its root (`AGENTS.md`, `README.md`, `docs/`, `dev/`, `patcher/`, `tests/`, and related folders), with `public_repo/` as a separate staging directory. Future AI agents should start at the `bravearena` root and read `AGENTS.md`.

## What to include in `bravearena`

Copy the project-specific development tree from `private_development/`, preserving its relative layout. This includes the current source/candidate, guarded patchers, prior release baselines needed for reproducible builds, tests, tools, project documentation/ADRs/handoffs, and the current release-staging outputs. Also copy the whole `public_repo/` staging folder so a future session can inspect the exact public files, release attachment, checksums, and owner instructions. In this **private** repository, `public_repo/For User Only/` is private release-preparation material and may remain tracked; it is not for the public product repository.

| Arena workspace source | Destination in private `bravearena` | Handling |
|---|---|---|
| `private_development/AGENTS.md`, `CLAUDE.md`, `GLOSSARY.md`, `README.md` | Repository root | Include; AI instructions and vocabulary must be at the root. |
| `private_development/dev/`, `docs/`, `patcher/`, `releases/`, `release-staging/`, `review/`, `tests/`, `tools/` | Same relative paths from repository root | Include; these are project source, build, test, release-baseline, and engineering-history materials. |
| `private_development/archive/legacy-builds/`, `private_development/archive/release-history/` | `archive/legacy-builds/`, `archive/release-history/` | Include curated prior script builds and release snapshots. |
| `private_development/archive/chat-logs/` | None | Omit; these are old assistant/chat-workspace transcripts, not project source. |
| `private_development/evidence/README.md` | `evidence/README.md` (optional) | Safe index/context if useful; do not copy the evidence payload wholesale. |
| Reviewed/sanitized fixture(s) from `private_development/evidence/` | Same relative path | Include only when needed for a specific test and approved after privacy review. |
| Entire sibling `public_repo/` | `public_repo/` at repository root | Include as private release staging; preserve its two-folder layout. |
| Files outside `/home/user/arena/` or Arena-only metadata | None | Do not copy. Keep the target clone's `.git`. |

Before copying/committing, apply these privacy exclusions:

- Do not copy user uploads kept outside the Arena workspace. They have not been moved or modified by this work.
- Do not add `archive/chat-logs/` to the development-repo update. It contains old AI/chat-workspace transcripts; the project decisions and handoffs preserve the useful engineering context without the conversations.
- Do not copy `evidence/` wholesale. It includes real conversation/API captures, user-submitted PDF/screenshots, and generated review outputs. For current v1.5.11 development the active offline tests do not require those originals. Include `evidence/README.md` as a context/index if useful, and add only a specific, reviewed, sanitized fixture when a future task needs it. `test_pdf_audit_matrix.py` skips its optional supplied-font PDF comparison when those two user-provided fixtures are absent.
- Do not copy credentials, cookies, tokens, browser profiles, Arena system/session messages, caches, virtual environments, `node_modules`, or other machine-specific/generated files.

Keep the local evidence untouched. These exclusions are about what to upload, not permission to delete or move anything from the workspace. If older raw evidence is already in `bravearena`, this plan does not remove it; decide separately before deleting existing remote history.

## What goes to the public product repository

The public repository is **not** `bravearena`. When the owner is ready to publish, open the public `Ask-Brave-Chat-Exporter` repository and copy only the **contents** of `bravearena/public_repo/Ask-Brave-Chat-Exporter/` into that public repository's root. The five files are:

1. `README.md`
2. `CHANGELOG.md`
3. `TECHNICAL.md`
4. `LICENSE` (byte-identical to the existing public license)
5. `Ask-Brave-Chat-Exporter.js` (stable root script)

Do not copy the enclosing `Ask-Brave-Chat-Exporter/` folder. Do not copy `public_repo/For User Only/`, private development files, tests, patchers, evidence, or handoffs to the public repository. Attach `For User Only/Release Assets/Ask Brave Chat Exporter-1.5.11.js` to the new public GitHub Release separately; do not commit it to the public repository. Keep the published v1.5.10 release/tag/asset unchanged. Use `For User Only/GREASYFORK-DESCRIPTION-v1.5.11.md` only as the matching Greasy Fork description draft; do not copy it into the public GitHub repository.

## Manual sync checks

Before committing a private update to `bravearena`, verify that:

- `AGENTS.md` and `README.md` are at the private repository root.
- There is no accidental nested `private_development/` directory.
- `public_repo/` is present as staging and contains exactly `Ask-Brave-Chat-Exporter/` and `For User Only/`.
- No raw uploads or unreviewed evidence were added.
- The Git diff is reviewed; no public repository, Greasy Fork, or release action is implied by this private sync.

For the separate public update, follow `docs/playbooks/public-repo.md` and the current release instructions in `public_repo/For User Only/GITHUB-RELEASE-v1.5.11.md`.
