#!/usr/bin/env python3
"""Generate the v1.5.9 audit patch from the unshipped v1.5.8 draft.

Usage: python3 patcher/gen-patch-v1.5.9.py "releases/Ask Brave Chat Exporter-1.5.8.user.js"
"""
import json
import os
import sys

SRC = sys.argv[1] if len(sys.argv) > 1 else "releases/Ask Brave Chat Exporter-1.5.8.user.js"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "patch-v1.5.9.data.json")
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


# ── 01 — remember all selected file formats, including PDF ──────────────────
add(
    "01-export-format-preference-key",
    "    PDF_PROFILE_KEY: 'abx_pdf_profile_v1'\n};",
    "    PDF_PROFILE_KEY: 'abx_pdf_profile_v1',\n    EXPORT_FORMATS_KEY: 'abx_export_formats_v1'\n};",
)

FORMAT_HELPERS = r'''function savePdfProfile(profile) {
    if (profile !== 'reading' && profile !== 'printing') return;
    try { localStorage.setItem(CONFIG.PDF_PROFILE_KEY, profile); } catch (e) {}
}
function loadExportFormats() {
    const defaults = { markdown: true, html: true, pdf: false };
    try {
        const raw = localStorage.getItem(CONFIG.EXPORT_FORMATS_KEY);
        const saved = raw ? JSON.parse(raw) : null;
        if (!saved || typeof saved !== 'object') return defaults;
        return {
            markdown: typeof saved.markdown === 'boolean' ? saved.markdown : defaults.markdown,
            html: typeof saved.html === 'boolean' ? saved.html : defaults.html,
            pdf: typeof saved.pdf === 'boolean' ? saved.pdf : defaults.pdf
        };
    } catch (e) { return defaults; }
}
function saveExportFormats(formats) {
    const saved = {
        markdown: !!(formats && formats.markdown),
        html: !!(formats && formats.html),
        pdf: !!(formats && formats.pdf)
    };
    try { localStorage.setItem(CONFIG.EXPORT_FORMATS_KEY, JSON.stringify(saved)); } catch (e) {}
}
function loadSourcesInPrint()'''
add(
    "02-export-format-preference-load-save",
    "function savePdfProfile(profile) {\n    if (profile !== 'reading' && profile !== 'printing') return;\n    try { localStorage.setItem(CONFIG.PDF_PROFILE_KEY, profile); } catch (e) {}\n}\nfunction loadSourcesInPrint()",
    FORMAT_HELPERS,
)

add(
    "03-load-format-preferences-for-dialog",
    "    const fs = getDisplayFontSettings();\n\n    const dialog = document.createElement('div');",
    "    const fs = getDisplayFontSettings();\n    const formatPrefs = loadExportFormats();\n\n    const dialog = document.createElement('div');",
)
add(
    "04-markdown-checkbox-restores-preference",
    '<input type="checkbox" id="export-markdown" checked>',
    '<input type="checkbox" id="export-markdown" ${formatPrefs.markdown ? \'checked\' : \'\'}>',
)
add(
    "05-html-checkbox-restores-preference",
    '<input type="checkbox" id="export-html" checked>',
    '<input type="checkbox" id="export-html" ${formatPrefs.html ? \'checked\' : \'\'}>',
)
add(
    "06-pdf-checkbox-restores-preference",
    '<input type="checkbox" id="export-pdf">',
    '<input type="checkbox" id="export-pdf" ${formatPrefs.pdf ? \'checked\' : \'\'}>',
)
add(
    "07-persist-format-checkbox-changes",
    "    document.body.appendChild(dialog);\n\n    const pdfCheckbox = document.getElementById('export-pdf');",
    "    document.body.appendChild(dialog);\n\n    const persistFormatPreferences = () => saveExportFormats({\n        markdown: document.getElementById('export-markdown').checked,\n        html: document.getElementById('export-html').checked,\n        pdf: document.getElementById('export-pdf').checked\n    });\n    ['export-markdown', 'export-html', 'export-pdf'].forEach(id => {\n        const checkbox = document.getElementById(id);\n        if (checkbox) checkbox.addEventListener('change', persistFormatPreferences);\n    });\n\n    const pdfCheckbox = document.getElementById('export-pdf');",
)
add(
    "08-save-format-preferences-on-export",
    "        const pdfProfile = pdfProfileEl ? pdfProfileEl.value : loadPdfProfile();\n        savePdfProfile(pdfProfile);\n        return {",
    "        const pdfProfile = pdfProfileEl ? pdfProfileEl.value : loadPdfProfile();\n        savePdfProfile(pdfProfile);\n        saveExportFormats({\n            markdown: document.getElementById('export-markdown').checked,\n            html: document.getElementById('export-html').checked,\n            pdf: document.getElementById('export-pdf').checked\n        });\n        return {",
)

