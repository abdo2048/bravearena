#!/usr/bin/env python3
"""Generate the v1.5.7 JSON patch from the canonical v1.5.6 release.

Every marker is extracted from and asserted unique against the actual input.
Usage: python3 patcher/gen-patch-v1.5.7.py "releases/Ask Brave Chat Exporter-1.5.6.user.js"
"""
import json
import os
import sys

SRC = sys.argv[1] if len(sys.argv) > 1 else "releases/Ask Brave Chat Exporter-1.5.6.user.js"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "patch-v1.5.7.data.json")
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


# ── 01 — pinned highlighter dependency; export generation stays self-contained ──
add(
    "01-require-highlightjs",
    "// @require      https://cdn.jsdelivr.net/npm/marked/marked.min.js\n",
    "// @require      https://cdn.jsdelivr.net/npm/marked/marked.min.js\n"
    "// @require      https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.11.1/highlight.min.js\n",
)

# ── 02 — Code multiplier in the persisted font settings ───────────────────────
add(
    "02-default-code-scale",
    "const DEFAULT_FONT_SETTINGS = {\n"
    "    base: 16,\n"
    "    questionScale: 1.0,\n"
    "    answerScale: 1.0,\n"
    "    headingScale: 1.0\n"
    "};",
    "const DEFAULT_FONT_SETTINGS = {\n"
    "    base: 16,\n"
    "    questionScale: 1.0,\n"
    "    answerScale: 1.0,\n"
    "    headingScale: 1.0,\n"
    "    codeScale: 1.0\n"
    "};",
)

add(
    "03-display-code-scale",
    "        answerScale:   s.answerScale   != null ? s.answerScale   : DEFAULT_FONT_SETTINGS.answerScale,\n"
    "        headingScale:  s.headingScale  != null ? s.headingScale  : DEFAULT_FONT_SETTINGS.headingScale\n",
    "        answerScale:   s.answerScale   != null ? s.answerScale   : DEFAULT_FONT_SETTINGS.answerScale,\n"
    "        headingScale:  s.headingScale  != null ? s.headingScale  : DEFAULT_FONT_SETTINGS.headingScale,\n"
    "        codeScale:     s.codeScale     != null ? s.codeScale     : DEFAULT_FONT_SETTINGS.codeScale\n",
)

# ── 04 — add Code slider and wire it into persistence/reset ────────────────────
add(
    "04-code-slider-row",
    "            <div class=\"font-row\">\n"
    "                <label for=\"font-heading\">Headings</label>\n"
    "                <input type=\"range\" id=\"font-heading\" min=\"0.7\" max=\"1.5\" step=\"0.05\" value=\"${fs.headingScale}\">\n"
    "                <span id=\"font-heading-val\">${fs.headingScale.toFixed(2)}×</span>\n"
    "            </div>\n",
    "            <div class=\"font-row\">\n"
    "                <label for=\"font-heading\">Headings</label>\n"
    "                <input type=\"range\" id=\"font-heading\" min=\"0.7\" max=\"1.5\" step=\"0.05\" value=\"${fs.headingScale}\">\n"
    "                <span id=\"font-heading-val\">${fs.headingScale.toFixed(2)}×</span>\n"
    "            </div>\n"
    "            <div class=\"font-row\">\n"
    "                <label for=\"font-code\">Code</label>\n"
    "                <input type=\"range\" id=\"font-code\" min=\"0.7\" max=\"1.5\" step=\"0.05\" value=\"${fs.codeScale}\">\n"
    "                <span id=\"font-code-val\">${fs.codeScale.toFixed(2)}×</span>\n"
    "            </div>\n",
)

add(
    "05-bind-code-slider",
    "    bindRange('font-heading', 'headingScale', true);\n",
    "    bindRange('font-heading', 'headingScale', true);\n"
    "    bindRange('font-code', 'codeScale', true);\n",
)

add(
    "06-reset-code-slider",
    "        ['font-base','font-question','font-answer','font-heading'].forEach((id, i) => {\n"
    "            const key = ['base','questionScale','answerScale','headingScale'][i];",
    "        ['font-base','font-question','font-answer','font-heading','font-code'].forEach((id, i) => {\n"
    "            const key = ['base','questionScale','answerScale','headingScale','codeScale'][i];",
)

