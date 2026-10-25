# Historical GitHub Release instructions — v1.5.9 (for my use)

**Superseded:** this records the earlier plan to update v1.5.9 without a version bump. The owner did not save that Greasy Fork edit. Its old `bravearena` destination wording was also wrong: `bravearena` is the private development repo, not the public product repo. Do not follow these old steps; use ADR 0030, `GITHUB-RELEASE-v1.5.10.md`, `docs/playbooks/private-development-repo.md`, and `docs/playbooks/public-repo.md`.

This is a private release-preparation note. It is not part of the repository contents copied to GitHub. The public v1.5.9 release already exists; these steps update its repository files and attached script without creating a new version or tag.

## Keep these release values

- **Existing tag:** `v1.5.9` — keep it unchanged.
- **Release title:** keep the existing `v1.5.9 — Shopping Results, Answer Matching, and PDF Profiles`.
- **Pre-release / latest flags:** preserve the existing settings.
- **Replacement asset:** `For User Only/Release Assets/Ask Brave Chat Exporter-1.5.9.js`.

## Steps

1. In my downloaded development repository (`bravearena`), copy the **contents** of `../Ask-Brave-Chat-Exporter/` into the repository root. Do not copy the enclosing folder or anything from `public_repo/For User Only/` into the repository.
2. In GitHub Desktop, review the five intended repository-root files, commit them, and push to the intended branch. The existing `LICENSE` copy is unchanged and byte-identical to the public LICENSE.
3. Open the existing `v1.5.9` entry on the repository's **Releases** page and choose **Edit release** — do not choose **Draft a new release**.
4. Keep tag `v1.5.9` and the existing release title/settings. Do not create or retarget a tag.
5. Replace the release description with the text below if updating the notes.
6. Remove the old `Ask Brave Chat Exporter-1.5.9.js` asset from this release and upload the replacement file with the same filename. Do not attach the stable alias or any historical v1.2 / v1.5.2 assets, and do not commit the `Release Assets/` folder.
7. Save the edited release. Then verify the repository-root stable script and replacement v1.5.9 asset are the intended files.

**Tag archive note:** the existing `v1.5.9` tag points to commit `d0ccae678cf1170c29f2b5eb65a7512454da8f08`. Updating `main` and replacing the release asset does not change that tag's source archive. Do not retarget the tag as part of this handoff. If I want the tagged source archive itself changed, I will decide that separately.

GitHub's general release UI steps are in [Managing releases in a repository](https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository).

## Release description to use

Ask Brave Chat Exporter v1.5.9 improves answer matching, adds matching Brave shopping results, and offers a clearer export and PDF workflow. The Export button is also available when starting from Brave Search results and remains available when a follow-up opens Ask without a page refresh.

### What's included

- **More reliable answers and Sources.** Exports the answer currently shown, including after regeneration; cited Sources are included only when the match is clear.
- **Flexible exports and PDF profiles.** Select Markdown, HTML, and/or PDF together. Choose Reading or Print-friendly for PDF, with a clickable Contents page.
- **Brave shopping results.** Eligible captured results appear with their associated answers in Markdown, HTML, and Reading PDF. The three-column layout is not a product limit. Retailer pages are not scraped, and prices may be cached.
- **Safe Search and localized Copy controls.** Supports standard and Safe Search, recognizes the supplied Brave Copy-button labels across 49 display-language entries, and pins Marked to 15.0.12.
- **Search-to-Ask continuity.** The userscript matches the two supported Brave Search hosts before in-page navigation into Ask. The Export button may be visible on search-result pages before Ask opens; this is intentional.
- **Cleaner Markdown spacing.** Shopping tables are followed by one blank line before the next heading or sentence.

### Testing

I tested the final v1.5.9 script and all tests passed.

### Install or update

Install or update from the stable script in the repository root: [Ask-Brave-Chat-Exporter.js](https://raw.githubusercontent.com/abdo2048/Ask-Brave-Chat-Exporter/main/Ask-Brave-Chat-Exporter.js). If opening the `.js` link does not show an install prompt, use the userscript manager's **Install from URL** option or import the script. The versioned `Ask Brave Chat Exporter-1.5.9.js` file is attached to this release for direct download.
