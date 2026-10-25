# Development changelog — private

This is the complete project history, including unpublished drafts, issue-test builds, and temporary versions.
It is retained for the private development workspace and must not be copied as the public changelog.
The public release history is maintained in `public_repo/Ask-Brave-Chat-Exporter/CHANGELOG.md` (workspace-root-relative path).

**Release status (updated 2026-10-25):** v1.2 (2025-12), v1.5.2, v1.5.9, and v1.5.10 are public releases; the official GitHub release page lists v1.5.10 as published on 2026-10-24. Versions v1.5.3–v1.5.8 remain unpublished private development, draft, or issue-test history. The local v1.5.11 candidate/staging includes the question-text fix, source-matched PDF-preview timeout correction, and two locally validated Reading-only print fixes: short-table pagination and the Contents-page gutter; it remains unpublished. At the owner's request, the five-file public package, versioned release asset, GitHub draft, and Greasy Fork Markdown description are now prepared locally. The owner reports the timeout fix works and, on 2026-10-25, says the requested native Firefox 150.0.3/Tampermonkey 5.5.0 Reading-PDF validation passed. The owner supplied an exported PDF; the exact sub-checks/settings were not separately itemized. The owner has since published an edited README to public `main`; the workspace copy is synchronized to the fetched file. The versioned v1.5.11 release remains owner-managed and unpublished. The assistant performed no remote write. The no-bump v1.5.9 Greasy Fork edit was not saved; its superseded plan is marked historical in the dated handoff and private release draft, while ADR 0029 records why it was replaced.

## Changelog

### v1.5.11 (local candidate 2026-10-24–25; unpublished)
- **Preserve raw multiline question text.** Exported question bodies retain line breaks, tabs, and indentation rather than using a matching normalizer that collapses whitespace.
- **Exclude Brave's expand/collapse UI structurally.** Clone the bubble and remove buttons/role controls; preserve user-authored text such as “Show more” or “Show less”.
- **Keep matching behavior.** Use normalized question text only for conversation identity and answer/Sources matching; multiline questions still match the correct captured answer and Sources.
- **Reading-PDF short-table pagination fix.** Affected heading/table groups with 1–8 body rows receive a print-only keep-together class in the Reading PDF profile. Long tables remain fragmentable and their `thead` continues to repeat; Print-friendly and standalone-HTML print CSS are unchanged. Firefox 150.0.3 headless tests passed on a forced page boundary, a 45-row long table, and an oversized seven-row group that still fragments. The supplied Reading HTML's seven-row table prints together on page 3; the exact header-only page from the supplied PDF was not reproduced in the headless baseline; the owner later reported that the requested Firefox 150.0.3/Tampermonkey 5.5.0 native check passed.
- **Reading-PDF Contents padding audit and correction.** Inspection found that the top-level print-only `.printed-contents` nav had zero top/side padding, unlike the already-padded reader/content cards, question callouts, citations, code, shopping, and table cells. The Reading-only print rule now gives it the existing `1.25rem` top / `1.4rem` side reader gutter while retaining its `0.45rem` bottom padding. It does not add a new surface or change the 0.5in page margin, and Print-friendly/standalone CSS are unchanged. Firefox 153.5.0 ESR headless PDF checks measure Contents at x=52.8pt in Reading versus x=36pt in the no-fix and Print-friendly output; the title moves 15pt down. See ADR 0032. On 2026-10-25 the owner subsequently reported that the requested native Firefox 150.0.3/Tampermonkey 5.5.0 Reading-PDF validation passed and supplied an exported PDF; the exact sub-checks/settings were not itemized (see `docs/TEST-STATUS.md`).
- **PDF preview false-timeout correction.** The user's installed v1.5.11 source hash matches the earlier local candidate. The load timer is cancelled after the iframe document is validated, before the font wait and `window.print()`; this prevents a long print-dialog wait from being reported as a load failure. The dimming overlay remains an independent in-progress indicator while `startExport()` awaits printing.
- Assistant-run regression: question text/Markdown 11/11; answer/Sources matching 15/15; shopping/diagnostics 6/6; copy-label/version metadata, syntax, guarded patch validation, generator compilation, `tests/test_reading_table_pagination.py`, and `tests/test_reading_content_padding.py` pass. The Firefox 153.5.0 ESR headless Contents test verifies Reading-only inset and Print-friendly/standalone isolation; the previous Firefox 150.0.3 pagination run remains recorded. The timeout regression is mocked and detects the archived pre-fix candidate. The owner reports the timeout fix works; exact post-fix conditions were not detailed.

