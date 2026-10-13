# 0010 — Table fidelity: no synthetic first-column bold, no header capitalization

**Status:** Accepted (2026-10-12)

## Context

The HTML export applied two rules the source conversation did not contain:

1. `tbody td:first-child { font-weight: 600; }` — every first column was
   made bold regardless of what Brave's original table showed.
2. `thead th { text-transform: uppercase; }` — headers were rendered in
   all-caps regardless of the original header text.

This produced visible inconsistency between exports of the same tone:

- In the "how-many-cookies…" conversation, a table under
  *"2. Google Reader API vs. Fever API"* had a genuinely bold first
  column in the original conversation. Our synthetic bold **stacked** on
  top of the real one — the double-bold looked heavier than any other
  table in the document.
- A different table under *"If cross-device or cross-app sync matters…"*
  had **no** bold in the original; our synthetic bold made it stand out
  in the export even though the conversation did not.
- Brave's own header case is mixed ("Project", "What it does"); uppercasing
  erased that.

## Principle

The exporter's job is fidelity, not improvement. If a style exists in the
original conversation, export it as-is. If it does not, do not invent it.
Decoration choices (which column is emphasized, how headers read) belong
to the content author — Brave's model — not to the export theme.

## Decision

- Remove `tbody td:first-child { font-weight: 600; }`. Bold appears in a
  first column only when the source markdown (`**…**` in that cell) says so.
- Remove `text-transform: uppercase` from `thead th`. Header text is
  exported exactly as written in the conversation.

Both changes are in the HTML export's theme block only — the Markdown
output is unaffected (it never added these styles).

## Consequence

- Tables look consistent with one another across exports of the same
  conversation, and match the original conversation's emphasis.
- Exports where the synthetic bold was masking a missing source bold will
  now show plain first columns. This is the intended fidelity trade, not
  a regression.
- No dark-mode or print paths are affected; both inherit from the same
  theme block and neither reference the removed rules.
