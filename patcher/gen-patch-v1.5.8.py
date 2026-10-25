#!/usr/bin/env python3
"""Generate the v1.5.8 JSON patch from the canonical v1.5.7 release.

Every marker is extracted from and asserted unique against the actual input.
Usage: python3 patcher/gen-patch-v1.5.8.py "releases/Ask Brave Chat Exporter-1.5.7.user.js"
"""
import json
import os
import sys

SRC = sys.argv[1] if len(sys.argv) > 1 else "releases/Ask Brave Chat Exporter-1.5.7.user.js"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "patch-v1.5.8.data.json")
source = open(SRC, encoding="utf-8").read()
plan = []


def add(label, find, replace):
    count = source.count(find)
    assert count == 1, f"{label}: marker count={count} (must be exactly 1)"
    plan.append({"label": label, "find": find, "replace": replace})
    print(f"  OK  {label}")


def add_region(label, start, end_marker, replacement):
    begin = source.find(start)
    assert begin >= 0, f"{label}: start marker not found"
    end = source.find(end_marker, begin + len(start))
    assert end >= 0, f"{label}: end marker not found"
    find = source[begin:end]
    assert source.count(find) == 1, f"{label}: region is ambiguous"
    add(label, find, replacement)


# ── 01 — HTML print profiles, contents page, and table-header pagination ─────
PRINT_CSS = r'''/* --- Print-only CSS. Applies exclusively inside @media print. ----------- */
function buildPrintCSS(userFs, pdfMode) {
    const rawBase = Number(userFs && userFs.base);
    const safeBase = Number.isFinite(rawBase) && rawBase >= 12 && rawBase <= 22 ? rawBase : 16;
    const reading = pdfMode === 'reading';
    const paper = pdfMode === 'printing';
    const printBase = (safeBase * (reading ? 1 : 0.78)).toFixed(2);
    /* Reading keeps screen-size code; print/default retain the reviewed 0.92 factor. */
    const printCodeCorrection = (reading ? 1 : (0.92 / 0.78)).toFixed(8);
    const pageBg = reading ? '#f8fafc' : '#ffffff';
    const blockBg = paper ? '#ffffff' : '#E5E9F0';
    const inlineBg = paper ? '#ffffff' : '#E5E9F0';
    const questionBg = paper ? '#ffffff' : '#f1f5f9';
    const tableHeadBg = paper ? '#ffffff' : '#4f46e5';
    const tableHeadText = paper ? '#0f172a' : '#ffffff';
    const contentBorder = reading ? '1px solid #e2e8f0' : 'none';
    const codeBorder = paper ? '1px solid #cbd5e1' : '1px solid transparent';
    return `
<style id="print-rules">
@page { margin: 0.5in; }
.printed-contents { display: none; }
@media print {
  /* Print is always light, independent of the saved reader theme. */
  :root, :root[data-theme="light"], :root[data-theme="dark"], :root:not([data-theme="light"]) {
    color-scheme: light;
    --bg-body: ${pageBg}; --bg-surface: #ffffff; --bg-sidebar: #ffffff;
    --bg-blockquote-q: ${questionBg}; --bg-blockquote-note: ${paper ? '#ffffff' : '#f8fafc'}; --border-note: #cbd5e1;
    --bg-code-block: ${blockBg}; --bg-code-inline: ${inlineBg};
    --text-code-block: #2E3440; --text-code-inline: #2E3440;
    --text-primary: #0f172a; --text-secondary: #475569;
    --primary: #4f46e5; --primary-hover: #4338ca; --accent: #0C6E7B;
    --text-accent: #4F46E5; --text-on-primary: #ffffff;
    --text-table-head: ${tableHeadText}; --bg-primary-soft: rgba(79,70,229,0.08);
    --border-color: #e2e8f0;
    --code-comment: #586275; --code-keyword: #3B5E85; --code-attribute: #466582;
    --code-function: #0C6E7B; --code-type: #1C7473; --code-string: #51693C;
    --code-number: #7E5A79; --code-name: #9D4E58; --code-operator: #8D563F;
    --code-constant: #7A6012; --code-addition: #51693C; --code-deletion: #9D4E58;
  }

  html {
    font-size: ${printBase}px !important;
    background: ${pageBg} !important;
    color: #0f172a !important;
    color-scheme: light !important;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }
  body {
    background: ${pageBg} !important;
    color: #0f172a !important;
    color-scheme: light !important;
    line-height: 1.38 !important;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }

  /* Hide interactive-only UI, including both floating TOC controls. */
  .toc-sidebar, .toc-toggle, .toc-toggle--floating, .theme-toggle,
  .mobile-menu-btn, .overlay, .copy-btn, .table-menu-btn,
  .table-dropdown, .separator, .print-tip { display: none !important; }

  /* A plain-text contents page replaces the non-printing sidebar. */
  .printed-contents {
    display: block !important;
    margin: 0 0 1.5rem !important;
    padding: 0 !important;
    color: #0f172a !important;
    break-after: page;
    page-break-after: always;
  }
  .printed-contents h1 {
    border: 0 !important; padding: 0 !important; margin: 0 0 1rem !important;
    font-size: 1.35rem !important; line-height: 1.2 !important; color: #0f172a !important;
  }
  .printed-contents ol, .printed-contents ul { margin: 0.25rem 0 0.6rem 1.5rem !important; padding: 0 !important; }
  .printed-contents li { margin: 0.2rem 0 !important; overflow-wrap: anywhere; break-inside: avoid; page-break-inside: avoid; }
  .printed-contents ul { list-style: disc; font-size: 0.92em; color: #334155; }

  /* Flatten the screen grid while preserving the reading profile's surfaces. */
  .container { display: block !important; }
  .main-content { padding: 0 !important; max-width: 100% !important; }
  .header {
    padding: 1.5rem 0 !important;
    margin-bottom: 1rem !important;
    background: #ffffff !important;
    box-shadow: none !important;
    border: ${contentBorder} !important;
  }
  .content {
    padding: 0 !important;
    background: #ffffff !important;
    box-shadow: none !important;
    border: ${contentBorder} !important;
  }

  /* Question text remains semibold; use literal light print colors. */
  .question { page-break-inside: avoid; }
  .question blockquote {
    background: ${questionBg} !important;
    border-left: 6px solid #4f46e5 !important;
    box-shadow: none !important;
    color: #0f172a !important;
  }
  .question strong { color: #4f46e5 !important; }
  .question pre.question-text {
    background: transparent !important;
    color: #0f172a !important;
    font-weight: 600 !important;
  }

  /* Print type follows the saved Base and role multipliers. */
  .answer { page-break-inside: auto; }
  .answer p { margin-bottom: 1.5rem !important; }
  h1, h2, h3, h4 { break-after: avoid; page-break-after: avoid; }

  /* Repeat table headings; keep a table's header and first row together when it fits. */
  .table-wrapper {
    overflow: visible !important;
    box-shadow: none !important;
    break-inside: avoid;
    page-break-inside: avoid;
  }
  table {
    width: 100% !important;
    table-layout: fixed !important;
    /* Also works in the sandboxed PDF frame, where interactive wrappers are absent. */
    break-inside: avoid;
    page-break-inside: avoid;
  }
  table th, table td { overflow-wrap: anywhere; word-break: break-word; }
  thead {
    display: table-header-group;
    break-after: avoid;
    page-break-after: avoid;
    break-inside: avoid;
    page-break-inside: avoid;
  }
  tbody { break-before: avoid; page-break-before: avoid; }
  tbody tr:first-child { break-before: avoid; page-break-before: avoid; }
  tr { page-break-inside: avoid; break-inside: avoid; }
  thead th, tbody td {
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }

  /* Code is always Nord Light; the paper profile flattens its ground to white. */
  pre {
    background: ${blockBg} !important;
    border: ${codeBorder} !important;
    font-size: calc(var(--text-scale-code) * ${printCodeCorrection}) !important;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }
  pre code { font-size: inherit !important; }
  :not(pre) > code {
    background: ${inlineBg} !important;
    border-color: ${paper ? '#cbd5e1' : 'transparent'} !important;
    font-size: calc(var(--text-scale-code) * ${printCodeCorrection}) !important;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }

  /* URLs after non-citation links; sources already carry their cited title. */
  a[href]:not([href^="#"]):not(.citations-block a)::after {
    content: " (" attr(href) ")";
    font-size: 0.85em;
    color: #555;
    overflow-wrap: anywhere;
    word-break: break-word;
  }
  ${paper ? `
  /* Toner-friendly profile: retain structure, not large colored fills. */
  .question blockquote { background: #ffffff !important; }
  thead { background: #ffffff !important; color: #0f172a !important; }
  thead th { border-bottom: 1px solid #0f172a; }
  tbody tr:nth-child(odd), tbody tr:nth-child(even) { background: #ffffff !important; }
  .citations-block { background: #ffffff !important; }
  ` : ''}
}
</style>`;
}
'''
add_region(
    "01-print-profiles-and-table-keep-together",
    "/* --- Print-only CSS. Applies exclusively inside @media print. ----------- */\nfunction buildPrintCSS(userFs) {",
    "\n/* --- User font overrides. Emits rules ONLY for fields the user set. ------ */",
    PRINT_CSS,
)

