#!/usr/bin/env python3
"""Generate guarded local v1.5.11 question-text, PDF, and Reading-layout patches.

The published v1.5.10 script is the immutable input. This generator creates a JSON
manifest only; the Node runner applies it to dev/ or release-staging/ outputs.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SOURCE = ROOT / "release-staging" / "Ask Brave Chat Exporter-1.5.10.js"
OUTPUT = HERE / "question-text-v1.5.11.data.json"
EXPECTED_SHA256 = "fe2c29a38d27e7b2ad1bb3117f5aba6b29230b871c1fbd4e67c28df546ab3b7b"

raw = SOURCE.read_bytes()
source_hash = hashlib.sha256(raw).hexdigest()
if source_hash != EXPECTED_SHA256:
    raise SystemExit(
        "Refusing to patch an unexpected v1.5.10 base.\n"
        f"Expected SHA-256: {EXPECTED_SHA256}\n"
        f"Received SHA-256: {source_hash}\n"
        "Review the published source and update the guard deliberately if needed."
    )
source = raw.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
if "// @version      1.5.10" not in source:
    raise SystemExit("Expected the published v1.5.10 script")

patches: list[dict[str, str]] = []


def add(label: str, find: str, replace: str) -> None:
    count = source.count(find)
    if count != 1:
        raise SystemExit(f"{label}: marker count={count}; expected exactly one")
    patches.append({"label": label, "find": find, "replace": replace})


add("bump-userscript-version-to-1-5-11", "// @version      1.5.10", "// @version      1.5.11")
add(
    "bump-local-diagnostics-version-to-1-5-11",
    "    SCRIPT_VERSION: '1.5.10',",
    "    SCRIPT_VERSION: '1.5.11',",
)
add(
    "normalize-first-question-only-for-conversation-selection",
    "    const first = extractDomQuestions()[0] || '';",
    "    const first = abxNormQuestion(extractDomQuestions()[0] || '');",
)
add(
    "normalize-live-first-question-key",
    "    var first = n ? abxNormQuestion(bubbles[0].textContent) : '';",
    "    var first = n ? abxNormQuestion(abxReadQuestionText(bubbles[0])) : '';",
)
add(
    "normalize-live-last-question-key",
    "    var last = n ? abxNormQuestion(bubbles[n - 1].textContent) : '';",
    "    var last = n ? abxNormQuestion(abxReadQuestionText(bubbles[n - 1])) : '';",
)
add(
    "preserve-raw-question-content-and-remove-controls-structurally",
    '''function extractDomQuestions() {
    return Array.from(document.querySelectorAll('.message.user .user-bubble'))
        // abxNormQuestion strips Brave's "Show more" affordance. It is a UI
        // control, not part of the question. Truncation itself is only
        // visual (.user-bubble-text is line-clamped), so textContent already
        // holds the full question.
        .map(function (e) { return abxNormQuestion(e.textContent); })
        .filter(function (t) { return t; });
}''',
    '''function abxReadQuestionText(bubble) {
    if (!bubble) return '';
    // Work on a clone: never expand, collapse, or edit Brave's live interface.
    const clone = bubble.cloneNode(true);
    clone.querySelectorAll('button, [role="button"], [role="toolbar"]').forEach(el => el.remove());
    const content = clone.querySelector('.user-bubble-text') || clone;
    const blocks = new Set(['DIV', 'P', 'PRE', 'BLOCKQUOTE', 'LI']);
    let out = '';
    function visit(node) {
        if (node.nodeType === 3) { out += node.nodeValue || ''; return; }
        if (node.nodeType !== 1) return;
        if (node.tagName === 'BR') { out += '\\n'; return; }
        const block = blocks.has(node.tagName);
        if (block && out && !out.endsWith('\\n')) out += '\\n';
        Array.from(node.childNodes).forEach(visit);
        if (block && node !== content && out && !out.endsWith('\\n')) out += '\\n';
    }
    visit(content);
    return out.replace(/\\r\\n?/g, '\\n');
}

function extractDomQuestions() {
    return Array.from(document.querySelectorAll('.message.user .user-bubble'))
        .map(abxReadQuestionText)
        .filter(text => text.trim().length > 0);
}''',
)
add(
    "make-question-normalizer-matching-only",
    '''/* The ONE question normaliser. extractDomQuestions() used to strip Brave's
   "Show more" affordance while abxRelevantConversations() did not, so the two
   disagreed and the exact-equality match against the API question failed —
   silently discarding captured answers. */
function abxNormQuestion(v) {
    return String(v == null ? '' : v)
        .replace(/\\s+Show more\\s*$/i, '')
        .replace(/\\s+/g, ' ')
        .trim();
}''',
    '''/* Matching key only. Keep this lossy normalizer at identity/comparison
   boundaries; exported question content comes from abxReadQuestionText(). */
function abxNormQuestion(v) {
    return String(v == null ? '' : v).replace(/\\s+/g, ' ').trim();
}''',
)
add(
    "clear-pdf-preview-load-timeout-after-validated-load",
    '''                if (!doc || !doc.body || !doc.querySelector('.container')) {
                    finish(new Error('The PDF preview could not load its isolated print document.'));
                    return;
                }
                frame.style.visibility = 'visible';''',
    '''                if (!doc || !doc.body || !doc.querySelector('.container')) {
                    finish(new Error('The PDF preview could not load its isolated print document.'));
                    return;
                }
                if (timeoutId !== null) {
                    clearTimeout(timeoutId);
                    timeoutId = null;
                }
                frame.style.visibility = 'visible';''',
)
add(
    "mark-short-table-heading-groups-for-reading-pagination",
    '''        if (table) {
            const end = afterHeading + spacing.length + table[0].length;
            output += '<div class="table-heading-group">' + source.slice(match.index, end) + '</div>';''',
    '''        if (table) {
            const tbodyGroups = table[0].match(/<tbody[^>]*>[\\s\\S]*?<\\/tbody>/gi) || [];
            const bodyRowCount = tbodyGroups.reduce((total, tbody) =>
                total + (tbody.match(/<tr\\b/gi) || []).length, 0);
            const shortTableClass = bodyRowCount > 0 && bodyRowCount <= 8
                ? ' table-heading-group--short-table'
                : '';
            const end = afterHeading + spacing.length + table[0].length;
            output += '<div class="table-heading-group' + shortTableClass + '">' + source.slice(match.index, end) + '</div>';''',
)
add(
    "define-reading-only-short-table-pagination-rule",
    "    const codeBorder = '1px solid #cbd5e1';",
    '''    const codeBorder = '1px solid #cbd5e1';
    const shortTableGroupRule = reading ? `
  /* Reading-only: keep a compact heading+table together when it can fit;
     oversized groups and long tables remain fragmentable. */
  .table-heading-group--short-table {
    break-inside: avoid-page !important;
    page-break-inside: avoid !important;
  }` : '';''',
)
add(
    "insert-reading-only-short-table-pagination-rule",
    "  .table-heading-group > .table-outer { margin: 0 !important; break-inside: auto !important; page-break-inside: auto !important; }",
    '''  .table-heading-group > .table-outer { margin: 0 !important; break-inside: auto !important; page-break-inside: auto !important; }
  ${shortTableGroupRule}''',
)
add(
    "inset-reading-contents-to-match-reader-gutter",
    "  html, body { background: #f8fafc !important; }",
    '''  html, body { background: #f8fafc !important; }
  /* The print-only Contents nav is outside .main-content; restore the Reading outer gutter. */
  .printed-contents {
    padding: 1.25rem 1.4rem 0.45rem !important;
  }''',
)

manifest = {
    "source_sha256": source_hash,
    "source_version": "1.5.10",
    "output_version": "1.5.11",
    "source": "release-staging/Ask Brave Chat Exporter-1.5.10.js",
    "default_output": "dev/Ask Brave Chat Exporter-1.5.11-question-text-pdf-timeout-reading-table.js",
    "patches": patches,
}
OUTPUT.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"Wrote {OUTPUT} ({len(patches)} guarded patch entries; source SHA-256 {source_hash})")
