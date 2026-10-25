# Ask Brave Chat Exporter — State

**Snapshot:** 2026-10-25
**Repository roles:** `abdo2048/bravearena` is the private development repo; `abdo2048/Ask-Brave-Chat-Exporter` is the public product repo. See `docs/playbooks/private-development-repo.md` for the upload map.
**Current worktree:** v1.5.10 is the latest published release (2026-10-24). The local v1.5.11 candidate includes the raw-question-text fix, source-matched PDF-preview timeout correction, Reading-only short-table pagination, and a Reading-only Contents-page inner-gutter correction. Both Reading layout changes are assistant-tested in headless Firefox; Print-friendly and standalone output remain unchanged. The versioned v1.5.11 release package is staged in the sibling `public_repo/`. The owner has since published an edited README to public `main`; the assistant fetched the exact current file read-only and synchronized the local public-root copy. The assistant made no remote write; the versioned GitHub release and Greasy Fork update remain owner-managed. On 2026-10-25 the owner reported that the requested Firefox 150.0.3/Tampermonkey 5.5.0 Reading-PDF validation passed and supplied an exported PDF; per-check settings were not restated.
**v1.5.11 candidate:** `dev/Ask Brave Chat Exporter-1.5.11-question-text-pdf-timeout-reading-table.js` — 194,086 bytes, SHA-256 `14ff380efc8087e9aef44613c13996dcc6fbd0e025420f11fbe31745a6d9aa66`; staged versioned artifact: `release-staging/Ask Brave Chat Exporter-1.5.11.js` (byte-identical).
**Superseded table-only artifacts:** `archive/release-history/v1.5.11-question-text-pdf-timeout-reading-table-only/` preserves the immediately previous candidate/stage pair; each SHA-256 `cf1f2a2de495af5e82be93abb00e32ee90f8154cedb7536bd53dd77e7d459698`.
**Superseded timeout-only artifacts:** `archive/release-history/v1.5.11-question-text-pdf-timeout-only/` preserves both earlier candidate and staged copies; each SHA-256 `bed1c8d05a0b8d099c6f988c083446893008a2144c0c8eeb9eb44a4e823263b6`.
**Previous question-text-only artifacts:** `archive/release-history/v1.5.11-question-text-only/` preserves the earlier candidate and stage; each SHA-256 `45c124d77969dfbbac916ff2dd89989d3c7187840ecb73fce488270623fb285b`.
**Published baseline:** `release-staging/Ask Brave Chat Exporter-1.5.10.js` — SHA-256 `fe2c29a38d27e7b2ad1bb3117f5aba6b29230b871c1fbd4e67c28df546ab3b7b`; immutable patch input.
**PDF evidence/validation:** the supplied Reading PDF shows a header alone at the foot of page 2; the Print-friendly PDF keeps a row with it. The Reading Contents begins at x=36pt (the 0.5in printable edge); the new Reading-only gutter moves it to x=52.8pt and 15pt down, while Print-friendly remains unchanged. Table and padding regressions pass in headless Firefox 153.5.0 ESR. The owner now reports the requested native Reading-PDF check passed in Firefox 150.0.3/Tampermonkey 5.5.0; read-only inspection of the supplied PDF confirms the Contents title and first Q1 label start at x=52.8pt. Details and provenance are in `docs/TEST-STATUS.md`.
**Installed-source check:** the user-supplied raw Gist script reports `@version 1.5.11` and its SHA-256 (`45c124d77969dfbbac916ff2dd89989d3c7187840ecb73fce488270623fb285b`) exactly matches the prior local question-text candidate. The stack line offsets differ, but code identity is confirmed. The timeout fix is staged and covered by an offline regression; the owner reports that it works in their browser (specific test matrix not given).
**Public hand-off:** local v1.5.11 files are staged under `public_repo/Ask-Brave-Chat-Exporter/` and `public_repo/For User Only/`. The latter contains the private GitHub release draft and Greasy Fork description; these are preparation materials, not public-repository files. The owner reports the requested native verification passed on 2026-10-25 and has published an edited README to public `main`; the current README is synchronized locally. The versioned release and Greasy Fork update remain owner-managed; the assistant made no remote write.
**Publication:** the owner has published an edited README to public `main`; the versioned v1.5.11 release and Greasy Fork update remain unpublished. The assistant performed no remote write, upload, or issue reply.
**Last public release:** v1.5.10 (2026-10-24). Versions v1.5.3–v1.5.8 remain unpublished development builds.

This file orients a fresh session. Where it points at another file, read that target — this
document deliberately does not restate every design decision.

---

## Read these first

1. **`AGENTS.md`** — router, layout, rules of engagement.
2. **`docs/INVARIANTS.md`** — behavior every change must preserve.
3. **`docs/TECHNICAL.md`** — private implementation details and development notes. The public overview is `public_repo/Ask-Brave-Chat-Exporter/TECHNICAL.md`.
4. **`GLOSSARY.md`** — project vocabulary.
5. **`docs/decisions/`** — newest first: ADR 0032 covers the Reading Contents-page gutter; ADR 0031 covers raw question text and matching-only normalization; ADR 0030 covers private/public repository roles.
6. **`docs/handoff/2026-10-25-v1.5.11-release-preparation.md`** — latest local release-package status, artifact hashes, tests, private/public boundaries, and owner-reported validation provenance. `docs/handoff/2026-10-25-v1.5.11-reading-contents-gutter.md` preserves the detailed Contents audit/fix evidence.
7. **`docs/playbooks/private-development-repo.md`** — which workspace files belong in private `bravearena`, and what to omit.
8. **`docs/public-staging/README.md`** and **`docs/repository-split-guide.svg`** — the distinct private-staging and public-repository boundaries.
9. The current v1.5.11 private GitHub release draft and Greasy Fork Markdown description are in `public_repo/For User Only/`. `docs/public-staging/GITHUB-RELEASE-v1.5.10.md` remains historical; do not use it for v1.5.11.
10. **`tests/README.md`** — offline and browser regression instructions.
11. **`docs/NOTES.md`** — open bugs, deferred work, and feature notes.

## Mission

A userscript that passively captures Ask Brave conversations and exports Markdown, standalone HTML,
and a browser print-to-PDF preview. It observes responses already fetched by Brave, uses the page's own
Copy controls, and keeps optional diagnostics local and explicitly user-triggered. It now supports
standard Ask Brave and Safe Search and can include matching Brave shopping results; it does not scrape
retailer pages or verify current prices.

---

## Active v1.5.11 local work — question text and PDF follow-up — 2026-10-25

### Status and scope