# ── 02 — dialog CSS: dedicated tokens, segmented controls, focus treatment ───
DIALOG_CSS = r'''function injectDialogCSS() {
    if (document.getElementById('abx-dialog-css')) return;
    const style = document.createElement('style');
    style.id = 'abx-dialog-css';
    style.textContent = `
.export-dialog-wrapper {
  --abx-dialog-overlay: rgba(15,23,42,0.72);
  --abx-dialog-surface: #ffffff;
  --abx-dialog-surface-muted: #f8fafc;
  --abx-dialog-text: #0f172a;
  --abx-dialog-muted: #475569;
  --abx-dialog-border: #e2e8f0;
  --abx-dialog-accent: #4f46e5;
  --abx-dialog-accent-hover: #4338ca;
  --abx-dialog-on-accent: #ffffff;
  --abx-dialog-focus: #4f46e5;
  --abx-dialog-selected: rgba(79,70,229,0.08);
  position: fixed; inset: 0; background: var(--abx-dialog-overlay);
  display: flex; align-items: center; justify-content: center;
  z-index: 999999; padding: 12px; backdrop-filter: blur(4px);
  color: var(--abx-dialog-text); color-scheme: light;
  font-family: Inter, system-ui, sans-serif;
}
.export-dialog-content {
  background: var(--abx-dialog-surface); color: var(--abx-dialog-text);
  padding: 26px; border-radius: 12px; box-shadow: 0 8px 32px rgba(0,0,0,0.3);
  max-width: 520px; width: min(520px, 100%);
  border: 1px solid var(--abx-dialog-border);
  max-height: 90vh; overflow-y: auto;
}
.export-dialog-content h2 {
  margin: 0 0 16px; font-size: 22px; color: var(--abx-dialog-text);
  border-bottom: 2px solid var(--abx-dialog-border); padding-bottom: 12px;
}
.export-dialog-status { margin: 0 0 16px; font-size: 13px; color: var(--abx-dialog-muted); line-height: 1.45; }
.export-dialog-field { margin: 0 0 18px; }
.export-dialog-label, .export-dialog-group legend {
  display: block; margin: 0 0 8px; padding: 0;
  font-weight: 600; color: var(--abx-dialog-text); font-size: 14px;
}
.export-dialog-input {
  width: 100%; padding: 11px 12px; border: 1px solid var(--abx-dialog-border); border-radius: 8px;
  font-size: 14px; font-family: inherit;
  background: var(--abx-dialog-surface-muted); color: var(--abx-dialog-text); box-sizing: border-box;
}
.export-dialog-input:focus { border-color: var(--abx-dialog-accent); box-shadow: 0 0 0 3px var(--abx-dialog-selected); }
.export-dialog-group { min-width: 0; padding: 0; border: 0; margin: 0 0 18px; }
.export-dialog-formats { display: flex; flex-wrap: wrap; gap: 10px; }
.export-dialog-option {
  display: flex; align-items: center; cursor: pointer; color: var(--abx-dialog-text);
  font-size: 14px; line-height: 1.35; min-height: 36px;
}
.export-dialog-option input[type="checkbox"],
.export-dialog-option input[type="radio"] {
  flex: 0 0 auto; margin: 0 8px 0 0; width: 18px; height: 18px;
  accent-color: var(--abx-dialog-accent); cursor: pointer;
}
.export-dialog-option--format {
  padding: 7px 10px; border: 1px solid var(--abx-dialog-border);
  border-radius: 8px; background: var(--abx-dialog-surface-muted);
}
.export-dialog-option--sources { margin-top: 10px; font-size: 13px; }
.export-dialog-segmented {
  display: flex; flex-wrap: wrap; gap: 4px; width: 100%;
  padding: 4px; border: 1px solid var(--abx-dialog-border); border-radius: 10px;
  background: var(--abx-dialog-surface-muted);
}
.export-dialog-segmented .export-dialog-option {
  flex: 1 1 110px; justify-content: center; padding: 7px 9px;
  border: 1px solid transparent; border-radius: 7px; white-space: nowrap;
}
.export-dialog-segmented .export-dialog-option:has(input:checked) {
  background: var(--abx-dialog-surface); border-color: var(--abx-dialog-border);
  box-shadow: 0 1px 2px rgba(15,23,42,0.08); font-weight: 600;
}
.export-dialog-hint { margin: 8px 0 0; color: var(--abx-dialog-muted); font-size: 12px; line-height: 1.45; }
.export-dialog-pdf-actions { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }
.export-dialog-link { color: var(--abx-dialog-accent); text-decoration: none; font-weight: 600; font-size: 13px; }
.export-dialog-link:hover { color: var(--abx-dialog-accent-hover); text-decoration: underline; }
.export-dialog-note { margin: 2px 0 16px; color: var(--abx-dialog-muted); font-size: 13px; }
.export-dialog-buttons { display: flex; gap: 10px; justify-content: flex-end; margin-top: 18px; }
.export-dialog-btn {
  min-height: 42px; padding: 10px 18px; border-radius: 8px; font-weight: 600; font-size: 14px;
  cursor: pointer; border: 1px solid transparent; font-family: inherit;
  transition: background-color 0.15s ease, border-color 0.15s ease, transform 0.15s ease;
}
.export-dialog-btn-cancel { background: var(--abx-dialog-surface-muted); color: var(--abx-dialog-muted); border-color: var(--abx-dialog-border); }
.export-dialog-btn-cancel:hover { background: var(--abx-dialog-border); color: var(--abx-dialog-text); }
.export-dialog-btn-download { background: var(--abx-dialog-accent); color: var(--abx-dialog-on-accent); }
.export-dialog-btn-download:hover { background: var(--abx-dialog-accent-hover); transform: translateY(-1px); }
.export-dialog-btn-pdf {
  display: flex; align-items: center; justify-content: center; text-align: center;
  background: var(--abx-dialog-surface-muted); color: var(--abx-dialog-text);
  border-color: var(--abx-dialog-border); padding: 10px 12px;
}
.export-dialog-btn-pdf:hover { background: var(--abx-dialog-selected); border-color: var(--abx-dialog-accent); }
.export-dialog-btn-small { min-height: 32px; padding: 6px 12px; font-size: 12px; margin-top: 6px; }
.font-row { display: grid; grid-template-columns: 110px 1fr 60px; gap: 10px; align-items: center; margin-bottom: 10px; font-size: 13px; }
.font-row label { color: var(--abx-dialog-muted); }
.font-row input[type="range"] { width: 100%; accent-color: var(--abx-dialog-accent); }
.font-row span { font-family: ui-monospace, monospace; color: var(--abx-dialog-text); text-align: right; }
.export-dialog-summary { cursor: pointer; font-weight: 600; font-size: 14px; color: var(--abx-dialog-text); }
details#font-settings-block[open] > summary { margin-bottom: 14px; }
.export-dialog-content :focus-visible { outline: 2px solid var(--abx-dialog-focus); outline-offset: 3px; }
.export-dialog-input:focus-visible { outline: 2px solid var(--abx-dialog-focus); outline-offset: 2px; }
@media (max-width: 540px) {
  .export-dialog-content { padding: 20px; }
  .export-dialog-pdf-actions { grid-template-columns: 1fr; }
  .export-dialog-buttons { gap: 8px; }
  .export-dialog-btn { padding-left: 14px; padding-right: 14px; }
}
@media (prefers-color-scheme: dark) {
  .export-dialog-wrapper {
    --abx-dialog-overlay: rgba(0,0,0,0.78);
    --abx-dialog-surface: #1e293b;
    --abx-dialog-surface-muted: #0f172a;
    --abx-dialog-text: #f1f5f9;
    --abx-dialog-muted: #cbd5e1;
    --abx-dialog-border: #334155;
    --abx-dialog-accent: #818cf8;
    --abx-dialog-accent-hover: #A5B4FC;
    --abx-dialog-on-accent: #0f172a;
    --abx-dialog-focus: #A5B4FC;
    --abx-dialog-selected: rgba(129,140,248,0.18);
    color-scheme: dark;
  }
}
`;
    abxAppendToDoc(style, true);
}
'''
add_region(
    "02-dialog-css-approved-cleanups-and-private-theme",
    "function injectDialogCSS() {",
    "\n/* =========================================================================\n * INIT",
    DIALOG_CSS,
)

