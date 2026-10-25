<h1 align="center">
  <br>
  <img width="430" height="215" alt="Ask Brave Chat Exporter main page" src="https://github.com/user-attachments/assets/e097cac0-8ac3-4c69-a400-dfc0c8f94bec" />
  <br>
  Ask Brave Chat Exporter
  <br>
</h1>

<h4 align="center">browser userscript that exports Ask Brave conversations to Markdown, standalone HTML, and print-to-PDF — with cited Sources and captured shopping results.<br>
  (((Built with AI tools)))</h4>
<p align="center">

  </a>
</p>

&nbsp;

https://github.com/user-attachments/assets/82a15cfe-143a-4831-b41d-70eed53e0b09

&nbsp;

## Screenshots

<div align="center">
  <img src="https://github.com/user-attachments/assets/1d8fc990-4253-402a-8087-95cad625f5cf" width="49%" />
  &nbsp;
  <img src="https://github.com/user-attachments/assets/abda0ce0-c005-4b38-a45e-7dd7e430c38c" width="49%" />
</div>

&nbsp;

<div align="center">
  <img src="https://github.com/user-attachments/assets/58aed5ab-4e66-4f27-98c6-f3434f045e18" width="49%" />
  &nbsp;
  <img src="https://github.com/user-attachments/assets/74c9fd5d-62ab-4a09-9aeb-1b23282e6343" width="49%" />
</div>

&nbsp;

<div align="center">
  <img src="https://github.com/user-attachments/assets/a9b9ebb3-175f-4dcf-9ea1-78902aee3ce4" width="49%" />
  &nbsp;
  <img src="https://github.com/user-attachments/assets/4d3e0677-56bd-437b-95ea-7b5e9c7ef0e5" width="49%" />
</div>

&nbsp;

<div align="center">
  <img src="https://github.com/user-attachments/assets/e4a13af4-dbc5-4ca8-90f1-646ff86f750b" width="50%" />
</div>

## Features

### Core
- **Multi-format export** — select Markdown (.md), HTML (.html), PDF, or combine them in one export action
- **Two PDF profiles** — Reading retains HTML-like light-reader surfaces and the HTML font stack where available, plus screen-scale type, cited Sources, and light accent fills; Print-friendly uses smaller print-scale type, hides Sources, and flattens fills; both open a sandboxed browser print preview for Save as PDF
- **Three capture methods** — Auto / API only / Clipboard only
- **Custom conversation titles**
- **Sources per answer** — every answer's citations appear as a numbered list in both Markdown and HTML
- **Font-size controls** — 16px body/master with independent Questions, Answers, Headings, and shared inline/block Code sliders; code defaults to 0.78rem (12.48px); settings persist
- **Shopping results** — includes matching, passively captured product results at their answer position in Markdown, HTML, and Reading PDF; product prices are Brave-reported and may be cached
- **HTML print options** — saved Sources and shopping settings control Ctrl+P from downloaded HTML only; direct PDF profiles use their own rules

### Markdown output
- Callout question blocks (`> [!question] Q1`) — renders as a styled callout in Obsidian, plain blockquote elsewhere
- Horizontal rules between Q&A pairs
- Metadata header with title, export date, capture method, and the complete **Chat URL** (query and fragment preserved)
- **Shopping results** appear in a three-column table, separately from formal Sources; only the product title is linked, and prices/merchant domains stay plain text
- **Sources** section after each answer, linking cited URLs

