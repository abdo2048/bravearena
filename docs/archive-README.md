# docs/

Reference material for the Ask Brave Chat Exporter project. The router that
tells you what to read in what order is at the repo root: [`AGENTS.md`](../AGENTS.md).

## Files

| File | What it is | Change cadence |
|---|---|---|
| **STATE.md** | Where the project is right now. Current version, open issues, what's next. | Every release |
| **TECHNICAL.md** | How the capture pipeline works. Endpoints, event grammar, DOM structure, print rules. | When the pipeline changes |
| **diagnostics.md** | Console snippets reporters run to give maintainers evidence. | When a new bug class appears |

## Directories

| Directory | What lives there |
|---|---|
| **decisions/** | ADRs. One file per decision. Append-only; supersede rather than edit. |
| **playbooks/** | Runbooks. "How to do X" for repeatable processes (release, triage, diagnostics). |
| **archive/** | Frozen historical material. Kept for reference; not maintained. |

## When to add a file

- **A decision you might reverse** → a new ADR in `decisions/`.
- **A process you'll repeat** → a new playbook in `playbooks/`.
- **A bug class with a repeatable diagnostic** → a section in `diagnostics.md`.
- **A live state change** → edit `STATE.md` in place.

Never edit an ADR once written. To overturn a decision, write a new ADR that
supersedes the old one (name it in the new ADR's header, and add a
`Status: superseded by NNNN` line to the old file's first line).