# ── 03 — reusable printed contents listing ──────────────────────────────────
PRINTED_CONTENTS_HELPER = r'''function generatePrintedContentsHTML(conversation) {
    let html = '<section class="printed-contents" aria-label="Contents"><h1>Contents</h1><ol>';
    let questionNumber = 0;
    for (let i = 0; i < conversation.length; i++) {
        const message = conversation[i];
        if (message.type !== 'user') continue;
        questionNumber++;
        const question = String(message.content || '').replace(/\s+/g, ' ').trim();
        html += '<li><span class="printed-contents-question">Q' + questionNumber + ': ' + escapeHtml(question) + '</span>';
        let assistantIndex = -1;
        for (let k = i + 1; k < conversation.length; k++) {
            if (conversation[k].type === 'assistant') { assistantIndex = k; break; }
        }
        const headings = assistantIndex < 0 ? [] : __abxTocHeadings.filter(h => h.msg === assistantIndex);
        if (headings.length) {
            html += '<ul>';
            headings.forEach(h => { html += '<li>' + escapeHtml(h.text) + '</li>'; });
            html += '</ul>';
        }
        html += '</li>';
    }
    return html + '</ol></section>';
}

function generateHTML(title, conversation, usedMode, sourcesInPrint, options) {
    options = options || {};
    const pdfMode = options.pdfMode || null;
    if (sourcesInPrint === undefined) sourcesInPrint = loadSourcesInPrint();'''
