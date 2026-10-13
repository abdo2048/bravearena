# 0012 — Divider lines before h2: fidelity to Brave's rendering, not to remembered intent

**Status:** Superseded by 0013 (2026-10-12). Its "upstream variance, no fix" conclusion was wrong — the line is drawn by CSS `border-top` on the heading itself, not by `<hr>`, and is faithfully imitable in our export. This file is kept for the reasoning record only.

## Context

The user compared an export against the original conversation and found
lines present before some h2s on the Brave page but missing from the
exported HTML (e.g. before `Docker Compose` and `Optional: Auto-install
(skip web UI)` in the how-many-cookies / FreshRSS conversation). The
original assumption, carried over from ADR 0010 and from the user's own
`line.png` observation, was that Brave reliably draws a line before each
h2 that *separates a previous unrelated section*, and our exporter was
dropping some of them.

A diagnostic capture (`tools/hr-capture.js`, result in
`uploads from user/hr-capture-result.json`) was run against the live
conversation to find out where those lines live in Brave's DOM.

## Evidence

Two answers in the conversation (indices 1 and 3) contain h2s that do
have a real line before them. Their `prevSiblings[0].tag` is literally
`HR`:

- `Alternatives on Free-Tier Platforms (No Credit Card)` — prev = `HR`
- `2. Google Reader API vs. Fever API` — prev = `HR`

These are exported correctly and unchanged since ADR 0010.

Every h2 in answer 4, where the missing lines were reported, has **no
`HR` in its sibling chain at all**:

| Heading | previous sibling |
|---|---|
| `Docker Compose` | `P` (paragraph, no pseudo-element/border tricks) |
| `Optional: Auto-install (skip web UI)` | `P` |
| `Optional: PostgreSQL instead of SQLite` | `PRE` |
| `Exposing to the internet (free, no credit card)` | `PRE` |
| `Connecting a client` | `BLOCKQUOTE` |

All pseudo-element and pseudo-border checks on these previous siblings
come back `none` — Brave is not painting a divider with
`::before`/`::after`, background gradients, or borders either. **The page
itself does not render a line before these h2s.** The same holds in the
`.md` source Brave's own Copy button produces for this answer (`---`
appears only before the same two headings that have `<hr>` in the DOM,
plus the Q&A separators our exporter adds itself).

## Root cause

The lines the user remembered were never rendered by Brave for this
answer — they were real in *other* answers of the same conversation and
in a screenshot from an earlier stage, which led to the (reasonable but
wrong) generalization "Brave puts a line before every new-topic h2."
Brave's model simply didn't emit `---` before those headings in this
particular answer. There is no bug in the exporter and no rule Brave
implements that we fail to copy: **what Brave shows is what Brave
shows**, and our export already matches it exactly.

## Decision

1. **No code change.** v1.5.5's rule (ADR 0010) stands: a line appears
   before a heading only when the source markdown contains a real `---`,
   and it is styled in Brave's divider color. This is faithful to the
   page.
2. **Do not synthesize lines** based on heuristics ("new topic", "after
   N paragraphs", "h2 after a `PRE`"). There is no such rule in Brave to
   copy, and inventing one would put lines on the page that Brave does
   not draw — the opposite of the fidelity principle in ADR 0010.
3. Close the report as **upstream variance**: whether a divider exists
   before a given h2 depends on what the model emitted for that
   particular answer.

## Consequence

- Exports of this conversation will keep showing lines only before
  `Alternatives…` and `2. Google Reader API vs. Fever API` — same as the
  live page.
- If a future conversation shows a line in Brave's UI that the export
  lacks, re-run `tools/hr-capture.js` on that page and compare: if the
  line's source is an `HR` in Brave's DOM, and it still fails to appear
  in our export, that would be a genuine capture bug worth fixing. The
  tool is the gate for any future report of this class.