# ── 07 — print profile and user overrides (one cohesive replacement) ─────────
PRINT_AND_FONTS = r'''/* --- Print-only CSS. Applies exclusively inside @media print. ----------- */
function buildPrintCSS(userFs) {
    const rawBase = Number(userFs && userFs.base);
    const safeBase = Number.isFinite(rawBase) && rawBase >= 12 && rawBase <= 22 ? rawBase : 16;
    const printBase = (safeBase * 0.78).toFixed(2);
    /* Root rem sizes are reduced by 0.78 for print. The visually reviewed
       0.92 code coefficient still follows master + Code. */
    const printCodeCorrection = (0.92 / 0.78).toFixed(8);
    return `
<style id="print-rules">
@page { margin: 0.5in; }
@media print {
  /* Force the complete light profile even if OS or saved theme is dark. */
  :root, :root[data-theme="light"], :root[data-theme="dark"], :root:not([data-theme="light"]) {
    color-scheme: light;
    --bg-body: #f8fafc; --bg-surface: #ffffff; --bg-sidebar: #ffffff;
    --bg-blockquote-q: #f1f5f9; --bg-blockquote-note: #f8fafc; --border-note: #cbd5e1;
    --bg-code-block: #E5E9F0; --bg-code-inline: #E5E9F0;
    --text-code-block: #2E3440; --text-code-inline: #2E3440;
    --text-primary: #0f172a; --text-secondary: #475569;
    --primary: #4f46e5; --primary-hover: #4338ca; --accent: #0ea5e9;
    --text-table-head: #ffffff; --bg-primary-soft: rgba(79,70,229,0.08);
    --border-color: #e2e8f0;
    --code-comment: #586275; --code-keyword: #3B5E85; --code-attribute: #466582;
    --code-function: #0C6E7B; --code-type: #1C7473; --code-string: #51693C;
    --code-number: #7E5A79; --code-name: #9D4E58; --code-operator: #8D563F;
    --code-constant: #7A6012; --code-addition: #51693C; --code-deletion: #9D4E58;
  }

  html {
    font-size: ${printBase}px !important;
    background: #ffffff !important;
    color: #0f172a !important;
    color-scheme: light !important;
  }
  body {
    background: #ffffff !important;
    color: #0f172a !important;
    color-scheme: light !important;
    line-height: 1.38 !important;
  }

  /* Hide interactive-only UI, including both floating TOC controls. */
  .toc-sidebar, .toc-toggle, .toc-toggle--floating, .theme-toggle,
  .mobile-menu-btn, .overlay, .copy-btn, .table-menu-btn,
  .table-dropdown, .separator, .print-tip { display: none !important; }

  /* Flatten the grid layout */
  .container { display: block !important; }
  .main-content { padding: 0 !important; max-width: 100% !important; }
  .header {
    padding: 1.5rem 0 !important;
    margin-bottom: 1rem !important;
    background: #ffffff !important;
    box-shadow: none !important;
    border: none !important;
  }
  .content {
    padding: 0 !important;
    background: #ffffff !important;
    box-shadow: none !important;
    border: none !important;
  }

  /* Question — direct literal colors so nothing can leak through */
  .question { page-break-inside: avoid; }
  .question blockquote {
    background: #f1f5f9 !important;
    border-left: 6px solid #4f46e5 !important;
    box-shadow: none !important;
    color: #0f172a !important;
  }
  .question strong { color: #4f46e5 !important; }
  .question pre.question-text {
    background: transparent !important;
    color: #0f172a !important;
  }

  /* Print type follows the master + role multipliers at 0.78. */
  .answer { page-break-inside: auto; }
  .answer p { margin-bottom: 1.5rem !important; }
  h1, h2, h3, h4 { break-after: avoid; page-break-after: avoid; }

  /* Tables flow naturally. Repeat headers and keep rows intact where possible. */
  .table-wrapper {
    overflow: visible !important;
    box-shadow: none !important;
  }
  table {
    width: 100% !important;
    table-layout: fixed !important;
  }
  table th, table td {
    overflow-wrap: anywhere;
    word-break: break-word;
  }
  thead { display: table-header-group; }
  tr { page-break-inside: avoid; break-inside: avoid; }
  thead th, tbody td {
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }

  /* Code uses the light palette; the visually reviewed 0.92 coefficient. */
  pre {
    font-size: calc(var(--text-scale-code) * ${printCodeCorrection}) !important;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }
  pre code { font-size: inherit !important; }
  :not(pre) > code {
    font-size: calc(var(--text-scale-code) * ${printCodeCorrection}) !important;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }

  /* Links: show target URL after the text, except inside sources lists. */
  a[href]:not([href^="#"]):not(.citations-block a)::after {
    content: " (" attr(href) ")";
    font-size: 0.85em;
    color: #555;
    overflow-wrap: anywhere;
    word-break: break-word;
  }
}
</style>`;
}

/* --- User font overrides. Emits rules ONLY for fields the user set. ------ */
function buildFontOverridesCSS(userFs) {
    const baseSet = userFs.base != null;
    const qSet = userFs.questionScale != null;
    const aSet = userFs.answerScale != null;
    const hSet = userFs.headingScale != null;
    const codeSet = userFs.codeScale != null;
    if (!baseSet && !qSet && !aSet && !hSet && !codeSet) return '';

    const rules = [];
    if (baseSet) {
        const base = Number(userFs.base);
        if (Number.isFinite(base) && base >= 12 && base <= 22) {
            rules.push('html { font-size: ' + base + 'px !important; }');
        }
    }
    if (aSet) {
        const answerScale = Number(userFs.answerScale);
        if (Number.isFinite(answerScale) && answerScale >= 0.7 && answerScale <= 1.5) {
            rules.push(':root { --text-scale-base: ' + answerScale.toFixed(3) + 'rem !important; }');
        }
    }
    if (hSet) {
        const headingScale = Number(userFs.headingScale);
        if (Number.isFinite(headingScale) && headingScale >= 0.7 && headingScale <= 1.5) {
            rules.push(':root {\n' +
                '  --text-scale-h1: ' + (1.5 * headingScale).toFixed(3) + 'rem !important;\n' +
                '  --text-scale-h2: ' + (1.375 * headingScale).toFixed(3) + 'rem !important;\n' +
                '  --text-scale-h3: ' + (1.25 * headingScale).toFixed(3) + 'rem !important;\n' +
                '  --text-scale-h4: ' + (1.125 * headingScale).toFixed(3) + 'rem !important;\n' +
                '}');
        }
    }
    if (qSet) {
        const questionScale = Number(userFs.questionScale);
        if (Number.isFinite(questionScale) && questionScale >= 0.7 && questionScale <= 1.5) {
            rules.push(':root { --text-scale-question: ' + questionScale.toFixed(3) + 'rem !important; }');
        }
    }
    if (codeSet) {
        const codeScale = Number(userFs.codeScale);
        if (Number.isFinite(codeScale) && codeScale >= 0.7 && codeScale <= 1.5) {
            rules.push(':root { --text-scale-code: ' + (0.75 * codeScale).toFixed(3) + 'rem !important; }');
        }
    }

    return rules.length
        ? '<style id="user-font-overrides">\n' + rules.join('\n') + '\n</style>'
        : '';
}

'''
add_region(
    "07-print-and-font-css",
    "/* --- Print-only CSS. Applies exclusively inside @media print. ----------- */",
    "function renderCitationsHTML(citations) {",
    PRINT_AND_FONTS,
)