add(
    "03-print-contents-and-pdf-options",
    "function generateHTML(title, conversation, usedMode, sourcesInPrint) {\n    if (sourcesInPrint === undefined) sourcesInPrint = loadSourcesInPrint();",
    PRINTED_CONTENTS_HELPER,
)

add(
    "04-pass-profile-to-print-css",
    "    const printCSS = buildPrintCSS(loadFontSettings());",
    "    const printCSS = buildPrintCSS(loadFontSettings(), pdfMode);",
)

add(
    "05-profile-controls-citation-printing",
    "    const hideSourcesPrintCSS = sourcesInPrint ? '' : `\n<style id=\"hide-sources-print\">\n@media print { .citations-block { display: none !important; } }\n</style>`;",
    "    const includeSourcesInPrint = pdfMode === 'reading' ? true : (pdfMode === 'printing' ? false : sourcesInPrint);\n"
    "    const hideSourcesPrintCSS = includeSourcesInPrint ? '' : `\n<style id=\"hide-sources-print\">\n@media print { .citations-block { display: none !important; } }\n</style>`;",
)

add(
    "06-generate-print-contents-after-heading-render",
    "    const tocHTML = generateTOCHTML(conversation);",
    "    const tocHTML = generateTOCHTML(conversation);\n    const printedContentsHTML = generatePrintedContentsHTML(conversation);",
)

add(
    "07-place-print-contents-before-layout",
    "<body>\n<div class=\"container\">",
    "<body>\n${printedContentsHTML}\n<div class=\"container\">",
)

# ── 08 — distinct screen-text and text-on-fill tokens, theme-aware accent ────
LIGHT_ROOT = r''':root {
  color-scheme: light;
  --bg-body: #f8fafc; --bg-surface: #ffffff; --bg-sidebar: #ffffff;
  --bg-blockquote-q: #f1f5f9; --bg-blockquote-note: #f8fafc; --border-note: #cbd5e1;
  --bg-code-block: #E5E9F0; --bg-code-inline: #E5E9F0;
  --text-code-block: #2E3440; --text-code-inline: #2E3440;
  --text-primary: #0f172a; --text-secondary: #475569;
  --primary: #4f46e5; --primary-hover: #4338ca; --accent: #0C6E7B;
  --text-accent: #4F46E5; --text-on-primary: #ffffff;
  --text-table-head: #ffffff; --bg-primary-soft: rgba(79,70,229,0.08);
  --border-color: #e2e8f0;
  --code-comment: #586275; --code-keyword: #3B5E85; --code-attribute: #466582;
  --code-function: #0C6E7B; --code-type: #1C7473; --code-string: #51693C;
  --code-number: #7E5A79; --code-name: #9D4E58; --code-operator: #8D563F;
  --code-constant: #7A6012; --code-addition: #51693C; --code-deletion: #9D4E58;
  --shadow-sm: 0 1px 3px rgba(0,0,0,0.1);
  --shadow-md: 0 4px 6px -1px rgba(0,0,0,0.1);
  --shadow-float: 0 10px 15px -3px rgba(0,0,0,0.1);
  --font-base: 'Inter', system-ui, sans-serif;
  --font-mono: 'JetBrains Mono', 'Fira Code', monospace;
  --text-scale-base: 1rem;
  --text-scale-h1: 1.5rem;
  --text-scale-h2: 1.375rem;
  --text-scale-h3: 1.25rem;
  --text-scale-h4: 1.125rem;
  --text-scale-question: 1rem;
  --text-scale-code: 0.75rem;
  --sidebar-width: 300px;
  --container-max: 1000px;
  --radius-md: 12px; --radius-lg: 16px;
  --transition: 0.2s cubic-bezier(0.4, 0, 0.2, 1);
}'''
add_region(
    "08-light-theme-text-roles-and-accessible-heading-accent",
    ":root {\n  color-scheme: light;",
    "\n@media (prefers-color-scheme: dark) {",
    LIGHT_ROOT,
)

DARK_THEME_RULES = r'''@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    color-scheme: dark;
    --bg-body: #0f172a; --bg-surface: #1e293b; --bg-sidebar: #1e293b;
    --bg-code-inline: #2E3440; --text-code-inline: #D8DEE9;
    --bg-code-block: #2E3440; --text-code-block: #D8DEE9;
    --bg-blockquote-q: #334155; --bg-blockquote-note: #334155; --border-note: #475569;
    --text-primary: #f1f5f9; --text-secondary: #cbd5e1;
    --primary: #818cf8; --primary-hover: #6366f1; --accent: #88C0D0;
    --text-accent: #A5B4FC; --text-on-primary: #0F172A;
    --text-table-head: #0F172A; --bg-primary-soft: rgba(129,140,248,0.12);
    --border-color: #334155;
    --code-comment: #9AA6B2; --code-keyword: #8EA6C5; --code-attribute: #81A1C1;
    --code-function: #88C0D0; --code-type: #8FBCBB; --code-string: #A3BE8C;
    --code-number: #BC9AB5; --code-name: #D3939A; --code-operator: #D59580;
    --code-constant: #EBCB8B; --code-addition: #A3BE8C; --code-deletion: #D3939A;
  }
}
:root[data-theme="dark"] {
  color-scheme: dark;
  --bg-body: #0f172a; --bg-surface: #1e293b; --bg-sidebar: #1e293b;
  --bg-code-inline: #2E3440; --text-code-inline: #D8DEE9;
  --bg-code-block: #2E3440; --text-code-block: #D8DEE9;
  --bg-blockquote-q: #334155; --bg-blockquote-note: #334155; --border-note: #475569;
  --text-primary: #f1f5f9; --text-secondary: #cbd5e1;
  --primary: #818cf8; --primary-hover: #6366f1; --accent: #88C0D0;
  --text-accent: #A5B4FC; --text-on-primary: #0F172A;
  --text-table-head: #0F172A; --bg-primary-soft: rgba(129,140,248,0.12);
  --border-color: #334155;
  --code-comment: #9AA6B2; --code-keyword: #8EA6C5; --code-attribute: #81A1C1;
  --code-function: #88C0D0; --code-type: #8FBCBB; --code-string: #A3BE8C;
  --code-number: #BC9AB5; --code-name: #D3939A; --code-operator: #D59580;
  --code-constant: #EBCB8B; --code-addition: #A3BE8C; --code-deletion: #D3939A;
}'''
add_region(
    "09-dark-theme-text-roles-and-accessible-heading-accent",
    "@media (prefers-color-scheme: dark) {\n  :root:not([data-theme=\"light\"]) {",
    "\n*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }",
    DARK_THEME_RULES,
)