# ── 09 — printable CSS: accessible without backgrounds, cleaner pagination ───
PRINT_CSS = r'''/* --- Print-only CSS. Applies exclusively inside @media print. ----------- */
function buildPrintCSS(userFs, pdfMode) {
    const rawBase = Number(userFs && userFs.base);
    const safeBase = Number.isFinite(rawBase) && rawBase >= 12 && rawBase <= 22 ? rawBase : 16;
    const reading = pdfMode === 'reading';
    const paper = pdfMode === 'printing';
    const printBase = (safeBase * (reading ? 1 : 0.78)).toFixed(2);
    /* The shared code control remains relative to the approved 0.78rem default. */
    const printCodeCorrection = (reading ? 1 : (0.92 / 0.78)).toFixed(8);
    /* Keep the printable sheet white; use profile accents only inside content boxes. */
    const pageBg = '#ffffff';
    const blockBg = paper ? '#ffffff' : '#E5E9F0';
    const inlineBg = paper ? '#ffffff' : '#E5E9F0';
    const questionBg = paper ? '#ffffff' : '#f1f5f9';
    const tableHeadBg = paper ? '#ffffff' : '#e0e7ff';
    const tableHeadText = paper ? '#0f172a' : '#1e1b4b';
    const tableHeadRule = paper ? '#0f172a' : '#475569';
    const codeBorder = '1px solid #cbd5e1';
    return `
<style id="print-rules">
@page { margin: 0.5in; }
.printed-contents { display: none; }
@media print {
  /* Print is always light; colors are optional accents, never the only cue. */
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

  /* Use platform fonts in PDF output. Firefox/Cairo's ToUnicode mapping can
     corrupt some glyphs in the custom variable fonts; suppress ligatures too. */
  html, body, body * {
    font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif !important;
    font-variant-ligatures: none !important;
    font-feature-settings: "liga" 0, "clig" 0, "dlig" 0 !important;
    -webkit-print-color-adjust: economy;
    print-color-adjust: economy;
  }
  pre, pre *, code, kbd, samp {
    font-family: ui-monospace, SFMono-Regular, Consolas, "Liberation Mono", monospace !important;
    font-variant-ligatures: none !important;
    font-feature-settings: "liga" 0, "clig" 0, "dlig" 0 !important;
  }
  html {
    font-size: ${printBase}px !important;
    background: ${pageBg} !important;
    color: #0f172a !important;
    color-scheme: light !important;
  }
  body {
    background: ${pageBg} !important;
    color: #0f172a !important;
    color-scheme: light !important;
    line-height: 1.38 !important;
  }

  /* Hide interactive-only UI, including both floating TOC controls. */
  .toc-sidebar, .toc-toggle, .toc-toggle--floating, .theme-toggle,
  .mobile-menu-btn, .overlay, .copy-btn, .table-menu-btn,
  .table-dropdown, .separator, .print-tip { display: none !important; }

  /* Compact, Word-style contents: short question labels and nested headings. */
  .printed-contents {
    display: block !important;
    margin: 0 0 0.8rem !important;
    padding: 0 0 0.45rem !important;
    color: #0f172a !important;
    background: transparent !important;
    border: 0 !important;
    border-bottom: 1px solid #cbd5e1 !important;
    border-radius: 0 !important;
    break-after: page;
    page-break-after: always;
  }
  .printed-contents h1 {
    border: 0 !important;
    border-bottom: 1px solid #cbd5e1 !important;
    padding: 0 0 0.3rem !important;
    margin: 0 0 0.45rem !important;
    font-size: 1.25rem !important;
    line-height: 1.2 !important;
    color: #0f172a !important;
  }
  .printed-contents-intro { display: none !important; }
  .printed-contents-list { list-style: none !important; margin: 0 !important; padding: 0 !important; }
  .printed-contents-item {
    display: block;
    margin: 0 !important;
    padding: 0.2rem 0 0.24rem !important;
    background: transparent !important;
    border: 0 !important;
    border-bottom: 1px dotted #cbd5e1 !important;
    border-radius: 0 !important;
    overflow-wrap: anywhere;
    break-inside: avoid;
    page-break-inside: avoid;
  }
  .printed-contents-question {
    display: flex;
    align-items: flex-start;
    gap: 0.35rem;
    color: #0f172a !important;
    font-weight: 600;
    line-height: 1.25;
    text-decoration: none !important;
  }
  .printed-contents-number {
    flex: 0 0 auto;
    min-width: 2rem;
    color: #334155 !important;
    font-size: 0.9em;
    font-weight: 700;
  }
  .printed-contents-summary { flex: 1 1 auto; }
  .printed-contents-sections {
    list-style: none !important;
    margin: 0.12rem 0 0.08rem 2.35rem !important;
    padding: 0 0 0 0.58rem !important;
    border-left: 1px solid #94a3b8;
    font-size: 0.86em;
    line-height: 1.22;
  }
  .printed-contents-sections li { margin: 0.1rem 0 !important; break-inside: avoid; page-break-inside: avoid; }
  .printed-contents-sections a {
    color: #334155 !important;
    text-decoration: underline !important;
    text-underline-offset: 0.1em;
  }

  /* Flatten the screen grid; remove the card border that became page-edge rails. */
  .container { display: block !important; }
  .main-content { padding: 0 !important; max-width: 100% !important; }
  .header {
    padding: 0.3rem 0 0.55rem !important;
    margin: 0 0 0.45rem !important;
    background: transparent !important;
    box-shadow: none !important;
    border: 0 !important;
    border-radius: 0 !important;
    outline: 0 !important;
    text-align: center !important;
  }
  .header h1 {
    background: none !important;
    background-image: none !important;
    background-clip: border-box !important;
    -webkit-background-clip: border-box !important;
    -webkit-text-fill-color: #0f172a !important;
    color: #0f172a !important;
    text-shadow: none !important;
    filter: none !important;
    margin: 0 !important;
  }
  .header .meta { display: none !important; }
  .header .chat-url { display: none !important; }
  .content {
    padding: 0 !important;
    background: transparent !important;
    box-shadow: none !important;
    border: 0 !important;
    border-radius: 0 !important;
    outline: 0 !important;
  }

  /* A heading followed by a table is a print unit. This wrapper lets Firefox
     keep the heading with the first table fragment; oversized tables may split. */
  .table-heading-group {
    display: block !important;
    break-inside: auto !important;
    page-break-inside: auto !important;
  }
  .table-heading-group > :is(h1,h2,h3,h4) { break-after: avoid-page; page-break-after: avoid; }
  .table-heading-group > :is(h1,h2,h3,h4) + :is(table,.table-outer) { break-before: avoid-page; page-break-before: avoid; }
  .table-heading-group > .table-outer { margin: 0 !important; break-inside: auto !important; page-break-inside: auto !important; }

  /* Question labels and the left rule remain clear even when backgrounds are off. */
  .question {
    margin: 0.6rem 0 0.42rem !important;
    break-inside: avoid;
    page-break-inside: avoid;
    break-after: avoid-page;
    page-break-after: avoid;
  }
  .question blockquote {
    background: ${questionBg} !important;
    border-left: 5px solid #4f46e5 !important;
    padding: 0.68rem 1rem !important;
    margin: 0 !important;
    border-radius: 4px !important;
    box-shadow: none !important;
    color: #0f172a !important;
  }
  .question strong {
    color: #3730a3 !important;
    font-size: 1rem !important;
    margin-bottom: 0.14rem !important;
  }
  .question pre.question-text {
    font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif !important;
    font-size: var(--text-scale-question) !important;
    background: transparent !important;
    border: 0 !important;
    border-radius: 0 !important;
    box-shadow: none !important;
    padding: 0 !important;
    margin: 0 !important;
    color: #0f172a !important;
    font-weight: 600 !important;
    line-height: 1.32 !important;
  }

  /* Print type follows the saved Base and role multipliers. */
  .answer { page-break-inside: auto; }
  .answer p { margin-bottom: 1.1rem !important; }
  h1, h2, h3, h4 { break-after: avoid-page; page-break-after: avoid; }

  /* Repeat table headings; keep each row and the first table fragment readable. */
  .table-wrapper {
    overflow: visible !important;
    box-shadow: none !important;
    break-inside: auto !important;
    page-break-inside: auto !important;
  }
  table {
    width: 100% !important;
    table-layout: fixed !important;
    border-left: 0 !important;
    border-right: 0 !important;
    /* Multi-page tables must fragment; avoid-break belongs on rows, not the table. */
    break-inside: auto !important;
    page-break-inside: auto !important;
  }
  table th, table td { overflow-wrap: anywhere; word-break: break-word; }
  thead {
    display: table-header-group !important;
    background: ${tableHeadBg} !important;
    color: ${tableHeadText} !important;
    border-bottom: 1px solid ${tableHeadRule} !important;
    break-after: avoid-page;
    page-break-after: avoid;
    break-inside: avoid-page;
    page-break-inside: avoid;
  }
  thead th {
    background: ${tableHeadBg} !important;
    color: ${tableHeadText} !important;
    border-bottom: 1px solid ${tableHeadRule} !important;
    font-weight: 600 !important;
    -webkit-print-color-adjust: economy;
    print-color-adjust: economy;
  }
  thead th strong { font-weight: inherit !important; }
  tbody { break-before: avoid-page; page-break-before: avoid; }
  tbody tr:first-child { break-before: avoid-page; page-break-before: avoid; }
  tr { page-break-inside: avoid; break-inside: avoid; }
  tbody td {
    color: #0f172a !important;
    -webkit-print-color-adjust: economy;
    print-color-adjust: economy;
  }

  /* Keep code labels and panels together; Chromium otherwise splits short blocks at page edges. */
  .code-heading-group {
    display: block !important;
    break-inside: avoid-page !important;
    page-break-inside: avoid !important;
  }
  .code-heading-group > pre { margin: 0 !important; }

  /* Keep every code panel atomic; the caption wrapper also keeps its short label attached. */
  .answer pre:not(.question-text) { break-inside: avoid-page; page-break-inside: avoid; }

  /* Nord Light stays legible on either Nord5 or white; outlines survive ink-saving. */
  pre {
    background: ${blockBg} !important;
    border: ${codeBorder} !important;
    font-size: calc(var(--text-scale-code) * ${printCodeCorrection}) !important;
    color: #2E3440 !important;
  }
  pre code { font-size: inherit !important; color: inherit !important; }
  :not(pre) > code {
    background: ${inlineBg} !important;
    border: 1px solid #cbd5e1 !important;
    font-size: calc(var(--text-scale-code) * ${printCodeCorrection}) !important;
    color: #2E3440 !important;
  }

  /* Keep useful link text; the Chat URL is intentionally omitted above. */
  a[href]:not([href^="#"]):not(.citations-block a)::after {
    content: " (" attr(href) ")";
    font-size: 0.85em;
    color: #475569;
    overflow-wrap: anywhere;
    word-break: break-word;
  }
  ${paper ? `
  /* Paper profile: white surfaces, outlines, labels, and underlined links. */
  .question blockquote { background: #ffffff !important; }
  thead, thead th { background: #ffffff !important; color: #0f172a !important; }
  thead, thead th { border-bottom: 1px solid #0f172a !important; }
  tbody tr:nth-child(odd), tbody tr:nth-child(even) { background: #ffffff !important; }
  .citations-block { background: #ffffff !important; }
  ` : ''}
}
</style>`;
}
'''

