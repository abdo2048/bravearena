#!/usr/bin/env python3
"""Generate a guarded finalization patch for the owner-supplied v1.5.9 candidate.

The upload is read-only. The generated patch removes candidate diagnostics, clarifies
capture-method help, and writes a separate release artifact through the JS runner.

Usage:
  python3 patcher/gen-promote-v1.5.9-visible.py [candidate.user.txt]
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_SOURCE = Path(__file__).resolve().parents[2] / "uploads" / "Ask-Brave-Chat-Exporter-visible.user.txt"
OUTPUT = HERE / "promote-v1.5.9-visible.data.json"
EXPECTED_SHA256 = "fcb611587d119707fccb3b71e030758a055128a94dd409a180a9fe44b68a9c38"

source_path = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else DEFAULT_SOURCE.resolve()
raw = source_path.read_bytes()
source_hash = hashlib.sha256(raw).hexdigest()
if source_hash != EXPECTED_SHA256:
    raise SystemExit(
        "Refusing to generate a patch for an unexpected candidate.\n"
        f"Expected SHA-256: {EXPECTED_SHA256}\n"
        f"Received SHA-256: {source_hash}\n"
        "Review the new candidate and update this guard intentionally if it is the approved source."
    )
source = raw.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
if "// @version      1.5.9" not in source:
    raise SystemExit("Expected candidate version 1.5.9")

plan: list[dict[str, str]] = []


def add(label: str, find: str, replace: str = "") -> None:
    count = source.count(find)
    if count != 1:
        raise SystemExit(f"{label}: marker count={count}; expected exactly one")
    plan.append({"label": label, "find": find, "replace": replace})
    print(f"  OK  {label}")


def add_region(label: str, start: str, end: str, replacement: str) -> None:
    begin = source.find(start)
    if begin < 0:
        raise SystemExit(f"{label}: start marker not found")
    finish = source.find(end, begin + len(start))
    if finish < 0:
        raise SystemExit(f"{label}: end marker not found")
    find = source[begin:finish]
    if source.count(find) != 1:
        raise SystemExit(f"{label}: region is ambiguous")
    add(label, find, replacement)


# Remove the opt-in floating ABX debug panel and its report function entirely.
add_region(
    "remove-abx-debug-panel-and-report",
    "/* ABX-PATCH:debug-tools */",
    "/* ABX-PATCH:question-guard */",
    "",
)

# Remove debug-only global snapshots while leaving answer matching unchanged.
add("remove-visible-decision-global", "    window.__ABX_visibleDecisions = decisions;\n")
add("remove-visible-decision-list", "    const decisions = [];\n")
add(
    "remove-visible-decision-recording",
    "        decisions.push({ index: i + 1, matched: !!match,\n"
    "            reason: match ? 'visible-copy matches API text' : 'unverified visible text; no API sources' });\n",
)
add(
    "remove-last-export-debug-snapshot",
    "        /* ABX-PATCH:debug-tools:last-export */\n"
    "        window.__ABX_lastExport = {\n"
    "            mode: usedMode,\n"
    "            messages: conversation.length,\n"
    "            answers: conversation.filter(function (m) { return m.type === 'assistant'; })\n"
    "                .map(function (m) { return m.content.slice(0, 50); }),\n"
    "            sources: (conversation.sourcesByTurn || [])\n"
    "                .map(function (s) { return s.index + ':' + s.citations.length; })\n"
    "        };\n",
)
add("remove-debug-only-export-console-log", "        console.log('[ABX] Export mode:', usedMode, '| messages:', conversation.length);\n")

# Replace the stale tooltips: Auto verifies the visible answer, it does not simply
# try API first and fall back only when the API is missing.
add(
    "tooltip-auto-mode",
    'title="Try API first; fall back to clipboard if API data is missing."',
    'title="Keeps the answer shown on screen. Uses captured Brave answer data and cited Sources only when the visible version matches."',
)
add(
    "tooltip-api-only-mode",
    'title="Use only API-captured answers. Fails cleanly if nothing was captured."',
    'title="Requires every visible answer to match captured Brave data. If one cannot be verified, export stops."',
)
add(
    "tooltip-clipboard-mode",
    'title="Use clipboard-write capture (clicks each Copy button). Slower but works as a fallback."',
    'title="Uses Brave’s Copy buttons for the answers shown. Cited Sources are included only for verified matches."',
)

# Give the currently selected method a readable, persistent explanation, not just
# a hover-only tooltip. Also disclose that Copy-button capture can change clipboard.
add(
    "capture-method-fieldset-accessible-help",
    '<fieldset class="export-dialog-group" aria-labelledby="capture-method-label">',
    '<fieldset class="export-dialog-group" aria-labelledby="capture-method-label" aria-describedby="capture-method-help capture-method-note">',
)
add(
    "capture-method-visible-help",
    "            </div>\n        </fieldset>\n\n        <details id=\"font-settings-block\" class=\"export-dialog-field\">",
    "            </div>\n"
    "            <p id=\"capture-method-help\" class=\"export-dialog-hint\" aria-live=\"polite\">Auto keeps the answer version shown on screen. Matching captured Brave data can supply the answer text and cited Sources; unmatched answers stay visible without unverified Sources.</p>\n"
    "            <p id=\"capture-method-note\" class=\"export-dialog-hint\">Answer capture uses Brave’s Copy buttons. Your clipboard may change, and longer conversations can take longer to check.</p>\n"
    "        </fieldset>\n\n        <details id=\"font-settings-block\" class=\"export-dialog-field\">",
)
add(
    "capture-method-dynamic-help",
    "    document.body.appendChild(dialog);\n\n    const persistFormatPreferences = () => saveExportFormats({",
    "    document.body.appendChild(dialog);\n\n"
    "    const captureMethodHelp = dialog.querySelector('#capture-method-help');\n"
    "    const captureMethodHelpText = {\n"
    "        auto: 'Keeps the answer versions currently shown. Matching captured Brave data supplies the answer text and cited Sources; unmatched answers stay visible without unverified Sources.',\n"
    "        api: 'Every visible answer must match captured Brave data. If any answer cannot be verified, nothing is exported.',\n"
    "        clipboard: 'Uses the visible answer text from Brave’s Copy buttons. Cited Sources are included only when the copied answer matches captured data.'\n"
    "    };\n"
    "    const updateCaptureMethodHelp = () => {\n"
    "        const selected = dialog.querySelector('input[name=\"export-mode\"]:checked');\n"
    "        if (captureMethodHelp) captureMethodHelp.textContent = captureMethodHelpText[selected ? selected.value : 'auto'];\n"
    "    };\n"
    "    dialog.querySelectorAll('input[name=\"export-mode\"]').forEach(input => {\n"
    "        input.addEventListener('change', updateCaptureMethodHelp);\n"
    "    });\n"
    "    updateCaptureMethodHelp();\n\n"
    "    const persistFormatPreferences = () => saveExportFormats({",
)

# Make the status line and API-only failure message agree with the actual version-aware flow.
add(
    "capture-status-language",
    "    let sourceStatus;\n"
    "    if (CONFIG.EXPORT_MODE === 'clipboard') {\n"
    "        sourceStatus = '📋 Mode: clipboard only';\n"
    "    } else if (coveredTurns > 0) {\n"
    "        sourceStatus = 'API candidates available (' + coveredTurns + ' answer records). Auto checks the visible selected answers before attaching sources.';\n"
    "    } else {\n"
    "        sourceStatus = 'No API candidates available. Auto exports visible text without unverified source lists.';\n"
    "    }",
    "    let sourceStatus;\n"
    "    if (CONFIG.EXPORT_MODE === 'clipboard') {\n"
    "        sourceStatus = 'Clipboard only: exports the answers shown. Cited Sources are included only when captured data verifies a match.';\n"
    "    } else if (coveredTurns > 0) {\n"
    "        sourceStatus = 'Captured Brave answer data found (' + coveredTurns + ' records). Auto matches it to the answers shown before using it or adding cited Sources.';\n"
    "    } else {\n"
    "        sourceStatus = 'No captured Brave answer data yet. Auto can still export the answers shown; unverified Sources are left out.';\n"
    "    }",
)
add(
    "api-only-error-language",
    "throw new Error('API only: not every visible answer could be verified. Use Auto to export visible text without unverified sources.');",
    "throw new Error('API only: not every visible answer could be verified against captured Brave data. Switch to Auto to keep the answers shown and include cited Sources only for verified matches.');",
)
add(
    "export-method-metadata-language",
    "md += '**Method:** ' + (usedMode === 'api' ? 'API text verified against visible answers' : 'Visible-answer capture (only verified API sources included)') + '\\n';",
    "md += '**Method:** ' + (usedMode === 'api' ? 'Captured answers verified against what is shown' : 'Answers shown on screen (only verified Sources included)') + '\\n';",
)

manifest = {
    "source_sha256": source_hash,
    "source_version": "1.5.9",
    "patches": plan,
}
OUTPUT.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"\nWrote {OUTPUT} ({len(plan)} guarded patches; source SHA-256 {source_hash})")
