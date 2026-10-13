# AGENTS.md — read this first

Ask Brave Chat Exporter: a userscript that captures `search.brave.com/ask` conversations and
exports them to Markdown / HTML / PDF. This repository is the **development** repo. The
public repo (`abdo2048/Ask-Brave-Chat-Exporter`) holds only the shipped script and
user-facing docs.

This file is a router. It deliberately does not restate what the files it points to say.

## Reading order

1. **`docs/STATE.md`** — where the project is, what's in flight, what's next.
2. **`docs/INVARIANTS.md`** — hard constraints. Every change must preserve all of them.
   Confirm each one before you say a change is done.
3. **`docs/TECHNICAL.md`** — how the capture pipeline works. Read before touching capture or
   the export generators.
4. **`GLOSSARY.md`** — domain vocabulary. Use these terms exactly.
5. **`docs/decisions/`** — why things are the way they are. Highest number is newest. Read
   the ADR for whatever you are about to change; several "obvious improvements" have already
   been tried and rejected there.
6. **`docs/handoff/`** — most recent file = where the last session stopped, including what it
   did *not* verify.
7. **`docs/NOTES.md`** — known bugs, deferred work, and ideas not yet promoted to issues.
8. **`docs/plans/`** — proposals awaiting owner review. **Nothing in there is implemented.**
   Do not build from a plan without checking `docs/STATE.md` for whether it was approved.

## Layout

| Path | What it is |
|---|---|
| `releases/` | Built `.user.js` artifacts. `1.5.6` is current. |
| `patcher/` | The build. `patch-vX.js` + `patch-vX.data.json`; `gen-patch-*.py` regenerates the data. |
| `docs/plans/` | Proposals awaiting owner review — type system, dialog UX, print/PDF. Not implemented. |
| `tests/` | Playwright harnesses. See `tests/README.md`. **Run these before claiming a fix.** |
| `tools/` | One-off capture/probe scripts run against the live page. |
| `evidence/` | Saved DOM dumps, API payloads, stylesheets. Cited by ADRs — do not delete. |
| `archive/` | Chat logs and superseded builds. Historical. **Do not feed to a model as context.** |

## Before editing

| Touching | Do this first |
|---|---|
| Capture pipeline or export generators | Read `docs/TECHNICAL.md` |
| Anything in the `document-start` path | Read ADR 0014 and `docs/INVARIANTS.md` § Execution |
| Export HTML/CSS | Read ADR 0006, 0007, 0013, 0017 |
| Anchors, TOC, or the scrollspy | Read ADR 0016 |
| Question text or conversation matching | Read ADR 0015 |
| DOM selectors | Run `outerHTML` on the live page and paste the real structure (Svelte classes change) |
| Print CSS | Screenshot the print preview — text diagnostics hide these bugs |
| Markdown output | Export, then read the `.md` in a Markdown reader *and* in Obsidian |

## Building

```bash
# regenerate the patch set from the canonical 1.5.5 source
python3 patcher/gen-patch-v1.5.6.py "releases/Ask Brave Chat Exporter-1.5.5.user.js"
# apply it (verifies every marker is unique, then syntax-checks the result)
node patcher/patch-v1.5.6.js "releases/Ask Brave Chat Exporter-1.5.5.user.js" \
                             "releases/Ask Brave Chat Exporter-1.5.6.user.js"
```

Never hand-edit a file in `releases/`. Add a patch entry instead, so any single change can be
reverted on its own. If the patcher reports `Marker not found` or `Marker ambiguous`, fix the
marker — do not work around it.

## Before shipping

`docs/playbooks/release.md`. The short version: bump `@version`, save the previous build, run
every test in `tests/`, run the doc link check, update `docs/STATE.md`, write
`docs/handoff/<today>.md`.

## Rules of engagement

- **Smallest change that fixes the thing.** No refactors bundled with fixes.
- **No visible design change without an ADR the owner has agreed to.** Export format and
  typography are user-facing and breaking.
- **Verify by running something.** If you cannot run it, say so explicitly and mark it
  unverified. Never present a guess in the same voice as a tested fact — that is how ADR
  0005 came to record a wrong root cause as accepted fact.
- When a guard you added for a suspected cause does not remove the symptom, treat the
  diagnosis as disproved. Do not add a second guard.
- ADRs are append-only. Supersede, never edit.

## Known constraints

- **Greasemonkey is partial support.** Brave's CSP blocks the eval Firefox needs to bridge
  Greasemonkey's sandbox into the page realm. Three approaches have been tried; all fail.
  Do not re-attempt without a verified page-realm injection path. ADR 0004.
- **Headless automation gets bot-checked.** Ask Brave serves a slider CAPTCHA to automated
  submissions, so tests plant conversation state instead of creating real conversations.
  See `tests/README.md`.

## Vocabulary

If a term you want to use is not in `GLOSSARY.md`, either you are inventing language the
project does not use (reconsider) or there is a real gap (add it).