add_region(
    "09-print-css-colors-fonts-contents-and-layout-audit-fixes",
    "/* --- Print-only CSS. Applies exclusively inside @media print. ----------- */\nfunction buildPrintCSS(userFs, pdfMode) {",
    "\n/* --- User font overrides. Emits rules ONLY for fields the user set. ------ */",
    PRINT_CSS,
)

# ── 10 — short Word-style contents labels + heading/table keep-together ─────
PRINTED_CONTENTS_HELPER = r'''function compactContentsQuestion(value) {
    let question = String(value || '').replace(/\s+/g, ' ').trim();
    question = question.replace(/^https?:\/\/\S+\s*/i, '').trim();
    question = question.replace(/^(?:[-*•]+|\d+[.)])\s*/, '').trim();
    if (!question) return 'Question';
    const words = question.split(/\s+/);
    if (words.length > 7) return words.slice(0, 7).join(' ').replace(/[\s,;:!?]+$/, '') + '…';
    if (question.length > 62) {
        let cut = question.lastIndexOf(' ', 62);
        if (cut < 40) cut = 62;
        return question.slice(0, cut).replace(/[\s,;:!?]+$/, '') + '…';
    }
    return question;
}

function generatePrintedContentsHTML(conversation) {
    let html = '<nav class="printed-contents" aria-labelledby="printed-contents-title">' +
        '<h1 id="printed-contents-title">Contents</h1>' +
        '<p class="printed-contents-intro">Jump to a question or section.</p>' +
        '<ol class="printed-contents-list">';
    let questionNumber = 0;
    for (let i = 0; i < conversation.length; i++) {
        const message = conversation[i];
        if (message.type !== 'user') continue;
        questionNumber++;
        const question = String(message.content || '').replace(/\s+/g, ' ').trim();
        const shortLabel = compactContentsQuestion(question);
        html += '<li class="printed-contents-item"><a class="printed-contents-question" href="#Q' + questionNumber + '"' +
            ' aria-label="Q' + questionNumber + ': ' + escapeHtml(question) + '" title="' + escapeHtml(question) + '">' +
            '<span class="printed-contents-number">Q' + questionNumber + '</span>' +
            '<span class="printed-contents-summary">' + escapeHtml(shortLabel) + '</span></a>';
        let assistantIndex = -1;
        for (let k = i + 1; k < conversation.length; k++) {
            if (conversation[k].type === 'assistant') { assistantIndex = k; break; }
        }
        const headings = assistantIndex < 0 ? [] : __abxTocHeadings.filter(h => h.msg === assistantIndex);
        if (headings.length) {
            html += '<ul class="printed-contents-sections">';
            headings.forEach(h => {
                html += '<li><a href="#' + escapeHtml(h.id) + '">' + escapeHtml(h.text) + '</a></li>';
            });
            html += '</ul>';
        }
        html += '</li>';
    }
    return html + '</ol></nav>';
}

function wrapHeadingTablePairs(html) {
    /* Wrap only a heading immediately followed by a rendered table. Do not let
       the expression span paragraphs or later headings: that can group a whole
       answer into one oversized print unit and still strand the table heading. */
    const source = String(html || '');
    const headingRe = /<h([1-4])\b[^>]*>[\s\S]*?<\/h\1>/gi;
    let output = '';
    let cursor = 0;
    let match;
    while ((match = headingRe.exec(source)) !== null) {
        output += source.slice(cursor, match.index);
        const afterHeading = match.index + match[0].length;
        const tail = source.slice(afterHeading);
        const spacing = tail.match(/^\s*/)[0];
        const table = tail.slice(spacing.length).match(/^<table\b[\s\S]*?<\/table>/i);
        if (table) {
            const end = afterHeading + spacing.length + table[0].length;
            output += '<div class="table-heading-group">' + source.slice(match.index, end) + '</div>';
            cursor = end;
            headingRe.lastIndex = end;
        } else {
            output += match[0];
            cursor = afterHeading;
        }
    }
    return output + source.slice(cursor);
}

function wrapCodeBlockPairs(html) {
    /* Keep a short paragraph label with its following code panel in print.
       `display: contents` preserves the screen layout; print turns this into a
       break-avoiding unit so engines do not orphan the label or split a snippet. */
    const source = String(html || '');
    const paragraphRe = /<p\b[^>]*>[\s\S]*?<\/p>/gi;
    let output = '';
    let cursor = 0;
    let match;
    while ((match = paragraphRe.exec(source)) !== null) {
        output += source.slice(cursor, match.index);
        const afterParagraph = match.index + match[0].length;
        const tail = source.slice(afterParagraph);
        const spacing = tail.match(/^\s*/)[0];
        const pre = tail.slice(spacing.length).match(/^<pre\b[^>]*>[\s\S]*?<\/pre>/i);
        const captionText = match[0].replace(/<[^>]*>/g, '').replace(/&nbsp;/gi, ' ').replace(/\s+/g, ' ').trim();
        if (pre && captionText.length <= 80) {
            const end = afterParagraph + spacing.length + pre[0].length;
            output += '<div class="code-heading-group">' + source.slice(match.index, end) + '</div>';
            cursor = end;
            paragraphRe.lastIndex = end;
        } else {
            output += match[0];
            cursor = afterParagraph;
        }
    }
    return output + source.slice(cursor);
}

function generateHTML(title, conversation, usedMode, sourcesInPrint, options) {'''