- The guarded v1.5.11 candidate preserves raw multiline question content, removes Brave's Show more/Show less controls structurally from a clone, and normalizes only at identity/matching boundaries. It retains the source-matched PDF-preview timeout correction. Reading-only print refinements include a keep-together rule for heading/table groups with 1–8 body rows and an inner Contents-page gutter matching the `.main-content` top/side inset. Print-friendly and standalone-HTML print CSS are unchanged.
- The supplied Reading PDF confirms a header alone at the bottom of page 2 and a repeated header above page-3 data; the supplied Print-friendly PDF keeps the page-2 header with a data row. Firefox A4 tests preserve repeated headers and long-table fragmentation. The exact header-only orphan was not reproduced in headless rendering; the owner later reported that the requested Firefox 150.0.3/Tampermonkey 5.5.0 native validation passed. Table-wide `break-inside: avoid` remains unsuitable. The separate Contents audit measured its title/list at x=36pt, flush to the 0.5in printable edge, because `.printed-contents` is outside `.main-content` and had no top/side padding. Other shaded Reading components inspected already have interior padding. ADR 0032 adds the Reading-only `1.25rem 1.4rem 0.45rem` inset; no outer-margin or Print-friendly change is made.
- The delayed preview warning is source-matched to the user's active v1.5.11 script: the supplied raw Gist script hash equals the prior local candidate's SHA-256 `45c124d...`. The 20-second timer remains active through validated iframe load, font readiness, and `previewWindow.print()`. The updated local v1.5.11 candidate clears it immediately after document validation. Stack line offsets differ in the Tampermonkey runtime, but the exact source bytes match. Offline regression passes; the owner reports the updated fix works, though exact post-fix test conditions were not detailed.

### Artifacts

- Current v1.5.11 candidate: `dev/Ask Brave Chat Exporter-1.5.11-question-text-pdf-timeout-reading-table.js` — 194,086 bytes; SHA-256 `14ff380efc8087e9aef44613c13996dcc6fbd0e025420f11fbe31745a6d9aa66`.
- Versioned local staging: `release-staging/Ask Brave Chat Exporter-1.5.11.js` — byte-identical to the candidate. It is not an upload or publication. The separate local public package now uses the same bytes for its stable alias and versioned release attachment; neither has been sent remotely.
- Superseded timeout-only candidate/stage are archived under `archive/release-history/v1.5.11-question-text-pdf-timeout-only/`; both SHA-256 `bed1c8d05a0b8d099c6f988c083446893008a2144c0c8eeb9eb44a4e823263b6`. Earlier question-text-only artifacts remain in `archive/release-history/v1.5.11-question-text-only/`; both SHA-256 `45c124d77969dfbbac916ff2dd89989d3c7187840ecb73fce488270623fb285b`.
- Immutable patch input: `release-staging/Ask Brave Chat Exporter-1.5.10.js` — SHA-256 `fe2c29a38d27e7b2ad1bb3117f5aba6b29230b871c1fbd4e67c28df546ab3b7b`.
- Guarded build files: `patcher/gen-question-text-v1.5.11.py`, `patcher/question-text-v1.5.11.data.json`, and `patcher/apply-question-text-v1.5.11.js`; the manifest has twelve guarded patch entries. The previous table-only candidate/stage pair is preserved under `archive/release-history/v1.5.11-question-text-pdf-timeout-reading-table-only/`. No file under `releases/` is edited.

### Verification and provenance

- Current v1.5.11 candidate and staged artifact pass: question text/Markdown **11/11**; answer/Sources matching **15/15**; shopping/diagnostics **6/6**; copy-label/version/host metadata; JavaScript syntax; guarded patch check; and Python generator/test compilation.
- `tests/test_reading_table_pagination.py` passes in Firefox 150.0.3 and was rerun in Firefox 153.5.0 ESR, headless, A4 portrait, 0.5in margins, backgrounds on. It builds its fixture from the candidate's actual `wrapHeadingTablePairs()` and `buildPrintCSS()` functions: the no-fix control splits the short table across pages 1–2, while the candidate keeps the heading/header/all seven rows on page 2. A 45-row table spans multiple pages; headers repeat on pages 2–6 with data, and all rows appear exactly once. An oversized seven-row group also fragments across pages with repeated headers and data. The 8-row threshold is included; 9-row and non-Reading profiles do not receive the rule.
- `tests/test_reading_content_padding.py` passes in Firefox 153.5.0 ESR, headless, A4/0.5in/background-on. It prints a no-gutter Reading control, the Reading candidate, and Print-friendly. PDF text coordinates confirm x=36pt for control/Print-friendly and x=52.8pt for Reading, plus a 15pt downward title shift; the test also verifies no Reading gutter in standalone CSS.
- Against the supplied Reading HTML, the candidate's generated Reading CSS and short-group class print a 4-page PDF with the table heading/header and all rows together on page 3. With the same CSS but without the class, the table spans pages 2–3 (both headers have data rows); that headless baseline does not reproduce the exact supplied page-2 orphan, so the owner must still validate the native route.
- `tests/test_pdf_preview_timeout.mjs` passes against the updated candidate. It simulates the 20-second load timer firing during a long native-print wait; the archived timeout-only predecessor fails this regression with the reported timeout. This is a mocked/offline lifecycle test, not a native Firefox print-dialog certification.
- The owner-supplied raw script Gist reports `@version 1.5.11` and has SHA-256 `45c124d77969dfbbac916ff2dd89989d3c7187840ecb73fce488270623fb285b`, exactly matching the prior local question-text candidate and confirming the timeout patch targets the installed code. The extension stack's reported line offsets do not alter that byte-identity result.
- The new candidate and versioned staging artifact are byte-identical: 194,086 bytes, SHA-256 `14ff380efc8087e9aef44613c13996dcc6fbd0e025420f11fbe31745a6d9aa66`. The immediately previous table-only pair (SHA-256 `cf1f2a2de495af5e82be93abb00e32ee90f8154cedb7536bd53dd77e7d459698`), timeout-only pair, and question-text-only pair are preserved in the archives listed above.
- The owner reports Firefox 150.0.3 (64-bit), Tampermonkey 5.5.0, A4, default Firefox margins, background graphics enabled, and default slider font sizes. Their fresh logs show the load-timeout in both Reading and Print-friendly flows after refresh; the owner now reports that the updated local fix works. The exact post-fix test matrix was not specified. The preview may remain usable and the PDF can be saved; do not characterize the original warning as export failure.
- The owner-supplied code shows `startExport()` calls `showOverlay()` then awaits `printHTMLInPopup()`. The overlay is hidden on completion/error; it reflects the in-progress wait and is not the timeout cause. Clearing the load timer prevents a valid loaded preview from being rejected after 20 seconds, but the overlay may still remain until Firefox's print call returns.
- Standard anti-orphan CSS already exists in the supplied HTML (`thead` repeat group and break-avoid rules for header/body/first row); these did not prevent the supplied Reading orphan. The new workaround only adds a print-time keep-together rule to Reading heading/table groups with at most eight body rows. Firefox headless testing confirms long tables still fragment with repeating headers; no Reading CSS is emitted for Print-friendly or standalone HTML. The exact supplied orphan was not reproduced in the headless baseline; the owner subsequently reported that the requested native Firefox 150.0.3/Tampermonkey 5.5.0 check passed. See the dated test-status note for provenance and limits.

