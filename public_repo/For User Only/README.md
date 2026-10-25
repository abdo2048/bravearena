# For User Only — private release staging

This folder is part of the private `bravearena/public_repo/For User Only/` release-preparation package. It may stay in the private development repository. **Do not copy this folder into the public product repository `abdo2048/Ask-Brave-Chat-Exporter` or commit it there.**

## Current preparation: v1.5.11

- The current public-root package is staged in the sibling `../Ask-Brave-Chat-Exporter/` folder as five files: `README.md`, `CHANGELOG.md`, `TECHNICAL.md`, `LICENSE`, and `Ask-Brave-Chat-Exporter.js`.
- The public-root stable script and `Release Assets/Ask Brave Chat Exporter-1.5.11.js` are byte-identical to the guarded local v1.5.11 artifact, SHA-256 `14ff380efc8087e9aef44613c13996dcc6fbd0e025420f11fbe31745a6d9aa66`.
- The prior v1.5.10 release asset remains present and unchanged. Its published release/tag must not be edited or reattached.
- `GITHUB-RELEASE-v1.5.11.md` contains the private GitHub release form/draft and records the owner-reported native verification pass.
- `GREASYFORK-DESCRIPTION-v1.5.11.md` is the Markdown draft adapted from the owner's supplied Greasy Fork description. Use it for the Greasy Fork description; do not copy it into the public GitHub repository.
- The owner has published an edited public README to `main`; the workspace copy matches the current raw file exactly (SHA-256 `b2025c55c88013f0709d8476d8d8e2585ceb805c890d00b08c164eb66889e243`). This does not publish the versioned v1.5.11 release or Greasy Fork update. The owner also reported the requested Firefox 150.0.3 / Tampermonkey 5.5.0 Reading-PDF verification passed; exact sub-checks/settings were not itemized. The assistant made no remote write.

## Two separate repository destinations

- **Private development repo:** `abdo2048/bravearena`. Sync the contents of the Arena workspace's `private_development/` folder to the private repo root, then keep the entire `public_repo/` folder there as private staging. See `docs/playbooks/private-development-repo.md` for the upload/exclusion map.
- **Public product repo:** `abdo2048/Ask-Brave-Chat-Exporter`. The sibling `../Ask-Brave-Chat-Exporter/` folder contains exactly five public-root files. Copy only those contents into the public repo root—not the enclosing folder, not `bravearena`, and never this `For User Only/` folder.

## Owner-managed release steps

1. Preserve the owner's reported native-browser PASS in `GITHUB-RELEASE-v1.5.11.md`; repeat only if the source changes or the owner requests it.
2. The owner has already published the edited README, and the local copy matches current `main`; do not overwrite it with an older copy. Review and sync only remaining public-root files that are not already current.
3. Create the new GitHub Release `v1.5.11` using the matching release draft and attach only `Release Assets/Ask Brave Chat Exporter-1.5.11.js`. Keep the stable alias in the repository root; do not commit `Release Assets/` or this folder.
4. Update Greasy Fork with the matching v1.5.11 source and version. Use `GREASYFORK-DESCRIPTION-v1.5.11.md` as the description draft.
5. Keep GitHub and Greasy Fork on the same version. Confirm the stable GitHub script and release asset have matching hashes.
6. Leave the v1.5.10 release/tag/asset unchanged. All commit, push, upload, and publication actions are owner-managed.

## Checksums

`SHA256SUMS.txt` covers the five public-root files and the retained v1.5.10 and prepared v1.5.11 release attachments. When this folder is under `public_repo/`, run this from the `public_repo/` directory:

```bash
sha256sum -c "For User Only/SHA256SUMS.txt"
```

The README, release drafts, Greasy Fork description, diagram, and `Release Assets/` are private staging materials. Only the versioned `.js` release attachment is intended to be attached to the matching GitHub release; none of these files should be copied into the public repository tree.
