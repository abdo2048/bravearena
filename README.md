<h1 align="center">
  <br>
  <img width="430" height="215" alt="Ask Brave Chat Exporter main page" src="https://github.com/user-attachments/assets/e097cac0-8ac3-4c69-a400-dfc0c8f94bec" />
  <br>
  Ask Brave Chat Exporter
  <br>
</h1>

<h4 align="center">browser userscript that exports Ask Brave AI conversations to Markdown and styled HTML — with sources, font-size controls, and print-to-PDF support.<br>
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
- **Dual format export** — Markdown (.md) and HTML (.html)
- **Three capture methods** — Auto / API only / Clipboard only
- **Custom conversation titles**
- **Sources per answer** — every answer's citations appear as a numbered list in both Markdown and HTML
- **Font-size controls** — base size, questions, answers, and headings scale independently; saved for next time
- **Sources-in-print toggle** — choose whether source lists appear in printed/PDF output

### Markdown output
- Callout question blocks (`> [!question] Q1`) — renders as a styled callout in Obsidian, plain blockquote elsewhere
- Horizontal rules between Q&A pairs
- Metadata header with title, export date, and capture method
- **Sources** section after each answer, linking cited URLs

### HTML output
- **Professional theme** — WCAG AA+ compliant, automatic dark mode, fluid responsive typography
- **Sticky table of contents** with active-section highlighting and auto-scroll
- **Mobile-responsive** with hamburger menu
- **Copy buttons** for code blocks and questions (appear on hover)
- **Three-dot table menu** — Copy for Excel (TSV), Copy as Text, or Copy Markdown (appears on hover)
- **Print-optimized** — hides UI chrome, repeats table headers across pages, avoids orphan headings
- **Sources block** after each answer with favicons and clickable links

### Compatibility
- Works in **Firefox** and **Chromium-based browsers** (Chrome, Edge, Brave)
- **Firefox-specific fix** — instead of reading the clipboard (which Firefox blocks without user gesture), the script taps the page's clipboard-write calls directly
- **Localized copy-button detection** — falls back through aria-labels in 13+ languages

### Userscript managers

| Manager | Support | Notes |
|---|---|---|
| **Tampermonkey** | ✅ Full | Recommended. All features including API capture. |
| **Violentmonkey** | ✅ Full | All features including API capture. |
| **Greasemonkey 4+** | ⚠️ Partial | API capture is disabled. Clipboard/DOM fallback only — answers export as plain text, sources aren't captured. A red banner appears at the top of the page on install. **For full features, use Tampermonkey or Violentmonkey.** |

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

**Method 2 (GitHub):** Download the latest release's `.js` file, open Tampermonkey → **Utilities** → **Import from URL**, and paste the release asset URL.

### Use