### Next steps

1. The owner reports the timeout fix works; no further timeout action is pending unless the error recurs.
2. The owner reports the requested native Firefox 150.0.3/Tampermonkey 5.5.0 Reading-PDF check passed and supplied an exported PDF. Read-only inspection confirms the Contents/Q1 side inset; the owner said the result is fine, but did not itemize each sub-check or repeat the print settings in that message. No known functional validation gate remains.
3. Local public-release files and the Greasy Fork Markdown draft are prepared. The owner alone handles commit, push, upload, Greasy Fork, GitHub, and issue-reply actions; none were performed here.

---

## Historical v1.5.10 release staging and Search-to-Ask record — 2026-10-24

> The following section preserves the pre-publication staging snapshot for v1.5.10. Its statements that v1.5.10 was pending publication were accurate at that time; current status is recorded at the top of this file.

### Public release history and version status

- The public GitHub repo has releases v1.2 (2025-12), v1.5.2, and v1.5.9; v1.5.9 was published on 2026-10-22 and remains the latest public release until the owner publishes v1.5.10.
- Versions v1.5.3–v1.5.8 were private development builds, temporary issue-test scripts, or drafts; they were not public releases.
- The accepted correction now bumps to `@version 1.5.10` so Greasy Fork can offer it to existing installs. Prepare a new tag/release `v1.5.10` targeting `main`, with previous tag `v1.5.9`.
- The owner did not save the prior no-bump edit on Greasy Fork; no external Greasy Fork or GitHub action has been taken from this workspace.
- Older internal notes and ADRs that say v1.5.3 or v1.5.4 "shipped" reflect a prior mistaken publication assumption. Preserve them as dated historical notes, but use the current release history above.

### Private development and public-repository layout

- `abdo2048/bravearena` is the private development repository where future AI-assisted work should happen. The contents of this Arena workspace's `private_development/` folder belong at the root of `bravearena`; do not nest them under another `private_development/` directory.
- The sibling Arena `public_repo/` folder is the release-handoff package. Keep the whole folder at `bravearena/public_repo/` as private staging so the next session has the exact public files, checksums, release asset, and instructions.
- The public product repository is `abdo2048/Ask-Brave-Chat-Exporter`. When publishing, copy only the **contents** of `bravearena/public_repo/Ask-Brave-Chat-Exporter/` into that public repo's root. Do not copy the enclosing folder or any private development files.
- `bravearena/public_repo/For User Only/` may be stored in the private development repo, but must never be copied to or committed in the public product repo. Its versioned `.js` is attached to the public GitHub Release separately.
- Never copy the Arena wrapper's `.git` or external user uploads into `bravearena`. Omit `archive/chat-logs/` and do not upload `evidence/` wholesale; see `docs/playbooks/private-development-repo.md` for privacy review and optional fixtures.
- ADR 0030 records the clarified private/public repo roles. ADRs 0026–0027 remain append-only historical records of the earlier local workspace boundary; the current upload instructions are in `docs/playbooks/private-development-repo.md`.
- Full development version history is retained in `docs/DEVELOPMENT-CHANGELOG.md`. Shipped public releases are v1.2, v1.5.2, and v1.5.9; the local public changelog prepares v1.5.10 for the next release.

### Current script artifacts

- Working candidate: `dev/Ask Brave Chat Exporter-1.5.10-shopping-diagnostics.js` — 192,701 bytes; SHA-256 `8bbe5c13f344a3f35cca9a66300e7f225478c5b427250cf5ce58e42df33d17cd`; 53 guarded patches.
- Private finalizer outputs: `release-staging/Ask Brave Chat Exporter-1.5.10.js` and `release-staging/Ask-Brave-Chat-Exporter.js` — byte-identical, 192,523 bytes; SHA-256 `fe2c29a38d27e7b2ad1bb3117f5aba6b29230b871c1fbd4e67c28df546ab3b7b`.
- The 15-patch finalizer removes internal issue/ADR/unpublished-version references from public comments. The candidate bumps `@version` and the diagnostics version constant to 1.5.10 and keeps exactly the two approved host-wide `@match` lines; exporter logic is otherwise unchanged.
- Public product files are staged in `public_repo/Ask-Brave-Chat-Exporter/`; copy their contents to the root of public `Ask-Brave-Chat-Exporter` only when publishing. The new v1.5.10 release asset is `public_repo/For User Only/Release Assets/Ask Brave Chat Exporter-1.5.10.js`, stored as private staging in `bravearena` and attached to the public release separately.
- `docs/public-staging/SHA256SUMS.txt` and `public_repo/For User Only/SHA256SUMS.txt` record matching hashes for the five repo files and the v1.5.10 attachment. The public LICENSE remains byte-identical to the existing LICENSE (7,048 bytes; SHA-256 `a2010f343487d3f7618affe54f789f5487602331c0a8d03f49e9a7c547cf0499`).
- The preserved 1.5.9 baseline at `releases/Ask Brave Chat Exporter-1.5.9.user.js` remains unchanged; SHA-256 `69aba87c6688fcb5b331560bdf32e6b14ae6024e29fb4794cbacd3f4227e483b`. The superseded no-bump handoff remains marked historical at `docs/handoff/2026-10-24.md`; candidate/finalizer artifacts and the old public transfer snapshot are archived under `archive/release-history/v1.5.9-2026-10-24/`.
- The public script metadata and README use the stable raw URL ending in `Ask-Brave-Chat-Exporter.js`.

### Existing functionality retained and v1.5.10 change

- Supports standard Ask Brave and Safe Search; recognizes the supplied 49-locale Copy-button table and pins Marked to 15.0.12.
- Matches both complete Brave Search hosts so the button is available on search pages and survives same-document Search-to-Ask navigation without refresh.
- Bumps `@version` and the diagnostic script-version constant to 1.5.10 so userscript managers can offer the correction to existing installs.
- Matches the answer currently shown, including regenerated answers, and attaches Sources only when the answer/source match is unambiguous.
- Adds passively captured Brave shopping results at their answer positions. The three-column layout is not a product cap; retailer pages are not scraped and prices may be cached.
- Normalizes Markdown spacing after shopping tables to one blank line before following answer content.
- Includes combined export choices and Reading / Print-friendly PDF behavior, plus the finalized table, Contents, theme/type, and export-dialog refinements.

