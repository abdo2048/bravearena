# Notes — bugs, deferred work, and ideas

A running log of deferred work and detailed evidence. Completed items remain here when their evidence is still useful; headings carry their current status. The Done section below points to accepted decisions and completed work.

Legend: **[bug]** broken now · **[risk]** works but fragile · **[ux]** user-facing polish ·
**[idea]** enhancement · **[work-in-progress]** local implementation staged but not published · **[chore]** repo/process

---

## Current notes and retained evidence

### [work-in-progress] v1.5.11 raw question body — local candidate validated offline

The local v1.5.11 candidate preserves multiline question text while normalizing only at identity/matching
boundaries. It removes Brave's Show more/Show less controls structurally from a clone, rather than deleting
suffix words. Assistant-run synthetic regressions pass: 11/11 question-text/Markdown, 15/15 answer/Sources,
6/6 shopping/diagnostics, plus metadata and syntax checks. The owner separately reports real-Brave testing
of the earlier pre-bump candidate with collapsed/expanded equality, Sources, HTML, Reading PDF, and
Print-friendly PDF working. Exact artifact/browser provenance is recorded in `docs/TEST-STATUS.md` and
ADR 0031. The versioned v1.5.11 release remains unpublished. Its local release package is prepared in sibling
`public_repo/`. The owner has since published an edited README to public `main`; the workspace copy now matches
the fetched file exactly. The assistant made no remote write; the Greasy Fork source/update remains owner-managed. The current candidate and
versioned staging artifact are byte-identical and include the source-matched preview-timeout correction plus
two Reading-only print fixes: short-table pagination and the Contents-page inner gutter. The prior table-only pair is preserved in
`archive/release-history/v1.5.11-question-text-pdf-timeout-reading-table-only/`; timeout-only and earlier
question-text-only pairs remain in their documented archive folders.

### [headless validation and owner-reported native pass] Orphaned table header in Reading PDF

Read-only parsing confirms the supplied Reading PDF has the table header alone near the bottom of page 2,
then repeats it above page-3 data. The supplied Print-friendly PDF keeps the page-2 header with a data row
and repeats a header on its continued page, so this is profile-specific. The supplied HTML already has a
repeated `thead` and anti-orphan `break-after`/`break-before` rules, but these did not prevent the Reading
orphan. A local print-only workaround now marks heading/table groups with 1–8 body rows and applies
`break-inside: avoid-page` only to those groups in the Reading PDF profile. Print-friendly and standalone
HTML printing do not receive the new rule. Long tables remain fragmentable with repeated `thead` headers.

The guarded v1.5.11 candidate passed `tests/test_reading_table_pagination.py` in Firefox 150.0.3 with A4,
0.5in margins, and backgrounds on: a short group stayed together at a forced page boundary; a 45-row
table fragmented across five pages (2–6), with every repeated header accompanied by data and all
rows present exactly once; a content-tall seven-row group also fragmented with repeated headers and data.
The supplied HTML also printed with the candidate rule, moving its 7-row table
group to page 3; the headless baseline using the same CSS without the new class split the table over pages
2–3 but did not reproduce the exact header-only page from the supplied PDF. This assistant-run check is headless validation, not owner/Tampermonkey/native-dialog certification. On
2026-10-25, the owner reported that the requested native Firefox 150.0.3/Tampermonkey 5.5.0 verification
passed and said everything was fine; the individual sub-checks and print settings were not itemized in that
message. Do not add table-wide `break-inside: avoid` or suppress repeated headers. See ADR 0020 and `docs/TEST-STATUS.md`.

### [headless validation and owner-reported native pass] Reading-PDF Contents gutter

The user's `output.png` points to a different layout issue from the table header: the printed Contents text is flush against the `#f8fafc` page ground. Code audit found `.printed-contents` is a direct child of `<body>`, outside the padded `.main-content`, and its shared print rule had only `padding-bottom: 0.45rem`; the heading had no top/side pad and list rows had only vertical padding. The other shaded Reader components inspected already have interior padding, so they were left unchanged.

