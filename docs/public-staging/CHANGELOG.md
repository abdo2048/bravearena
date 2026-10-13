# Changelog

User-facing changes only. Internal build details live in the development repository.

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
| Tampermonkey | Full |
| Violentmonkey | Full |
| Greasemonkey 4+ | Partial — see README |

Greasemonkey runs the script in a sandbox that Brave's Content Security Policy prevents from
bridging into the page. The script detects this, shows a notice, and falls back to
clipboard-based capture, so exports still work but without the streamed-API detail.
