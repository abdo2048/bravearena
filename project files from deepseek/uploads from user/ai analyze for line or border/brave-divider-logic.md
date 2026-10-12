# The divider logic in that Brave "Ask" conversation

Source: `https://search.brave.com/ask?q=...&conversation=09ab54a7ca89a08275c9c63e8dcc9a1710b3#cIhQMUgubxrEIF_2whtM87SC5LCgok066XJIE03IicY`

How I checked it (not guessed):

1. Loaded the exact URL in headless Chromium, let it hydrate, dumped the live DOM (`rendered.html`).
2. Pulled the conversation's raw model output from the endpoint the page itself calls:
   `GET https://search.brave.com/api/tap/v1/get_current_state?id=09ab54a7ca89a08275c9c63e8dcc9a1710b3&symmetric_key=cIhQMUgubxrEIF_2whtM87SC5LCgok066XJIE03IicY&source=shared` → `state.json` (241 stream events, 5 turns; the answer text is in the `text_delta` events — it is plain Markdown, saved to `transcript.md`).
3. Read `getComputedStyle()` for every `.llm-output .heading` and every `.llm-output hr`.
4. Downloaded the one stylesheet the page uses, `https://cdn.search.brave.com/serp/v3/_app/immutable/assets/app.CpD1CvzH.css` (1,133,842 bytes) → `app.css`, and extracted the matching rules.

---

## The short answer

**The line above a heading is drawn by CSS, not by `<hr>`.**

Brave's stylesheet puts `border-top: 1px solid` on **every** heading inside an answer. The `<hr>` is the *exception* case: when the model happens to emit a Markdown `---` before a heading, the CSS deliberately switches the heading's own border **off** so you don't get two lines stacked.

So it's not "sometimes he uses `<hr>`, sometimes he uses border-top". It's always the CSS border, and the `<hr>` only shows up when the model wrote `---`, at which point the CSS steps aside and lets the `<hr>` be the line.

---

## The four CSS rules that decide it

All from `app.css` (selectors verbatim):

```css
/* 1 — DEFAULT: every heading in an answer gets the line */
.llm-output .heading{
  border-top:1px solid var(--color-divider-subtle);
  margin-top:var(--heading-separator-gap);
  padding-top:var(--heading-separator-gap);
  margin-bottom:var(--spacing-xl);
}

/* 2 — no line for the FIRST heading of the message, or a heading right after another heading */
.llm-output.first .heading:first-child,
.llm-output .heading+.heading{
  margin-top:var(--spacing-2xl);
  border-top:none;
  padding-top:0;
}

/* 3 — if the model wrote `---`, the hr IS the line, so kill the heading's border */
.llm-output hr+.heading{
  border-top:none !important;
  padding-top:0 !important;
}

/* 4 — the hr itself */
.llm-output hr{
  background:var(--color-divider-subtle);
  height:1px;
  margin:var(--spacing-4xl) 0;
  border:0;
}
```

Resolved values on this page (measured, `getComputedStyle`, root `font-size: 20px`):

| token | value | pixels |
|---|---|---|
| `--color-divider-subtle` | `#e4e4e5` (`--color-primitive-neutral-20` in light theme) | — |
| `--heading-separator-gap` | `var(--spacing-4xl)` = `2rem` | **40px** |
| `--spacing-2xl` | `1.2rem` | 24px |
| `hr` | `height:1px`, `background:#e4e4e5`, `border:0` | 1px line |

---

## Proof from the actual page

The conversation has **9 headings and only 2 `<hr>` elements** — that alone shows the line is not coming from `<hr>`.

| # | Heading (`h2.heading`) | prev sibling | `border-top` (computed) | margin-top / padding-top | Why |
|---|---|---|---|---|---|
| 1 | `1-cfrss` "CFRSS" | *(first in message)* | `0px none` | 0 / 0 | rule 2 (`.first .heading:first-child`) |
| 2 | `1-alternatives-on-free-tier-platforms-no-credit-card` | `<hr>` | `0px none` | 40px / 0 | rule 3 (`hr+.heading`) |
| 3 | `3-1-what-is-the-google-reader-api` | *(first in message)* | `0px none` | 0 / 0 | rule 2 |
| 4 | `3-2-google-reader-api-vs-fever-api` | `<hr>` | `0px none` | 40px / 0 | rule 3 |
| 5 | `4-docker-compose` | `<p>` | **`1px solid rgb(228,228,229)`** | 40px / 40px | rule 1 |
| 6 | `4-optional-auto-install-skip-web-ui` | `<pre>` | **`1px solid …`** | 40px / 40px | rule 1 |
| 7 | `4-optional-postgre-sql-instead-of-sq-lite` | `<pre>` | **`1px solid …`** | 40px / 40px | rule 1 |
| 8 | `4-exposing-to-the-internet-free-no-credit-card` | `<pre>` | **`1px solid …`** | 40px / 40px | rule 1 |
| 9 | `4-connecting-a-client` | `<blockquote>` | **`1px solid …`** | 40px / 40px | rule 1 |