### v1.5.10 (published 2026-10-24; Search-to-Ask fix and version bump)
- **Search-to-Ask continuity.** Matches all paths on the two exact supported Brave Search hosts so the userscript starts before same-document navigation from results into Ask. The button may be visible on search-result pages before Ask opens; this is intentional.
- **Version bump for update delivery.** Bumps `@version` and the diagnostics version constant from 1.5.9 to 1.5.10 so userscript managers can offer the change to existing installs.
- **Runtime preservation.** Aside from the approved host match and version metadata, v1.5.9 capture, Sources, shopping, Markdown spacing, rendering, and export behavior are carried forward.
- The owner reports manually testing both-host Search-to-Ask flows, direct Ask, Back/Forward, older sidebar and new conversations, matching answers/Sources, and no duplicate button before the version bump. Offline v1.5.10 tests are recorded separately in `docs/TEST-STATUS.md`.
- The official GitHub release page now lists `v1.5.10` as published on 2026-10-24. This workspace did not perform the remote publication; the assistant made no commit, push, upload, or release action.

### v1.5.9 (published 2026-10-22; unchanged)
- **Exports the answer version currently shown.** The exporter verifies visible copied answers against captured API candidates, including regenerated versions, before using captured wording or attaching cited Sources. If identical answer text maps to conflicting citation sets, it omits those uncertain Sources rather than guessing.
- **Clearer capture choices.** Auto keeps visible answers and uses captured data only when verified; API only stops if any visible answer cannot be verified; Clipboard only uses the visible copy while still allowing verified Sources. The dialog now explains the selected method and warns that Copy-button capture may change clipboard contents or take longer on long chats.
- **PDF preview controls refined.** The preview remains open after the print dialog; the user closes it manually. The HTML print-source setting is visibly scoped to printing the downloaded HTML, not direct PDF profiles.
- **Debug panel removed.** The opt-in ABX debug button/report and export snapshots are not in the release candidate.
- **Shopping results are included.** Matching results are placed with their answer and kept separate from formal Sources. The exporter applies URL/offer deduplication, does not scrape retailer pages, and does not verify current prices.
- **Cleaner Markdown spacing.** Shopping tables are followed by one blank line before the next heading or sentence, rather than several extra blank lines.
- **Safe Search and localization.** Supports the standard and Safe Search hosts, recognizes the supplied Brave Copy labels across 49 display-language entries, and pins Marked to 15.0.12.

### v1.5.8 (superseded draft; unshipped)
- **Combined export formats** — select Markdown, HTML, and/or PDF together; choosing PDF reveals the persistent Reading / Print-friendly profile.
- **CSP-safe PDF preview** — the real preview path is exercised without a `window.print()` test stub in Chromium and Firefox; answer-provided script markup remains inert.
- **Clickable contents in print/PDF** — a styled contents page links to questions and sections in HTML and generated PDFs; PDF outlines/bookmarks are still browser-limited.
- **Print title and metadata** — print the title as crisp selectable text, hide export date/capture metadata, and remove the zoom-sensitive header line.
- **Chat URL** — show the requested label and preserve the complete current URL, including query parameters and fragment.
- **Code default** — inline and block code share `0.78rem` (12.48px at a 16px base); the selected 0.92 print coefficient yields 11.48px in the Print-friendly profile.
- **Table consistency** — normalize nested `<strong>` inside table headers to the same 600 weight as sibling headers; improve dark header contrast while preserving the Slate/Indigo UI.
- **Regression coverage** — includes light/dark/mobile checks, Chromium and Firefox print tests, repeated table headers, clickable PDF destinations, and a restrictive-CSP no-stub preview.

### v1.5.7 (superseded, unshipped draft)
- **Type defaults and controls** — 16px master/body, h1–h4 at 24/22/20/18px, bold 16px questions, and a shared 12px Code slider for inline and block code; saved settings carry into later exports.
- **Nord code surfaces and syntax** — both inline and block code use Nord5 `#E5E9F0` in light mode and Nord0 `#2E3440` in dark mode. Highlight.js 11.11.1 adds token spans for supported languages; unknown languages remain safely escaped plain text.
- **Theme control** — floating Auto / Light / Dark toggle, persisted in localStorage; print ignores the selected mode and uses light tokens.
- **Targeted contrast fixes** — dark table-header text now contrasts with the existing Indigo fill; the print-tip fill uses a theme token. The rest of the Slate/Indigo page palette is unchanged.
- **Print typography and pagination** — 0.78 body and 0.92 code factors, visually reviewed in a generated PDF; 0.5in `@page` margins, repeated table headers, safer heading breaks, and hidden theme/TOC controls.

### v1.5.6 (internal, unpublished build)

**Fixed**