The local v1.5.11 fix adds `padding: 1.25rem 1.4rem 0.45rem` only in the Reading print branch, matching `.main-content`'s top/side gutter. It leaves the transparent page ground, `@page` margin, Contents break/links, Print-friendly, and standalone CSS unchanged. In headless Firefox 153.5.0 ESR, the A4/0.5in/background-on PDF positions the Contents title at x=52.8pt/y=65pt versus x=36pt/y=50pt in the no-fix control; Print-friendly remains at x=36pt. `tests/test_reading_content_padding.py` verifies the text coordinates and profile isolation. On 2026-10-25 the owner reported the requested Firefox 150.0.3/Tampermonkey 5.5.0 validation passed.
The supplied four-page Reading PDF was inspected read-only: its page-1 Contents title and first Q1 label
start at x=52.8pt. See ADR 0032 and `docs/TEST-STATUS.md` for provenance and limitations.

### [locally corrected — owner reports working] Delayed PDF-preview timeout warning

The owner supplied an active `@version 1.5.11` raw script whose SHA-256 exactly matches the prior local
question-text candidate. Fresh logs show the warning in both Reading and Print-friendly flows after refresh:
`Export failed: Error: The PDF preview did not finish loading.` The preview can remain usable and the PDF can
be saved; do not call this an export failure.

The 20-second timeout starts before `srcdoc` load and remains armed after the frame document is validated,
through font readiness and `previewWindow.print()`. A long native print wait can therefore trigger a stale
*load* timeout. The current local v1.5.11 candidate clears the timer immediately after checking the isolated
document's body/container, before fonts and print. `tests/test_pdf_preview_timeout.mjs` passes on the updated
candidate and fails on the pre-fix source; this is a deterministic mocked regression, not native Firefox or
Tampermonkey certification.

`startExport()` shows the dimming overlay, awaits `printHTMLInPopup()`, and hides the overlay when that
promise resolves or rejects. The overlay reports the pending print workflow and is not the cause of the
load-timeout. The timeout fix does not change how long the overlay remains while Firefox's print call is
active. The owner reports the updated fix works; exact post-fix test conditions were not detailed.

### [completed] Shopping results — included in published v1.5.9 (2026-10-22)

The approved scope is to export shopping blocks at their answer positions in Markdown, HTML, and PDF,
separate from formal **Sources**, as static read-only content. Preserve the selected product records and
regional offers; do not click Brave's “View all,” fetch retailer pages, infer/update prices, or include image
carousels/other enrichment types. The owner clarified that “three” refers to the three-column layout,
not a product-count cap; preserve all eligible results after the approved URL and nested-offer exclusions.
The v1.5.9 candidate implemented these shopping capture and rendering rules and was published on
2026-10-22. The unchanged source baseline remains preserved at
`releases/Ask Brave Chat Exporter-1.5.9.user.js` as historical build input; it is not the finalized
public v1.5.9 script.

That baseline file still reduces `augment_with_shopping` to its type and query and does not intercept
`/api/tap/v1/run_tool`, so it does not export shopping items. Keep this baseline evidence distinct from
the published, finalized v1.5.9 artifact.

Sanitized DOM captures are at `uploads/brave-shopping-airpods-markup.json` and
`uploads/brave-shopping-xiaomi-markup.json`. AirPods has three ordered shopping blocks with five cards
each, following three assistant-message segments. Xiaomi has a separate image augmentation, then five
shopping cards after Xiaomi 17 Ultra content and two after Xiaomi 17 content; the final Xiaomi 17T segment
has no shopping block. Each shopping block is inside `.message.augment`; sibling order within `.tap-round`
preserves placement. Prefer `.enrichment-content.shopping` and `.enrichment-card-item` over generated
`svelte-*` suffixes.

### Live HAR evidence (2026-10-19)

The user-provided extracts are `/home/user/uploads/brave-shopping-airpods-har-extract.json` and
`/home/user/uploads/brave-shopping-xiaomi-har-extract.json`. Both contain useful `/api/tap/v1/run_tool`
response bodies; no new chat, rerun, or HAR export is needed to establish the payload shape.

