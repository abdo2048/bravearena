# Ask Brave Chat Exporter — State

**Snapshot:** 2026-10-13
**Current build:** v1.5.6 (`releases/Ask Brave Chat Exporter-1.5.6.user.js`)
**Last shipped release:** v1.5.4
**Built, not shipped:** v1.5.5, v1.5.6

This file orients a fresh session. Where it points at another file, read that target — this
document deliberately does not restate it.

---

## Read these first

1. **`AGENTS.md`** — router, layout, rules of engagement.
2. **`docs/INVARIANTS.md`** — what every change must preserve.
3. **`docs/TECHNICAL.md`** — how the capture pipeline works.
4. **`GLOSSARY.md`** — vocabulary.
5. **`docs/decisions/`** — newest first: 0017, 0016, 0015, 0014.
6. **`docs/handoff/2026-10-13.md`** — where the last session stopped, and what it did not verify.
7. **`docs/NOTES.md`** — open bugs, deferred work, ideas.

## Mission

A userscript that captures Ask Brave conversations and exports them to Markdown and HTML. It
runs **passively** — it never forges a request, only reads responses the page already
fetched, and taps the page's own clipboard writes.

---

## Where v1.5.6 stands

Built from 1.5.5 by `patcher/patch-v1.5.6.js` (21 patch entries). **Every fix in it was
reproduced before being fixed, and verified after.** Nothing here is a guess.

| # | Patch group | Fixes | ADR |
|---|---|---|---|
| 01–05 | Tolerant DOM append + `init()` decoupling | Public issue #10 — Export button never created | 0014 |
| 06–08 | Shared question normaliser + API-sourced questions | Public issue #11, and the #9×#11 data-loss interaction | 0015 |
| 09–14, 20 | One slug function; TOC reuses the renderer's ids | Dead TOC anchors and the "highlighter skips headings" report | 0016 |
| 15–19 | Type tokens become the single source of heading sizes | Two of the four font sliders were dead | 0017 |
| 21 | `h3` inherits the heading colour the way `h2` does | `h3` rendered muted grey; Brave's own page uses one colour for both | — |

### Verification actually run

```
tests/test_button_injection.py   3/3 at document-start, 1/1 at idle, 0 page errors
tests/test_export_integrity.py   1.5.5: 6 dead TOC links, 1 duplicate id
                                 1.5.6: 0 dead, 0 duplicates
tests/test_font_sliders.py       1.5.5: h2 22→22px, h3 18→18px (dead), question hijacked
                                 1.5.6: h1/h2/h3 all move, question left alone, defaults unchanged
tests/test_h3_color.py           1.5.6: .answer h3 == .answer h2 in light AND dark;
                                 .citations-block h3 stays --text-secondary
patcher/patch-v1.5.6.js          21/21 markers unique, syntax check passed
```

### Not verified

- **Real Firefox + Violentmonkey.** The reproduction was Chromium-based. The mechanism is
  manager-independent (`document.head` is null at `document-start` per spec), but the issue
  reporter must confirm on his own setup before public issue #10 is closed.
- **The `Show more` regex against a live toggle** in the *DOM fallback* path. The API path
  sidesteps it entirely, and the toggle was confirmed present and labelled exactly
  `"Show more"` on a live long question — but the fallback string surgery has not been
  exercised end to end.
- **Greasemonkey**, mobile, print preview, and dark mode. No test covers these yet.

---

## What's next

In priority order. Detail and rationale in `docs/NOTES.md`.

1. **Publish v1.5.6** and update the three public issues. #10 needs the reporter's
   confirmation; #9 and #11 can be closed on the evidence already recorded.
2. **Find out why the conversation id sometimes fails to parse.** It is the real bug behind
   the `__unknown__` bucket; v1.5.6 only made it visible.
3. **Typography redesign.** Needs an ADR and the owner's sign-off — it is a visible design
   change. Draft in `docs/NOTES.md` § Ideas. The question text still renders at 24.8px/700
   against h2's 22px/600.
4. **Screenshot-diff test** for the exported HTML at 375px and 1400px in both colour schemes.
   This is what mechanically enforces the light/dark and mobile invariants; nothing does today.
5. **Test fixtures from captured API payloads**, so the export pipeline can be tested offline.

## Deferred, with reasons

| Item | Why deferred |
|---|---|
| TOC lists h3 as well as h2 | Visible change; needs the owner's call |
| `.answer { max-width: 70ch }` | Visibly narrows the page; one line, high value, needs sign-off |
| Remove or debounce the ADR 0005 button guard | ADR 0014 means the button no longer needs it, but removing it is a behaviour change needing its own test |
| h1/h3/h4 anchor dedup | Not user-visible until the TOC grows h3 support |
| Greasemonkey bridge | Three approaches tried, all fail. ADR 0004 |

## Userscript manager support

| Manager | Support | Reason |
|---|---|---|
| Tampermonkey | ✅ Full | Runs in page context under `@grant none` |
| Violentmonkey | ✅ Full | Same |
| Greasemonkey 4+ | ⚠️ Partial | Sandbox + Brave CSP blocks the bridge; clipboard/DOM fallback only. ADR 0004 |

## Building

```bash
python3 patcher/gen-patch-v1.5.6.py "releases/Ask Brave Chat Exporter-1.5.5.user.js"
node patcher/patch-v1.5.6.js "releases/Ask Brave Chat Exporter-1.5.5.user.js" \
                             "releases/Ask Brave Chat Exporter-1.5.6.user.js"
```

The runner verifies the input version, asserts every marker is present exactly once, and
syntax-checks the result before writing. See `docs/playbooks/release.md`.

## Testing checklist before any ship

Automated:

- [ ] `tests/test_button_injection.py` — all four runs pass
- [ ] `tests/test_export_integrity.py` — 0 dead links, 0 duplicate ids
- [ ] `tests/test_font_sliders.py` — every slider moves something
- [ ] `docs/playbooks/release.md` doc link check — no broken links

Manual (no automated coverage yet):

- [ ] Firefox + Tampermonkey — page loads, button visible, font normal
- [ ] Firefox + Violentmonkey — same
- [ ] Firefox + Greasemonkey — page loads, banner shows, clipboard path works
- [ ] Export → Markdown + HTML download with correct names
- [ ] Three-thread test — no cross-thread contamination
- [ ] Reopened old conversation — exports correctly
- [ ] Live follow-up — exports correctly
- [ ] HTML — numbered list indented; no blank pages in print preview
- [ ] HTML — correct in **both** light and dark mode
- [ ] HTML — usable at phone width, no horizontal scroll
- [ ] Markdown — reads correctly in a plain reader **and** in Obsidian

## Session log

**2026-10-13** — v1.5.6 built. Four defects reproduced and fixed (ADR 0014–0017), three
Playwright tests added, repo reorganised into `releases/ patcher/ tests/ tools/ evidence/
docs/ archive/`, missing `docs/TECHNICAL.md` and `GLOSSARY.md` written, `docs/INVARIANTS.md`
and `docs/NOTES.md` created, ADR 0005's wrong Context superseded, ADR 0007's committed
tool-artifacts cleaned.

**2026-10-12** — v1.5.5 built (not shipped). ADR 0009 reversal, table fidelity, Auto-mode
clipboard fallback, code-block wrapping, scroll-position TOC highlighter, dialog status sync.

**2026-10-10** — v1.5.3 shipped. Migration to full project structure. List-indent CSS fixed.
Greasemonkey documented as partial.

**2026-09-25** — Diagnostic-first approach adopted. Callout question format decided.

**2026-09-24** — First checkpoint. API + clipboard pipelines verified. Print CSS overhauled.
