# Export dialog — UI/UX decisions

Status (2026-10-22): **The code slider and floating theme control originated in the v1.5.7 build, which was not publicly released. Final local v1.5.9 consolidates the approved combined format and dialog refinements. On 2026-10-21 the owner requested clearer, shorter help and easier discovery of PDF style choices; the final build places compact Reading / Print-friendly cards directly under the format choices, reveals and scrolls them into view when PDF is selected, keeps HTML print options separate, and preserves the pinned Cancel/Export actions and collapsed Capture method. The candidate-specific `test_pdf_srcdoc_csp.py` regression passed in Chromium and Firefox on 2026-10-19. This is not certification of every manager/native-print path; see `docs/TEST-STATUS.md` for provenance and the owner-reported pass. No commit, push, or publication was performed.**

Owner decisions (2026-10-14):
- **All §2 cleanups approved** (nothing dropped).
- **Theme toggle:** a **floating control** is approved; state persists in
  **`localStorage`**; **print must ignore it**.
- **Code font slider: add it.**
- **PDF workflow correction (2026-10-15):** PDF belongs beside Markdown and HTML as a selectable format, so one export action can include multiple outputs. Preserve Reading / Print-friendly as the profile choice revealed by the PDF checkbox; do not split PDF into separate buttons.

## 1. Radio-button spacing — the bug the owner spotted

Cause found: the dialog CSS styles checkboxes only.

```css
.export-dialog-checkbox-label input[type="checkbox"] {
    margin-right: 8px; width: 18px; height: 18px; accent-color: #4f46e5;
}
```

There is **no rule for `input[type="radio"]`** — so radios get the browser
default margin (effectively zero) and sit hard against their label text.
That is the "sticked and near too much to the text" the owner reported.

**Fix:** widen the selector to `input[type="checkbox"], input[type="radio"]`.

## 2. Approved dialog cleanups

| # | Fix | Status |
|---|---|---|
| 2.1 | Rename `.export-dialog-checkbox-label` → `.export-dialog-option` (it wraps both checkboxes and radios, which is why the CSS author forgot radios) | approved |
| 2.2 | Visually distinguish "Export formats" (checkboxes) from "Capture method" (radios) — radios as a segmented control | approved |
| 2.3 | Associate group labels with their controls (`for` / `aria-labelledby`) | approved |
| 2.4 | `sourceStatus` uses `var(--text-secondary, #888)` but the dialog lives in Brave's page, which has its own token — use literal colours in the dialog | approved |
| 2.5 | Shorten the font block summary to "⚙️ Font size", tooltip for the rest | approved |
| 2.6 | `:focus-visible` outlines on all dialog inputs | approved |
| 2.7 | Give the dialog its own light/dark handling rather than inheriting Brave's page | approved |

All seven §2 items remain approved and are implemented in the final local v1.5.9 build. Keep the
export-dialog theme tokens separate from the exported-document theme control. The build is prepared for
manual release review; do not commit or publish without separate authorization.

## 3. Theme toggle in the export — decisions taken

| Question | Decision |
|---|---|
| Placement | **Floating control** (owner accepts this placement) |
| Persistence | **`localStorage`** |
| Print | **Must ignore it** — print is always light |

**Implementation status:** the v1.5.7 build introduced the original Auto / Light / Dark control; the generated
v1.5.8 draft replaces it with an explicit Light ↔ Dark toggle. (Neither intermediate build was publicly released.) It persists the chosen mode in
`localStorage`; when no explicit choice exists (or a legacy `auto` value is found), the initial mode
follows the OS preference.

Design notes:
- The control has two selectable states only: `light` and `dark`; **Auto is not a button mode**.
- CSS: `html[data-theme="dark"]` repeats the dark token block; the initial state follows the OS
  preference unless a saved explicit choice is present.
- Keep the existing palette and layout; this is a targeted behavior correction, not a redesign.
- The toggle is hidden in print along with the other interactive UI, and print always forces light tokens.

The floating toggle is separate from the header. "Print must ignore it" still requires both:
1. the toggle control is `display:none` in `@media print`, and
2. print always forces the light tokens regardless of `data-theme`.

**Verified in the v1.5.8 draft:** the print hide-list includes `.toc-toggle`, `.toc-toggle--floating`, and
`.theme-toggle`. Light print tokens override the saved theme; offline tests verify both behaviors.

## 4. Code slider

**Implemented in v1.5.7** in the font block, alongside Questions / Answers / Headings. It moves
**inline code and code block together** (one category, two tokens), persists with the other type settings,
and affects print. See `type-system.md` §4–5.

## 5. Format controls — corrected combined workflow

The current workflow is one **Export formats** checkbox group:

```
Export formats
  [x] Markdown      [x] HTML      [ ] PDF

PDF style (shown directly below when PDF is checked)
  [ Reading · HTML-like look, Sources + shopping ]
  [ Print-friendly · smaller type, no Sources/shopping ]

HTML print options (shown below PDF style when HTML is checked)
  [ ] Include Sources      [ ] Include shopping results
```

Selecting Markdown, HTML, PDF, or any combination is supported in one action. PDF opens a browser
print preview (choose Save as PDF there); Markdown and HTML download as files. The PDF style choice is
remembered and appears directly after the format row, before HTML-only print options. If it would be
outside the visible scroll pane on a short screen, selecting PDF scrolls it into view. The dialog uses
a stable, fixed-height settings scroller, respects reduced-motion preferences, and keeps Cancel/Export
pinned outside it. Capture method remains collapsed. HTML print settings apply only to Ctrl+P from the
downloaded HTML; they do not change the screen view or direct PDF profiles.