### Test provenance

See `docs/TEST-STATUS.md` for the detailed split between assistant-run checks and owner-reported tests.

- **Assistant-run offline checks:** copy-label checks passed on the candidate, staged versioned script, and public stable alias (34 supplied labels / 38 unique fallbacks); shopping diagnostics passed 6/6 synthetic cases on the candidate; visible-answer tests passed 14/14 on the candidate and staged versioned script. Finalized staged/public `.js` files pass syntax checks; finalizer compilation, byte identity, whitespace, diff, and SVG XML checks passed.
- **Assistant-run browser regression:** `tests/test_pdf_srcdoc_csp.py` passed in Chromium and Firefox on 2026-10-19 against the candidate before finalizer-only comment cleanup. A 2026-10-22 rerun on the staged script could not start because the current environment lacks the Python Playwright module; import failed before any assertion, so this is not a test failure. The earlier pass is not manager certification or proof of every native print/PDF path.
- **Project-owner-reported (2026-10-22):** the final v1.5.9 script was tested, working, and all tests passed.
- **Project-owner-reported (2026-10-24, before the version bump):** both broad host matches were tested on standard and Safe Search. The search-results-to-Ask transition retained a `window` marker; direct Ask, back/forward, sidebar conversation, and new conversation exports worked with correct answers/Sources and no duplicate button. No browser/manager version matrix was supplied; do not invent one. The owner has not yet reported retesting the `@version 1.5.10` file.
- **Important distinction:** assistant-run shopping fixtures are synthetic and do not independently prove live Brave traffic handling. This is a limit of the assistant's test run, not a claim that the owner did not test live behavior or a test failure.

### Publication state

The v1.5.10 public files are staged locally for the owner to copy into the public `Ask-Brave-Chat-Exporter` repository through GitHub Desktop, then publish as a new release. This is separate from syncing the development tree and private `public_repo/` staging to `bravearena`. The v1.5.9 tag/release remain unchanged. No commit, push, Greasy Fork update, upload, release, or issue reply has been made from this workspace. The owner retains all remote actions.

### Public docs and v1.5.10 staging — 2026-10-24

- The public README retains its capture/print comparison tables, documents Search-to-Ask behavior, and distinguishes owner-reported manual route tests from the current offline regression checks. The private technical reference now has a 14-link TOC; all anchors resolve.
- The public changelog adds v1.5.10 while preserving the accurate published history for v1.5.9, v1.5.2, and v1.2 (2025-12); it contains no unpublished intermediate versions.
- The standalone converter roadmap still describes converting any supplied Markdown into a themed standalone HTML page; it can include only information present in the Markdown.
- `docs/public-staging/GITHUB-RELEASE-v1.5.10.md` prepares a new tag/release `v1.5.10` targeting `main`, with previous tag `v1.5.9`. The existing v1.5.9 release and asset remain unchanged.
- Existing v1.2, v1.5.2, and v1.5.9 assets stay with their original releases and are not copied or reattached.

---

## Historical local v1.5.9 baseline (not the v1.5.11 input)

`releases/Ask Brave Chat Exporter-1.5.9.user.js` is a local baseline finalized 2026-10-19. It is not the
current candidate or the published v1.5.9 release artifact. Its SHA-256 is
`69aba87c6688fcb5b331560bdf32e6b14ae6024e29fb4794cbacd3f4227e483b`. It was built from the separate
owner-supplied visible-answer candidate; that upload was not modified.

The baseline contains visible-answer version verification, updated capture-method help, debug-panel and
snapshot removal, the reviewed srcdoc print-preview workflow, manual Close, HTML-only print settings, and
no generated `(URL)` suffix. It does not contain the shopping capture, Safe Search match, complete Copy-label
list, or Marked 15.0.12 pin added for v1.5.10. Earlier test results for that v1.5.9 baseline must not be
described as validation of the current v1.5.11 candidate.

---

## Shopping-source evidence and limits

The earlier AirPods and Xiaomi HAR extracts verified item-level `/run_tool` payloads and matched them to
paired DOM cards. They overlap across conversations; signed conversation ID/query is required rather than
file labels. The “xiami” link ID differs from the actual Xiaomi API conversation ID. Detailed counts and
privacy notes are in `docs/handoff/2026-10-19.md` and `docs/NOTES.md`.

The matching supplied AirPods `(3).html` contains no shopping markup; its matching `regenerate_answer`
stream capture has 201 events and no shopping augmentation, while earlier HTML exports contain shopping
markup. This does not validate current candidate association. The current synthetic fixtures cover the
approved correlation and exclusions but are not live Brave traffic.

---

## PDF/HTML print-route distinction and approved Reading-PDF styling — 2026-10-21

Reading uses HTML reader font stacks where available, a light `#f8fafc` page ground, reader header/content
surfaces, and roomier line spacing; ligatures remain disabled. It keeps screen-scale type, the printed
Contents page, cited Sources, and captured shopping. Print-friendly remains paper-oriented, with system
fonts, print-scale type, hidden Sources/shopping, and white fills. Downloaded HTML → Ctrl+P remains on its
separate embedded stylesheet and system fonts; its checkboxes affect print only, not the screen view or direct
PDF profiles. The approved `keep_economy` policy remains intact, and browser print settings may suppress CSS
backgrounds.

---

## Export-dialog UX and local shopping-capture status — 2026-10-21

The local dialog places compact PDF-style cards below format choices and before HTML-only print controls.
Selecting PDF reveals the cards and scrolls them into view; a saved PDF selection is also revealed on reopen.
Scrolling respects reduced-motion preferences and reserves a stable scrollbar gutter. Cancel/Export remain
pinned outside the settings scroller, and Capture method remains collapsed. A local status reports captured
shopping items, none captured, or still loading for the relevant conversation; it does not issue requests or
scrape pages. As of this 2026-10-21 note, Firefox wheel-scroll feel and rendered small-screen behavior had not
been independently verified here. **Status correction (2026-10-22):** the project owner reports the final v1.5.9
script works and all tests passed. The exact cases/matrix were not supplied, so this dated note is not evidence
that those specific UI checks failed or that they were included in the owner's test set; see `docs/TEST-STATUS.md`.

---

## Historical: 2026-10-17 review of the user's patched4 candidate

This section records the status as of 2026-10-17; its statements that the 1.5.9 release was untouched
and the candidate was unmerged predate the 2026-10-19 visible-answer candidate promotion.

`uploads/Ask Brave Chat Exporter-1.5.9.user-patched4.txt` was the separate user-supplied candidate and had not been merged into the v1.5.9 worktree at that time. Its diff includes a 12-hour capture cutoff, Blob-to-`srcdoc` preview route, and Firefox-specific fragment rewrite. The owner authorized changes to a **separate** working copy at `review/Ask Brave Chat Exporter-1.5.9.patched4-review.user.js`; the uploaded `.txt` and checked-in release remain untouched.

