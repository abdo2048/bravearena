# Changelog

User-facing changes only. Internal build details live in the development repository.

## 1.5.9 — local release candidate; not yet published

**Fixed / clarified**

- Exports the answer version currently shown after regeneration. Captured API text and cited Sources are
  used only when the visible answer can be verified against the matching question; ambiguous citation
  sets fail closed rather than attaching potentially unrelated Sources.
- Auto keeps visible answer text when it cannot be verified; API only stops if any visible answer does
  not match captured data; Clipboard only uses Brave's Copy buttons while still allowing verified Sources.
- Capture-method help explains these differences and warns that checking visible answers may change
  clipboard contents or take longer on long conversations.
- The PDF preview remains open after the print dialog so the user can close it manually. HTML print
  settings apply only to Ctrl+P from downloaded HTML; they do not change the screen view or direct PDF.
- Reading PDF restores the HTML-like light reader presentation where fonts are available and keeps
  cited Sources and captured shopping; Print-friendly stays paper-oriented and hides both.
- Shopping results are captured passively from matching Brave tool responses and placed at their answer
  positions in Markdown, HTML, and Reading PDF. The three-column layout has no product-count cap; eligible
  results follow the approved URL and nested-offer exclusions. Prices are Brave-reported, may be cached,
  and are not checked against retailers.
- Markdown now uses a single blank line after a shopping table before the following heading or text,
  instead of carrying over excessive blank lines from the captured answer.
- Export settings now keep the action buttons visible while the menu scrolls, reveal PDF style choices
  on small screens, and show a local shopping-capture status.
- The script matches both standard Ask Brave and Safe Search, recognizes the supplied Copy labels for
  49 display-language entries, and pins Marked to 15.0.12.
- Removed the opt-in ABX debug panel/report and export debug snapshots.

This release candidate is staged locally and has **not** been published. Browser and userscript-manager
validation has not been completed for this candidate.

## 1.5.6 — not yet released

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

## 1.5.5

**Fixed**

- Tables now export with the fidelity of the rendered page instead of being flattened.
- Code blocks wrap instead of overflowing the page.
- The reading-progress highlight in the exported HTML follows scroll position.
- The export dialog's status line stays in sync with the actual export state.
- Auto mode falls back to captured clipboard data when the API capture is empty.

**Changed**

- A previous attempt to strip stray formatting markers was reverted; it removed more than it
  fixed.

## 1.5.3

**Fixed**

- Downloads that stall as a `.part` file are now released after 60 seconds instead of
  immediately. (Issue #8)
- Exporting one conversation no longer picks up another conversation's answer. (Issue #9)
- Reference links and non-English interfaces are handled. (Issues #4, #5)
- Numbered and bulleted lists keep their indentation in the exported HTML.
- "Show more" toggles are expanded before the question is read.

## Userscript manager support

| Manager | Support |
|---|---|
| Tampermonkey | Intended target; owner reports earlier-build use in Chrome and Firefox. Current v1.5.9 candidate is not manager-tested. |
| Violentmonkey | Intended target; owner reports earlier-build use in Chrome and Firefox. Current v1.5.9 candidate is not manager-tested. |
| Greasemonkey | Not supported |

The Chrome/Firefox smoke results are owner-reported for earlier builds, not this v1.5.9 candidate, and
are not a guarantee for every browser/manager version. Exact-version tracking is not a release gate for
this small project. Generic capture fallbacks are best-effort and do not promise Greasemonkey compatibility.