| API conversation (from signed request) | Shopping query | API results | Cards in paired DOM snapshot |
|---|---|---:|---:|
| Xiaomi (`09b35b23…`) | `Xiaomi 17 Ultra` | 13 | 5 |
| Xiaomi (`09b35b23…`) | `Xiaomi 17` | 2 | 2 |
| AirPods (`09b3bc64…`) | `Apple AirPods Pro 3` | 8 | 5 |
| AirPods (`09b3bc64…`) | `Apple AirPods 5 wireless charging case` | 33 | 5 |
| AirPods (`09b3bc64…`) | `AirPods Max 2` | 49 | 5 |

That is five unique `(signed conversation, shopping tool, query)` request/result sets and 105 item records,
not 20 or 14 unique products. The AirPods-labeled extract has 1,108 HAR entries, 21 filtered API calls,
20 counted `augment_with_shopping` occurrences, and three DOM blocks. The Xiaomi-labeled extract has 821
entries, 16 API calls, 14 counted events, and two DOM blocks. The network logs overlap: both include two
identical Xiaomi shopping-call rounds and one AirPods round; the later AirPods extract includes a second
AirPods round. The repeated `run_tool` result arrays are identical for each conversation/query. `get_current_state`
responses also replay the same shopping events, so `shoppingEventCount` counts occurrences across direct
tool responses and restored/shared state responses, not unique requests or products. Use signed conversation
ID plus tool/query (and response identity if needed) to deduplicate network events; never deduplicate product
records by product name.

The AirPods shopping calls are signed for the AirPods link ID (`09b3bc64…`). The Xiaomi shopping calls and
Xiaomi DOM snapshot correspond to a different API ID (`09b35b23…`). The supplied link labelled “xiami” has
ID prefix `09b327ce…`, whose query string also says AirPods; that ID appears in `has_current_state` polling,
not on the Xiaomi shopping `run_tool` requests. Keep this provenance mismatch explicit rather than assigning
the Xiaomi results to the linked `09b327ce…` ID. The DOM snapshot itself is clearly the Xiaomi question.

Each `augment_with_shopping` response has `service_response.type="shopping"` and a `results[]` array. All
105 records are `subtype="product"`; every record has a title, top-level result URL, `meta_url.hostname`,
thumbnail, `product.price`, and a non-empty `product.offers` list. Across the 105 records there are 109
nested offers, each carrying `price`, `priceCurrency`, and `url`; currencies include USD, GBP, EUR, AUD,
MYR, AED, and CAD. `product.url` has no usable value on 11 records, so do not require it when a top-level result URL
exists. Descriptions are present on only 55/105 records and ratings on 15/105; treat those fields as
optional. One AirPods Max result has five repeated identical USD offers, so preserve the raw offer array
unless a deliberate display rule is approved.

For all 22 cards in the paired DOM captures, the corresponding first results in API order match on card
title, merchant host, numeric price, and link origin/path. The HAR extractor intentionally strips query and
fragment from DOM URLs; the API response bodies retain their result URLs. This verifies the item-to-card
mapping for these examples while preserving the extractor's privacy treatment of the DOM snapshot.

The result lists are not semantically clean: the Xiaomi 17 query also returns Xiaomi 17T; the AirPods 5
query includes accessories such as a case and chargers; the AirPods Max results include marketplace listings
whose titles disclose condition issues. Preserve API order and individual records rather than silently
filtering or merging by name. The API returns more records than the current carousel DOM displays (for
example 49 results but five visible cards). The three-column table/grid is a layout, not a three-product
limit; include every eligible API result after the approved exclusions. Do not click “View all.”

`tools/extract-shopping-har.js` remains available for historical HAR inspection, and
`tools/capture-shopping-api.js` remains separate developer tooling. The future-only capture for the
supplied AirPods `(3).html` recorded a `regenerate_answer` stream with 201 events and no shopping
augmentation; this supports no matching shopping augmentation for that generation, not that shopping was
never present. Earlier HTML exports contain shopping markup. The supplied Reading PDF has not been
independently text-extracted. These tools omit headers/cookies and redact auth/session-like fields, but the
HAR extract still contains user query text, conversation IDs, product/retailer URLs, and API/DOM content.
Treat it as local developer evidence, not a user-facing diagnostics report or a privacy-minimized fixture.
The local capture/export work remains separate from the unchanged v1.5.9 release baseline.