The first interpretation of `tests/test_pdf_srcdoc_csp.py` overclaimed: Chromium `href="#..."` anchors in the live srcdoc resolve against the inherited Brave parent URL, and clicking one navigates the live frame there. This is DOM behavior, not a native PDF annotation result. The owner supplied four Chrome-generated PDFs (two conversations × Reading/Print-friendly); pypdf found all Contents links resolve to named internal destinations: 18/18 for each first-conversation PDF and 11/11 for each second-conversation PDF, with zero unresolved. The owner later supplied a Firefox Reading PDF and Print-friendly PDF; the Reading file has the Q2 citations list and Print-friendly omits it. The owner confirms Contents links work in both browsers when using the separate review copy. The test now reports live-fragment behavior diagnostically and does not treat it as a broken PDF route. A repeatable automated native nested-frame print fixture remains unverified.

The owner also noted the duplicate URL text after conversation hyperlinks in example2. Patched4's print-only `a[href]::after` rule caused the suffix. The separate review copy removes only that generated suffix; actual anchors remain. Its Chromium standalone-PDF check finds no visible `(URL)` suffix and still finds the ordinary external URI annotation.

The owner reports that the prior separate review copy was manually tested in Chrome and Firefox: Contents links work and the user can close the preview with the button. The owner later clarified that the earlier observation about the HTML checkbox changing Reading-PDF sources was mistaken. The existing profile logic is correct: Reading keeps available citations, Print-friendly hides them, and the checkbox controls only Ctrl+P from exported HTML. The updated copy moves the checkbox to a visible `HTML print options` group shown only when HTML export is selected, with clear help text.

The updated `test_pdf_srcdoc_csp.py` was run against the original upload and separate review copy with Playwright 1.64, Chromium 156.0.8078.4, and Firefox 157.0 under a parent CSP excluding `blob:`. The original upload fails the HTML-option placement, URL-suffix, and Close preview assertions. The review copy passes both engines and now covers the full source-setting matrix: actual HTML downloads keep citations visible in screen media for either setting and show/hide them in print according to the checkbox; Reading PDFs retain citations with the HTML checkbox both checked and unchecked; Print-friendly PDFs hide them in both cases. The test also checks that HTML options appear only when HTML export is selected, the default remains checked, and visible help explains the scope. `afterprint` makes zero close attempts; manual Close is visible and makes one `window.close()` attempt. The standalone PDF retains the citation and ordinary answer-link URI annotations without appending the visible URL suffix. These are direct page-injection and standalone-PDF checks, not native print-dialog or userscript-manager tests. The checked-in v1.5.9 baseline tests `test_pdf_workflow.py` and `test_pdf_popup_csp.py` previously passed; `keep_economy` remains the approved print-color policy.

Greasemonkey is no longer a supported target (ADR 0022). Tampermonkey and Violentmonkey remain intended targets. Exact browser/manager versions may help reproduce a report, but tracking them is intentionally not a release gate for this small project; distinguish owner-reported smoke from formal automated coverage.

---

## Historical status of the v1.5.8 draft

At the time of the 2026-10-15 review, the uncommitted v1.5.8 worktree built on v1.5.7. Its then-current release file was `releases/Ask Brave Chat Exporter-1.5.8.user.js`; that draft was **not committed or published**. This remains historical context, not the current worktree status.

That draft included the combined Markdown/HTML/PDF selector with a persistent Reading / Print-friendly profile; a CSP-safe sandboxed print preview; a styled, clickable contents page in HTML/PDF; the Chat URL label with full query and fragment; print-only removal of export metadata and the zoom-sensitive header line; a solid selectable print title; a shared `0.78rem` inline/block code default (12.48px at 16px base) with the selected 0.92 print coefficient; and table-header strong weight normalization. Approved dialog cleanup, targeted contrast fixes, theme handling, and table pagination were scoped to the agreed plan.

### Verification actually run

| Check | Result |
|---|---|
| `test_button_injection.py` | PASS — 3/3 at document-start and 1/1 at idle; no page errors |
| `test_export_integrity.py` | PASS — 20 sidebar/printed-contents links, 0 dead links, 0 duplicate IDs, no page errors or alerts |
| `test_font_sliders.py` | PASS — defaults 16 / 24 / 22 / 20 / 18px; code 12.48px inline/block; sliders affect intended roles |
| `test_h3_color.py` | PASS — answer h3 matches h2 in light and dark; citations h3 stays muted |
| `test_nord_theme.py` | PASS — light/dark contrast and tokens, 375px mobile width without overflow, print profile and PDF smoke test |
| `test_pdf_workflow.py` | PASS — combined Markdown + HTML + PDF preview without a print stub, both profiles, 14 contents links in Chromium PDF, full Chat URL, hidden print metadata, selectable title text, table pagination |
| `test_pdf_popup_csp.py` | PASS — actual no-stub preview in Chromium and Firefox under restrictive CSP; inert answer scripts, full URL, live contents anchors, title/meta rules, no browser errors |
| `test_firefox_print.py` | PASS — Firefox A4/0.5in/background-on PDF, repeated headers with rows, Chat URL label, no metadata line, internal link annotations |
| Contents visual review | PASS — Chromium and Firefox first-page PDF renders reviewed; card hierarchy and link affordance remain readable |
| HTML theme/mobile check | PASS — light/dark and 375px tests in `test_nord_theme.py`; visual screenshots remain available via `ABX_VISUAL_DIR` |

### Not verified / remaining checks

- Manual end-to-end smoke test in Firefox GUI and a real Tampermonkey/Violentmonkey installation; the current browser regressions use Playwright/WebDriver, not the user's installed managers.
- Exact real-manager smoke results for intended Tampermonkey/Violentmonkey + browser/version combinations; Greasemonkey is unsupported (ADR 0022).
- Physical printer output, Edge, and PDF viewer variations. The default print-code coefficient is still based on the documented Chromium review; automated Chromium/Firefox fixtures do not certify every printer/viewer.
- Real Brave question submission remains blocked by automated CAPTCHA; fixture-based tests cannot validate server-side capture behavior.

---

## Historical v1.5.6 snapshot (2026-10-13)

Built from 1.5.5 by `patcher/patch-v1.5.6.js` (21 patch entries). **Every fix in it was
reproduced before being fixed, and verified after.** Nothing here is a guess.