`rgb(228,228,229)` = `#e4e4e5`. The two `<hr>`s sit exactly before headings 2 and 4, and both are `height:1px; background:#e4e4e5; border:0; margin:40px 0`.

The Markdown source confirms it — the model wrote `---` in only 2 of the 5 answers:

```
## CFRSS
...
**Deployment:** One-click "Deploy to Cloudflare" button...

---            <-- becomes <hr>, so the next h2 loses its border-top

## Alternatives on Free-Tier Platforms (No Credit Card)
```

```
It supports JSON and XML output.

---            <-- becomes <hr>

## 2. Google Reader API vs. Fever API
```

…and in the last answer ("write snippet code on how to deploy freshrss") there is **no `---` at all**, so all five of its h2s fall through to rule 1 and carry the CSS border.

---

## The visual difference between the two paths

They are intentionally near-identical — same 1px `#e4e4e5` line — but the rhythm differs slightly:

- **CSS border path** (no `---`): 40px above the line (`margin-top`), 40px below it (`padding-top`), then `margin-bottom: 0.8rem` (16px) down to the body text. Total gap across the line = **80px**, with the heading's own background sitting on top of the border.
- **`<hr>` path** (`---` present): `<hr>` has `margin: 2rem 0` = 40px above, 40px below, and the heading after it has `margin-top: 1.2rem` = **24px** extra. Total gap across the line = **104px**, and the line is a real element (so it can be selected, copied, or hidden by other rules — e.g. `#codebox #codebox-answer hr{display:none}` and `.inline-qa .inline-qa-answer hr{display:none}` elsewhere in the same sheet).

## Decision rule, restated

For each heading inside `.llm-output`:

1. Is it the first heading of the message? → **no line**, `margin-top: 0` (or `1.2rem` on `.first`).
2. Is the element right before it another heading (`.heading + .heading`)? → **no line**, 24px gap.
3. Is the element right before it an `<hr>`? → **no border**, the `<hr>` is the line, 24px between rule and text.
4. Anything else (paragraph, table, `pre`, blockquote, list)? → **`border-top: 1px solid #e4e4e5`** with 40px of `padding-top`.

## Extra details found in the same sheet

```css
.llm-output{ --heading-separator-gap: var(--spacing-4xl); }             /* 40px — h1/h2 */
.llm-output h3,.llm-output h4,.llm-output h5,.llm-output h6{
  --heading-separator-gap: var(--spacing-2xl); }                        /* 24px — smaller headings */
.llm-output.compact h1,.llm-output.compact h2{
  --heading-separator-gap: var(--spacing-2xl); }                        /* compact variant */
@media (width<=684px){ .llm-output{ --heading-separator-gap: var(--spacing-4xl); } }  /* mobile */

.llm-output hr:first-child{ margin-top: var(--spacing-2xl); }           /* hr at the very top */
.llm-output .heading[id]{ scroll-margin-top:40px; }                     /* TOC anchor offset */
.llm-output.first .heading:first-child[id],
.llm-output .heading+.heading[id]{ scroll-margin-top:82px; }            /* line-less headings need more offset */
```

That last pair is a nice tell: the scroll offset is bigger for the headings that *don't* get the 40px padding, which only makes sense if the padding-top is what normally pushes them down — i.e. the border is the designed default.

### To copy this pattern

```css
.answer .heading{
  border-top:1px solid var(--divider);
  margin-top:var(--gap);
  padding-top:var(--gap);
}
.answer .heading:first-child,
.answer .heading+.heading{ border-top:0; padding-top:0; margin-top:1.2rem; }
.answer hr+.heading{ border-top:0 !important; padding-top:0 !important; }
.answer hr{ height:1px; border:0; background:var(--divider); margin:var(--gap) 0; }
```
