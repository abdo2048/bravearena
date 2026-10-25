# GitHub Release — v1.5.10 (for my use)

> **Historical record:** v1.5.10 was published on 2026-10-24. Keep this note as history; use the v1.5.11 release draft in `public_repo/For User Only/` for the current local preparation.

This is a private release-preparation note for the public product repo `abdo2048/Ask-Brave-Chat-Exporter`. It may be stored in private `bravearena/public_repo/For User Only/`, but it is never copied into the public repository. The existing v1.5.9 release remains unchanged; v1.5.10 is a new release so userscript managers can offer the Search-to-Ask fix to existing installs.

## Form values

- **New tag:** `v1.5.10`
- **Target:** `main` (after the updated root files have been pushed)
- **Previous tag:** `v1.5.9`
- **Release title:** `v1.5.10 — Search-to-Ask Navigation Fix`
- **Pre-release:** leave unchecked
- **Latest release:** mark as latest
- **Asset to attach:** `For User Only/Release Assets/Ask Brave Chat Exporter-1.5.10.js`

## Steps in the GitHub UI

1. In my downloaded **public product repository** (`abdo2048/Ask-Brave-Chat-Exporter`), copy the **contents** of the sibling `../Ask-Brave-Chat-Exporter/` staging folder into the public repository root. Do not copy the enclosing folder, the private `bravearena` development tree, or anything from `For User Only/` into the public repository.
2. In GitHub Desktop, review the five intended files in the **public** `Ask-Brave-Chat-Exporter` clone, commit them, and push to its `main`. The included `LICENSE` is unchanged and byte-identical to the public LICENSE.
3. On GitHub, open the repository's **Releases** page and choose **Draft a new release**.
4. Create the new tag `v1.5.10`, targeting `main`, with previous tag `v1.5.9`.
5. Enter the title above and paste the release description below.
6. Attach `Ask Brave Chat Exporter-1.5.10.js` from `public_repo/For User Only/Release Assets/`. Do not attach the stable alias or any historical v1.2, v1.5.2, or v1.5.9 assets, and do not commit the `Release Assets/` folder.
7. Review the draft, leave **pre-release** unchecked, mark it as latest, and publish when I am ready.
8. After publishing, verify that `v1.5.10` appears as the latest release, the stable raw URL serves `@version 1.5.10`, and the versioned asset downloads correctly.

The v1.5.9 tag and its existing release asset remain unchanged. No historical assets are moved or reattached.

## Release description to paste

Ask Brave Chat Exporter v1.5.10 fixes the missing Export button when continuing from Brave Search results into Ask without a page refresh.

### What's new

- **Search-to-Ask continuity.** The userscript starts on all pages of the two supported hosts—standard Brave Search and Safe Search—before same-document navigation into Ask. The Export button may be visible on search-result pages before Ask opens; this is intentional.
- **Update delivery.** The version is bumped to 1.5.10 so userscript managers can offer the correction to existing installs.
- **Existing export features remain.** Answer/Sources matching, shopping results, Markdown spacing, export formats, and PDF profiles are retained.

### Testing

Before the 1.5.10 metadata bump, I tested the Search-to-Ask flow on both supported hosts, including direct Ask, Back/Forward, an older sidebar conversation, and New Conversation. Answers and Sources matched where available, and no duplicate Export button appeared. The v1.5.10 change is version metadata; the runtime code is otherwise unchanged. Local offline shopping/diagnostics and answer/Sources regression suites passed, as did JavaScript syntax checks.

### Install or update

Install or update from the stable script in the repository root: [Ask-Brave-Chat-Exporter.js](https://raw.githubusercontent.com/abdo2048/Ask-Brave-Chat-Exporter/main/Ask-Brave-Chat-Exporter.js). If opening the `.js` link does not show an install prompt, use the userscript manager's **Install from URL** option or import the script. The versioned `Ask Brave Chat Exporter-1.5.10.js` file is attached to this release for direct download.
