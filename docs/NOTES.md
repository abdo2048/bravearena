# Notes — bugs, deferred work, and ideas

A running log. Anything noticed but not yet promoted to an ADR or a patch lives here.
Newest first within each section. When something gets done, move it out and say where it went.

Legend: **[bug]** broken now · **[risk]** works but fragile · **[ux]** user-facing polish ·
**[idea]** enhancement · **[chore]** repo/process

---

## Open

### [bug] `__unknown__` conversations are captured but unrecoverable

When the conversation id cannot be parsed from the request URL, `abxConv()` files everything
under `'__unknown__'`. Those turns have `question: null`, so `abxRelevantConversations()` can
never match them and their answers are dropped. v1.5.6 makes this *visible* (a
`console.warn`), which is the right first step, but the data is still lost.

Seen in the wild — a user's own console output showed a `__unknown__` bucket holding three
complete answers.

Two things to do: (a) find out *why* the id parse fails — that is the real bug; (b) consider
matching `__unknown__` by turn count when exactly one unmatched bucket and one page exist.
(a) before (b).

### [bug] h1/h3/h4 anchor ids are not deduplicated

`abxUniqueSlug()` only runs for `depth === 2`, because that is the only level the TOC links.
Two identical h3s in one answer still collide on one id. Not user-visible today (nothing
links to them), but it will become visible the moment the TOC grows h3 support — and that is
a reasonable thing to want for long answers.

### [risk] The scrollspy measures `offsetTop`, which is `offsetParent`-relative

`updateActiveTOC()` compares `sections[i].offsetTop` against a document scroll position.
Today this is correct only because no ancestor of `.answer` is positioned — I checked:
`.question`, `.code-wrapper` and `.table-outer` are `position: relative`, but `.container`,
`.main-content` and `.answer` are not. If anyone ever adds `position: relative` to
`.main-content`, every offset silently shifts and the highlighter breaks again — with no
error. Worth switching to `getBoundingClientRect().top + scrollY`, which is
`offsetParent`-independent, or at minimum adding a comment and a test.

### [risk] The Export button's MutationObserver runs on every DOM mutation

`abxInstallButtonGuard` (ADR 0005) observes `document.documentElement` with `subtree: true`
and calls `document.getElementById` + `getComputedStyle(document.body)` on every mutation.
On a streaming Svelte page that is a lot of forced style recalculations. It is not currently
a reported problem, and ADR 0014 means the button no longer *needs* the guard to survive —
but removing the guard is a behaviour change that needs its own test. Candidate for a
follow-up: keep the guard, debounce it.

### [risk] `revokeObjectURL` delay is a fixed 60 s

The fix for public issue #8. A user who leaves the Save dialog open longer than a minute hits
the original bug again. Cheap hardening: also revoke on `pagehide`, and revoke the previous
blob when a new export starts.

### [ux] TOC lists only h2

`generateTOCHTML()` used to call `extractH2Headers()`; v1.5.6 removed that function and now
reuses the renderer's recorded ids, but still only records `depth === 2`. Long answers with
h3 subsections get no sub-entries. Probably worth adding, with h3 indented — but it is a
visible change, so it needs the owner's call.

### [ux] Question text still renders larger and bolder than h2

v1.5.6 gave the question its own token (`--text-scale-question`) but deliberately kept the
old value, so it is still **24.8px at weight 700** against h2's **22px at weight 600**. The
plumbing is fixed; the design decision is pending. See Typography below.

### [ux] Line length is ~100 characters

`--container-max: 1000px` with `4rem` padding leaves ~900px of text. At 18px Inter that is
roughly 100 characters per line; comfortable reading is 60–75. `.answer { max-width: 70ch }`
is a one-line change and probably does more for readability than any font size. Needs owner
sign-off because it visibly narrows the page.

### [idea] Typography redesign (needs an ADR + owner sign-off)

Draft, deliberately not implemented:

- Derive every size from `--text-scale-base` via named factors; `--f-answer` /
  `--f-heading` / `--f-question` become the three sliders.
- Proposed scale at an 18px base: h1 34 / h2 25 / h3 21.1 / body 18 / question 17.1 /
  small 15.1. Non-uniform on purpose — a document with frequent h2s needs a tighter h2:h3
  step than a pure modular ratio gives.
- Question drops to ~17.1px at weight 600 (below body text, above meta).
- Add `.answer { max-width: 70ch }`.
- Six ordered steps: introduce tokens without changing appearance → re-point h2/h3 → fix the
  question → move `.question-text` off `--text-scale-h3` → add `70ch` → rewire
  `buildFontOverridesCSS()` to emit factors instead of `px !important`.
- Only step 5 is a visible opinion; keep it in its own commit.

For the record: **WCAG sets no minimum font size.** 16px is convention from ad-density
layouts, not accessibility. 18px is correct for a reading document. Its actual text rules are
1.4.3 contrast, 1.4.4 survive 200% zoom, 1.4.12 survive user spacing overrides — the last two
should be added to the release checklist.

### [idea] Screenshot-diff test for the exported HTML

The two invariants most likely to regress silently are light/dark correctness and mobile
layout. Both are visual, and text diagnostics hide them. A Playwright screenshot test
rendering a fixture export at 375px and 1400px in both colour schemes would enforce them
mechanically. Highest-value test not yet written.

### [idea] Ship captured API payloads as fixtures

The interception code already sees `get_current_state` responses. Dumping one per interesting
conversation into `tests/fixtures/` would make the whole export pipeline testable offline —
no bot-check, no network, fully reproducible. Would also let the Markdown and HTML generators
be tested without a browser at all.

### [chore] `docs/TECHNICAL.md` was missing for at least one session

`AGENTS.md` and `docs/STATE.md` both listed it as reading items 2 and 3, and it did not exist
anywhere in the repo (only in the public repo, at a different path). A router whose first
destinations are dead ends is worse than no router, because the model trusts it and stops
looking. Now restored, and `docs/playbooks/release.md` runs a link check.

### [chore] `evidence/` needs a README

The artifacts there are cited by ADRs but nothing explains what each one is or how it was
captured. `evidence/divider-analysis/` in particular is the entire basis for ADR 0013 and
should say so.

### [chore] Two files named `Ask Brave Chat Exporter-1.5.4.user.js`

One was at the repo root, one under the old `build/`. Both are now in
`archive/legacy-builds/` (the root copy is suffixed `.root-copy`). Confirm they are identical
before deleting either.

## Done — moved out of this file

- **Export button never created at document-start** → ADR 0014, v1.5.6.
- **Questions taken from the DOM instead of the API** → ADR 0015, v1.5.6.
- **Two slug functions breaking TOC links and the scrollspy** → ADR 0016, v1.5.6.
- **Dead font sliders** → ADR 0017, v1.5.6 (plumbing only; the redesign is still open above).
- **ADR 0007 had AI-tool artifacts committed into it** (`</BDS:create_file>` and an embedded
  copy of ADR 0008) → cleaned 2026-10-13.
- **`build/_recovered.pkl` and three copies of 1.5.4** → removed / archived 2026-10-13.