add_region(
    "10-compact-contents-and-heading-table-groups",
    "function generatePrintedContentsHTML(conversation) {",
    "\n    options = options || {};",
    PRINTED_CONTENTS_HELPER,
)

add(
    "11-group-heading-and-following-table-for-print",
    "    const printedContentsHTML = generatePrintedContentsHTML(conversation);\n    const chatUrlHTML = chatUrl",
    "    const printedContentsHTML = generatePrintedContentsHTML(conversation);\n    contentHTML = wrapHeadingTablePairs(contentHTML);\n    contentHTML = wrapCodeBlockPairs(contentHTML);\n    const chatUrlHTML = chatUrl",
)

# Preserve the existing Brave divider model for the new wrapper's heading children.
DIVIDER_RULES = r'''/* Divider model mirrors Brave's own (ADR 0013). A dedicated table wrapper lets
   print engines keep a heading with the first table fragment. */
.answer > h1, .answer > h2, .answer > h3, .answer > h4,
.answer > .table-heading-group > h1, .answer > .table-heading-group > h2,
.answer > .table-heading-group > h3, .answer > .table-heading-group > h4 {
  border-top: 1px solid var(--border-color);
  margin-top: 2.5rem;
  padding-top: 2.5rem;
}
.answer > :is(h1,h2,h3,h4):first-child,
.answer > :is(h1,h2,h3,h4) + :is(h1,h2,h3,h4),
.answer > .table-heading-group:first-child > :is(h1,h2,h3,h4),
.answer > :is(h1,h2,h3,h4) + .table-heading-group > :is(h1,h2,h3,h4) {
  border-top: none; padding-top: 0; margin-top: 1.2rem;
}
.answer > hr + h1, .answer > hr + h2,
.answer > hr + h3, .answer > hr + h4,
.answer > hr + .table-heading-group > :is(h1,h2,h3,h4) {
  border-top: none !important; padding-top: 0 !important;
}'''