# ── 08 — pass current persisted settings to the print-profile builder ─────────
add(
    "08-print-profile-settings",
    "    const printCSS = buildPrintCSS();\n",
    "    const printCSS = buildPrintCSS(loadFontSettings());\n",
)

# ── 09 — Highlight.js code renderer with safe language labels and fallback ────
RENDERER = r'''    const renderer = {
        heading({ tokens, depth }) {
            const text = this.parser.parseInline(tokens);
            /* Slug the PLAIN TEXT, with the same function the TOC uses.
               Slugging the rendered HTML is what produced ids like
               "the-code-code-code-heading". Only h2 ids are recorded for
               the TOC, because that is the only level it links. */
            const plain = abxHtmlToText(text);
            const slug = (depth === 2) ? abxUniqueSlug(plain) : abxSlug(plain);
            if (depth === 2) __abxTocHeadings.push({ msg: __abxCurMsgIdx, text: plain, id: slug });
            return '<h' + depth + ' id="' + slug + '">' + text + '</h' + depth + '>';
        },
        code({ text, lang }) {
            const raw = String(text == null ? '' : text);
            const label = String(lang || '').trim().split(/\s+/)[0].toLowerCase();
            const aliases = {
                js: 'javascript', jsx: 'javascript', ts: 'typescript', tsx: 'typescript',
                py: 'python', sh: 'bash', shell: 'bash', yml: 'yaml', html: 'xml',
                svg: 'xml', md: 'markdown'
            };
            const language = aliases[label] || label;
            const safeClass = /^[a-z0-9_+-]+$/.test(label) ? ' language-' + label : '';
            let html = escapeHtml(raw);
            try {
                if (language && typeof hljs !== 'undefined' && hljs.getLanguage(language)) {
                    html = hljs.highlight(raw, { language: language, ignoreIllegals: true }).value;
                }
            } catch (e) {
                /* Keep malformed or unsupported code readable as escaped text. */
                html = escapeHtml(raw);
            }
            return '<pre><code class="hljs' + safeClass + '">' + html + '</code></pre>\n';
        }
    };'''
