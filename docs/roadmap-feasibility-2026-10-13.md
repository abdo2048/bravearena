# Roadmap feasibility — findings from live probing (2026-10-13)

Probed against the live Brave Ask API from the sandbox, read-only GET/POST on
already-shared public conversations. Nothing was created or mutated.

These findings **correct an assumption in `TECHNICAL.md` §2.1 and the public
README roadmap** (the "Standalone Converter" deferral rationale). See below.

## 1. `get_current_state?source=shared` needs no HMAC and no auth

```
GET /api/tap/v1/get_current_state?id=<conversation>&symmetric_key=<key>&source=shared
```

| Probe | Result |
|---|---|
| correct `id` + `key` | **HTTP 200**, full replay (241 events / 352 events) |
| correct `id` + **wrong** key | HTTP 404 (Brave's own not-found page) |
| correct `id`, **no** key | HTTP 404 |
| no cookies, no `sig`, no `nonce` | **works anyway** |

**No `sig` and no `nonce` on this path.** `TECHNICAL.md` §2.1 says "All requests
carry a per-conversation `symmetric_key` and per-request `nonce` + `sig` (HMAC)"
— that is true of `/stream`, `/new`, `/run_tool`, but **not** of
`get_current_state?source=shared`. The captured URL in
`evidence/divider-analysis/brave-divider-logic.md` has no `sig`/`nonce` either,
which corroborates this.

At the time of this 2026-10-13 note, the README deferred **Standalone Converter** based on research into retrieving shared conversations. The current converter scope is recorded below.

## Current converter scope — 2026-10-22

The standalone converter accepts any supplied Markdown file, whether produced by this exporter or another source, and renders it as standalone HTML using the Ask Brave Chat Exporter theme. It can include only information present in the Markdown input. Whether it is a separate program or an import feature remains a product and packaging decision.

## 2. The `symmetric_key` is the `#` fragment of the share URL

```
https://search.brave.com/ask?q=...&conversation=<id>#<key>
                                                   ^^^^ fragment = symmetric_key
```

That is exactly why a shared link opens without login. Confirmed in
`evidence/README.md` and reproduced here.

**Open question, not settled:** the *same* key (`cIhQMUgu…`) opened **two
different** conversation ids (`09ab54a7…` and `09acdce1…`). `TECHNICAL.md` §8.6
says "Every page load gets a new `symmetric_key`. Don't cache or hardcode." Both
can be true if §8.6 is talking about the live-stream key while the share-fragment
key is derived more loosely — but two samples is not enough to claim either way.
**Do not build on "one key opens many" until this is tested with more pairs.**

## 3. `has_current_state` takes a batch

```
POST /api/tap/v1/has_current_state
Content-Type: application/json
{"ids":["<id1>","<id2>"]}
-> {"<id1>":true,"<id2>":true}      HTTP 200
```

This is exactly the preflight a bulk exporter wants: ask which ids are still
fetchable before spending rate limit on them. Verified with a 2-id batch.

## 4. Rate limiting is the main design constraint

After ~5 requests in quick succession: **HTTP 429 Too Many Requests**.

- Recovers after a **~75 s cooldown** (measured: 429 → 75 s sleep → 200).
- Served via CloudFront (`x-amz-cf-pop`, `x-cache: Miss from cloudfront`).
- **No `Retry-After` header** — the client must use its own backoff.

Any bulk export must therefore be **sequential with pacing**, not parallel, and
must be **resumable** (a 50-conversation run that dies at #37 must not restart
at #1).

## 5. Full turn reconstruction works — questions are in `user.query`, not `text`

Reconstructed both conversations end to end from the replay alone:

| | events | turns | all questions non-empty | answer chars |
|---|---|---|---|---|
| conv A (`09ab54a7…`) | 241 | 5 | yes | 10,655 |
| conv B (`09acdce1…`) | 352 | 6 | yes | 19,500 |

Field mapping that matters:

- **question** = `event.query` on `type:"user"` events — **not** `event.text`
- **answer** = concatenation of `text_delta` / `text_start` `.text`

Conv B's turn 6 is the 612-char long question from public issue #11, and it
survives intact through `query`. This independently confirms the v1.5.6 patch 08
decision to prefer API questions over DOM questions.

The replay also carries `augment_with_inline_citation`, `inline_entity`, `rag`,
`tool_use` — i.e. sources come along for free, same as the live path.

## 6. No conversation-list endpoint found

Probed `list_conversations`, `get_conversations`, `history` — all **404**.

The live DOM *does* contain a history UI (`.sidebar-history`,
`.ask-left-history-info`) with conversation **titles**, but no conversation ids
are present in the pre-hydration DOM dump. So a bulk list must come from
somewhere else — see the options in the feasibility note below.

---

# Feasibility assessment

## Share URL Integration — **very high, nearly free**

The URL is already in `location.search` + `location.hash`; the script already
reads `?conversation=` (patch 08 region). Emitting it into the export header is
small and low-risk.

**One thing to decide first:** the `#fragment` is the *read key*. Putting the
full URL in an export means the export file carries the capability to re-read
that conversation. Options: include it verbatim (most useful), strip the
fragment (safer, but the link then 404s), or include it behind a click. This is
a product decision, not a technical one — **it needs the owner's call.**

## Editable HTML Metadata — **high**

The export is already a self-contained HTML file. A small inline editor
(`contenteditable` on the title, a metadata panel) is straightforward.

The honest constraint: **a `.html` file cannot write itself back to disk.** So
"edit" really means *edit, then re-download* — or edit purely for
view/print. Worth scoping as "edit + re-export" rather than "edit in place".

Depends on Share URL Integration landing first (the share URL is a metadata
field), so it should sequence after.

## Bulk Export — **high, but only for share URLs, and it needs three decisions**

Technically the fetch side is now proven (§1–§5). What is genuinely missing is
not code — it is three product decisions and one unknown.

**The unknown: where does the list come from?**

| Option | Feasibility | Notes |
|---|---|---|
| (a) User pastes/imports share URLs | **Works today** | Each URL carries its own `id`+`key`. No auth, no HMAC. This is the MVP. |
| (b) Scrape `.sidebar-history` after hydration | Medium | Needs the user logged in and on the page; ids appear only client-side; DOM is Svelte-styled and may change. |
| (c) Find the real history endpoint | Unknown | Not in the obvious shapes. Would need a logged-in capture of the page's own history request. **I cannot do this without the user's logged-in session.** |
| (d) **Drive the sidebar with simulated clicks** | Medium | Owner's own idea. The script walks `.sidebar-history` and clicks each entry, waits for the page to load, exports, repeats. Needs no history endpoint and no login capture — it uses the UI that already exists. |

### On option (d) — automated sidebar clicking

Worth recording properly, even though the owner says it is not preferred now.

**What it has going for it:** it needs no discovery at all. The sidebar is
already on the page, already lists the conversations, and each click loads a
conversation the normal way — so the existing capture path (§1–§5) just works
with no new API knowledge.

**The real costs:**
- It is inherently **sequential and slow** — one click plus a page load plus a
  rate-limited fetch per conversation. Combined with §4's pacing this could be
  tens of minutes for a large history.
- It **hijacks the user's tab and attention**. The owner's own framing — "show
  a screen telling the user not to interact until the script finishes" — is a
  direct consequence. Any modal that must block input for minutes is a design
  smell and a support burden.
- It **fragile-ly depends on the sidebar DOM** (`.sidebar-history`,
  `svelte-*` classes that will change).
- The sidebar appears to be **scroll/pagination-limited** — likely recent
  conversations only.

**A better hybrid worth considering:** use (d) only to *harvest the list*
(scroll + read each entry's conversation id as it is clicked), then fetch the
content via `get_current_state` at the script's own pace. That turns the
blocking UI into a short collection phase, then exports in the background. This
combines (d)'s zero-discovery advantage with (a)'s clean fetch model.

**Recommendation unchanged:** ship (a) first — paste/import share URLs, sequential
paced fetch, one HTML per conversation plus a small `manifest.json` of what
succeeded and failed. (d) or the hybrid becomes an optional later phase once (a)
has proven the fetch and pacing behaviour.

**The three decisions only the owner can make:**

1. **Packaging.** One HTML per conversation (N downloads — browsers block
   multiple), one combined HTML, or a `.zip`? A zip needs an in-script zip
   writer (store-only is enough and is small) or a dependency.
2. **Pacing.** Given §4, how slow is acceptable? A safe default is ~1 request
   per 3–5 s with exponential backoff on 429. For 50 conversations that is
   ~3–4 minutes. Acceptable?
3. **Failure semantics.** When conversation #37 of 50 404s (link revoked, or
   the key rotated — §2's open question), do we skip and report, stop entirely,
   or produce a partial archive with a manifest of what failed?

**What I would need to actually build it:**

- The owner's answer to the three decisions above.
- For option (c): a network capture from his logged-in browser (the history
  request URL + response shape), or permission to ship (a) first.
- Confirmation on **how the rate limit is scoped**. Correction after the owner's
  question: **Ask Brave has no account system at all** — it works logged out, so
  "per-account" is meaningless here and was a mistake in the original wording.
  The realistic scopes are **per-IP** or **per-client/session** (per
  `symmetric_key`, or per some cookie). This matters because a bulk run of 50
  fetches from one IP might throttle that user's normal Brave Search browsing,
  not just the export. Testing it means deliberately provoking 429s from the
  owner's own address, so his appetite matters before I do.
- A decision on whether bulk export should use the same `generateHTML` path
  (so every conversation gets the full styled export) — I would assume yes.

**Recommended scope:** ship (a) — paste/import a list of share URLs, sequential
paced fetch, one HTML per conversation plus a small `manifest.json` of what
succeeded and failed. It is fully verifiable with what I already know, and it
makes (b)/(c) optional later rather than blocking.