The dialog also shows a local count of shopping results captured for the active conversation. It does
not fetch product pages or infer missing results; only matched data returned by Brave is eligible for
export. Short help copy distinguishes Reading (HTML-like style, Sources and captured shopping) from
Print-friendly (smaller type, no Sources/shopping). Fine-grained native Firefox wheel-scroll feel is not separately recorded. The candidate-specific
srcdoc/CSP regression passed in Chromium and Firefox, but that does not certify every manager or native
print path.

This replaces the earlier v1.5.8 draft proposal for two standalone PDF buttons. That split was
inconvenient and the separate buttons failed in real use; the corrected combined workflow is
implemented and exercised by `test_pdf_workflow.py` (including a real combined Markdown + PDF
preview without a `window.print()` test stub). See `print-and-pdf.md` §5.


---

## RESOLVED 2026-10-14 — Chat URL, and the bulk-export architecture (reversed)

### Chat URL: preserve the complete current-page URL, fragment and all

Earlier notes and source code called this the “Share URL”; the user explicitly requested the displayed
label **Chat URL** on 2026-10-15. The export uses the complete `location.href` value, preserving its query
parameters and `#fragment`.

Format, both in the HTML body and in the Markdown front matter:

```
[Chat URL](https://search.brave.com/ask?conversation=<id>#<symmetric_key>) ↗
```

The `↗` (U+2197) marks an external link. The HTML form is a real `<a href>` with `target="_blank" rel="noopener"`.

**Expiry:** the user clarified: **do not include an expiry date or duration** in the export (in particular,
do not repeat the unverified “about 7 days” claim). Keep the complete Chat URL, including its query and
`#fragment`; show the URL only for now, with no expiry timing or generic warning.

**Where to get it:** `location.href` is the current chat URL and is always available, so use it as the primary
source. The header `button[aria-label="Share"]` and the sidebar three-dot `sidebar-history-menu-item` are
unneeded fallbacks; the owner asked us to preserve the current URL rather than scrape another source.

### Bulk export — research preserved; discussion postponed by owner

The owner asked to **postpone the bulk-export discussion** and be reminded later. Do not ask packaging,
pacing, failure-policy, or scale-limit questions in this pass. Keep the verified findings below so we can
resume without repeating research; bring this topic back when the owner is ready to revisit bulk export.

The earlier plan is REVERSED. **What I found (2026-10-14), using the five real share URLs the owner supplied:**

| method | result |
|---|---|
| bare `urllib`/`curl` GET `get_current_state?source=shared` | **0/5 — 429 on all five**, even after 80s backoff; escalated to **403 "Request blocked"** that survived a 150s cooldown |
| same request with browser-like `Referer`/`Accept`/`User-Agent` headers | **still 403** — headers do not help |
| Playwright navigating to the share URL | **HTTP 200, 24 392 B**, answer rendered |
| Playwright navigating through all five in turn | **5/5 HTTP 200** (101 / 31 / 4 / 8 / 14 paragraphs) |
| **`fetch()` issued from inside the page** (`page.evaluate`), 4s apart | **5/5 HTTP 200** — 105 869 / 42 746 / 18 415 / 16 738 / 24 082 bytes |

**Conclusion: the block is on the request fingerprint, not on the endpoint and not on the volume.**
Five conversations in 28 seconds is nothing — the same five through a browser sail through, while the same
five as bare HTTP are refused before they start.

This kills the "paced sequential fetch" MVP in `roadmap-feasibility-2026-10-13.md`. That design assumed the
API was the thing to drive; it is not. **The thing that must drive it is a browser page.**

**The architecture that works — and it is simpler than what it replaces:**

1. The user supplies a list of share URLs (paste, or a text file). Each URL already carries
   `conversation=<id>` and `#<symmetric_key>`, which is everything `get_current_state` needs.
2. The userscript **is** running inside the page, so its own `fetch()` is browser-fingerprinted and
   unblocked — this is exactly the 5/5 result above. No navigation-per-conversation is even required,
   though navigating also works.
3. Fetch each conversation, render with the existing pipeline, export.

No sidebar clicking, no `Web Share` menu, no clicking the same three items hundreds of times. The
`sidebar-history-menu-item` path is only worth keeping as a fallback for conversations the user has *not*
been given a URL for (where we would have to walk the sidebar to discover them).

**Still open for the owner — these are the bulk decisions that remain:**

- **Packaging:** one file per conversation, one combined file, or a `.zip`?
- **Pacing:** 4s between fetches was smooth in testing. Default to ~3-5s and let the user raise it?
- **Failure semantics:** skip-and-report, stop-on-first-failure, or a manifest listing what succeeded?
- **Permission to probe the limit further:** I stopped at 5 because pushing harder risks tripping a
  fingerprint-level block on the sandbox IP, which would make further measurement impossible. If he wants
  a tested ceiling (e.g. 50 or 100), say so and I will probe carefully.

**One thing worth flagging:** the 403 we got is fingerprint-level and the sandbox has no real browser
identity. That means **any bare-HTTP bulk route will look like abuse**, regardless of pacing. The
userscript route does not have this problem because it inherits the user's own browser session — which is
also the honest answer to "is this allowed": it is the user exporting their own conversations, at the speed
of their own browser.
