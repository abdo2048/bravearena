# Playbook — Release

How to ship a new version of Ask Brave Chat Exporter. AGENTS.md points
here; this playbook is the long form of "Before shipping" there.

In the Arena workspace, project paths such as `patcher/` are relative to `private_development/`, and `public_repo/` is its sibling at the workspace root. After syncing to private `bravearena`, both the project tree and `public_repo/` are at the repository root; run build commands from that root. For the public product repo, follow the separate copy instructions below.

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
patcher/gen-patch-vX.Y.Z.py       # extract/assert unique markers from prior release
patcher/patch-vX.Y.Z.data.json    # labeled find/replace entries
patcher/patch-vX.Y.Z.js           # guarded runner; reads the JSON
```

Run the generator and then the runner with explicit input and output paths, for example:

```
python3 patcher/gen-patch-v1.5.7.py "releases/Ask Brave Chat Exporter-1.5.6.user.js"
node patcher/patch-v1.5.7.js "releases/Ask Brave Chat Exporter-1.5.6.user.js" \
                             "releases/Ask Brave Chat Exporter-1.5.7.user.js"
```

The runner:

1. Verifies the input version string, then bumps `@version`.
2. Applies each labeled find/replace, refusing missing or ambiguous
   markers.
3. Compiles the result with `vm.compileFunction` (syntax check).
4. On failure writes `<output>.debug.js` and names the exact label.

**Historical v1.5.10 layout:** the preserved v1.5.9 baseline at
`releases/Ask Brave Chat Exporter-1.5.9.user.js` remains untouched. The guarded candidate builder bumped it
to v1.5.10, then the v1.5.10 finalizer wrote into `release-staging/`. The official GitHub release page now lists v1.5.10 as published on 2026-10-24.

**Current local v1.5.11 layout:** the published v1.5.10 script at `release-staging/Ask Brave Chat Exporter-1.5.10.js` is the immutable patch input. Run `patcher/gen-question-text-v1.5.11.py`, `node patcher/apply-question-text-v1.5.11.js --check`, and then the guarded runner to produce the `dev/` candidate. After all relevant offline tests pass, the runner may write the explicitly versioned private artifact `release-staging/Ask Brave Chat Exporter-1.5.11.js`. Do not overwrite the v1.5.10 source. On 2026-10-25 the owner requested local v1.5.11 release-file preparation; the five public-root files and private release materials are now staged in sibling `public_repo/`. This authorizes local preparation only, not a commit, push, upload, Greasy Fork update, GitHub release, or publication. The owner subsequently reported that the requested Firefox 150.0.3/Tampermonkey 5.5.0 Reading-PDF verification passed on 2026-10-25. The owner has also published an edited README to public `main`; its current bytes are synchronized locally (SHA-256 `b2025c55c88013f0709d8476d8d8e2585ceb805c890d00b08c164eb66889e243`). The assistant made no remote write; versioned release and Greasy Fork actions remain owner-managed.

`bravearena` is the private development repo: the contents of the Arena workspace's `private_development/`
folder belong at its root, with the whole sibling `public_repo/` folder preserved there as private release
staging. This is not the public product repo. To publish, open the separate public
`Ask-Brave-Chat-Exporter` clone and copy only the **contents** of
`public_repo/Ask-Brave-Chat-Exporter/` into that public repo's root. Keep
`public_repo/For User Only/` out of the public repo; its historical versioned v1.5.10 `.js` was attached
to the v1.5.10 GitHub Release, not committed. That published release remains unchanged. Keep the full
development history in `docs/DEVELOPMENT-CHANGELOG.md`. Do not use the older `gen-patch-v1.5.9.py` /
`patch-v1.5.9.js` pair, which builds a superseded 1.5.8-based draft. Neither staging folder is itself a
public release.

If a marker fails, compare the real file's surrounding bytes with the
`find` string — the drift is usually whitespace or single-line vs
multi-line formatting.

## 2. Back up the previous version

Keep the previous `.user.js` unchanged under `releases/` as the rollback input. If a build is later
archived, move a copy to `archive/legacy-builds/`; do not overwrite a shipped artifact.

## 3. Verify

Run the checklist in `docs/STATE.md` § Testing for the affected areas,
plus any new items this release adds (each ADR names what to test). A
release with unverified items ships marked as such in STATE.md, or waits.

Known hard requirements from past releases:

- Userscript-manager behavior can differ by browser and version. Test the intended
  Tampermonkey/Violentmonkey combinations you plan to claim; Greasemonkey is not a release
  target (ADR 0022). Exact versions can aid reproduction, but recording them is not a release
  gate for this small project; identify owner-reported smoke separately from automated coverage.
- Print preview bugs don't show in DOM dumps; screenshot them.
- The three-thread test (three conversations, export each) is the fastest
  catch for cross-thread contamination.

## 4. Update the docs atomically

A release is not done until all of these are in the same change:

| File | Update |
|---|---|
| `docs/STATE.md` | "Current version" line; session log entry; testing checklist |
| `public_repo/Ask-Brave-Chat-Exporter/README.md` | Public-facing install, feature, and support copy |
| `public_repo/Ask-Brave-Chat-Exporter/CHANGELOG.md` | Public releases only; internal drafts remain in `docs/DEVELOPMENT-CHANGELOG.md` |
| `docs/decisions/` | Any ADRs written during this release |
| `docs/TECHNICAL.md` | Only if the pipeline, selectors, or event grammar changed |
| `patcher/patch-vX.data.json` and `patcher/gen-patch-vX.py` | New labeled patch entries and deterministic generation logic |
| `public_repo/Ask-Brave-Chat-Exporter/TECHNICAL.md` | Public technical overview; no internal draft history or handoff notes |
| `public_repo/Ask-Brave-Chat-Exporter/` | Five files staged for the root of the separate public `Ask-Brave-Chat-Exporter` repo; copy only their contents there. |
| `public_repo/For User Only/` | Private release guidance and versioned release attachment; may stay in private `bravearena`, but never copy/commit it to the public repo. |
| `docs/playbooks/private-development-repo.md` | Private `bravearena` upload map and privacy exclusions. |
| `release-staging/` | Private generator output only; never upload it wholesale. |

## 5. Publish (only after explicit owner authorization)

Do not interpret local release-staging approval as permission to publish. Before any external write,
obtain explicit authorization covering the requested action. v1.5.10 is already published; the v1.5.11
question-text candidate is local only. The owner handles Greasy Fork and GitHub publication.

When separately authorized:

1. Review `docs/public-staging/README.md`; it distinguishes the private and public transfer steps. The owner has already published the edited README, and the workspace copy matches current `main`; do not restore an older README. Open the downloaded **public** `Ask-Brave-Chat-Exporter` clone—not `bravearena`—and sync/review only public-root files that are not already current. Leave its existing LICENSE unchanged because the local copy is byte-identical. Never copy `For User Only/`, private development files, or the Arena wrapper into the public repository.
2. Greasy Fork: upload the approved `.js` script and bump the page version, only when separately authorized.
3. GitHub: update the stable root alias `Ask-Brave-Chat-Exporter.js`; create the versioned release, tag
   `vX.Y.Z`, and attach the matching versioned file from `public_repo/For User Only/Release Assets/`
   (the v1.5.10 handoff asset was `Ask Brave Chat Exporter-1.5.10.js`) as a release asset, not as a second
   root script or a committed repository file. For a future v1.5.11 release, prepare the matching
   versioned attachment and use previous tag `v1.5.10`.
4. Post issue replies only when separately approved; close issues only when their state/fix is confirmed.
5. Update `docs/STATE.md`'s “Last shipped release” line after publication — this is the signal for the next session.

The GitHub connector is unsupported in this workspace, so the owner must perform the public upload manually.

## Rollback

If a shipped version breaks in the field: restore the previous script
to Greasy Fork and GitHub via a new release (never edit a published
release in place), and write a STATE.md session-log line naming the
regression and the rollback. A fix attempt then follows the normal
diagnostic-first path.

---

## Added 2026-10-13

### Automated tests are now part of the gate

```bash
python3 tests/test_button_injection.py  "releases/Ask Brave Chat Exporter-<ver>.js"
python3 tests/test_export_integrity.py  "releases/Ask Brave Chat Exporter-<ver>.js"
python3 tests/test_font_sliders.py      "releases/Ask Brave Chat Exporter-<ver>.js"
python3 tests/test_h3_color.py          "releases/Ask Brave Chat Exporter-<ver>.js"
python3 tests/test_nord_theme.py        "releases/Ask Brave Chat Exporter-<ver>.js"
```

All five exit non-zero on failure. Setup: `tests/README.md`. If a test cannot be run, say so
in the handoff note — do not ship on the strength of a syntax check.

### Doc link check

`AGENTS.md` and `docs/STATE.md` are routers. A router with dead destinations is worse than no
router, because the reader trusts it and stops looking. This happened: both listed
`docs/TECHNICAL.md` and `GLOSSARY.md` while neither existed in the repo.

```bash
grep -ohE '`[A-Za-z0-9_./-]+\.md`' AGENTS.md docs/STATE.md | tr -d '`' | sort -u |
  while read -r f; do
    case "$f" in
      public_repo/*) [ -f "../$f" ] || echo "BROKEN LINK: $f" ;;
      *) [ -f "$f" ] || echo "BROKEN LINK: $f" ;;
    esac
  done
```

Run it before every release. Add new router files to the `grep` list.

### Handoff note is mandatory

Write `docs/handoff/<today>.md` before ending a session. It must include **what was not
verified** and **what is blocked** — those two sections are what stop the next session
re-asserting an unchecked guess as fact.