add_region(
    "12-preserve-screen-divider-model-for-table-heading-wrapper",
    "/* Divider model mirrors Brave's own (ADR 0013). Default: every heading",
    "\nh1 { font-size: var(--text-scale-h1);",
    DIVIDER_RULES,
)
add(
    "13-table-heading-wrapper-is-layout-transparent-on-screen",
    ".answer > * + * { margin-top: 1.5rem; }",
    ".answer > * + * { margin-top: 1.5rem; }\n.table-heading-group { display: contents; }\n.code-heading-group { display: contents; }",
)

# ── 14 — clarify optional background printing; do not tell users to force it ─
add(
    "14-print-tip-makes-background-graphics-optional",
    '''  <strong>💡 Print tip:</strong> before saving as PDF (Ctrl+P), tick the
  <em>"Background graphics"</em> checkbox in the browser print dialog so the
  question backgrounds, table headers, and code blocks keep their colours.''',
    '''  <strong>💡 Print tip:</strong> Background graphics is optional; the text, question labels,
  table headings, and code remain readable if the browser omits colored fills.''',
)
add(
    "15-reading-profile-copy-does-not-promise-unconditional-colors",
    'title="Preserve colors and sources for comfortable on-screen reading."',
    'title="Keep sources and light accent fills for comfortable on-screen reading."',
)
add(
    "16-pdf-profile-help-describes-optional-fills",
    'Reading keeps sources and color. Print-friendly omits sources and uses paper-light fills.',
    'Reading keeps sources and uses light accent fills. Print-friendly omits sources and uses paper-light fills.',
)