1. Visit [search.brave.com/ask](https://search.brave.com/ask) and open a conversation (or start a new one)
2. Click the **💾 Export** button (bottom-right corner)
3. Choose your options in the dialog (title, formats, capture method, fonts, sources-in-print)
4. Click **Download**

---

## Export options explained

| Option | What it does |
|---|---|
| **Formats** | Choose Markdown, HTML, or both |
| **Capture method** | `Auto` tries API first, falls back to clipboard. `API only` fails cleanly if no capture. `Clipboard only` clicks Copy buttons and reads what the page writes |
| **Include sources when printing** | Uncheck for paper-friendly output (sources stay on screen but hide in print/PDF) |
| **Font size** | Four sliders: base size, questions, answers, headings. Saved automatically |

---

## Print / PDF tips

The HTML export is print-optimized. Before saving as PDF:

1. Open the HTML file in your browser
2. Press **Ctrl+P** (or **Cmd+P**)
3. **Tick "Background graphics"** in the print dialog so colors and table headers render
4. Set margins to your preference (default is fine)
5. Choose **Save as PDF**

In Chrome, "Save as PDF" produces a **text-based PDF** — selectable text and clickable links. If your PDF editor can't select text, try opening the PDF in Firefox or Adobe Reader instead.

---

## How does it work?

The script uses a **passive dual-path capture**:

### Path 1 — API interception (primary)
Ask Brave fetches conversation data from `/api/tap/v1/stream` using a **newline-delimited JSON** format. The script wraps `window.fetch` at document-start and clones the response body via `ReadableStream.tee()`, parsing every event without disturbing the page. Events like `text_delta`, `inline_entity`, and `augment_with_inline_citation` are reduced into a per-turn structure that includes the answer text and all cited URLs.

### Path 2 — Clipboard-write capture (fallback)
When API capture isn't available (older conversations opened mid-session, SPA edge cases, Greasemonkey sandbox), the script clicks each Copy button and captures the text from the page's own `clipboard.writeText` call — no clipboard reads, no Firefox activation issues.

### Hybrid output
Questions always come from the DOM (Brave doesn't echo them back in the live stream). Answers come from the API when available. Sources always come from the API when captured, even when content came from clipboard.

**Full technical details:** see [docs/TECHNICAL.md](docs/TECHNICAL.md).

---

## Known limitations

- **Share URLs only.** The script exports conversations currently open in the browser. Bulk export from a share URL is on the roadmap.
- **Greasemonkey partial support.** API capture is disabled on Brave due to CSP; the script falls back to clipboard/DOM extraction, which loses Markdown formatting and sources. Use Tampermonkey or Violentmonkey for full functionality.
- **Chrome's "Background graphics" quirk.** In some Chrome versions, the PDF renderer decides between text-based and image-based output based on this checkbox and internal heuristics. The current script produces text-based PDFs in our tests, but browser updates can change this.
- **Localized UI.** The copy-button fallback tries 13+ languages, but if yours isn't covered, please open an issue with the button label text.
- **Deep Research mode** exports correctly, but its specialized UI timeline isn't captured — only the final answer and sources.

---

## Changelog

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
- **Greasemonkey warning** — a red banner appears at the top of the page on install, explaining the partial support, in addition to the console warning.

### v1.5.3
- **Partial file fix** — delayed `URL.revokeObjectURL` so Firefox's Open/Save dialog can finish the download (#8)
- **Cross-thread contamination fix** — `abxRelevantConversations()` prefers the URL's conversation and never mixes turns from other threads (#9)
- **Button survival guard** — the Export button now survives Brave's SPA re-renders (#10)
- **Font fix** — the button guard copies the body's `font-family` explicitly, so the button renders correctly when attached to `<html>`
- **"Show more" strip** — Brave's truncation affordance no longer leaks into exported questions
- **List-indent fix** — numbered and bulleted lists inside answers now indent correctly
- **Greasemonkey support documented as partial**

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

### v1.2 (2026-12)
- Initial release
- Markdown and HTML export via clipboard copy buttons

---

## Contributing

Bug reports, pull requests or suggestions are welcome.

When reporting a bug, please include:
- Browser name and version
- Userscript manager (Tampermonkey / Violentmonkey / Greasemonkey)
- Conversation share URL (if possible)
- Console output (F12 → Console) — especially `window.__ABX` if it relates to capture issues
- A screenshot if the issue is visual

See [docs/TECHNICAL.md](docs/TECHNICAL.md) for architecture details before submitting code changes.

## 🛑 Notes
- When running the script, the browser may ask you if you want to let the script use your clipboard or not. You should press **Allow** so that the script can copy user prompts and AI answers to clipboard.
  - <img width="49%" alt="brave_tHOfxefFbvi" src="https://github.com/user-attachments/assets/163137af-ddb7-4545-bd02-10db670be13c" />

## Roadmap

Status legend: ✅ **Done** · 🚧 **In progress** · 📋 **Planned** · ⏸️ **Deferred** · ❌ **Not feasible as originally scoped**

### Phase 1 — Core export ✅ *(shipped in v1.2)*
- **Markdown + HTML export** via clipboard copy buttons
- **Custom conversation titles**
- **Styled HTML theme** with dark mode and responsive layout

### Phase 2

- ✅ **PDF Export** — *Shipped in v1.5.2.*
  Print-optimized stylesheet; hides sidebar and interactive UI, repeats table headers across pages, avoids orphan headings, keeps rows intact across page breaks.

- 📋 **Share URL Integration** — *Planned.*
  Include the Brave Ask share URL in exports, either by scraping the current conversation or accepting a manually-entered URL in the export dialog.

- 📋 **Editable HTML Metadata** — *Planned.*
  Allow editing title and share URL directly in the exported HTML file.

### Phase 3

- ✅ **Resources Section** — *Shipped in v1.5.2.*
  Every answer now includes a numbered **Sources** list in both Markdown and HTML.

- ✅ **Configurable Export Options** — *Partially shipped.*
  Current options: three capture methods, font-size sliders, sources-in-print toggle. All persisted.
  Remaining: resources toggle (`none` / `cited` / `all`), title length, consolidated options panel.

- 📋 **Session-scoped bulk export** — *Planned.*
  "Export every conversation whose state we captured this session."

- 📋 **Full sidebar bulk export** — *Planned, larger.*
  Requires reverse-engineering the sidebar's own data source and signing chain.

- 📋 **Greasemonkey full support** — *Deferred.*
  A possible approach via `blob:` script injection (CSP allows `blob:`), but unproven.

- ⏸️ **Standalone Converter** — *Deferred.*
  A pre-built binary to convert any Markdown file to this HTML theme, offline.
  **Why deferred:** Brave's API requests are HMAC-signed with per-conversation symmetric keys generated client-side. A standalone tool cannot mint those signatures.

## Dependencies
- **marked.js**: Markdown to HTML conversion
- **Inter font**: UI typography
- **JetBrains Mono**: Code block typography