add_region(
    "09-marked-code-renderer",
    "    const renderer = {",
    "    marked.use({ renderer });",
    RENDERER + "\n",
)

# ── 10 — light/dark palette, typography tokens, and syntax token variables ────
PALETTE = r''':root {
  color-scheme: light;
  --bg-body: #f8fafc; --bg-surface: #ffffff; --bg-sidebar: #ffffff;
  --bg-blockquote-q: #f1f5f9; --bg-blockquote-note: #f8fafc; --border-note: #cbd5e1;
  --bg-code-block: #E5E9F0; --bg-code-inline: #E5E9F0;
  --text-code-block: #2E3440; --text-code-inline: #2E3440;
  --text-primary: #0f172a; --text-secondary: #475569;
  --primary: #4f46e5; --primary-hover: #4338ca; --accent: #0ea5e9;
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
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    color-scheme: dark;
    --bg-body: #0f172a; --bg-surface: #1e293b; --bg-sidebar: #1e293b;
    --bg-code-inline: #2E3440; --text-code-inline: #D8DEE9;
    --bg-code-block: #2E3440; --text-code-block: #D8DEE9;
    --bg-blockquote-q: #334155; --bg-blockquote-note: #334155; --border-note: #475569;
    --text-primary: #f1f5f9; --text-secondary: #cbd5e1;
    --primary: #818cf8; --primary-hover: #6366f1;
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
  --primary: #818cf8; --primary-hover: #6366f1;
  --text-table-head: #0F172A; --bg-primary-soft: rgba(129,140,248,0.12);
  --border-color: #334155;
  --code-comment: #9AA6B2; --code-keyword: #8EA6C5; --code-attribute: #81A1C1;
  --code-function: #88C0D0; --code-type: #8FBCBB; --code-string: #A3BE8C;
  --code-number: #BC9AB5; --code-name: #D3939A; --code-operator: #D59580;
  --code-constant: #EBCB8B; --code-addition: #A3BE8C; --code-deletion: #D3939A;
}'''
add_region(
    "10-theme-and-type-tokens",
    ":root {\n  --bg-body:",
    "*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }",
    PALETTE + "\n",
)

