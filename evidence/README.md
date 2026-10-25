# Evidence

Saved artifacts that ADRs cite as their basis. Preserve them in the Arena workspace unless the owner authorizes cleanup; do not regenerate historical evidence in place.

**Upload/privacy note:** this inventory is not an automatic permission to add the files to private `bravearena`. The folder mixes generated output with live conversation/API captures and user-submitted review material. Do not copy `evidence/` wholesale to the private development repo. Keep raw/user-derived items local by default; include a specific minimized/sanitized fixture only when a task needs it and the owner approves. See `docs/playbooks/private-development-repo.md`. The optional supplied-font PDF check in `test_pdf_audit_matrix.py` skips when its two fixture PDFs are absent.

| Path | What it is | Cited by |
|---|---|---|
| `divider-analysis/rendered.html` | Full DOM dump of a live Ask Brave conversation, captured headlessly after hydration | ADR 0013 |
| `divider-analysis/state.json` | The raw `get_current_state` payload for that conversation — 241 stream events, 5 turns | ADR 0013, 0015 |
| `divider-analysis/app.css` | Brave's own compiled stylesheet (1.13 MB), downloaded from the page | ADR 0013 |
| `divider-analysis/styles.json` | `getComputedStyle()` readings for every heading and `<hr>` on that page | ADR 0013 |
| `divider-analysis/transcript.md` | The conversation's text, reassembled from the `text_delta` events | ADR 0013 |
| `divider-analysis/brave-divider-logic.md` | The analysis that established the divider model | ADR 0013 |
| `sheets.works-export-sample.html` / `.md` | A real export produced by v1.5.x. Source of the TOC link report — 4 of its 9 heading anchors are dead | ADR 0016 |
| `hr-capture-result.json` | Output of `tools/hr-capture.js`. Note: this tool had a blind spot — it never checked the heading's own computed `border-top`, which is why ADR 0012 reached the wrong conclusion | ADR 0012 (superseded), 0013 |
| `pdf-pagination-v1.5.8-review.md` | Review record for the owner-supplied Firefox export/PDF: orphan-header reproduction, v1.5.8 fix comparison, Firefox/Chromium test results, and rechecked contrast ratios | ADR 0020 |
| `pdf-popup-csp-review/pagination-fixture.html` | Current standalone test export: combined workflow, clickable contents, Chat URL query/fragment, and source-style table headers | ADR 0021; PDF regressions |
| `pdf-popup-csp-review/spanning-table-a4.pdf` / `firefox-a4.pdf` | Generated A4 PDF outputs; both contain clickable internal destinations and repeat table headers without orphan pages | ADR 0021 |
| `pdf-popup-csp-review/chromium-contents-1.png` / `firefox-contents-1.png` | First-page renders of the clickable printed contents page in Chromium and Firefox | ADR 0021 |
| `pdf-popup-csp-review/html-themes/` | Light/dark desktop and 375px mobile HTML visual-check screenshots | ADR 0018 / 0021 |
| `pdf-audit-review/report.md` and `controlled-matrix/` | Nine-point PDF audit report, supplied-PDF metrics, eight controlled PDFs (Chromium/Firefox × Reading/Print-friendly × backgrounds on/off), layout captures, and full-flow Blob PDF | v1.5.9 unshipped audit |

## How the DOM/API captures were made

Headless Chromium against the live page, with a shared-link conversation URL (no login
needed). The conversation state endpoint is:

```
GET /api/tap/v1/get_current_state?id=<conversation>&symmetric_key=<key>&source=shared
```

Both parameters are required. The `symmetric_key` is the `#` fragment of a shared Ask Brave
URL — which is why a shared link works without authentication.

Ask Brave serves a slider CAPTCHA to automated *submissions*, so new conversations cannot be
created headlessly. Captures must use an existing shared conversation, or be run manually
with `tools/`.
