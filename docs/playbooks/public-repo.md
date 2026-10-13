# Playbook: the public repo (`abdo2048/Ask-Brave-Chat-Exporter`)

The development repo (`bravearena`) and the public repo serve different audiences and
should hold different things.

**Rule:** the public repo contains what a *user* needs to install the script and report a
problem, plus what a *contributor* needs to make a small change. Everything else — the
patcher, the evidence, the diagnostic logs, the ADR trail — stays private.

---

## Include

| Path | Why |
|---|---|
| `Ask Brave Chat Exporter.user.js` | The script. **No version in the filename** — update-in-place is what makes Tampermonkey/Violentmonkey auto-update work. This is ADR 0008. |
| `README.md` | Install steps, what it does, the three managers' support status, how to report an issue. |
| `INSTALL.md` | Only if the README's install section grows past ~20 lines. |
| `CHANGELOG.md` | User-facing only: what changed and what to expect. No patch-entry names, no ADR numbers. |
| `LICENSE` | Pick one. Right now there is none, which legally means "all rights reserved" — contributors cannot submit anything. |
| `SECURITY.md` | Only if the script ever handles credentials. It does not today; skip it and say why if asked. |
| `.github/ISSUE_TEMPLATE/bug_report.yml` | **High value.** Issue #10 took several rounds because the report lacked the manager, version, and console output. A structured form collects those up front. |
| `screenshots/` | 2–4 images for the README: the button, the export dialog, a light-mode export, a dark-mode export. |

## Exclude

| Item | Why |
|---|---|
| `patcher/`, `build/`, `releases/` | Internal build tooling. Nobody installing the script needs it, and it advertises that releases are produced by regex surgery on the previous version. |
| `evidence/`, chat logs, NDJSON captures | Contain **real conversation content** from live sessions. Not the owner's data alone — it includes the AI answers and, in some captures, other users' URLs. |
| `docs/decisions/`, `docs/handoff/`, `AGENTS.md` | Written for an AI taking over the private repo. They read as internal process notes and will confuse contributors. |
| `tests/` | Playwright, a Chromium download, `LD_LIBRARY_PATH` hacks and a hand-built userscript host. Too much setup for a public contributor to run, and a failing-looking test suite is worse than none. **Revisit if a real contributor appears.** |
| `docs/TECHNICAL.md` | Borderline. It is genuinely useful and already written. **Recommend including it**, trimmed of anything that references private paths — it answers "how does this actually work" for anyone curious, and that is a reasonable public question. |

## Decisions taken (2026-10-13)

- **License: CC0-1.0, already set in the GitHub repo settings.** Do not add a `LICENSE` file
  — a file and a settings declaration that disagree is worse than either alone.
- **`TECHNICAL.md` goes public**, trimmed of private paths (`evidence/…`, `patcher/…`,
  `docs/decisions/…`). It answers "how does this actually work", which is a fair public
  question.
- **`tests/` stays private.**
- **Typography redesign: deferred.** The owner declined both the line-length fix and the full
  round. v1.5.6 is a zero-visual-change release and stays that way. Re-propose only with a
  plan. The draft remains in `docs/NOTES.md`.

## Open questions for the owner

1. **Versioned filenames on the public repo** would break auto-update for every existing
   user. If a versioned copy is wanted for reference, put it in GitHub Releases as an
   attachment, not as a tracked file.

---

## Bug report template

Save as `.github/ISSUE_TEMPLATE/bug_report.yml`. Fields chosen because these are exactly the
things that were missing from issue #10 and cost several rounds to establish.

```yaml
name: Bug report
description: Something isn't working
labels: [bug]
body:
  - type: input
    id: version
    attributes:
      label: Script version
      description: Shown in the Export dialog's title bar, e.g. "1.5.6"
    validations: { required: true }
  - type: dropdown
    id: manager
    attributes:
      label: Userscript manager
      options: [Tampermonkey, Violentmonkey, Greasemonkey, Other]
    validations: { required: true }
  - type: input
    id: manager-version
    attributes:
      label: Manager version
      description: Tampermonkey/Violentmonkey settings page
    validations: { required: true }
  - type: dropdown
    id: browser
    attributes:
      label: Browser
      options: [Brave, Chrome, Edge, Firefox, Other]
    validations: { required: true }
  - type: dropdown
    id: os
    attributes:
      label: Operating system
      options: [Windows, macOS, Linux, Android, iOS, Other]
    validations: { required: true }
  - type: textarea
    id: expected
    attributes:
      label: What did you expect to happen?
    validations: { required: true }
  - type: textarea
    id: actual
    attributes:
      label: What happened instead?
    validations: { required: true }
  - type: textarea
    id: steps
    attributes:
      label: Steps to reproduce
      description: Include the Ask Brave URL if it is a specific conversation
    validations: { required: true }
  - type: textarea
    id: console
    attributes:
      label: Console output
      description: F12 -> Console. Paste everything, including anything in red.
      render: text
    validations: { required: true }
  - type: textarea
    id: extra
    attributes:
      label: Anything else
      description: Other extensions installed, ad blockers, VPN, Brave Shields settings
```

That last field matters: Brave Shields and other extensions change CSP behaviour, which is
directly relevant to how the userscript can run.