### [completed] User-triggered Copy diagnostics — included in published v1.5.9 (2026-10-22)

The approved Copy diagnostics flow is implemented in the local candidate as an on-demand report: show a
redacted preview, require separate Copy confirmation, generate locally only, send no telemetry, and warn
that copying replaces the clipboard. The strict minimal allowlist excludes questions/answers, transcript
text, citation URLs, chat URL/conversation ID, raw API payloads, request headers/nonces/signatures,
symmetric keys, cookies, localStorage, clipboard contents, and raw stacks that may expose them. Browser/
manager versions remain omitted. The HAR extractor is separate developer tooling and is not used as the
Copy diagnostics payload. This flow was included in the published v1.5.9 script. The 2026-10-21
handoff is historical; current release state and the local metadata correction are recorded in
`docs/handoff/2026-10-24.md`.

### [risk] Chromium's live srcdoc fragment resolution differs from native PDF destinations

The patched4 candidate rewrites fragment hrefs to `about:srcdoc#...` only in Firefox. A Chromium
156 page-injection test showed that, in the *live embedded srcdoc DOM*, an untouched
`href="#section"` resolves against the parent Ask Brave URL, and clicking it navigates the frame
to that URL. This is a real live-preview DOM behavior, but it does **not** establish how the native
print pipeline encodes Contents links in the PDF.

The owner supplied four PDFs printed from patched4 in Chrome (Reading and Print-friendly for two
conversations). A pypdf annotation audit found 18 internal link annotations with 18 matching named
destinations in each first-conversation PDF, and 11 with 11 matching destinations in each second-
conversation PDF; there were no unresolved internal destinations. The owner also confirms the
Contents links work when viewing those PDFs in Chrome and Firefox. Thus the earlier conclusion that
patched4's Chrome PDF Contents links were broken was an overclaim from a DOM-only test. The harness
now logs live-fragment behavior as diagnostic and does not treat it as a PDF failure. The actual
nested-frame native print path still needs a repeatable automated fixture; standalone HTML and DOM
navigation tests are not substitutes. Do not add an `about:srcdoc` rewrite based only on the DOM
probe. Preserve ordinary answer hyperlinks.

### [ux] PDF print CSS URL suffix — included in the v1.5.9 candidate

In the original patched4 print stylesheet, `a[href]:not([href^="#"]):not([href^="about:srcdoc#"]):not(.citations-block a)::after`
set `content: " (" attr(href) ")"`, explaining why example2 showed the link label followed by
the URL in parentheses while HTML showed only the label. The separate review copy removed the
print-only suffix while keeping each actual `<a href>` intact, and the finalized v1.5.9 candidate
includes that change. The exact candidate passed `tests/test_pdf_srcdoc_csp.py` in Chromium 156.0.8078.4
and Firefox 157.0. In Chromium's supplemental standalone PDF copy, the target URL was not appended as
visible text and the external URI annotation remained. This is not a native nested-frame PDF annotation
audit.

### [bug] PDF preview Close can be blocked after an automatic close attempt — fixed in candidate

The original uploaded patched4 candidate shared `closePreview()` between `afterprint` and the manual
button, set `closeScheduled` before `window.close()`, and consequently prevented a manual retry. The
reviewed correction leaves the preview open after Save or Cancel, exposes the Close button independently
of `afterprint`, and lets a manual click attempt `window.close()`. The separate review copy passed the
Playwright check in Chromium 156 and Firefox 157 (afterprint attempts: 0; manual close attempts: 1).
The v1.5.10 candidate carries this correction forward, but that result is not an end-to-end native
print-dialog/userscript-manager test; `afterprint` cannot distinguish Save/Print from Cancel.

