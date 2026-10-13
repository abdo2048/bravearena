# Playbook — Release

How to ship a new version of Ask Brave Chat Exporter. AGENTS.md points
here; this playbook is the long form of "Before shipping" there.

## 0. Before you touch the code

- Read `docs/STATE.md` — confirm which version is canonical and whether
  a decision in `docs/decisions/` already covers the change.
- Confirm the canonical source file. The published GitHub copy wins over
  local `build/` copies unless `diff` proves they are identical apart
  from a trailing newline. Re-download before each patch session if in
  doubt.
- Every reversible decision needs an ADR **before or with** the code, in
  `docs/decisions/`, following the numbering. Never edit an old ADR —
  write a new one that supersedes it.

## 1. Build, don't retype

Full re-emit of the userscript is forbidden. Use the JSON-driven patcher:

```
build/patch-vX.Y.Z.data.json    # find/replace pairs, one labeled entry each
build/patch-vX.Y.Z.js           # ~100-line runner; reads the JSON
```

Run:

```
node build/patch-vX.Y.Z.js "build/Ask Brave Chat Exporter-1.5.(N-1).user.js"
```

The runner:

1. Verifies the input version string, then bumps `@version`.
2. Applies each labeled find/replace, refusing missing or ambiguous
   markers.
3. Compiles the result with `vm.compileFunction` (syntax check).
4. On failure writes `<output>.debug.js` and names the exact label.

If a marker fails, compare the real file's surrounding bytes with the
`find` string — the drift is usually whitespace or single-line vs
multi-line formatting.

## 2. Back up the previous version

Copy the previous `.user.js` into `build/old/` before the patcher runs.
One directory, flat, named by version. This is the rollback path.

## 3. Verify

Run the checklist in `docs/STATE.md` § Testing for the affected areas,
plus any new items this release adds (each ADR names what to test). A
release with unverified items ships marked as such in STATE.md, or waits.

Known hard requirements from past releases:

- Firefox + Tampermonkey and Firefox + Greasemonkey behave differently —
  test both.
- Print preview bugs don't show in DOM dumps; screenshot them.
- The three-thread test (three conversations, export each) is the fastest
  catch for cross-thread contamination.

## 4. Update the docs atomically

A release is not done until all of these are in the same change:

| File | Update |
|---|---|
| `docs/STATE.md` | "Current version" line; session log entry; testing checklist |
| `README.md` | Changelog entry, release-tag phrasing consistent with past entries |
| `docs/decisions/` | Any ADRs written during this release |
| `docs/TECHNICAL.md` | Only if the pipeline, selectors, or event grammar changed |
| `build/README.md` | New patcher entries (labels and what they do) |

## 5. Publish

1. Greasy Fork: upload the new `.user.js`, bump the page version.
2. GitHub: create the release, tag `vX.Y.Z`, attach the `.user.js`.
3. Close the issues the release fixed, using the closing template in
   `docs/playbooks/bug-triage.md`.
4. Update `docs/STATE.md`'s "Last shipped release" line — this is the
   signal for the next session.

## Rollback

If a shipped version breaks in the field: restore `build/old/<previous>.user.js`
to Greasy Fork and GitHub via a new release (never edit a published
release in place), and write a STATE.md session-log line naming the
regression and the rollback. A fix attempt then follows the normal
diagnostic-first path.

---

## Added 2026-10-13

### Automated tests are now part of the gate

```bash
python3 tests/test_button_injection.py  "releases/Ask Brave Chat Exporter-<ver>.user.js"
python3 tests/test_export_integrity.py  "releases/Ask Brave Chat Exporter-<ver>.user.js"
python3 tests/test_font_sliders.py      "releases/Ask Brave Chat Exporter-<ver>.user.js"
python3 tests/test_h3_color.py          "releases/Ask Brave Chat Exporter-<ver>.user.js"
```

All four exit non-zero on failure. Setup: `tests/README.md`. If a test cannot be run, say so
in the handoff note — do not ship on the strength of a syntax check.

### Doc link check

`AGENTS.md` and `docs/STATE.md` are routers. A router with dead destinations is worse than no
router, because the reader trusts it and stops looking. This happened: both listed
`docs/TECHNICAL.md` and `GLOSSARY.md` while neither existed in the repo.

```bash
grep -ohE '`[A-Za-z0-9_./-]+\.md`' AGENTS.md docs/STATE.md | tr -d '`' | sort -u |
  while read -r f; do [ -f "$f" ] || echo "BROKEN LINK: $f"; done
```

Run it before every release. Add new router files to the `grep` list.

### Handoff note is mandatory

Write `docs/handoff/<today>.md` before ending a session. It must include **what was not
verified** and **what is blocked** — those two sections are what stop the next session
re-asserting an unchecked guess as fact.
