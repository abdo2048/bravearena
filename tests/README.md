# Tests

Real-browser tests. They load the real `https://search.brave.com/ask`, inject the real
userscript at `document-start` (the same phase `@run-at document-start` uses), drive the real
export dialog, and inspect the real downloaded file.

A bug that is invisible to code review is usually trivial to catch by running it. Every fix
in this repo has one of these behind it.

## Setup

```bash
pip install playwright
python3 -m playwright install chromium
# Chromium needs a handful of system libs. On Debian/Ubuntu:
#   sudo playwright install-deps chromium
```

The tests also need `marked` at `/home/user/marked.min.js` (Playwright has no `@require`
support, and without it `generateHTML()` hits its "marked not loaded" alert):

```bash
curl -sL https://cdn.jsdelivr.net/npm/marked/marked.min.js -o /home/user/marked.min.js
```

Adjust that path in the test files if your layout differs.

## Running

```bash
python3 tests/test_button_injection.py  "releases/Ask Brave Chat Exporter-1.5.6.user.js"
python3 tests/test_export_integrity.py  "releases/Ask Brave Chat Exporter-1.5.6.user.js"
python3 tests/test_font_sliders.py      "releases/Ask Brave Chat Exporter-1.5.6.user.js"
python3 tests/test_h3_color.py          "releases/Ask Brave Chat Exporter-1.5.6.user.js"
```

Each exits non-zero on failure, so they can gate a release.

| Test | Asserts | Catches |
|---|---|---|
| `test_button_injection.py` | Button exists, is visible, has CSS, and opens the dialog — 3× at document-start plus once at idle | ADR 0014 |
| `test_export_integrity.py` | Every TOC `href="#x"` resolves to an `id="x"`; no duplicate ids; no page errors; no alerts | ADR 0016 |
| `test_font_sliders.py` | Each dialog font control measurably changes what it claims to | ADR 0017 |
| `test_h3_color.py` | `.answer h3` matches `.answer h2` in light **and** dark; `.citations-block h3` stays muted | The `h3` muted-grey regression (patch 21) |

`ABX_LATE=1` injects after load instead of at document-start. Use it to run the *older*
builds, which cannot reach the export dialog at document-start at all — that failure is
itself the ADR 0014 bug.

## Why tests plant conversations instead of creating them

Ask Brave serves a slider CAPTCHA ("Verifying you're not a bot") to automated submissions,
so a headless browser cannot start a real conversation. The tests instead plant the state the
script expects: `.message.user .user-bubble` elements in the DOM, and a conversation in
`window.__braveExporterData.convs`.

This is a real limitation, not a workaround to hide behind. Anything that depends on Brave's
*server* behaviour — the actual stream events, the real "Show more" toggle appearing — cannot
be covered here and needs a manual check. `tools/` holds the probe scripts for that.

## Reference numbers

Recorded so a future change that moves them gets noticed.

`test_font_sliders.py`, Heading slider at 1.6×, 1400px viewport:

| element | v1.5.5 | v1.5.6 |
|---|---|---|
| h1 | 43.2 → 56.32px | 43.2 → 69.12px |
| h2 | 22 → **22px (dead)** | 22 → 35.2px |
| h3 | 18 → **18px (dead)** | 18 → 28.8px |
| question | 24.8 → **34.56px (wrong target)** | 24.8 → 24.8px |

`test_export_integrity.py`, nine deliberately awkward headings:

| | v1.5.5 | v1.5.6 |
|---|---|---|
| dead TOC links | **6** | 0 |
| duplicate ids | **1** | 0 |
