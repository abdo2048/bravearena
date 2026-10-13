# Evidence

Saved artifacts that ADRs cite as their basis. **Do not delete or regenerate these** — an ADR
whose evidence has vanished is an unverifiable claim.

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
