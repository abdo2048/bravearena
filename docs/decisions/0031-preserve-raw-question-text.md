# ADR 0031 — Preserve raw question text; normalize only matching keys

- **Status:** Accepted — 2026-10-24 (owner authorized the local v1.5.11 fix)
- **Decision owner:** Project owner
- **Supersedes:** ADR 0015 only where it states that exported multiline questions are unaffected by whitespace normalization or that the lossy normalizer may serve as both export content and a matching key.

## Context

Issue #12 reports that question newlines and indentation are lost in Markdown, HTML, and PDF, and that an expanded question may export Brave's “Show less” control. In the published v1.5.10 code, `extractDomQuestions()` passed the bubble's `textContent` through `abxNormQuestion()`. That normalizer collapsed every whitespace run to one space and stripped a trailing “Show more” string, so it both destroyed formatting and handled the UI label asymmetrically.

The current export builder uses the question bubble from the live DOM as the question body. The live answer stream has no user-question event. Captured API questions remain useful for identity and answer/Sources matching, but they are not a replacement for the current visible-question body.

The project owner reports that the proposed candidate produced identical collapsed and expanded question exports, retained Sources, and rendered the question correctly in HTML, Reading PDF, and Print-friendly PDF. This is owner-reported manual validation of the pre-bump candidate, not an assistant-run browser test of the final v1.5.11 artifact.

## Decision

1. Keep exported question content raw. `abxReadQuestionText()` clones the question bubble, removes button/role controls from the clone, prefers `.user-bubble-text`, and reconstructs line breaks from text nodes, `<br>`, and the known block elements. Normalize CRLF/CR to LF; do not collapse ordinary spaces, tabs, or line breaks.
2. Use `abxNormQuestion()` only to build identity/matching keys. Apply it explicitly at live-key and conversation-selection boundaries. Never pass its lossy result into `conversation[].content`.
3. Exclude “Show more” / “Show less” controls structurally. Do not remove those words from question text with a suffix regex; they may be user-authored.
4. Keep the existing Markdown escaping and HTML `<pre>` rendering unchanged. No PDF/CSS or table-pagination behavior changes are part of this question-text patch.
5. Leave the unused `copyUserMessages()` fallback unchanged; it has no call sites in the current script.

## Verification

- `tests/test_question_text.mjs` covers raw line/indent preservation, UI-control exclusion, literal “Show more” / “Show less” retention, clone non-mutation, live-key normalization, and Markdown-source line output.
- `tests/test_visible_answers.mjs` adds a multiline question case and verifies the correct answer and Sources still match.
- The project owner reports collapsed/expanded equality and successful Sources, HTML, Reading-PDF, and Print-friendly-PDF checks on the real page with the pre-bump candidate. The exact v1.5.11 artifact still needs the owner's final local smoke test before publication.
- PDF table-header pagination remains a separate report. Repeated headers are intentional; do not suppress them globally. Investigate only if a header is stranded without a following row.

## Consequences

- The visible question retains formatting for all export formats while matching continues to use a normalized identity key.
- The prior ADR 0015 answer/Sources matching policy remains in force. This ADR records the current live export-body path and corrects only the shared-normalizer assumption.
- No commit, push, upload, Greasy Fork update, GitHub release, or issue reply is authorized or performed by this ADR.