### HTML output
- **Theme control** — Light / Dark only; the first visit or a legacy `auto` preference follows the OS, and an explicit selection persists; printing always uses light tokens
- **Nord code palette** — Nord5 `#E5E9F0` in light mode and Nord0 `#2E3440` in dark mode for both inline and block code; syntax colors are contrast-adjusted
- **Offline-ready highlighting** — Highlight.js tokenizes supported languages at export time; highlighted HTML and CSS travel with the export, while unknown languages remain plain text
- **Slate/Indigo page palette retained** — no page-wide Nord recolor
- **Sticky table of contents** with active-section highlighting and auto-scroll
- **Chat URL** shown as a link, preserving the complete current URL including query parameters and fragment
- **Mobile-responsive** with hamburger menu
- **Copy buttons** for code blocks and questions (appear on hover)
- **Three-dot table menu** — Copy for Excel (TSV), Copy as Text, or Copy Markdown (appears on hover)
- **Print-optimized** — downloaded HTML uses its own print stylesheet for Ctrl+P; it requests 0.5in margins, adds a styled clickable contents page, hides screen UI/export metadata, prints a crisp title, repeats table headers, and uses the 0.78 body / 0.92 code print scale. Direct PDF profiles use a separate sandboxed preview
- **Shopping results** appear in a three-column grid at their answer positions; URLs are deduplicated by the approved rules, and alternate offers are clearly labeled as Brave-reported
- **Sources block** after each answer with favicons and clickable links

### Compatibility
- **Owner-reported earlier-build smoke tests:** Chrome and Firefox with both Tampermonkey and Violentmonkey. The current v1.5.9 candidate has not been tested in a browser or userscript manager. Exact versions are intentionally not a release blocker; this is not a guarantee for every version or setup.
- **Firefox-specific fix** — instead of reading the clipboard (which Firefox blocks without user gesture), the script taps the page's clipboard-write calls directly
- **Localized copy-button detection** — recognizes the supplied Brave copy-button labels for 49 display-language entries (38 distinct fallback labels, including legacy aliases)

### Userscript managers

| Manager | Support | Notes |
|---|---|---|
| **Tampermonkey** | Intended target; earlier-build use reported | No install/update-flow test on the current v1.5.9 candidate. |
| **Violentmonkey** | Intended target; earlier-build use reported | No install/update-flow test on the current v1.5.9 candidate. |
| **Greasemonkey** | Not supported | No compatibility promise or dedicated testing. Do not assume the generic fallback works in this manager. |

---

## Installation

### Requirements

Install **Tampermonkey** (recommended) or **Violentmonkey**:

