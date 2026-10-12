# 0003 — Callout question format replaces the divider

**Status:** Accepted (2026-09). Supersedes the divider format used through v1.5.1.

## Context

Two requirements for the Markdown export's question section:

1. Distinguish questions from answers visually when scrolling.
2. Preserve whatever the user typed, including markdown syntax, without
   breaking the surrounding document.

The v1.2–v1.5.1 format was an emoji divider:

```

◤━━━━━━ Q1 ━━━━━◥
question text
◣━━━━━━ Q1 ━━━━━◢

```

This satisfies requirement 1 — the dividers are visible on any Markdown
reader. It does not satisfy requirement 2, because questions frequently
contain Markdown syntax (`>` quotes, `*` emphasis, `` ` `` code, nested
`>` blockquotes) and the plain-text question content mixed with that syntax
breaks the parser's expectation about where the question ends.

Wrapping the question in a blockquote (`> question`) fails on CommonMark's
"lazy continuation" rule: a line with fewer `>` markers is treated as a
continuation of the deepest paragraph, so a nested `>>` inside the question
swallows the following line.

Wrapping in `<details>` works structurally but is not a "box" visually.

## Decision

Use the Obsidian callout syntax:

```

> [!question] Q1
> 
> question text, each line prefixed with `> `

```

Escape the question content with `escapeForMarkdownQuote()` — a small
function that backslash-escapes every CommonMark-significant character
(`\`, `` ` ``, `*`, `_`, `[`, `]`, `<`, `>`, `&`), and every line-leading
marker (`>`, `#`, `+`, `-`, digits followed by `.`).

The result renders as a styled callout in Obsidian, a plain blockquote in
other Markdown readers, and never breaks the surrounding document because
the escaping is mechanical.

## Consequence

- Obsidian users get the styled "question" callout.
- Every other reader gets a plain blockquote with `[!question] Q1` as a
  semantic label.
- The escaping covers the entire CommonMark spec — no case-by-case fixes.
- The divider format is deprecated in v1.5.3 but kept as a term in
  `GLOSSARY.md` because older exports use it.
