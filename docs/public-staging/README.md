# Staging for the public repo (`abdo2048/Ask-Brave-Chat-Exporter`)

Files here are ready to copy into the public repo. They are **not** the public repo — nothing
here is live until it is pushed there.

Decisions behind this set: `docs/playbooks/public-repo.md`.

## What to copy

| From here | To there | Note |
|---|---|---|
| `CHANGELOG.md` | `CHANGELOG.md` | New file. The public repo has none today. |
| `TECHNICAL.md` | `TECHNICAL.md` | **Overwrites** the existing one. This is the private `docs/TECHNICAL.md` with the ADR cross-references removed — the public repo already ships a `TECHNICAL.md`, and this keeps the two in step instead of letting them drift. |
| `.github/ISSUE_TEMPLATE/bug_report.yml` | `.github/ISSUE_TEMPLATE/bug_report.yml` | New file. YAML parses; 12 fields. |

## What NOT to touch

- **`README.md`** — it has the owner's screenshots, video and voice. Do not regenerate it.
  If anything needs adding, propose a specific diff.
- **`LICENSE`** — already CC0 1.0 Universal, matching the GitHub repo setting. Adding a
  second declaration would create a conflict, not clarity.
- **`Ask Brave Chat Exporter v1.2.js`, `Ask Brave Chat Exporter-1.5.2.js`** — see below.

## Worth deciding before publishing 1.5.6

**Test builds are distributed as GitHub attachments, not raw repo links.** The README's
current test link points at
`github.com/user-attachments/files/33336428/Ask.Brave.Chat.Exporter-1.5.5.user.js`.

That works for a test build, but an attachment **cannot auto-update** — every user has to
re-download manually each time, which is exactly why "please install this version before you
open an issue" is needed at all. A raw link to a stable filename would let Tampermonkey and
Violentmonkey update on their own.

Separately, the two old versioned `.js` files tracked at the repo root are dead weight: they
are not what anyone installs, and they are the only files in the repo that suggest
version-in-filename is the convention. Suggest moving them to GitHub Releases as attachments
and deleting the tracked copies — but that is the owner's call, and it rewrites public
history's file list, so it needs a deliberate decision.

## Verification done on this staging set

- `TECHNICAL.md`: scanned for residual private references (`ADR`, `evidence/`, `patcher/`,
  `bravearena`) → **none**.
- `bug_report.yml`: parsed with `yaml.safe_load` → **12 body fields, no errors**.
- `CHANGELOG.md`: entries cross-checked against the shipped patch groups, not written from
  memory.