# ── 11 — approved heading ladder, including the previously implicit h4 ───────
add(
    "11-heading-defaults",
    "h2 { font-size: var(--text-scale-h2); font-weight: 600; letter-spacing: -0.5px; margin: 2rem 0 1rem; }\n"
    "hr { border: 0; height: 1px; background: var(--border-color); margin: 2.5rem 0; }\n"
    "h3 { font-size: var(--text-scale-h3); font-weight: 600; margin: 1.5rem 0 0.75rem; }",
    "h1 { font-size: var(--text-scale-h1); font-weight: 700; }\n"
    "h2 { font-size: var(--text-scale-h2); font-weight: 600; letter-spacing: -0.5px; margin: 2rem 0 1rem; }\n"
    "hr { border: 0; height: 1px; background: var(--border-color); margin: 2.5rem 0; }\n"
    "h3 { font-size: var(--text-scale-h3); font-weight: 600; margin: 1.5rem 0 0.75rem; }\n"
    "h4 { font-size: var(--text-scale-h4); font-weight: 600; margin: 1.25rem 0 0.75rem; }",
)

# ── 12 — screen code uses one 12px token and a shared surface ─────────────────
add(
    "12-code-css-and-token-map",
    ".code-wrapper { position: relative; margin: 2rem 0; }\n"
    "pre {\n"
    "  background: var(--bg-code-block); color: var(--text-code-block);\n"
    "  padding: 1.5rem; border-radius: var(--radius-md);\n"
    "  font-family: var(--font-mono); font-size: 0.9rem;\n"
    "  white-space: pre-wrap;\n"
    "  overflow-wrap: anywhere;\n"
    "  word-break: break-word;\n"
    "  overflow-x: hidden;\n"
    "}\n"
    "pre code { background: none; padding: 0; font-family: inherit; }\n"
    ":not(pre) > code {\n"
    "  background-color: var(--bg-code-inline); color: var(--text-code-inline);\n"
    "  padding: 0.15em 0.3em; border-radius: 4px;\n"
    "  font-family: var(--font-mono); font-size: 0.85em; border: 1px solid transparent;\n"
    "}",
    r'''.code-wrapper { position: relative; margin: 2rem 0; }
pre {
  background: var(--bg-code-block); color: var(--text-code-block);
  padding: 1.5rem; border-radius: var(--radius-md);
  font-family: var(--font-mono); font-size: var(--text-scale-code);
  white-space: pre-wrap;
  overflow-wrap: anywhere;
  word-break: break-word;
  overflow-x: hidden;
}
pre code { background: none; padding: 0; font-family: inherit; }
pre code.hljs {
  display: block; background: transparent; color: var(--text-code-block);
  font: inherit; white-space: inherit; overflow-wrap: inherit; word-break: inherit;
}
:not(pre) > code {
  background-color: var(--bg-code-inline); color: var(--text-code-inline);
  padding: 0.15em 0.3em; border-radius: 4px;
  font-family: var(--font-mono); font-size: var(--text-scale-code); border: 1px solid transparent;
}
/* Hand-mapped Nord semantic colors; adjusted to >=4.5:1 at 12px on both surfaces. */
.hljs-comment, .hljs-quote, .hljs-doctag { color: var(--code-comment); font-style: italic; }
.hljs-keyword, .hljs-selector-tag, .hljs-literal { color: var(--code-keyword); }
.hljs-attr, .hljs-attribute, .hljs-variable, .hljs-template-variable,
.hljs-params, .hljs-selector-class, .hljs-selector-id, .hljs-selector-attr,
.hljs-selector-pseudo { color: var(--code-attribute); }
.hljs-title, .hljs-title.function_, .hljs-title.class_, .hljs-title.class_.inherited__,
.hljs-section { color: var(--code-function); }
.hljs-built_in, .hljs-type { color: var(--code-type); }
.hljs-string, .hljs-regexp, .hljs-link { color: var(--code-string); }
.hljs-number, .hljs-symbol, .hljs-bullet { color: var(--code-number); }
.hljs-name, .hljs-tag { color: var(--code-name); }
.hljs-meta, .hljs-operator, .hljs-punctuation { color: var(--code-operator); }
.hljs-constant { color: var(--code-constant); }
.hljs-addition { color: var(--code-addition); }
.hljs-deletion { color: var(--code-deletion); }
.hljs-subst { color: inherit; }
.hljs-emphasis { font-style: italic; }
.hljs-strong { font-weight: 700; }''',
)