# ── 17 — Blob-backed sandboxed preview: same-PDF anchors + close fallback ────
PRINT_PREVIEW = r'''/* Make an inert, isolated print document. Loading it as a Blob gives #anchors
   the print document's own URL, so PDF links become internal destinations rather
   than links back to the Brave chat URL. The iframe sandbox and CSP still deny
   scripts, forms, nested frames, objects, and network connections from content. */
function prepareSandboxedPrintHTML(html) {
    const policy = "default-src 'none'; img-src https: data:; font-src https: data:; style-src 'unsafe-inline' https:; script-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'; connect-src 'none'; frame-src 'none'";
    const csp = '<meta http-equiv="Content-Security-Policy" content="' + policy + '">';
    let safeHTML = String(html || '').replace(/<head([^>]*)>/i, '<head$1>' + csp);
    // A raw answer can contain hostile document-level navigation directives.
    safeHTML = safeHTML.replace(/<meta\b[^>]*http-equiv\s*=\s*(["'])?refresh\1[^>]*>/gi, '');
    return safeHTML;
}

function printHTMLInPopup(printWindow, html) {
    return new Promise((resolve, reject) => {
        if (!printWindow || printWindow.closed) { resolve(); return; }
        let frame = null;
        let previewBlobUrl = null;
        let timeoutId = null;
        let settled = false;
        let closeScheduled = false;
        const revokePreviewURL = () => {
            if (!previewBlobUrl) return;
            try { URL.revokeObjectURL(previewBlobUrl); } catch (e) {}
            previewBlobUrl = null;
        };
        const finish = (error) => {
            if (settled) return;
            settled = true;
            if (timeoutId !== null) clearTimeout(timeoutId);
            if (frame) frame.removeEventListener('load', onFrameLoad);
            if (error) reject(error); else resolve();
        };
        const closePreview = () => {
            if (closeScheduled) return;
            closeScheduled = true;
            try { if (printWindow && !printWindow.closed) printWindow.close(); } catch (e) {}
            setTimeout(revokePreviewURL, 0);
            finish();
        };
        const onPopupPageHide = () => {
            revokePreviewURL();
            finish();
        };
        const onAfterPrint = () => closePreview();
        const onFrameLoad = () => {
            if (settled || !frame || !previewBlobUrl) return;
            try {
                const previewWindow = frame.contentWindow;
                const doc = frame.contentDocument;
                if (!previewWindow || previewWindow.location.href !== previewBlobUrl) return;
                if (!doc || !doc.body || !doc.querySelector('.container')) {
                    finish(new Error('The PDF preview could not load its isolated print document.'));
                    return;
                }
                frame.style.visibility = 'visible';
                const status = printWindow.document.getElementById('abx-print-status');
                const closeButton = printWindow.document.getElementById('abx-print-close');
                if (status) status.style.display = 'none';
                if (closeButton) closeButton.addEventListener('click', closePreview);
                previewWindow.addEventListener('afterprint', onAfterPrint, { once: true });
                const fontsReady = doc.fonts && doc.fonts.ready ? doc.fonts.ready : Promise.resolve();
                if (doc.title) printWindow.document.title = doc.title;
                const fontTimeout = new Promise(resolveFonts => setTimeout(resolveFonts, 1800));
                Promise.race([Promise.resolve(fontsReady).catch(() => {}), fontTimeout]).then(() => {
                    if (settled || printWindow.closed) return;
                    try {
                        printWindow.focus();
                        previewWindow.focus();
                        if (typeof previewWindow.print !== 'function') {
                            throw new Error('The PDF preview is ready but printing is unavailable.');
                        }
                        previewWindow.print();
                        /* Some engines return before the preview UI closes. Keep a manual
                           fallback; afterprint closes the script-opened tab when available. */
                        if (!printWindow.closed && closeButton) closeButton.style.display = 'block';
                        finish();
                    } catch (err) {
                        finish(err);
                    }
                });
            } catch (err) {
                finish(err);
            }
        };
        try {
            const outer = printWindow.document;
            outer.open();
            outer.write('<!doctype html><html><head><meta charset="utf-8"><title>Preparing PDF preview…</title>' +
                '<style>html,body{margin:0;width:100%;height:100%;overflow:hidden;background:#fff;font:15px/1.5 system-ui,sans-serif;color:#334155}#abx-print-status{position:fixed;inset:0;display:grid;place-items:center}#abx-print-frame{position:fixed;inset:0;width:100%;height:100%;border:0;background:#fff;visibility:hidden}#abx-print-close{display:none;position:fixed;right:14px;top:14px;z-index:5;padding:9px 14px;border:1px solid #cbd5e1;border-radius:7px;background:#fff;color:#0f172a;font:600 14px/1.2 system-ui,sans-serif;cursor:pointer;box-shadow:0 2px 8px rgba(15,23,42,.16)}#abx-print-close:focus-visible{outline:3px solid #4f46e5;outline-offset:2px}@media print{#abx-print-status,#abx-print-close{display:none!important}}</style>' +
                '</head><body><div id="abx-print-status" role="status">Preparing PDF preview…</div>' +
                '<button type="button" id="abx-print-close" aria-label="Close PDF preview">Close preview</button>' +
                '<iframe id="abx-print-frame" title="PDF print preview" sandbox="allow-same-origin allow-modals"></iframe></body></html>');
            outer.close();
            frame = outer.getElementById('abx-print-frame');
            if (!frame) { finish(new Error('Could not create the PDF preview frame.')); return; }
            printWindow.addEventListener('pagehide', onPopupPageHide, { once: true });
            const printableHTML = prepareSandboxedPrintHTML(html);
            previewBlobUrl = URL.createObjectURL(new Blob([printableHTML], { type: 'text/html' }));
            frame.addEventListener('load', onFrameLoad);
            timeoutId = setTimeout(() => finish(new Error('The PDF preview did not finish loading.')), 20000);
            frame.src = previewBlobUrl;
        } catch (err) {
            finish(err);
        }
    });
}
'''
add_region(
    "17-blob-backed-sandboxed-preview-and-afterprint-close-fallback",
    "/* Prepare inert print HTML. The parent document's CSP is inherited by srcdoc",
    "\n/* =========================================================================\n * EXPORT FLOW",
    PRINT_PREVIEW,
)

# ── 18 — release description -------------------------------------------------
add(
    "18-description-names-persistent-pdf-selection-and-print-profiles",
    "// @description  Export Ask Brave conversations to Markdown, HTML, and reading/printing PDFs with accessible themes and saved type controls",
    "// @description  Export Ask Brave conversations to Markdown, HTML, and selectable reading/printing PDFs with saved themes, formats, and type controls",
)

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(plan, f, ensure_ascii=False, indent=2)
    f.write("\n")
print(f"\nWrote {OUT} with {len(plan)} unique patch entries")
