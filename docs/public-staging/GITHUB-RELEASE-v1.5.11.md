# GitHub Release — v1.5.11 (private preparation draft)

This note is for the owner only. The owner has published an edited README to public GitHub `main`; that current raw file is synchronized locally at `../Ask-Brave-Chat-Exporter/README.md` (relative to this folder; SHA-256 `b2025c55c88013f0709d8476d8d8e2585ceb805c890d00b08c164eb66889e243`). The versioned v1.5.11 release asset, GitHub release, and Greasy Fork update remain owner-managed. The assistant made no remote write. On 2026-10-25, the owner reported that the requested native Firefox 150.0.3 / Tampermonkey 5.5.0 Reading-PDF verification passed and supplied an exported Reading PDF. Read-only inspection found four A4-sized pages (596×842pt) with the Contents title and first Q1 label at x=52.8pt. The owner did not itemize each sub-check or restate print settings in that message; this provenance limit is recorded in `docs/TEST-STATUS.md`.

## Form values

- **New tag:** `v1.5.11`
- **Target:** `main`, after the public root files have been reviewed and pushed
- **Previous tag:** `v1.5.10`
- **Release title:** `v1.5.11 — Question Text and PDF Refinements`
- **Pre-release:** leave unchecked
- **Latest release:** mark as latest after confirming the release is ready
- **Asset to attach:** `For User Only/Release Assets/Ask Brave Chat Exporter-1.5.11.js`

The existing v1.5.10 release and asset must remain unchanged.

## Owner-managed release steps

1. The owner reports that the requested native Firefox 150.0.3 / Tampermonkey 5.5.0 verification passed on 2026-10-25 and supplied the exported Reading PDF. The report was not itemized by sub-check or print setting; repeat the check only if the source artifact changes or a regression is reported.
2. In the separate **public product repository** (`abdo2048/Ask-Brave-Chat-Exporter`), the owner-published README is already current and the local copy matches its raw `main` bytes; do not replace it with an older version. Review and sync only public-root files that are not already current. The five public-root files are `README.md`, `CHANGELOG.md`, `TECHNICAL.md`, `LICENSE`, and `Ask-Brave-Chat-Exporter.js`. Do not copy `For User Only/` or the private development tree.
3. Review the public diff, confirm the root stable script reports `@version 1.5.11`, and confirm its install/update URLs still target the stable root alias. Commit and push only when ready.
4. Create the new GitHub release/tag `v1.5.11` on `main`, previous tag `v1.5.10`, and attach only `Ask Brave Chat Exporter-1.5.11.js` from `For User Only/Release Assets/`. Do not attach the stable alias or commit the asset directory.
5. On Greasy Fork, upload the matching v1.5.11 source and version update. Use the companion `GREASYFORK-DESCRIPTION-v1.5.11.md` as the Markdown description draft, keeping its version and feature notes aligned with GitHub.
6. Verify both public surfaces advertise v1.5.11 and the stable GitHub script resolves to the same source hash as the versioned release attachment.
7. After publication, update private state/handoff records; do not alter the old v1.5.10 release/tag/asset.

## Release description to paste

Ask Brave Chat Exporter v1.5.11 preserves the question text currently shown in Ask Brave and improves PDF preview and Reading-layout behavior.

### What's new

- **Raw question text.** Meaningful line breaks, tabs, and indentation are preserved. Brave's expand/collapse controls are removed structurally from a clone, so user-written phrases such as “Show more” remain in the export.
- **PDF preview reliability.** After the preview document is validated, its load timer is cleared before the font wait and browser print call. A long print-dialog wait is not mistaken for an unfinished preview load.
- **Reading PDF pagination.** Compact heading/table groups with 1–8 body rows are kept together when they fit. Larger or oversized tables can continue across pages with repeated headers.
- **Reading Contents inset.** The printed Contents title and question rows have a restrained top/side gutter matching the Reading content. Print-friendly and downloaded-HTML print styles are unchanged.
- **Update delivery.** The userscript version is bumped so managers can offer v1.5.11 to existing installs.

### Testing

Automated offline checks pass: 11/11 question-text/Markdown cases, 15/15 answer/Sources cases, and 6/6 shopping/diagnostics cases, along with copy-label/version metadata and JavaScript syntax checks. The preview-timeout test is a mocked lifecycle regression. Reading pagination and Contents-inset tests pass in headless Firefox 153.5.0 ESR with A4/0.5in/background-on settings. The owner separately reports that the requested native Reading-PDF check passed in Firefox 150.0.3/Tampermonkey 5.5.0; this is one reported configuration, not an exhaustive browser/manager matrix.

### Install or update

Install or update from the stable script in the repository root: [Ask-Brave-Chat-Exporter.js](https://raw.githubusercontent.com/abdo2048/Ask-Brave-Chat-Exporter/main/Ask-Brave-Chat-Exporter.js). If opening the `.js` link does not show an install prompt, use the userscript manager's **Install from URL** option or import the script. The versioned `Ask Brave Chat Exporter-1.5.11.js` file is attached to this release for direct download.
