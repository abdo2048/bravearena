# AGENTS.md — read this first

Ask Brave Chat Exporter: a userscript that runs across `search.brave.com` and
`safe.search.brave.com` so it remains active through in-page navigation into Ask, then exports
conversations to Markdown / HTML / PDF. This file belongs at the root of the **private development** repo `abdo2048/bravearena`; the public product repo is `abdo2048/Ask-Brave-Chat-Exporter`.

In the Arena workspace, the project tree is under `private_development/` and `public_repo/` is its sibling release-handoff folder. When syncing to `bravearena`, copy the **contents** of `private_development/` to the private repo root (not as a nested folder) and copy the entire `public_repo/` folder as private staging. Keep the downloaded `bravearena` clone's own `.git`; do not copy `/home/user/arena/.git` or the outer Arena wrapper. When preparing the public repo, copy only the **contents** of `public_repo/Ask-Brave-Chat-Exporter/` to the public repo root. `public_repo/For User Only/` may be kept in the private `bravearena` staging tree, but never copied to or committed in the public product repo. See `docs/playbooks/private-development-repo.md` for the upload map.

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
6. **`docs/handoff/`** — most recent file = where the last session stopped.
7. **`docs/TEST-STATUS.md`** — assistant-run results versus project-owner-reported results.
8. **`docs/DEVELOPMENT-CHANGELOG.md`** — full private history, including unpublished versions.
9. **`docs/NOTES.md`** — known bugs, deferred work, and ideas not yet promoted to issues.
10. **`docs/plans/`** — approved decisions, implementation notes, and proposals. Check
    `docs/STATE.md` and the newest ADR to distinguish shipped scope from follow-up work.

## Layout

| Path | What it is |
|---|---|
| `dev/` | Current local v1.5.11 question-text candidate; generated from the published v1.5.10 baseline. |
| `releases/` | Preserved source/history artifacts; the v1.5.9 source baseline remains unchanged. v1.5.10 is the latest public release; v1.5.11 is still local. |
| `release-staging/` | Private build output before the editorial/release copy is prepared. Never upload this directory wholesale. |
| `public_repo/` | Private staging folder at the root of `bravearena`, with exactly `Ask-Brave-Chat-Exporter/` (five public-root files) and `For User Only/` (personal release guidance and separate release asset). Copy only the first folder's contents into the public product repo; `For User Only/` is allowed in the private repo but must never enter the public repo. See `docs/playbooks/private-development-repo.md` and `docs/playbooks/public-repo.md`. |
| `patcher/` | Guarded generators, manifests, and runners. The active candidate and staging commands are in `docs/STATE.md`. |
| `docs/plans/` | Approved decisions, implementation notes, and proposals awaiting review. Confirm current status in `docs/STATE.md` and the newest ADR. |
| `tests/` | Browser harnesses plus offline Node/Python regressions. See `tests/README.md`. **Run relevant checks before claiming a fix.** |
| `tools/` | One-off capture/probe scripts run against the live page. |
| `evidence/` | Mixed generated and user-derived captures/review material. Preserve locally; do not upload wholesale. Review and sanitize before adding any fixture to `bravearena`; see the private-repo upload guide. |
| `archive/` | Historical builds and old chat-workspace transcripts. Keep useful project builds/history; omit `archive/chat-logs/` from the private-repo upload and do not feed those transcripts to a model. |

## Before editing

| Touching | Do this first |
|---|---|
| Capture pipeline or export generators | Read `docs/TECHNICAL.md` |
| Anything in the `document-start` path | Read ADR 0014 and `docs/INVARIANTS.md` § Execution |
| Export HTML/CSS | Read ADR 0006, 0007, 0013, 0017 |
| Anchors, TOC, or the scrollspy | Read ADR 0016 |
| Question text or conversation matching | Read ADR 0031 (raw question body / matching-only normalization) and ADR 0015 (superseded details retained historically) |
| DOM selectors | Run `outerHTML` on the live page and paste the real structure (Svelte classes change) |
| Print CSS | Screenshot the print preview — text diagnostics hide these bugs |
| Markdown output | Export, then read the `.md` in a Markdown reader *and* in Obsidian |

## Building

The active local candidate is v1.5.11, built from the preserved published v1.5.10 script. The
v1.5.10 public package in `public_repo/` remains untouched as the prior-release snapshot. In the Arena
workspace, run the guarded question-text generator and patcher from `private_development/`; after syncing
to `bravearena`, run them from the private repository root (where `patcher/` is located):

```bash
python3 patcher/gen-question-text-v1.5.11.py
node patcher/apply-question-text-v1.5.11.js --check
node patcher/apply-question-text-v1.5.11.js
node patcher/apply-question-text-v1.5.11.js 'release-staging/Ask Brave Chat Exporter-1.5.11.js'
```

The runner defaults to `dev/` and only permits an explicit output under `release-staging/`; it does not
write to `releases/`, the public repository, or the Greasy Fork source. Run the tests in `tests/README.md`
before preparing public files. The current `release-staging/Ask Brave Chat Exporter-1.5.11.js` is a
private versioned artifact, not an upload or stable alias. When a future public release is explicitly
approved, prepare the five public root files under `public_repo/Ask-Brave-Chat-Exporter/` and the separate
versioned attachment under `public_repo/For User Only/`, preserving the v1.5.10 history. Keep exactly
two folders inside `public_repo`; copy only the five public folder contents to the public product repo.
Do not publish the private development tree or `For User Only/`. The v1.5.10 shopping/diagnostics and
finalizer commands above this workspace's historical handoff are retained in older docs, not the active
build path. Do not treat staged files as published until the public update is confirmed.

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
- **Verify and record provenance.** Mark each result as assistant-run, project-owner-reported, or
  not independently run by the assistant. “Not independently run” is not a failure and must not
  contradict an owner-reported pass. Never present a guess in the same voice as a tested fact —
  that is how ADR 0005 came to record a wrong root cause as accepted fact.
- When a guard you added for a suspected cause does not remove the symptom, treat the
  diagnosis as disproved. Do not add a second guard.
- ADRs are append-only. Supersede, never edit.

## Known constraints

- **Greasemonkey is unsupported.** Tampermonkey and Violentmonkey are supported targets. The owner reports that an earlier pre-bump question-fix candidate worked in real Brave (collapsed/expanded question equality; Sources, HTML, Reading PDF, and Print-friendly PDF). This does not certify the exact version-bumped v1.5.11 artifact or a userscript-manager update prompt. Keep owner-reported results separate from assistant-run offline tests in `docs/TEST-STATUS.md`. See ADR 0022; do not pursue a Greasemonkey bridge.
- **Headless automation gets bot-checked.** Ask Brave serves a slider CAPTCHA to automated
  submissions, so tests plant conversation state instead of creating real conversations.
  See `tests/README.md`.

## Vocabulary

If a term you want to use is not in `GLOSSARY.md`, either you are inventing language the
project does not use (reconsider) or there is a real gap (add it).
