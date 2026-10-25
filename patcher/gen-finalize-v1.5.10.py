#!/usr/bin/env python3
"""Generate a guarded public-release manifest from the reviewed local 1.5.10 candidate.

The builder keeps the local candidate untouched and stages a clean, versioned script plus a stable
raw-install/update alias under release-staging/. It never publishes or writes to GitHub.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SOURCE = ROOT / "dev" / "Ask Brave Chat Exporter-1.5.10-shopping-diagnostics.js"
OUTPUT = HERE / "finalize-v1.5.10-shopping.data.json"
EXPECTED_SHA256 = "8bbe5c13f344a3f35cca9a66300e7f225478c5b427250cf5ce58e42df33d17cd"
RAW_URL = "https://raw.githubusercontent.com/abdo2048/Ask-Brave-Chat-Exporter/main/Ask-Brave-Chat-Exporter.js"

raw = SOURCE.read_bytes()
source_hash = hashlib.sha256(raw).hexdigest()
if source_hash != EXPECTED_SHA256:
    raise SystemExit(
        "Refusing to finalize an unexpected local candidate.\n"
        f"Expected SHA-256: {EXPECTED_SHA256}\n"
        f"Received SHA-256: {source_hash}\n"
        "Review the source and update the guard deliberately if it changed."
    )
source = raw.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
if "// @version      1.5.10" not in source:
    raise SystemExit("Expected a v1.5.10 candidate")

patches: list[dict[str, str]] = []


def add(label: str, find: str, replace: str) -> None:
    count = source.count(find)
    if count != 1:
        raise SystemExit(f"{label}: marker count={count}; expected exactly one")
    patches.append({"label": label, "find": find, "replace": replace})


add(
    "restore-public-userscript-name",
    "// @name         Ask Brave Chat Exporter (local shopping and diagnostics test)",
    "// @name         Ask Brave Chat Exporter",
)
add(
    "remove-local-only-warning",
    "// ==/UserScript==\n\n// LOCAL DEVELOPMENT BUILD ONLY — not a release artifact.\n",
    "// ==/UserScript==\n\n",
)
add(
    "add-stable-raw-update-and-download-urls",
    "// @namespace    http://tampermonkey.net/\n",
    "// @namespace    http://tampermonkey.net/\n"
    f"// @updateURL    {RAW_URL}\n"
    f"// @downloadURL  {RAW_URL}\n",
)
add(
    "refresh-public-userscript-description",
    "// @description  Export Ask Brave conversations to Markdown, HTML, and selectable reading/printing PDFs with saved themes, formats, and type controls",
    "// @description  Export Ask Brave conversations to Markdown, HTML, and PDF with Sources, captured shopping results, and saved settings",
)
add(
    "remove-private-issue-reference-from-conversation-comment",
    "/* --- Conversation selection (issue #9) --- */",
    "/* --- Conversation selection --- */",
)
add(
    "remove-unpublished-version-from-shared-helper-comment",
    " * SHARED HELPERS (v1.5.6)\n",
    " * SHARED HELPERS\n",
)
add(
    "remove-private-issue-and-adr-references-from-helper-comment",
    "   init() — which is why the Export button sometimes never appeared (issue\n   #10; see ADR 0014). appendChild",
    "   init() — which could prevent the Export button from appearing. appendChild",
)
add(
    "simplify-public-toc-comment",
    "/* extractH2Headers() removed in v1.5.6 — the TOC now reuses the ids the\n   heading renderer recorded, so nothing re-parses the markdown for headings.\n   That second parse was the other half of the drift: see ADR 0016. */",
    "/* The TOC reuses heading IDs recorded by the renderer; it does not re-parse\n   the Markdown to generate them. */",
)
add(
    "simplify-public-slug-comment",
    "/* slugify() removed in v1.5.6 — abxSlug() is the single slug function.\n   Keeping two was the bug: see ADR 0016. */",
    "/* abxSlug() is the single slug function used throughout the export. */",
)
add(
    "remove-private-adr-reference-from-question-comment",
    "silently discarding every captured answer. See ADR 0015.",
    "silently discarding captured answers.",
)
add(
    "remove-private-adr-reference-from-toc-comment",
    "silently dropped it. See ADR 0016.",
    "silently dropping it.",
)
add(
    "remove-private-adr-reference-from-divider-comment",
    "/* Divider model mirrors Brave's own (ADR 0013). A dedicated table wrapper lets",
    "/* Divider model mirrors Brave's own. A dedicated table wrapper lets",
)
add(
    "remove-private-adr-reference-from-init-comment",
    "       re-render, is what made the button vanish (ADR 0014). */",
    "       re-render, is what made the button vanish. */",
)
add(
    "remove-unpublished-version-from-guard-comment",
    "/* --- ABX guards (added in 1.5.3) --- */",
    "/* --- ABX guards --- */",
)
add(
    "remove-unpublished-version-from-sidebar-comment",
    "/* Sidebar collapse toggle (added in 1.5.4) */",
    "/* Sidebar collapse toggle */",
)

manifest = {
    "source_sha256": source_hash,
    "source_version": "1.5.10",
    "version_policy": "new public release v1.5.10; stage versioned script and stable alias",
    "raw_install_alias": RAW_URL,
    "outputs": [
        "release-staging/Ask Brave Chat Exporter-1.5.10.js",
        "release-staging/Ask-Brave-Chat-Exporter.js",
    ],
    "patches": patches,
}
OUTPUT.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"\nWrote {OUTPUT} ({len(patches)} guarded release-staging patches; source SHA-256 {source_hash})")