| # | Patch group | Fixes | ADR |
|---|---|---|---|
| 01–05 | Tolerant DOM append + `init()` decoupling | Public issue #10 — Export button never created | 0014 |
| 06–08 | Shared question normaliser + API-sourced questions | Public issue #11, and the #9×#11 data-loss interaction | 0015 |
| 09–14, 20 | One slug function; TOC reuses the renderer's ids | Dead TOC anchors and the "highlighter skips headings" report | 0016 |
| 15–19 | Type tokens become the single source of heading sizes | Two of the four font sliders were dead | 0017 |
| 21 | `h3` inherits the heading colour the way `h2` does | `h3` rendered muted grey; Brave's own page uses one colour for both | — |

### Verification actually run

```
tests/test_button_injection.py   3/3 at document-start, 1/1 at idle, 0 page errors
tests/test_export_integrity.py   1.5.5: 6 dead TOC links, 1 duplicate id
                                 1.5.6: 0 dead, 0 duplicates
tests/test_font_sliders.py       1.5.5: h2 22→22px, h3 18→18px (dead), question hijacked
                                 1.5.6: h1/h2/h3 all move, question left alone, defaults unchanged
tests/test_h3_color.py           1.5.6: .answer h3 == .answer h2 in light AND dark;
                                 .citations-block h3 stays --text-secondary
patcher/patch-v1.5.6.js          21/21 markers unique, syntax check passed
```

### Not verified

- **Specific installed-manager regression reproduction.** The earlier reproduction was Chromium-based.
  The owner subsequently reported Chrome and Firefox working with both Tampermonkey and Violentmonkey;
  exact versions are intentionally not tracked and this is not a release blocker. The automated
  page-injection test still does not certify manager-specific behavior.
- **The `Show more` regex against a live toggle** in the *DOM fallback* path. The API path
  sidesteps it entirely, and the toggle was confirmed present and labelled exactly
  `"Show more"` on a live long question — but the fallback string surgery has not been
  exercised end to end.
- **At the v1.5.6 point:** Greasemonkey, mobile, print preview, and dark mode had no automated coverage. v1.5.7 adds offline Chromium checks for light/dark/mobile/print, but real manager and cross-browser print checks remain open.

---

## What's next (historical 2026-10-22 snapshot; superseded by the active v1.5.11 section above)

The owner authorized finalizing the v1.5.9 candidate locally. The requested local docs, issue drafts, and split guide are now staged. Remaining work is final review and verification only:

1. Restore/check the clipboard-permission screenshot and review the root README install copy — done locally.
2. Align public-staging technical docs and changelog with Safe Search and shopping — done locally.
3. Draft issue replies #8–#11 and create the visual private/public split guide — done; drafts remain private and unposted.
4. Run final repository diff, syntax, candidate/staged artifact, and baseline integrity checks.
5. Browser/userscript-manager tests remain unverified in this workspace; do not imply them as complete.
6. Do not commit, push, upload, tag, publish, or post without separate explicit authorization.

The standalone HTML safety caveat remains: HTML sanitization was declined. Standalone downloaded HTML is not necessarily safe, and the print-preview CSP does not protect downloaded HTML. Preserve the approved PDF Contents, ordinary answer links, and `keep_economy` policy.

**Deferred discussion:** the owner asked to postpone bulk-export discussion and be reminded later. Preserve research in `docs/plans/export-dialog-ux.md`; do not bring up packaging/pacing/failure-policy until the owner reopens it. Share links must remain complete, including the fragment; do not include an expiry date or duration in the export.

## Deferred, with reasons

| Item | Why deferred |
|---|---|
| TOC lists h3 as well as h2 | Visible change; needs the owner's call |
| `.answer { max-width: 70ch }` | Visibly narrows the page; one line, high value, needs sign-off |
| Remove or debounce the ADR 0005 button guard | ADR 0014 means the button no longer needs it, but removing it is a behaviour change needing its own test |
| h1/h3/h4 anchor dedup | Not user-visible until the TOC grows h3 support |
| Greasemonkey support | Not planned; explicitly dropped by the owner. Historical bridge experiments remain in ADR 0004; current decision is ADR 0022 |

## Userscript manager support

The v1.5.10 version bump has not yet been tested in a userscript manager's update flow; the table records prior owner-reported support evidence. Separately, the owner reported the Search-to-Ask flow worked before the bump, but did not supply the browser/manager pairing for that test.

| Manager | Project status | Owner-reported evidence (pre-v1.5.10) |
|---|---|---|
| Tampermonkey | Supported | Owner reported (2026-10-19) that Chrome/Firefox with Tampermonkey and Violentmonkey worked on v1.5.9; exact versions and pairings were not recorded. |
| Violentmonkey | Supported | Same owner report; no separate manager/browser pairings or exact versions were recorded. |
| Greasemonkey | Unsupported | Owner explicitly dropped support; no compatibility promise or release gate. ADR 0022. |

Keep the owner's testing report separate from assistant-run offline checks in `docs/TEST-STATUS.md`.

## Current v1.5.11 build command

```bash
python3 patcher/gen-question-text-v1.5.11.py
node patcher/apply-question-text-v1.5.11.js --check
node patcher/apply-question-text-v1.5.11.js
node patcher/apply-question-text-v1.5.11.js 'release-staging/Ask Brave Chat Exporter-1.5.11.js'
```

The runner uses guarded patches and a pinned v1.5.10 input hash; it writes only to `dev/` by default or to an explicit versioned path under `release-staging/`. It does not modify `releases/`, public staging, or a remote. See `docs/playbooks/release.md` before any future transfer.

### Historical v1.5.10 build commands

The previous local shopping/diagnostics candidate and finalizer were built with:

```bash
python3 patcher/gen-shopping-diagnostics.py
node patcher/apply-shopping-diagnostics.js
python3 patcher/gen-finalize-v1.5.10.py
node patcher/apply-finalize-v1.5.10.js
```

These commands describe the prior v1.5.10 staging snapshot; do not rerun them to build v1.5.11.

## Historical v1.5.10 testing checklist — 2026-10-24

These are the completed v1.5.10 staging checks; they are not the current v1.5.11 test status. See the active v1.5.11 section above and `docs/TEST-STATUS.md` for current commands and provenance.

**Assistant-run — PASS:**

- [x] Copy-label/version/host-metadata test — 34 supplied labels, 38 unique fallbacks, exact two host-wide matches, no Ask-only or wildcard match; all five v1.5.10 artifacts.
- [x] Shopping/diagnostics offline test — 6/6 synthetic cases on all five artifacts.
- [x] Visible-answer/source matching simulation — 14/14 offline cases on all five artifacts.
- [x] JavaScript syntax on all five artifacts; both active candidate/finalizer Python generators compile.
- [x] Candidate generator (53 guarded patches), finalizer (15 guarded patches), versioned/stable/public/asset identity, and unchanged baseline SHA.
- [x] Prior candidate-specific srcdoc/CSP browser regression passed in Chromium and Firefox on 2026-10-19 against the pre-bump v1.5.9 code; the 2026-10-22 rerun could not start because Python Playwright was missing (no assertion ran). No assistant-run live Search-to-Ask or manager update-flow test this turn.
- [x] `git diff --check`, checksum verification for all six deliverables, and public/private copy synchronization: **PASS** on 2026-10-24.