### [risk] 12-hour answer-candidate cutoff and sub-conversation selection need focused testing

The published v1.5.10 code (inherited by the local v1.5.11 candidate) ignores stored answer candidates
older than 12 hours. The owner reports that a test after about 20 minutes restored capture data/Sources. The direct URL-id shortcut can still
select only that bucket when it has data. Before treating the longer window as robust, test old/new turns,
follow-ups/sub-conversations, and multiple recent conversations with similar first questions. This risk
remains open in the current release candidate.

### [accepted risk] Standalone HTML raw markup — sanitizer deferred by owner

The owner does not want HTML sanitization, on the view that exports come from Brave. No sanitizer is
approved or implemented. Technical caveat: the exporter runs `marked.parse(m.content)` on captured answer
Markdown and embeds the result in a downloaded standalone HTML file; that is not necessarily the same as
Brave's sanitized live DOM. The print-preview iframe has a restrictive CSP, but the downloaded HTML does
not. Raw HTML or unsafe URL forms may therefore remain active. Respect the owner's decision not to add a
sanitizer, but do not describe standalone exports as sanitized or inherently safe; revisit only if the
owner changes scope.

### [ux] HTML source-print setting clarified in v1.5.9; retained in v1.5.10

The original checkbox had its scope only in a `title` tooltip and remained visible when HTML export was
not selected, directly under the PDF profile. The v1.5.10 candidate carries forward the revised `HTML
print options` group, shown only when HTML is selected, with visible help that it affects Ctrl+P from the
downloaded HTML rather than direct PDF output. The PDF profile help says Reading keeps available cited
Sources and Print-friendly hides them. The expanded `tests/test_pdf_srcdoc_csp.py` regression passed on
the pre-bump v1.5.9 candidate in Chromium 156.0.8078.4 and Firefox 157.0: HTML screen citations are unaffected
by the checkbox, HTML print follows it, Reading PDFs keep available citations either way, and Print-friendly
PDFs hide them either way. It has not been rerun on the v1.5.10 file.

### [bug] `__unknown__` conversations are captured but unrecoverable

When the conversation id cannot be parsed from the request URL, `abxConv()` files everything
under `'__unknown__'`. Those turns have `question: null`, so `abxRelevantConversations()` can
never match them and their answers are dropped. v1.5.6 makes this *visible* (a
`console.warn`), which is the right first step, but the data is still lost.

Seen in the wild — a user's own console output showed a `__unknown__` bucket holding three
complete answers.

Two things to do: (a) find out *why* the id parse fails — that is the real bug; (b) consider
matching `__unknown__` by turn count when exactly one unmatched bucket and one page exist.
(a) before (b).

### [bug] h1/h3/h4 anchor ids are not deduplicated

`abxUniqueSlug()` only runs for `depth === 2`, because that is the only level the TOC links.
Two identical h3s in one answer still collide on one id. Not user-visible today (nothing
links to them), but it will become visible the moment the TOC grows h3 support — and that is
a reasonable thing to want for long answers.

### [risk] The scrollspy measures `offsetTop`, which is `offsetParent`-relative

`updateActiveTOC()` compares `sections[i].offsetTop` against a document scroll position.
Today this is correct only because no ancestor of `.answer` is positioned — I checked:
`.question`, `.code-wrapper` and `.table-outer` are `position: relative`, but `.container`,
`.main-content` and `.answer` are not. If anyone ever adds `position: relative` to
`.main-content`, every offset silently shifts and the highlighter breaks again — with no
error. Worth switching to `getBoundingClientRect().top + scrollY`, which is
`offsetParent`-independent, or at minimum adding a comment and a test.

### [risk] The Export button's MutationObserver runs on every DOM mutation

`abxInstallButtonGuard` (ADR 0005) observes `document.documentElement` with `subtree: true`
and calls `document.getElementById` + `getComputedStyle(document.body)` on every mutation.
On a streaming Svelte page that is a lot of forced style recalculations. It is not currently
a reported problem, and ADR 0014 means the button no longer *needs* the guard to survive —
but removing the guard is a behaviour change that needs its own test. Candidate for a
follow-up: keep the guard, debounce it.

