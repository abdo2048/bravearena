# Public product repository hand-off — `abdo2048/Ask-Brave-Chat-Exporter`

This playbook covers the **public product repository only**. It is not the private development repo `abdo2048/bravearena`. Future AI-assisted development belongs in private `bravearena`; see `docs/playbooks/private-development-repo.md` for the private upload map.

## The two local/workspace layers

In the Arena workspace, `private_development/` contains the development-tree payload and `public_repo/` is its sibling release-staging package. After syncing, the private repo should contain the project tree at its root and the complete staging package in its root-level `public_repo/` directory.

The private repo's root-level `public_repo/` is not a clone of the public repository. Its two folders have different purposes:

- `public_repo/Ask-Brave-Chat-Exporter/` — five reviewed files for the **public repository root**.
- `public_repo/For User Only/` — personal instructions, checksums, the Greasy Fork description draft, and versioned release attachments. This may be stored in private `bravearena`; it must never be copied to or committed in the public repo.

## Files to copy to the public repository root

Open the downloaded public repository `abdo2048/Ask-Brave-Chat-Exporter` in GitHub Desktop. The owner-published README is already current and matches the local copy; do not restore an older README. Sync only public-root files that are not already current, and do not copy the enclosing folder.

| Source file | Destination | Handling |
|---|---|---|
| `public_repo/Ask-Brave-Chat-Exporter/README.md` | Public root `README.md` | User-facing install, feature, compatibility, safety, and testing information; structured to align with the supplied Greasy Fork description. |
| `public_repo/Ask-Brave-Chat-Exporter/CHANGELOG.md` | Public root `CHANGELOG.md` | Public release history and v1.5.11 notes. |
| `public_repo/Ask-Brave-Chat-Exporter/TECHNICAL.md` | Public root `TECHNICAL.md` | Public technical overview; no internal paths or private handoff notes. |
| `public_repo/Ask-Brave-Chat-Exporter/LICENSE` | Existing public root `LICENSE` | CC0 1.0 copy, byte-identical to the existing public license. |
| `public_repo/Ask-Brave-Chat-Exporter/Ask-Brave-Chat-Exporter.js` | Public root stable script | Stable raw install/update alias; metadata version 1.5.11. |

The `LICENSE` is unchanged; the other four files update their public-root counterparts.

## Keep separate; attach one file to the public release

Do not copy `public_repo/For User Only/` into the public product repository or commit it there. Attach only `Release Assets/Ask Brave Chat Exporter-1.5.11.js` to the new GitHub Release `v1.5.11`, not to the repository tree. Release form values/body and the owner-reported native-verification result are in `public_repo/For User Only/GITHUB-RELEASE-v1.5.11.md`.

The Markdown file `public_repo/For User Only/GREASYFORK-DESCRIPTION-v1.5.11.md` is a separate description draft for Greasy Fork. Use it only on the Greasy Fork page; it is not one of the five public GitHub root files. Keep GitHub and Greasy Fork on the same v1.5.11 source/version.

The existing v1.2, v1.5.2, v1.5.9, and v1.5.10 releases/assets stay attached to their original GitHub Releases. Do not copy or re-attach them to v1.5.11. The stable alias belongs in the public repository root, not as a separate release attachment.

## Keep out of the public repository

Never transfer private `bravearena` development materials: `AGENTS.md`, private docs, candidates, `releases/`, `review/`, `patcher/`, `release-staging/`, tests, tools, evidence, archives, handoffs, issue-reply drafts, or the private `public_repo/For User Only/` folder. Do not transfer user uploads, HAR data, conversation captures, or generated evidence. Do not copy a `.git` directory from the Arena workspace.

The old `.user.js` stable alias was removed by choice. The public root file and install/update URLs use `.js`.

## Owner-managed public release checklist

1. The owner reports the requested native Firefox 150.0.3 / Tampermonkey 5.5.0 Reading-PDF verification passed on 2026-10-25 and supplied an exported PDF. The exact sub-checks/settings were not itemized. Repeat the checks if the source artifact changes after that report.
2. The owner has already published the edited README to public `main`; verify that local `public_repo/Ask-Brave-Chat-Exporter/README.md` matches it and do not overwrite it with an older copy. Sync only other public-root files that are not already current.
3. Review the public files, commit, and push to `main` when ready. Leave the existing `LICENSE` unchanged; the local copy is byte-identical.
4. Confirm the README's stable raw URL and the script's `@updateURL` / `@downloadURL` use the public stable root alias and the root script reports `@version 1.5.11`.
5. Create new GitHub Release `v1.5.11` from `main`, with previous tag `v1.5.10`, and attach only `public_repo/For User Only/Release Assets/Ask Brave Chat Exporter-1.5.11.js`. Leave pre-release unchecked and mark it latest after verification.
6. Update Greasy Fork with the same v1.5.11 source/version, using the prepared description draft. Verify the current GitHub script, release asset, and Greasy Fork source are the intended matching version.
7. Leave the v1.5.10 tag/release/asset unchanged. Confirm the public history contains no unpublished intermediate versions or private testing notes.

The owner has published the README edit to GitHub `main`. The assistant made no remote write. Versioned v1.5.11 GitHub-release and Greasy Fork updates remain owner-managed.