- [Chrome Web Store — Tampermonkey](https://chrome.google.com/webstore/detail/tampermonkey/dhdgffkkebhmkfjojejmpbldmpobfkfo)
- [Firefox Add-ons — Tampermonkey](https://addons.mozilla.org/en-US/firefox/addon/tampermonkey/)
- [Firefox Add-ons — Violentmonkey](https://addons.mozilla.org/en-US/firefox/addon/violentmonkey/)
- [Microsoft Edge Add-ons — Tampermonkey](https://microsoftedge.microsoft.com/addons/detail/tampermonkey/iikmkjmpaadaobahmlepeloendndfphd)

### Install the script

**Method 1 (Greasy Fork):** Visit [the Greasy Fork page](https://greasyfork.org/en/scripts/561042-ask-brave-chat-exporter) and click *Install this script*.

**Method 2 (GitHub):** Open or download the [latest script](https://raw.githubusercontent.com/abdo2048/Ask-Brave-Chat-Exporter/main/Ask-Brave-Chat-Exporter.js). If your browser or manager does not show an install prompt for the `.js` link, use Tampermonkey or Violentmonkey’s **Install from URL** option with that link (or import/paste the script), then review and confirm the installation.

### 🛑 Notes

If the browser asks for clipboard access, choose **Allow** when you want to export. The script uses Brave’s Copy controls to capture the text currently shown; declining may prevent clipboard-based capture.

<img width="49%" alt="Brave clipboard permission prompt" src="https://github.com/user-attachments/assets/163137af-ddb7-4545-bd02-10db670be13c" />

### Use

1. Visit [search.brave.com/ask](https://search.brave.com/ask) or [safe.search.brave.com/ask](https://safe.search.brave.com/ask) and open a conversation (or start a new one)
2. Click the **💾 Export** button (bottom-right corner)
3. Choose formats, a PDF profile if needed, capture method, title, fonts, and print settings
4. Click **Export selected formats**; if PDF is selected, use **Save as PDF** in the browser print dialog

---

## Export options explained

| Option | What it does |
|---|---|
| **Formats** | Select Markdown, HTML, PDF, or any combination. PDF opens the print preview; Markdown and HTML download as files. |
| **PDF profile** | Reading keeps screen-scale type, cited Sources, and captured shopping; Print-friendly uses smaller type and hides both. Both open the sandboxed print preview and are separate from Ctrl+P on downloaded HTML. |
| **Capture method** | `Auto` exports the answers currently shown and uses captured API text/cited Sources only for verified matches. `API only` stops if any visible answer cannot be verified. `Clipboard only` uses Brave's Copy buttons; matching captured Sources may still be included. Checking answers may change clipboard contents and take longer on long chats. |
| **Include Sources when printing HTML** | The saved setting is embedded in the downloaded HTML's print stylesheet and applies only to Ctrl+P from that file; it does not change the screen view or direct PDF profiles. |
| **Include shopping results when printing HTML** | Saved separately for Ctrl+P from downloaded HTML only. It does not change the screen view or direct PDF profiles; shopping appears only when matching results were captured. |
| **Font size** | Five sliders: Base, Questions, Answers, Headings, and Code (inline and block code together; default 0.78rem / 12.48px at the 16px base). Saved automatically |

---

## Print / PDF tips

There are two print routes; they are not the same export:

### Downloaded HTML → Ctrl+P

Open the standalone `.html` file and press **Ctrl+P** (or **Cmd+P**). This prints that file with its own embedded print stylesheet and the Sources setting selected when the file was exported. The setting is remembered for later exports; it affects print output only, not the HTML screen view. The stylesheet requests 0.5in page margins, which the browser dialog can override.

### Direct PDF profile

Select **PDF** in the exporter, choose **Reading** or **Print-friendly**, then choose **Save as PDF** in the sandboxed browser print preview. This is a paginated print document, not a screenshot of the HTML screen: the page is forced light, screen-only controls/sidebar are hidden, and a printed Contents page replaces the sidebar. Reading keeps screen-scale type, available cited Sources, shopping, the HTML-like light reader surfaces, and the HTML font stack where those fonts are available; ligatures remain disabled to reduce PDF text-mapping problems. Print-friendly uses smaller print-scale type, hides cited Sources and shopping, and flattens fills to white. The PDF profile does not use the HTML print checkbox.

Reading PDF opts back into the HTML screen’s Inter / JetBrains Mono font stack where available. Print-friendly PDF and downloaded HTML → Ctrl+P retain system font stacks: custom variable fonts have caused glyph-to-Unicode mapping problems in Firefox/Cairo PDF output. Font availability and metrics vary by browser; line wrapping can change, and PDF rendering should be checked in the target browser.

To request CSS accent backgrounds in either print route, enable **Background graphics** in the browser dialog where available. Print settings can override CSS color requests, so backgrounds are not guaranteed; the Print-friendly profile intentionally uses white fills.

Earlier Chrome checks on previous builds produced a **text-based PDF** with selectable text and clickable contents links. The current v1.5.9 candidate has not been browser-tested; PDF behavior can vary by browser and version. If your PDF editor can't select text, try opening the file in Firefox or Adobe Reader.

---

## How does it work?

The script uses a **passive dual-path capture**:

### Path 1 — Passive API capture
Ask Brave fetches conversation data from `/api/tap/v1/stream` using a **newline-delimited JSON** format. The script wraps `window.fetch` at document-start and clones the response body via `ReadableStream.tee()`, parsing events without disturbing the page. The API store retains answer text and citation URLs, including earlier answer versions when Brave regenerates a response.

### Path 2 — Verify what is visible
At export time, the script clicks each answer's Brave Copy button and compares the copied answer with captured API candidates for the same question. It uses captured answer text and attaches cited Sources only when the visible version is verified; ambiguous matches with conflicting citation sets fail closed. `Auto` keeps unmatched visible text without unverified Sources. `API only` stops if any visible answer cannot be verified. `Clipboard only` uses the copied text, while still allowing Sources for a verified match. No clipboard reads are used; the page's clipboard-write calls are observed instead.

### Shopping results
For shopping, the script passively observes matching Brave tool responses and associates them with their answer positions. It renders static product cards, applies the URL and nested-offer exclusions, and keeps them separate from formal Sources. It does not visit retailer pages; displayed prices are Brave-reported and may be cached.

### Hybrid output
Questions come from the DOM. The answer version comes from what Brave currently shows; captured API text and Sources are used only when that exact answer (ignoring whitespace differences) can be matched. Answer verification uses Brave's Copy buttons, so clipboard contents may change and long conversations may take longer. This generic fallback is not a promise of support for unsupported managers.

**Full technical details:** see [TECHNICAL.md](https://github.com/abdo2048/Ask-Brave-Chat-Exporter/blob/main/TECHNICAL.md).

---

## Known limitations

- **Current conversation only.** The script exports the conversation currently open in the browser.
- **Greasemonkey is unsupported.** The project targets Tampermonkey and Violentmonkey, but only browser/manager/version combinations actually tested should be treated as verified.
- **Chrome's "Background graphics" quirk.** In some Chrome versions, the PDF renderer decides between text-based and image-based output based on this checkbox and internal heuristics. The current script produces text-based PDFs in our tests, but browser updates can change this.
- **Localized UI.** The copy-button fallback covers the 49 display-language entries in the supplied Brave list. If a new label is missing, open an issue with the exact button text.
- **Standalone HTML is not sanitized.** Treat exported HTML as untrusted if its conversation content is untrusted. The sandboxed PDF preview's CSP does not protect downloaded HTML.
- **Deep Research mode** exports correctly, but its specialized UI timeline isn't captured — only the final answer and sources.

---

## Changelog

### v1.5.9 (release candidate; not published)
- **Exports the answer version currently shown.** The exporter verifies visible copied answers against captured API candidates, including regenerated versions, before using captured wording or attaching cited Sources. If identical answer text maps to conflicting citation sets, it omits those uncertain Sources rather than guessing.
- **Clearer capture choices.** Auto keeps visible answers and uses captured data only when verified; API only stops if any visible answer cannot be verified; Clipboard only uses the visible copy while still allowing verified Sources. The dialog now explains the selected method and warns that Copy-button capture may change clipboard contents or take longer on long chats.
- **PDF preview controls refined.** The preview remains open after the print dialog; the user closes it manually. The HTML print-source setting is visibly scoped to printing the downloaded HTML, not direct PDF profiles.
- **Debug panel removed.** The opt-in ABX debug button/report and export snapshots are not in the release candidate.
- **Shopping results are included.** Matching results are placed with their answer and kept separate from formal Sources. The exporter applies URL/offer deduplication, does not scrape retailer pages, and does not verify current prices.
- **Cleaner Markdown spacing.** Shopping tables are followed by one blank line before the next heading or sentence, rather than several extra blank lines.
- **Safe Search and localization.** The script now matches `safe.search.brave.com` and recognizes the supplied Brave Copy labels across 49 display-language entries; Marked is pinned to 15.0.12.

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

### v1.5.5 (built, not yet published)
- **Auto mode is all-or-nothing** — when the API capture covers only some turns, the export now re-captures everything via the clipboard path (clean markdown for every answer) instead of silently filling the gaps with plain-text DOM extraction. The dialog status line and the actual capture path always agree. Console shows `Auto: API coverage partial (n/m turns) — re-capturing via clipboard`.
- **Table fidelity** — the first column is bold only when the conversation says so, and headers keep their original case (no more synthetic uppercase);
- **No synthetic line under headings** — a rule appears before a heading only when the source markdown contains a `---`; the line uses Brave's divider color.
- **Code blocks wrap** — long lines wrap instead of requiring horizontal scrolling.
- **Sidebar highlighter can no longer skip headings** — replaced the IntersectionObserver band with a scroll-position check that measures every section each frame.
- **Removed the orphan-`**` entity strip** (shipped in v1.5.4) — it sometimes damaged legitimate bold; occasional orphan markers from Brave itself may reappear.

### v1.5.4
- **Uniform block spacing** — every block inside an answer (paragraphs, lists, tables, code) now rhythms alike, instead of paragraphs having bottom margin and other elements having none. Fixes asymmetric list spacing (ADR 0007).
- **Sidebar auto-scroll** — the TOC sidebar now scrolls to keep the active section visible as you scroll the main content.
- **Sidebar polish** — long question titles wrap instead of overflowing their background; the list-indent rule is scoped to answers only, eliminating the horizontal scrollbar in Chrome; tighter padding throughout.
- **Historical Greasemonkey warning** — v1.5.4 adds a red banner for the then-documented partial mode. Greasemonkey is no longer a supported target.

### v1.5.3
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

## Contributing

Bug reports, pull requests or suggestions are welcome.

When reporting a bug, please include:
- Browser name and version
- Userscript manager and exact version (Tampermonkey / Violentmonkey are intended targets; Greasemonkey is unsupported)
- Ask Brave URL only if the conversation and its URL are safe to share; otherwise omit it
- A concise, redacted console error if relevant. Do **not** post `window.__ABX`, private prompts/answers, tokens, cookies, request headers, session data, or a private conversation URL
- A screenshot if the issue is visual, after removing any private conversation content

See [TECHNICAL.md](https://github.com/abdo2048/Ask-Brave-Chat-Exporter/blob/main/TECHNICAL.md) for architecture details before submitting code changes.

## Roadmap

Status legend: ✅ **Done** · 🚧 **In progress** · 📋 **Planned** · ⏸️ **Deferred** · ❌ **Not feasible as originally scoped**

### Phase 1 — Core export ✅ *(shipped in v1.2)*
- **Markdown + HTML export** via clipboard copy buttons
- **Custom conversation titles**
- **Styled HTML theme** with dark mode and responsive layout

### Phase 2

- ✅ **PDF Export** — *Shipped in v1.5.2.*
  Print-optimized stylesheet; hides sidebar and interactive UI, repeats table headers across pages, avoids orphan headings, keeps rows intact across page breaks.

- ✅ **Chat URL in exports** — *Implemented in the v1.5.8 draft.* The exported link preserves the full current URL, including query parameters and fragment.

- 📋 **Editable HTML Metadata** — *Planned.*
  Allow editing the title and Chat URL directly in the exported HTML file.

### Phase 3

- ✅ **Resources Section** — *Shipped in v1.5.2.*
  Every answer now includes a numbered **Sources** list in both Markdown and HTML.

- 🚧 **Brave shopping results in exports** — *Implemented in the local v1.5.9 release candidate; not yet published.* Static result cards stay at their answer positions in Markdown, HTML, and Reading PDF. Prices are source-reported and may be cached. The exporter applies the approved URL and nested-offer exclusions; it does not scrape retailers or click “View all.”

- ✅ **Configurable Export Options** — *Partially shipped.*
  Current options: three capture methods, font-size sliders, sources-in-print toggle. All persisted.
  Remaining: resources toggle (`none` / `cited` / `all`), title length, consolidated options panel.

- 📋 **Session-scoped bulk export** — *Planned.*
  "Export every conversation whose state we captured this session."

- 📋 **Full sidebar bulk export** — *Planned, larger.*
  Requires reverse-engineering the sidebar's own data source and signing chain.

- ⏸️ **Standalone Converter** — *Deferred.*
  A pre-built binary to convert any Markdown file to this HTML theme, offline.
  **Why deferred:** Brave's API requests are HMAC-signed with per-conversation symmetric keys generated client-side. A standalone tool cannot mint those signatures.

## Dependencies
- **marked.js**: Markdown to HTML conversion
- **Inter font**: UI typography
- **JetBrains Mono**: Code block typography