# ── 10 — contrast-correct text and controls while preserving Indigo fills ────
for label, old, new in [
    ("10-toc-heading-text-accent", ".toc-sidebar h2 { font-size: 1.1rem; margin: 0; color: var(--primary); letter-spacing: -0.01em; }", ".toc-sidebar h2 { font-size: 1.1rem; margin: 0; color: var(--text-accent); letter-spacing: -0.01em; }"),
    ("11-toc-hover-text-accent", ".toc-sidebar a:hover { background: var(--bg-body); color: var(--primary); transform: translateX(4px); }", ".toc-sidebar a:hover { background: var(--bg-body); color: var(--text-accent); transform: translateX(4px); }"),
    ("12-toc-active-text-accent", ".toc-sidebar a.active { background: var(--bg-blockquote-q); color: var(--primary); border-left-color: var(--primary); font-weight: 600; }", ".toc-sidebar a.active { background: var(--bg-blockquote-q); color: var(--text-accent); border-left-color: var(--primary); font-weight: 600; }"),
    ("13-copy-button-on-primary-text", ".copy-btn:hover { background: var(--primary); border-color: var(--primary); color: white; }", ".copy-btn:hover { background: var(--primary); border-color: var(--primary); color: var(--text-on-primary); }"),
    ("14-table-menu-hover-text-accent", ".table-menu-btn:hover { background: var(--bg-blockquote-q); border-color: var(--primary); color: var(--primary); }", ".table-menu-btn:hover { background: var(--bg-blockquote-q); border-color: var(--primary); color: var(--text-accent); }"),
    ("15-question-label-text-accent", "  display: block; color: var(--primary); font-size: 1.1rem;", "  display: block; color: var(--text-accent); font-size: 1.1rem;"),
    ("16-question-weight-semibold", "  font-size: var(--text-scale-question); font-weight: 700;", "  font-size: var(--text-scale-question); font-weight: 600;"),
    ("17-citation-link-text-accent", ".citations-list a { color: var(--primary); text-decoration: none; }", ".citations-list a { color: var(--text-accent); text-decoration: none; }"),
    ("18-print-tip-strong-text-accent", ".print-tip strong { color: var(--primary); }", ".print-tip strong { color: var(--text-accent); }"),
    ("19-mobile-toc-icon-on-primary", "    background: var(--primary); color: white; width: 50px; height: 50px; border-radius: 50%;", "    background: var(--primary); color: var(--text-on-primary); width: 50px; height: 50px; border-radius: 50%;"),
    ("20-toc-toggle-hover-text-accent", "  background: var(--bg-blockquote-q); color: var(--primary); border-color: var(--primary);", "  background: var(--bg-blockquote-q); color: var(--text-accent); border-color: var(--primary);"),
    ("21-theme-toggle-hover-text-accent", ".theme-toggle:hover { border-color: var(--primary); color: var(--primary); }", ".theme-toggle:hover { border-color: var(--primary); color: var(--text-accent); }"),
    ("22-table-copy-success-text-accent", "        menuBtn.style.color = 'var(--primary)';", "        menuBtn.style.color = 'var(--text-accent)';"),
]:
    add(label, old, new)

# ── 11 — only two theme modes; first load follows OS, then choice persists ────
add(
    "23-theme-toggle-accessible-two-state-html",
    "<button class=\"theme-toggle\" type=\"button\" aria-label=\"Color theme: Auto\" title=\"Theme: Auto (click to cycle)\">◐</button>",
    "<button class=\"theme-toggle\" type=\"button\" aria-label=\"Switch to dark theme\" title=\"Switch to dark theme\">☾</button>",
)
THEME_SCRIPT = r'''  var themeButton = document.querySelector('.theme-toggle');
  var themeKey = 'abx_export_theme_v1';
  var systemTheme = 'light';
  try {
    if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) systemTheme = 'dark';
  } catch (e) {}
  var themeMode = systemTheme;
  try {
    var savedTheme = localStorage.getItem(themeKey);
    if (savedTheme === 'light' || savedTheme === 'dark') themeMode = savedTheme;
    else if (savedTheme === 'auto') localStorage.removeItem(themeKey);
  } catch (e) {}
  function applyThemeMode() {
    document.documentElement.setAttribute('data-theme', themeMode);
    themeButton.textContent = themeMode === 'light' ? '☀' : '☾';
    var nextTheme = themeMode === 'light' ? 'dark' : 'light';
    themeButton.setAttribute('aria-label', 'Switch to ' + nextTheme + ' theme');
    themeButton.title = 'Theme: ' + (themeMode === 'light' ? 'Light' : 'Dark') + ' — click to switch to ' + nextTheme;
  }
  themeButton.addEventListener('click', function () {
    themeMode = themeMode === 'light' ? 'dark' : 'light';
    try { localStorage.setItem(themeKey, themeMode); } catch (e) {}
    applyThemeMode();
  });
  applyThemeMode();'''