- **The Export button never appeared for some users.** The script attached its dialog
  stylesheet to `document.head` during startup, but at that moment the document head does not
  exist yet. The resulting error stopped setup before the button was created, so the button
  simply never existed — a page refresh would appear to fix it, and then it would vanish
  again. Startup no longer depends on any element existing, and the stylesheet is attached
  idempotently. (Issue #10)
- **Long questions no longer corrupt an export.** Question text is now taken from the API
  response rather than scraped from the page. Previously, when a question was long enough to
  get a "Show more" toggle, an internal comparison would fail and the export would silently
  fall back to clipboard data only — losing the streamed answer, citations and sources with no
  warning. (Issues #9, #11)
- **"Show more" is expanded correctly** when the page layout is used as a fallback.
- **Table-of-contents links now work.** The export generated heading anchors with one set of
  rules and the table of contents with another, so links containing punctuation, numbers or
  repeated headings pointed nowhere. Anchors are now generated once and reused, and duplicates
  are numbered. This also fixes the reading-progress highlight skipping headings.
- **The "Heading size" and "Question size" sliders now work.** Heading size affected the
  hero title but not `##` or `###` headings, and Question size resized the `###` subheadings
  instead of the question. Both now control what their labels say.
- **Conversations that fail to identify themselves are reported** in the browser console
  instead of being exported as `__unknown__` with no explanation.

**Unchanged:** default font sizes, colours, layout and spacing are identical to 1.5.5.

### v1.5.5 (built, not yet published)
- **Auto mode is all-or-nothing** — when the API capture covers only some turns, the export now re-captures everything via the clipboard path (clean markdown for every answer) instead of silently filling the gaps with plain-text DOM extraction. The dialog status line and the actual capture path always agree. Console shows `Auto: API coverage partial (n/m turns) — re-capturing via clipboard`.
- **Table fidelity** — the first column is bold only when the conversation says so, and headers keep their original case (no more synthetic uppercase);
- **No synthetic line under headings** — a rule appears before a heading only when the source markdown contains a `---`; the line uses Brave's divider color.
- **Code blocks wrap** — long lines wrap instead of requiring horizontal scrolling.
- **Sidebar highlighter can no longer skip headings** — replaced the IntersectionObserver band with a scroll-position check that measures every section each frame.
- **Removed the orphan-`**` entity strip** (introduced in the v1.5.4 build) — it sometimes damaged legitimate bold; occasional orphan markers from Brave itself may reappear.

### v1.5.4 (internal, unpublished build)
- **Uniform block spacing** — every block inside an answer (paragraphs, lists, tables, code) now rhythms alike, instead of paragraphs having bottom margin and other elements having none. Fixes asymmetric list spacing (ADR 0007).
- **Sidebar auto-scroll** — the TOC sidebar now scrolls to keep the active section visible as you scroll the main content.
- **Sidebar polish** — long question titles wrap instead of overflowing their background; the list-indent rule is scoped to answers only, eliminating the horizontal scrollbar in Chrome; tighter padding throughout.
- **Historical Greasemonkey warning** — the v1.5.4 build added a red banner for the then-documented partial mode. Greasemonkey is no longer a supported target.

### v1.5.3 (internal, unpublished build)
- **Partial file fix** — delayed `URL.revokeObjectURL` so Firefox's Open/Save dialog can finish the download (#8)
- **Cross-thread contamination fix** — `abxRelevantConversations()` prefers the URL's conversation and never mixes turns from other threads (#9)
- **Button survival guard** — the Export button now survives Brave's SPA re-renders (#10)
- **Font fix** — the button guard copies the body's `font-family` explicitly, so the button renders correctly when attached to `<html>`
- **"Show more" strip** — Brave's truncation affordance no longer leaks into exported questions
- **List-indent fix** — numbered and bulleted lists inside answers now indent correctly
- **Historical Greasemonkey support note** — this policy was superseded; Greasemonkey is no longer supported.

### v1.5.2
- **Sources per answer** in both Markdown and HTML
- **Font-size controls** (base / questions / answers / headings), persisted
- **Sources-in-print toggle**, persisted
- **Capture-method selector** (Auto / API / Clipboard)
- **Three-dot table menu** (Copy for Excel / Copy as Text / Copy Markdown)
- **Firefox clipboard fix** — taps write side instead of reading
- **Localized copy-button detection** — 13+ language fallbacks
- **Print CSS overhaul** — pagination, table shrink, orphan control, clean sources
- **Question color and spacing fixes**
- **NDJSON stream parser** — correct handling of Brave's actual response format
- **Entity text injection** — `inline_entity` events appended to answers
- **Callout question format** — `> [!question] Q1` replaces the previous divider

### v1.2 (2025-12)
- Initial release
- Markdown and HTML export via clipboard copy buttons

---
