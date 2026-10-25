# Development and public-release hand-off — v1.5.11

**Status (2026-10-25):** v1.5.10 remains the latest versioned release. The owner has published an edited README to public `main`; the current 250-line, 18,335-byte file is synchronized locally at `/home/user/arena/public_repo/Ask-Brave-Chat-Exporter/README.md` (SHA-256 `b2025c55c88013f0709d8476d8d8e2585ceb805c890d00b08c164eb66889e243`). The remaining v1.5.11 release asset, GitHub release draft, and Greasy Fork Markdown description remain locally staged. The owner reports the requested Firefox 150.0.3 / Tampermonkey 5.5.0 Reading-PDF check passed and supplied an exported PDF; exact sub-checks/settings were not itemized. The assistant made no remote write; the README publication was owner-managed.

## The two repositories

- **Private development:** [`abdo2048/bravearena`](https://github.com/abdo2048/bravearena) — future AI-assisted work and private staging.
- **Public product:** [`abdo2048/Ask-Brave-Chat-Exporter`](https://github.com/abdo2048/Ask-Brave-Chat-Exporter) — only reviewed public-root files and release assets go here.

The Arena workspace uses sibling directories `private_development/` and `public_repo/`; these are not separate Git clones. The private `public_repo/` staging directory must retain exactly two folders: `Ask-Brave-Chat-Exporter/` and `For User Only/`.

## Five files for the public repository root

The owner has already published the edited README, and the local copy matches current `main`. When the owner is ready, review and sync only public-root files that are not already current; do not replace the published README with an older copy.

| File | Purpose |
|---|---|
| `README.md` | User-facing install, feature, compatibility, safety, and test information; now follows the supplied Greasy Fork description's section structure. |
| `CHANGELOG.md` | Public-facing v1.5.11 release summary plus published release history. |
| `TECHNICAL.md` | Public v1.5.11 implementation and privacy overview; no private paths or handoff notes. |
| `LICENSE` | Unchanged CC0 license copy, byte-identical to the existing public license. |
| `Ask-Brave-Chat-Exporter.js` | Stable install/update alias, `@version 1.5.11`. |

The staged stable script is byte-identical to `private_development/release-staging/Ask Brave Chat Exporter-1.5.11.js`, SHA-256 `14ff380efc8087e9aef44613c13996dcc6fbd0e025420f11fbe31745a6d9aa66`.

## Separate release / Greasy Fork materials

Never copy `public_repo/For User Only/` to the public repository or commit it there. It contains private preparation materials:

- `Release Assets/Ask Brave Chat Exporter-1.5.11.js` — versioned asset to attach to the new GitHub release, not commit as a root file.
- `GITHUB-RELEASE-v1.5.11.md` — owner-only release draft, form values, and owner-reported native-PDF verification result.
- `GREASYFORK-DESCRIPTION-v1.5.11.md` — Markdown description draft adapted from the owner-supplied Greasy Fork file. It is for Greasy Fork only, not the GitHub root.
- `SHA256SUMS.txt` — checksums for the five public-root files and both versioned release assets.

The old v1.5.10 GitHub release draft and asset remain as history. The existing v1.5.10 public release/tag/asset must remain unchanged.

## Owner-managed steps

1. Retain the owner-reported native pass for Firefox 150.0.3 / Tampermonkey 5.5.0. If the guarded source changes after this report, repeat the Reading Contents, table/repeated-header, Print-friendly, and timeout checks before release.
2. The README is already published by the owner and the local copy matches current `main`. Do not replace it with an older copy; review and sync only public-root files that are not already current, then confirm stable-script metadata and URLs.
3. Commit/push the public root files when ready; create a new GitHub release/tag `v1.5.11` targeting `main`, previous tag `v1.5.10`, and attach only the versioned v1.5.11 `.js` asset.
4. Update Greasy Fork with the same v1.5.11 source/version and the matching description draft. Keep GitHub and Greasy Fork versions aligned.
5. Verify the stable raw script, Greasy Fork source, and GitHub release asset are all the intended v1.5.11 bytes. Then update private state/handoff records.

All remote actions belong to the owner. The assistant performed none.