add_region(
    "24-theme-button-two-state-persistent-script",
    "  var themeButton = document.querySelector('.theme-toggle');",
    "\n  function toggle() {",
    THEME_SCRIPT,
)

# ── 12 — reset sidebar scroll exactly when the document returns to top ──────
SCROLL_SPY = r'''  var scrollSpyTicking = false;
  function updateActiveTOC() {
    var pageScrollTop = window.pageYOffset || document.documentElement.scrollTop || document.body.scrollTop || 0;
    var atPageTop = pageScrollTop <= 1;
    var target = null;
    var docTop = pageScrollTop + 90;
    for (var i = 0; i < sections.length; i++) {
      if (sections[i].offsetTop <= docTop) target = sections[i];
      else break;
    }
    if (!target) target = sections[0];
    tocLinks.forEach(function (l) {
      l.classList.toggle('active', target ? l.getAttribute('href') === '#' + target.id : false);
    });
    var al = null;
    if (target) {
      al = document.querySelector('.toc-sidebar a[href="#' + target.id + '"]');
      if (al) {
        var sb = document.querySelector('.toc-sidebar');
        if (sb) {
          if (atPageTop) {
            sb.scrollTop = 0;
          } else {
            var sr = sb.getBoundingClientRect();
            var ar = al.getBoundingClientRect();
            var headroom = 60;
            if (ar.top < sr.top + headroom || ar.bottom > sr.bottom - 12) {
              sb.scrollTop += (ar.top - sr.top - headroom);
            }
          }
        }
      }
    } else if (atPageTop) {
      var topSidebar = document.querySelector('.toc-sidebar');
      if (topSidebar) topSidebar.scrollTop = 0;
    }
  }'''
add_region(
    "25-toc-exact-top-reset",
    "  var scrollSpyTicking = false;",
    "\n  window.addEventListener('scroll', function () {",
    SCROLL_SPY,
)

# ── 13 — dialog markup: semantics, explicit PDF actions, shorter font summary ─
DIALOG_MARKUP = r'''    dialog.innerHTML = `
    <div class="export-dialog-content" role="dialog" aria-modal="true" aria-labelledby="export-dialog-title">
        <h2 id="export-dialog-title">Export Conversation</h2>

        <div class="export-dialog-status" role="status" aria-live="polite">${sourceStatus}</div>

        <div class="export-dialog-field">
            <label class="export-dialog-label" for="export-title">Title</label>
            <input type="text" id="export-title" class="export-dialog-input" value="" placeholder="${defaultTitle}">
        </div>

        <fieldset class="export-dialog-group" aria-labelledby="export-formats-label">
            <legend id="export-formats-label">Export formats</legend>
            <div class="export-dialog-formats">
                <label class="export-dialog-option export-dialog-option--format" title="Download a Markdown file.">
                    <input type="checkbox" id="export-markdown" checked><span>Markdown</span>
                </label>
                <label class="export-dialog-option export-dialog-option--format" title="Download a standalone HTML file.">
                    <input type="checkbox" id="export-html" checked><span>HTML</span>
                </label>
            </div>
            <label class="export-dialog-option export-dialog-option--sources" for="sources-in-print"
                   title="Applies to Ctrl+P from the downloaded HTML. The PDF buttons use their own profile defaults.">
                <input type="checkbox" id="sources-in-print" ${loadSourcesInPrint() ? 'checked' : ''}>
                <span>Include sources when printing HTML</span>
            </label>
        </fieldset>

        <fieldset class="export-dialog-group" aria-labelledby="capture-method-label">
            <legend id="capture-method-label">Capture method</legend>
            <div class="export-dialog-segmented" role="radiogroup" aria-labelledby="capture-method-label">
                <label class="export-dialog-option" title="Try API first; fall back to clipboard if API data is missing.">
                    <input type="radio" name="export-mode" value="auto" checked><span>Auto</span>
                </label>
                <label class="export-dialog-option" title="Use only API-captured answers. Fails cleanly if nothing was captured.">
                    <input type="radio" name="export-mode" value="api"><span>API only</span>
                </label>
                <label class="export-dialog-option" title="Use clipboard-write capture (clicks each Copy button). Slower but works as a fallback.">
                    <input type="radio" name="export-mode" value="clipboard"><span>Clipboard only</span>
                </label>
            </div>
        </fieldset>

        <fieldset class="export-dialog-group" aria-labelledby="pdf-actions-label">
            <legend id="pdf-actions-label">PDF</legend>
            <div class="export-dialog-pdf-actions">
                <button type="button" id="export-pdf-reading" class="export-dialog-btn export-dialog-btn-pdf" aria-describedby="pdf-actions-help">PDF for reading</button>
                <button type="button" id="export-pdf-printing" class="export-dialog-btn export-dialog-btn-pdf" aria-describedby="pdf-actions-help">PDF for printing</button>
            </div>
            <p id="pdf-actions-help" class="export-dialog-hint">Opens the browser print dialog; choose Save to PDF. Reading keeps sources and color. Printing omits sources and flattens large fills for paper.</p>
        </fieldset>

        <details id="font-settings-block" class="export-dialog-field">
            <summary class="export-dialog-summary" title="Base size plus Questions, Answers, Headings, and Code scales. Settings apply to exported HTML and PDF and are saved for future exports.">
                ⚙️ Font size
            </summary>

            <div class="font-row">
                <label for="font-base">Base size</label>
                <input type="range" id="font-base" min="12" max="22" step="1" value="${fs.base}">
                <span id="font-base-val">${fs.base}px</span>
            </div>
            <div class="font-row">
                <label for="font-question">Questions</label>
                <input type="range" id="font-question" min="0.7" max="1.5" step="0.05" value="${fs.questionScale}">
                <span id="font-question-val">${fs.questionScale.toFixed(2)}×</span>
            </div>
            <div class="font-row">
                <label for="font-answer">Answers</label>
                <input type="range" id="font-answer" min="0.7" max="1.5" step="0.05" value="${fs.answerScale}">
                <span id="font-answer-val">${fs.answerScale.toFixed(2)}×</span>
            </div>
            <div class="font-row">
                <label for="font-heading">Headings</label>
                <input type="range" id="font-heading" min="0.7" max="1.5" step="0.05" value="${fs.headingScale}">
                <span id="font-heading-val">${fs.headingScale.toFixed(2)}×</span>
            </div>
            <div class="font-row">
                <label for="font-code">Code</label>
                <input type="range" id="font-code" min="0.7" max="1.5" step="0.05" value="${fs.codeScale}">
                <span id="font-code-val">${fs.codeScale.toFixed(2)}×</span>
            </div>
            <button type="button" id="font-reset-btn" class="export-dialog-btn export-dialog-btn-cancel export-dialog-btn-small">Reset to defaults</button>
        </details>

        <div class="export-dialog-note">
            <span>Need something? </span>
            <a href="https://github.com/abdo2048/Ask-Brave-Chat-Exporter" target="_blank" rel="noopener" class="export-dialog-link">Visit GitHub repo</a>
        </div>

        <div class="export-dialog-buttons">
            <button type="button" id="export-cancel-btn" class="export-dialog-btn export-dialog-btn-cancel">Cancel</button>
            <button type="button" id="export-download-btn" class="export-dialog-btn export-dialog-btn-download">Download</button>
        </div>
    </div>`;

    document.body.appendChild(dialog);'''