**Project-owner-reported — PASS (pre-version-bump manual route tests):**

- [x] On 2026-10-22 the owner reported final v1.5.9 worked and all tests passed. On 2026-10-24, before the v1.5.10 version bump, the owner reports both host matches, Search-to-Ask, direct Ask, Back/Forward, older sidebar and new conversations, correct answers/Sources, and no duplicate button passed. No exact browser/manager versions supplied; do not invent them.
- [ ] The owner has not yet reported testing the newly versioned v1.5.10 file itself.

**Not independently run by the assistant (not failures):**

- The full current userscript-manager/browser matrix, live Brave shopping traffic, real shopping request/event association, physical printers, and browser/PDF-viewer variations are not evidenced by assistant-run checks. The owner separately reports the prior v1.5.9 runtime behavior worked; do not present the assistant's scope limits or setup issue as failures.

Historical automated baseline (v1.5.7, passed 2026-10-14; does not certify the current candidate):

- [x] `tests/test_button_injection.py` — 3 document-start runs + idle, no page errors
- [x] `tests/test_export_integrity.py` — 0 dead links, 0 duplicate IDs
- [x] `tests/test_font_sliders.py` — defaults and five independent controls
- [x] `tests/test_h3_color.py` — light/dark answer and citations headings
- [x] `tests/test_nord_theme.py` — palette, contrast, print/PDF, theme persistence, both mobile themes
- [x] HTML light/dark desktop and 375px checks; generated two-page PDF visually reviewed

Prior owner-reported Chrome/Firefox use with Tampermonkey and Violentmonkey applies to earlier builds,
not the current candidate; do not promote those earlier results as candidate certification. Separately,
on 2026-10-25 the owner reported that the requested Firefox 150.0.3/Tampermonkey 5.5.0 Reading-PDF
check passed; that result is owner-reported rather than assistant-run (see `docs/TEST-STATUS.md`).
Native print-dialog, physical-printer, and PDF-viewer variations remain outside the assistant's offline checks.

## Session log

**2026-10-25 (owner-published README synchronization)** — The owner said they edited and published the public README. Fetched the exact current raw `main` file from the supplied URL read-only and replaced the local `public_repo/Ask-Brave-Chat-Exporter/README.md` with the fetched 250-line, 18,335-byte file (SHA-256 `b2025c55c88013f0709d8476d8d8e2585ceb805c890d00b08c164eb66889e243`). Regenerated the seven-entry `For User Only/SHA256SUMS.txt` and mirrored `docs/public-staging/SHA256SUMS.txt`; all checksums pass. Updated handoff/guidance to distinguish the README publication from the still-owner-managed v1.5.11 versioned release and Greasy Fork update. No assistant remote write or user-upload edit.

**2026-10-25 (owner-reported native Reading-PDF pass)** — The owner replied that the requested Firefox 150.0.3/Tampermonkey 5.5.0 verification passed and supplied an exported Reading PDF. Read-only PyMuPDF inspection found four A4-sized pages (596×842pt); the page-1 Contents title and first Q1 label begin at x=52.8pt, consistent with the new inner gutter. The owner said everything was fine but did not separately enumerate each sub-check or restate print settings. Updated the active release status and test provenance to record the owner-reported pass. No code or assistant remote action followed at that point; the later owner-published README edit is recorded in the subsequent session entry.

**2026-10-25 (v1.5.11 local release preparation)** — At the owner's request, prepared the local public-release package from the guarded v1.5.11 artifact: updated the five public-root files, copied the exact script to the stable alias and versioned GitHub attachment, preserved the v1.5.10 asset, wrote the GitHub release draft and a Markdown Greasy Fork description based on the supplied description's section order, updated checksums and transfer guides, and kept `public_repo/` at exactly two folders. Candidate, stable alias, and v1.5.11 asset have the same SHA-256 `14ff380efc8087e9aef44613c13996dcc6fbd0e025420f11fbe31745a6d9aa66`. At initial preparation, the public README was fetched read-only before local revision; the owner later published an edit, which is recorded in the subsequent synchronization entry. The user upload was not changed. At that preparation point, before the later owner confirmation, native Firefox 150.0.3/Tampermonkey 5.5.0 verification was still pending. At that preparation point, no assistant remote write occurred; the later owner-published README synchronization is recorded in the subsequent session entry.

**2026-10-25 (validated Reading-table follow-up)** — Resolved missing GTK runtime libraries in temporary user space to run Firefox 150.0.3 headless. Added guarded v1.5.11 logic tagging heading/table groups with 1–8 body rows and a `@media print` keep-together rule emitted only for the Reading profile. Added `tests/test_reading_table_pagination.py`, which uses the candidate's actual wrapper/CSS functions: the 7-row group moves intact at a forced page boundary; a 45-row table fragments across multiple pages with repeated headers accompanied by data; an oversized seven-row group also fragments with repeated headers; all rows appear once; Print-friendly/standalone profiles receive no rule. Printed the supplied HTML with candidate CSS; its 7-row table sits together on page 3 in a 4-page PDF. The headless baseline split it across pages 2–3 but did not reproduce the exact header-only orphan in the supplied PDF; owner validation in native Firefox/Tampermonkey remained pending as of that session; the later same-day owner confirmation is recorded above. Promoted the guarded build to local versioned staging; candidate and stage are byte-identical (193,916 bytes, SHA-256 `cf1f2a2de495af5e82be93abb00e32ee90f8154cedb7536bd53dd77e7d459698`). Archived both timeout-only artifacts (SHA-256 `bed1c8d05a0b8d099c6f988c083446893008a2144c0c8eeb9eb44a4e823263b6`) and updated test/status/handoff docs. No public staging, remote release, commit, push, upload, Greasy Fork edit, GitHub action, or issue reply.

**2026-10-25 (v1.5.11 PDF follow-up)** — Parsed the supplied Reading and Print-friendly PDFs; confirmed a Reading-only orphaned table header and left pagination CSS unchanged. Retrieved the owner-supplied raw v1.5.11 Gist and verified its SHA-256 equals the pre-timeout local candidate. Added a guarded patch that cancels the preview-load timer once the iframe document is validated, before font wait/printing; added a mocked regression that fails on the old candidate and passes on the updated one. Promoted the tested code to the versioned local staging artifact (candidate and stage SHA-256 `bed1c8d05a0b8d099c6f988c083446893008a2144c0c8eeb9eb44a4e823263b6`), archived the prior question-text-only stage, and updated test/status/handoff docs. The dim overlay was traced to `startExport()` awaiting the print flow and is not the timeout cause. The owner reports the updated timeout fix works; exact post-fix test conditions were not provided. No print CSS, public files, or remote release state changed; no commit, push, upload, publication, Greasy Fork edit, GitHub action, or issue reply.

