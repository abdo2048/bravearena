# Playbook — Bug triage

How to respond to a bug report. The project rule is **diagnostic-first**.

## Reading order

1. Identify the affected subsystem (capture / export / UI / manager).
2. Check `docs/STATE.md` — is the report about a known constraint or an unsupported
   userscript manager? Greasemonkey is outside the supported scope (ADR 0022).
3. Check `docs/decisions/` — was a related decision already made?
4. Read the current code path in `Ask Brave Chat Exporter-<version>.js`.

## Response template

For every non-trivial bug report, respond with:

1. **Acknowledge** the report — short, specific.
2. **Hypothesis** — what you suspect, in one or two sentences. Say it's a
   hypothesis.
3. **Diagnostic snippet** — a self-contained console script for the
   reporter to run. See `docs/diagnostics.md` for existing snippets; add a
   new one if the bug is a new class.
4. **What the output means** — tell the reporter what to look for and what
   each outcome would indicate.

Do **not** propose a fix before seeing the diagnostic output, unless the
fix is safe-by-construction (pure try/catch, delayed timers, observer
guards). Those can ship alongside the diagnostic.

## After the reporter returns the output

Two paths:

- **Root cause identified.** Write a minimal reproduction. Decide the fix.
  Write the fix. Test in the affected environment if possible.
- **Root cause unclear.** Ask for a second snippet that narrows the
  possibilities. Never guess.

## Closing the issue

When the fix ships, close with a comment that:

1. Names the version that fixes it.
2. Explains the root cause in one paragraph.
3. Tells the reporter how to verify (usually: install the new version,
   repeat the reproduction steps).
4. Thanks them.

## When the bug is a known constraint

Some reports may concern unsupported environments or upstream constraints. Do not imply that
an unsupported manager is a defect the project promises to fix. Close with:

1. A one-paragraph explanation of the constraint.
2. A pointer to the ADR or the diagnostics file that documents it.
3. A workaround or a suggestion for the user.

Do not reopen a constraint that has already been decided. If the situation
has genuinely changed, write a new ADR that supersedes the old one.