add_region(
    "26-dialog-markup-formats-pdf-actions-and-accessibility",
    "    dialog.innerHTML = `",
    "\n\n    const bindRange = (id, key, isFloat) => {",
    DIALOG_MARKUP,
)

# ── 14 — button handlers for file downloads and separate reading/printing PDF ─
EXPORT_HANDLERS = r'''    const closeDialog = () => {
        if (dialog._enterKeyHandler) document.removeEventListener('keydown', dialog._enterKeyHandler);
        dialog.remove();
    };

    document.getElementById('export-cancel-btn').onclick = closeDialog;

    const getDialogSettings = () => {
        const titleInput = document.getElementById('export-title').value.trim();
        const modeEl = document.querySelector('input[name="export-mode"]:checked');
        const sourcesCheckbox = document.getElementById('sources-in-print');
        const sourcesInPrint = !!(sourcesCheckbox && sourcesCheckbox.checked);
        saveSourcesInPrint(sourcesInPrint);
        return {
            title: titleInput || defaultTitle,
            chosenMode: modeEl ? modeEl.value : 'auto',
            sourcesInPrint: sourcesInPrint
        };
    };

    document.getElementById('export-download-btn').onclick = function () {
        const exportMd = document.getElementById('export-markdown').checked;
        const exportHtml = document.getElementById('export-html').checked;
        if (!exportMd && !exportHtml) {
            alert('Select Markdown and/or HTML to download, or use one of the PDF actions.');
            return;
        }
        const settings = getDialogSettings();
        closeDialog();
        startExport(settings.title, exportMd, exportHtml, settings.chosenMode, settings.sourcesInPrint);
    };

    function openPdfProfile(profile) {
        const settings = getDialogSettings();
        let printWindow = null;
        try { printWindow = window.open('about:blank', '_blank'); } catch (e) {}
        if (!printWindow) {
            alert('The PDF preview was blocked. Allow pop-ups for search.brave.com, then try again.');
            return;
        }
        closeDialog();
        startExport(settings.title, false, false, settings.chosenMode, settings.sourcesInPrint, profile, printWindow);
    }
    document.getElementById('export-pdf-reading').onclick = function () { openPdfProfile('reading'); };
    document.getElementById('export-pdf-printing').onclick = function () { openPdfProfile('printing'); };

    const handleEnterKey = function (e) {
        const dlg = document.getElementById('brave-export-dialog');
        if (e.key === 'Enter' && dlg && e.target && e.target.id === 'export-title') {
            e.preventDefault();
            document.getElementById('export-download-btn').click();
        }
    };
    document.addEventListener('keydown', handleEnterKey);
    dialog._enterKeyHandler = handleEnterKey;

    document.getElementById('export-title').focus();'''
add_region(
    "27-export-dialog-separate-download-and-pdf-actions",
    "    const closeDialog = () => {",
    "\n}\n\n/* =========================================================================\n * EXPORT FLOW",
    EXPORT_HANDLERS,
)

