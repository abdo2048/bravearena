# Notes for agents working on this project

A router file. Read what you need, in this order. Do not duplicate content here.

## Reading order

1. **`docs/STATE.md`** — where the project is, what's in flight, what's next.
2. **`docs/TECHNICAL.md`** — how the capture pipeline works.
3. **`GLOSSARY.md`** — domain vocabulary; use these terms exactly.
4. **`README.md`** — user-facing docs.
5. **`docs/diagnostics.md`** — user-run snippets for bug reports.

When you need to make a decision, check **`docs/decisions/`** first — the
reasoning behind earlier choices lives there.

When you need to ship a change, read **`docs/playbooks/release.md`** first.

When you need to answer a bug report, read **`docs/playbooks/bug-triage.md`**
and **`docs/playbooks/diagnostic-first.md`** first.

## Before editing

| Touching | Do this first |
|---|---|
| Capture pipeline or export generators | Read `docs/TECHNICAL.md` |
| Print CSS | Screenshot the print preview — text diagnostics hide the bugs |
| DOM selectors | Run `outerHTML` and paste the real structure (Svelte classes change) |
| Markdown output | Export, then read the `.md` in a Markdown reader and in Obsidian |
| HTML output | Export, then open the `.html` and check lists, tables, and print |

## Before shipping

See `docs/playbooks/release.md`. The short version:

- Bump `@version` in the userscript header.
- Save the previous `.user.js` (backup).
- Run the tests in `docs/STATE.md` § Testing.
- Update `docs/STATE.md` if the phase state changed.

## Rules

- Split the NDJSON stream on `\n`, not `\n\n`.
- Key events by `ctx.convId` (stream URL), not `evt.conversation`.
- Inject `inline_entity` names into the answer.
- Tap the clipboard write side; never read it.
- Use `ReadableStream.tee()` for streaming responses, not `res.clone()`.
- Keep table rows intact (`tr { break-inside: avoid }`), never the table.
- Any CSS reset must restore `ol, ul` padding; see ADR 0006.

## Known constraints

- **Greasemonkey is partial support.** API capture can't be installed on
  Brave because the CSP blocks the eval Firefox needs to bridge
  Greasemonkey's sandbox into the page realm. Users should use Tampermonkey
  or Violentmonkey. Do not re-attempt a Greasemonkey bridge without a
  verified page-realm injection path — three approaches have been tried and
  all fail. See `docs/decisions/0004-greasemonkey-partial-support.md`.

## Vocabulary

If a term you use is not in `GLOSSARY.md`, either you're inventing language
the project doesn't use (reconsider) or there's a real gap (add it — use
`domain-modeling` if you have the skill available).