# ── 13 — preserve existing table fill; use a light foreground in dark mode ───
add(
    "13-dark-table-header-contrast",
    "thead { background: var(--primary); color: white; }",
    "thead { background: var(--primary); color: var(--text-table-head); }",
)

# ── 14 — theme-tokenize the print-tip wash without recoloring the page ────────
add(
    "14-theme-aware-print-tip",
    "  background: rgba(79,70,229,0.08);",
    "  background: var(--bg-primary-soft);",
)

# ── 15 — approved floating theme control and print hide-list hook ─────────────
add(
    "15-floating-theme-toggle-css",
    "</style>\n${fontOverrides}\n${printCSS}",
    r'''.theme-toggle {
  position: fixed; top: 16px; right: 16px; z-index: 1200;
  width: 38px; height: 38px; display: flex; align-items: center; justify-content: center;
  border: 1px solid var(--border-color); border-radius: 10px;
  background: var(--bg-surface); color: var(--text-primary);
  box-shadow: var(--shadow-md); cursor: pointer; font-size: 18px; line-height: 1;
}
.theme-toggle:hover { border-color: var(--primary); color: var(--primary); }
@media (max-width: 1024px) {
  .theme-toggle { top: 12px; right: 12px; }
}
</style>
${fontOverrides}
${printCSS}''',
)

add(
    "16-floating-theme-toggle-html",
    "<button class=\"toc-toggle--floating\" aria-label=\"Expand sidebar\" title=\"Expand sidebar\" aria-expanded=\"false\">&#8250;</button>\n",
    "<button class=\"toc-toggle--floating\" aria-label=\"Expand sidebar\" title=\"Expand sidebar\" aria-expanded=\"false\">&#8250;</button>\n"
    "<button class=\"theme-toggle\" type=\"button\" aria-label=\"Color theme: Auto\" title=\"Theme: Auto (click to cycle)\">◐</button>\n",
)

add(
    "17-floating-theme-toggle-script",
    "  var sidebar = document.querySelector('.toc-sidebar');\n"
    "  function toggle() {",
    r'''  var sidebar = document.querySelector('.toc-sidebar');
  var themeButton = document.querySelector('.theme-toggle');
  var themeMode = 'auto';
  var themeKey = 'abx_export_theme_v1';
  var themeModes = ['auto', 'light', 'dark'];
  try {
    var savedTheme = localStorage.getItem(themeKey);
    if (savedTheme === 'light' || savedTheme === 'dark') themeMode = savedTheme;
  } catch (e) {}
  function applyThemeMode() {
    if (themeMode === 'auto') document.documentElement.removeAttribute('data-theme');
    else document.documentElement.setAttribute('data-theme', themeMode);
    themeButton.textContent = themeMode === 'light' ? '☀' : themeMode === 'dark' ? '☾' : '◐';
    var labels = { auto: 'Auto (follows system preference)', light: 'Light', dark: 'Dark' };
    themeButton.setAttribute('aria-label', 'Color theme: ' + labels[themeMode]);
    themeButton.title = 'Theme: ' + labels[themeMode] + ' — click to change';
  }
  themeButton.addEventListener('click', function () {
    themeMode = themeModes[(themeModes.indexOf(themeMode) + 1) % themeModes.length];
    try {
      if (themeMode === 'auto') localStorage.removeItem(themeKey);
      else localStorage.setItem(themeKey, themeMode);
    } catch (e) {}
    applyThemeMode();
  });
  applyThemeMode();
  function toggle() {''',
)

# ── 18 — modernize the userscript description to name the new capability ──────
add(
    "18-description",
    "// @description  Export Ask Brave conversations to Markdown / styled HTML / PDF (API + clipboard-write capture; font-size settings; print-optimised)",
    "// @description  Export Ask Brave conversations to Markdown / syntax-highlighted HTML / PDF (API + clipboard capture; saved themes and type controls)",
)

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(plan, f, ensure_ascii=False, indent=2)
    f.write("\n")
print(f"\nWrote {OUT} ({len(plan)} entries)")