# ── 15 — safe, isolated print popup; shared capture flow supports PDF actions ─
EXPORT_FLOW = r'''/* Prepare an opaque-origin, sandboxed print document. Answers may contain raw HTML;
   never execute that markup with the Brave page's origin while creating a PDF. */
function prepareSandboxedPrintHTML(html) {
    let bytes = new Uint8Array(18);
    try { window.crypto.getRandomValues(bytes); }
    catch (e) { bytes = Array.from({ length: 18 }, () => Math.floor(Math.random() * 256)); }
    const nonce = Array.from(bytes).map(b => Number(b).toString(16).padStart(2, '0')).join('');
    const policy = "default-src 'none'; img-src https: data:; font-src https: data:; style-src 'unsafe-inline' https:; script-src 'nonce-" + nonce + "'; object-src 'none'; base-uri 'none'; form-action 'none'; connect-src 'none'; frame-src 'none'";
    const csp = '<meta http-equiv="Content-Security-Policy" content="' + policy + '">';
    let safeHTML = String(html || '').replace(/<head([^>]*)>/i, '<head$1>' + csp);
    const autoPrint = '<script nonce="' + nonce + '">(function(){var started=false;function begin(){if(started)return;started=true;var fonts=(document.fonts&&document.fonts.ready)?document.fonts.ready.catch(function(){ }):Promise.resolve();var timeout=new Promise(function(resolve){setTimeout(resolve,1800);});Promise.race([fonts,timeout]).then(function(){try{parent.postMessage({type:"abx-pdf-print-ready"},"*");}catch(e){}setTimeout(function(){try{window.print();}catch(e){}},100);});}if(document.readyState==="complete")begin();else window.addEventListener("load",begin,{once:true});setTimeout(begin,2500);})();<\/script>';
    if (/<\/body>/i.test(safeHTML)) safeHTML = safeHTML.replace(/<\/body>/i, autoPrint + '</body>');
    else safeHTML += autoPrint;
    return safeHTML;
}

function printHTMLInPopup(printWindow, html) {
    return new Promise((resolve, reject) => {
        if (!printWindow || printWindow.closed) { resolve(); return; }
        let frame;
        try {
            const outer = printWindow.document;
            outer.open();
            outer.write('<!doctype html><html><head><meta charset="utf-8"><title>Preparing PDF preview…</title>' +
                '<style>html,body{margin:0;width:100%;height:100%;overflow:hidden;background:#fff;font:15px/1.5 system-ui,sans-serif;color:#334155}#abx-print-status{position:fixed;inset:0;display:grid;place-items:center}#abx-print-frame{position:fixed;inset:0;width:100%;height:100%;border:0;background:#fff;visibility:hidden}</style>' +
                '</head><body><div id="abx-print-status" role="status">Preparing PDF preview…</div>' +
                '<iframe id="abx-print-frame" title="PDF print preview" sandbox="allow-scripts allow-modals"></iframe></body></html>');
            outer.close();
            frame = outer.getElementById('abx-print-frame');
            const status = outer.getElementById('abx-print-status');
            if (!frame) { reject(new Error('Could not create the PDF preview frame.')); return; }
            const printableHTML = prepareSandboxedPrintHTML(html);
            let settled = false;
            const finish = (error) => {
                if (settled) return;
                settled = true;
                clearTimeout(timeoutId);
                printWindow.removeEventListener('message', onMessage);
                if (error) reject(error); else resolve();
            };
            const onMessage = (event) => {
                if (event.source !== frame.contentWindow || !event.data || event.data.type !== 'abx-pdf-print-ready') return;
                try { printWindow.focus(); } catch (e) {}
                finish();
            };
            printWindow.addEventListener('message', onMessage);
            frame.addEventListener('load', function () {
                frame.style.visibility = 'visible';
                if (status) status.style.display = 'none';
            }, { once: true });
            const timeoutId = setTimeout(() => finish(new Error('The PDF preview did not finish loading.')), 20000);
            frame.srcdoc = printableHTML;
        } catch (err) {
            reject(err);
        }
    });
}

/* =========================================================================
 * EXPORT FLOW
 * ========================================================================= */
async function startExport(title, exportMd, exportHtml, modeOverride, sourcesInPrint, pdfMode, printWindow) {
    showOverlay();
    try {
        let conversation = null;
        let usedMode = 'api';

        const mode = modeOverride || CONFIG.EXPORT_MODE || 'auto';

        if (mode === 'api' || mode === 'auto') {
            updateOverlay('Reading captured conversation data...');
            conversation = buildConversationFromApiState();
            if (!conversation && mode === 'api') {
                alert('API mode selected, but no captured data is available for this conversation. Switch to Auto or Clipboard.');
                hideOverlay();
                if (printWindow && !printWindow.closed) printWindow.close();
                return;
            }
            if (conversation && mode === 'auto') {
                const domQCount = extractDomQuestions().length;
                const fullCoverage = conversation.apiTurnCount >= domQCount;
                if (!fullCoverage) {
                    console.log('[ABX] Auto: API coverage partial (' + conversation.apiTurnCount + '/' + domQCount + ' turns with API answers) - re-capturing via clipboard');
                    updateOverlay('API coverage partial - re-capturing via clipboard...');
                    conversation = null;
                }
            }
        }

        if (!conversation) {
            usedMode = 'clipboard';
            updateOverlay('Capturing user messages...');
            const userMessages = await copyUserMessages();
            updateOverlay('Capturing AI answers...');
            const aiAnswers = await copyAIAnswers();
            updateOverlay('Building conversation...');
            conversation = buildConversationSimple(userMessages, aiAnswers);
            updateOverlay('Attaching sources from API...');
            attachApiSources(conversation);
        }

        console.log('[ABX] Export mode:', usedMode, '| messages:', conversation.length);

        if (exportMd) {
            updateOverlay('Generating Markdown...');
            const md = generateMarkdown(title, conversation, usedMode);
            downloadFile(md, sanitizeFilename(title) + '.md', 'text/markdown');
        }
        if (exportHtml) {
            updateOverlay('Generating HTML...');
            const html = generateHTML(title, conversation, usedMode, sourcesInPrint);
            if (html) downloadFile(html, sanitizeFilename(title) + '.html', 'text/html');
        }
        if (pdfMode) {
            updateOverlay(pdfMode === 'reading' ? 'Preparing reading PDF preview...' : 'Preparing print PDF preview...');
            const pdfHTML = generateHTML(title, conversation, usedMode, sourcesInPrint, { pdfMode: pdfMode });
            if (!pdfHTML) throw new Error('PDF preview HTML could not be generated.');
            await printHTMLInPopup(printWindow, pdfHTML);
        }

        updateOverlay(pdfMode ? 'Print dialog ready.' : 'Export complete! ✓');
        await sleep(pdfMode ? 300 : 900);
        hideOverlay();
    } catch (err) {
        console.error('Export failed:', err);
        if (printWindow && !printWindow.closed) printWindow.close();
        alert('Export failed. Check console for details.');
        hideOverlay();
    }
}
'''
add_region(
    "28-sandboxed-pdf-preview-and-shared-export-flow",
    "async function startExport(title, exportMd, exportHtml, modeOverride, sourcesInPrint) {",
    "\n/* =========================================================================\n * CLIPBOARD-WRITE CAPTURE (fallback)\n * ========================================================================= */",
    EXPORT_FLOW,
)

# ── 16 — release description -------------------------------------------------
add(
    "29-description-for-pdf-modes-and-accessible-themes",
    "// @description  Export Ask Brave conversations to Markdown / syntax-highlighted HTML / PDF (API + clipboard capture; saved themes and type controls)",
    "// @description  Export Ask Brave conversations to Markdown, HTML, and reading/printing PDFs with accessible themes and saved type controls",
)

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(plan, f, ensure_ascii=False, indent=2)
    f.write("\n")
print(f"\nWrote {OUT} with {len(plan)} unique patch entries")