### [risk] `revokeObjectURL` delay is a fixed 60 s

The fix for public issue #8. A user who leaves the Save dialog open longer than a minute hits
the original bug again. Cheap hardening: also revoke on `pagehide`, and revoke the previous
blob when a new export starts.

### [ux] TOC lists only h2

`generateTOCHTML()` used to call `extractH2Headers()`; v1.5.6 removed that function and now
reuses the renderer's recorded ids, but still only records `depth === 2`. Long answers with
h3 subsections get no sub-entries. Probably worth adding, with h3 indented — but it is a
visible change, so it needs the owner's call.

### [ux] Line length is ~100 characters

`--container-max: 1000px` with `4rem` padding leaves ~900px of text. At 18px Inter that is
roughly 100 characters per line; comfortable reading is 60–75. `.answer { max-width: 70ch }`
is a one-line change and probably does more for readability than any font size. Needs owner
sign-off because it visibly narrows the page.

### [idea] Pixel-baseline screenshot diff for exported HTML

`tests/test_nord_theme.py` now captures optional 375px and 1400px screenshots in both themes and
asserts the key palette/type/overflow invariants; the v1.5.7 screenshots were manually reviewed.
A stable pixel-baseline diff is still not implemented. Consider it only if future visual changes
need automated screenshot comparisons; it is not required for the current release.

### [idea] Ship captured API payloads as fixtures

The interception code already sees `get_current_state` responses. Dumping one per interesting
conversation into `tests/fixtures/` would make the whole export pipeline testable offline —
no bot-check, no network, fully reproducible. Would also let the Markdown and HTML generators
be tested without a browser at all.

### [chore] `docs/TECHNICAL.md` was missing for at least one session

`AGENTS.md` and `docs/STATE.md` both listed it as reading items 2 and 3, and it did not exist
anywhere in the repo (only in the public repo, at a different path). A router whose first
destinations are dead ends is worse than no router, because the model trusts it and stops
looking. Now restored, and `docs/playbooks/release.md` runs a link check.

### [chore] `evidence/` needs a README

The artifacts there are cited by ADRs but nothing explains what each one is or how it was
captured. `evidence/divider-analysis/` in particular is the entire basis for ADR 0013 and
should say so.

### [chore] Two files named `Ask Brave Chat Exporter-1.5.4.user.js`

One was at the repo root, one under the old `build/`. Both are now in
`archive/legacy-builds/` (the root copy is suffixed `.root-copy`). Confirm they are identical
before deleting either.

## Done — moved out of this file

- **Export button never created at document-start** → ADR 0014, v1.5.6.
- **Questions taken from the DOM instead of the API** → ADR 0015, v1.5.6.
- **Two slug functions breaking TOC links and the scrollspy** → ADR 0016, v1.5.6.
- **Dead font sliders and type defaults** → ADR 0017/0018, v1.5.7. Approved body/heading/question/code defaults and five-slider behavior are implemented and tested; the 70ch line-width idea remains deferred.
- **Floating Marked dependency** → ADR 0024. The local v1.5.9 candidate pins Marked 15.0.12; pinning reduces version drift but does not sanitize answer content.
- **Safe Search match and supplied Brave Copy labels** → ADR 0023. The v1.5.9 release added Safe Search and covers 34 supplied distinct labels with 38 unique fallbacks.
- **Search-to-Ask SPA transition can leave Export absent until refresh** → ADR 0028 for the exact two-host matches and intentional button visibility; ADR 0029 supersedes its no-version-bump release plan and sets v1.5.10 for update propagation.
- **Stable raw install/update alias** → ADR 0025. The staged local alias points `@updateURL` and `@downloadURL` at the selected raw GitHub path; it is not live until an approved publication.
- **ADR 0007 had AI-tool artifacts committed into it** (`</BDS:create_file>` and an embedded
  copy of ADR 0008) → cleaned 2026-10-13.
- **`build/_recovered.pkl` and three copies of 1.5.4** → removed / archived 2026-10-13.
