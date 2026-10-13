# Playbook — Diagnostic-first

The project's core debugging rule.

## The rule

**Do not patch based on a description of a bug.** Ask the reporter for a
diagnostic snippet that captures the runtime state. Read the actual output.
Then decide the fix.

## Why

Every speculative fix costs a release cycle. If the hypothesis is wrong, you
ship nothing and learn nothing. If the hypothesis is right, you ship a fix
for a slightly different bug than the one that exists.

A diagnostic snippet closes the gap between "what the user sees" and "what
the code does". It's cheap — one paste, one console output — and it turns
guessing into observation.

## The exception

Fixes that are safe by construction can ship alongside a diagnostic. These
are changes that cannot make anything worse:

- Pure `try/catch` additions
- Delayed timers (`setTimeout`)
- Observer guards (add a `MutationObserver` that reacts to a removal)
- Detection that logs and continues

For these, ship the fix with a diagnostic log and validate the outcome with
the reporter's confirmation.

## What a good diagnostic snippet does

- Runs in the browser's DevTools console.
- Does nothing destructive.
- Captures exactly the state the maintainer needs.
- Prints in a shape the maintainer can read at a glance.
- Is short enough that the reporter will actually paste it.

## Where snippets live

`docs/diagnostics.md`. One section per bug class. When a new class appears,
add a section with:

- The hypothesis.
- When to run (which page, what state).
- The snippet.
- What to look for in the output.

## When to skip the diagnostic

Only two cases:

1. The bug is trivially reproducible and self-evident (a typo in the code,
   a broken selector that `outerHTML` immediately shows).
2. The bug is in a subsystem you've just built and can test yourself.

Otherwise, ask for the snippet.