**2026-10-24 (v1.5.11 question-text candidate)** — Confirmed published v1.5.10 as the immutable input and generated the guarded v1.5.11 raw-question candidate. Raw question text is preserved while normalized text remains matching-only; no PDF CSS or unrelated behavior changed. Offline checks passed (question text/Markdown 11/11, visible answer/Sources 15/15, shopping/diagnostics 6/6, metadata and syntax). Generated a byte-identical versioned local artifact and updated ADR 0031, invariants, technical notes, tests, changelog, handoff, and state. Owner-reported real-Brave checks apply to the earlier pre-bump candidate, not the exact v1.5.11 file. Reading-PDF table-header report remains separate/unconfirmed; no print CSS changed. No commit, push, upload, publication, Greasy Fork edit, GitHub action, or issue reply.

**2026-10-24 (repository mapping correction)** — The owner clarified that `bravearena` is the private development repository and `Ask-Brave-Chat-Exporter` is the separate public product repository. Recorded the repo-role correction in ADR 0030, corrected active upload/release guidance, updated the two-repo diagram, and added `docs/playbooks/private-development-repo.md` with the private sync map and privacy exclusions. No remote action or file upload occurred.

**2026-10-24 (v1.5.10 staged)** — The owner reported Greasy Fork's warning that a no-bump code edit might not reach existing installs and chose a coordinated 1.5.10 version bump. ADR 0029 supersedes ADR 0028's release-version decision while retaining its exact host matches and intentional pre-Ask button visibility. Built the candidate from the unchanged v1.5.9 baseline, finalized the versioned script and stable alias, prepared the five public root files and new-release instructions, marked the superseded no-bump handoff historical, and archived the prior artifacts/transfer snapshot. Offline tests and checksums are recorded in `docs/TEST-STATUS.md`. No commit, push, Greasy Fork edit, GitHub release, upload, or issue reply.

**2026-10-19** — Promoted the read-only visible-answer candidate (SHA-256 pinned) to a local v1.5.9 release candidate with a 15-entry guarded patcher. Removed the opt-in ABX debug panel/report, decision/last-export snapshots, and export-mode debug log; corrected capture-method tooltips, added visible dynamic help and a clipboard/latency notice, and updated export metadata wording. No shopping cards were added; markup order/card counts were documented. A later same-day inspection of the user-provided overlapping HAR extracts verified item-level payloads and example API-to-card mapping; see the Shopping-source evidence section above and the dated handoff. README, technical notes, roadmap, tests, state, and public-staging changelog keep shopping distinct from Sources and explicitly out of this release. Added `tools/capture-shopping-turn-markup.js` for sanitized `.tap-round` captures from the AirPods and Xiaomi examples. The 14-case offline answer-version test passes; JavaScript syntax and debug-marker checks pass. After installing Playwright 1.64.0, pypdf 6.21.1, Selenium 4.51.0, Chromium 156.0.8078.4, Firefox 157.0, and host libraries, the exact candidate's `tests/test_pdf_srcdoc_csp.py` passes in Chromium and Firefox; the harness does not certify native nested-frame PDF annotations or managers. The owner reports Chrome/Firefox with both Tampermonkey and Violentmonkey work; exact versions are not a priority and remain untracked. GitHub connector lookup was unsupported; no commit, push, upload, or publication.

**2026-10-17** — Reviewed the user's separate patched4 candidate; added a candidate-only srcdoc/CSP regression and documentation; recorded Greasemonkey as unsupported in ADR 0022, current manager policy, issue template, and triage/release guidance. The initial Playwright 1.64 Chromium 156 / Firefox 157 test overinterpreted live Chromium srcdoc href resolution as a native PDF failure. User-supplied Chrome PDFs have 18/18 and 11/11 Contents links resolving to internal named destinations; later Firefox Reading and Print-friendly PDFs confirm profile-specific citation visibility. The owner confirms the earlier review copy's Contents and manual Close work in Chrome and Firefox. The owner authorized a separate review copy with the print-only URL suffix removed, afterprint no longer auto-closing, and the Close control available manually. A further authorized update moved the HTML print-source checkbox into an HTML-only options group with visible help. The expanded candidate regression passes the full matrix in Chromium and Firefox: HTML screen citations are unaffected and HTML print follows the checkbox; Reading-PDF citations remain regardless of the checkbox; Print-friendly hides them regardless. The candidate-specific test fails the original upload on the old UI/suffix/close behaviors and passes the separate review copy in Chromium and Firefox. The checked-in Blob-route preview and workflow regressions passed earlier. The uploaded candidate and checked-in release remain untouched; no commit, upload, or publication.

**2026-10-14** — v1.5.7 built from v1.5.6 with 18 guarded patch entries; generator rerun clean and syntax check passed. Implemented the approved type defaults/Code slider, Nord5/Nord0 syntax theme, persisted Auto/Light/Dark toggle, targeted dark table-header and print-tip fixes, and print rules including 0.5in margins. All five Playwright tests pass. Light/dark desktop and mobile screenshots were reviewed; a two-page Chromium PDF was visually reviewed and the 0.92 code coefficient selected (ADR 0019). No commit or publication. Real Firefox/userscript-manager checks and a table-spanning print fixture remain open. Bulk discussion remains postponed.

**2026-10-13** — v1.5.6 built. Four defects reproduced and fixed (ADR 0014–0017), three
Playwright tests added, repo reorganised into `releases/ patcher/ tests/ tools/ evidence/
docs/ archive/`, missing `docs/TECHNICAL.md` and `GLOSSARY.md` written, `docs/INVARIANTS.md`
and `docs/NOTES.md` created, ADR 0005's wrong Context superseded, ADR 0007's committed
tool-artifacts cleaned.

**2026-10-12** — v1.5.5 built (not shipped). ADR 0009 reversal, table fidelity, Auto-mode
clipboard fallback, code-block wrapping, scroll-position TOC highlighter, dialog status sync.

**2026-10-10 (status corrected 2026-10-22)** — v1.5.3 was built and the list-indent CSS was fixed, but the project owner confirms it was not published; the public release remained v1.5.2.
Greasemonkey documented as partial.

**2026-09-25** — Diagnostic-first approach adopted. Callout question format decided.

**2026-09-24** — First checkpoint. API + clipboard pipelines verified. Print CSS overhauled.
