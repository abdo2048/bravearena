# Plans

Proposals awaiting owner review. **Nothing here is implemented** — each doc is a
plan with measured evidence and open decisions. When a plan is approved and
shipped, move its decisions into `docs/decisions/` as an ADR and delete or mark
the plan as done.

| Plan | Subject | Status |
|---|---|---|
| `type-system.md` | Consistent type scale + master slider + **print scale** | Decisions taken; 2 items need ruling (§3.1, §6) |
| `export-dialog-ux.md` | Export dialog UI/UX findings | Decisions taken |
| `print-and-pdf.md` | Print issues + two PDF modes | Decisions taken; 3 items need ruling (§6) |
| `html-style-guide.md` | Style/design guidelines system | Superseded — **written as `docs/STYLE.md`** |

`docs/STYLE.md` is the delivered style guide and is **public-safe** (verified: no
private paths, no ADR references). It belongs in `docs/public-staging/` when the
public repo is updated.

Tools used to gather the evidence live in `tools/` (`measure_type.py`,
`capture_ui.py`) so any claim here can be re-measured rather than trusted.
