# Plans

These documents contain a mix of approved implementation decisions, implementation notes, and proposals awaiting owner review. Check `docs/STATE.md` and the newest ADR for the current status; a plan heading alone does not mean the work is shipped.

| Plan | Subject | Status |
|---|---|---|
| `type-system.md` | Consistent type scale, role sliders, and print scale | Originated in the unpublished v1.5.7 build; retained in final local v1.5.9. The 0.92 code print factor was selected after PDF review (ADR 0019). |
| `export-dialog-ux.md` | Export dialog UI/UX findings, theme control, and combined format selector | Approved refinements consolidated in final local v1.5.9; the v1.5.8 draft remains private history. PDF profiles are conditional. |
| `print-and-pdf.md` | Print styles, PDF profiles, clickable contents, and pagination | Features from the unpublished v1.5.8 draft are consolidated in final local v1.5.9; see the plan for test provenance. |
| `theme-consistency.md` | Light/dark audit and Nord-inspired proposal | Nord code theme and targeted contrast fixes originated in unpublished v1.5.7 and remain in final local v1.5.9; wider Nord page recolor remains unapproved. |
| `html-style-guide.md` | Style/design guidelines system | Superseded — written as `docs/STYLE.md` |

`docs/STYLE.md` is the delivered style guide and is **public-safe** (verified: no private paths, no ADR references). It belongs in `docs/public-staging/` when the public repo is updated.

Tools used to gather evidence live in `tools/` (`measure_type.py`, `capture_ui.py`) so claims can be re-measured rather than trusted.
