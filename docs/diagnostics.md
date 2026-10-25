# Diagnostic snippets

Self-contained scripts users paste into DevTools console to give maintainers
evidence about runtime state. One snippet per symptom. Never destructive.

Rule: **do not patch based on a description of a bug.** Ask for the snippet,
read the output, then decide the fix. See `docs/playbooks/diagnostic-first.md`.

---

## #8 — Partial file stays partial on save

**Status:** Fixed in v1.5.3 (delayed revoke by 60 s). Snippet retained for
diagnostics if the symptom recurs.

**When to run:** on the Brave Ask page with the target conversation open,
BEFORE clicking Export. Then click Export and pick Save.

```js
(() => {
    const oc = URL.createObjectURL.bind(URL);
    const or = URL.revokeObjectURL.bind(URL);
    URL.createObjectURL = b => {
        const u = oc(b);
        console.log('[ABX-diag] createObjectURL @', Date.now(), u);
        return u;
    };
    URL.revokeObjectURL = u => {
        console.log('[ABX-diag] revokeObjectURL @', Date.now(), u);
        return or(u);
    };
    console.log('[ABX-diag] installed. Click Export now, pick Save, share log.');
})();
```

**What we look for:**

- `create` and `revoke` within ~100 ms → confirmed.
- `revoke` never fires → different root cause.

---

## #9 — Cross-contamination from other Brave threads

**Status:** Fixed in v1.5.3 — `abxRelevantConversations()` prefers the URL's
conversation and falls back to question-matched state only.

**When to run:** on the affected thread, without exporting yet.

```
(() => {
    const d = window.__braveExporterData;
    if (!d) { console.log('No __braveExporterData — script not loaded.'); return; }
    const urlId = (location.search.match(/[?&]conversation=([a-f0-9]+)/i) || [])[1] || '(none)';
    console.log('[ABX-diag] URL conversation:', urlId);
    console.log('[ABX-diag] convs captured:', Object.keys(d.convs).length);
    Object.keys(d.convs).forEach(id => {
        const c = d.convs[id];
        const age = ((Date.now() - c.updatedAt) / 60000).toFixed(1);
        console.log(`\n=== ${id} (updated ${age}m ago) ===`);
        c.turns.forEach(t => {
            console.log(`  [${t.index}] Q: ${(t.question || '(null)').slice(0, 60)}`);
            console.log(`  [${t.index}] A: ${(t.answerMd || '').slice(0, 80).replace(/\n/g, ' ')}`);
        });
    });
    console.log('\n[ABX-diag] Copy everything above and paste it in the issue.');
})();
```

---

## #10 — Search results → Ask follow-up leaves Export absent

**Current status (2026-10-24):** the owner reports the Search-to-Ask correction works on both supported hosts. The local v1.5.10 candidate uses exactly the two host-wide `@match` patterns and bumps the version so existing userscript installs can be offered the update. The owner saw Greasy Fork's no-version-bump warning and did not save that earlier edit. The same-document navigation marker persisted in the owner's pre-bump test; the owner has not reported retesting the versioned v1.5.10 file.

**Root cause:** the published v1.5.9 script matched only `/ask*`. When a search-result follow-up changes the page to Ask without a document reload, the userscript is not started again for that new route. Matching all paths on the two exact search hosts makes it active before the transition. The Export button may be visible before Ask opens by design; do not gate it by route or add a route watcher.

The prior refresh issue below is a separate, historical symptom; its removal observer does not diagnose the current Search-to-Ask initialization problem.

### Historical #10 — button removed on first answer

**Status:** Fixed in v1.5.6; a button guard attaches to `<html>` and re-attaches on removal. This older issue is distinct from Search-to-Ask initialization above.

**When to run:** on a **fresh** `/ask` page with no active conversation and
the button visible, BEFORE asking your first question. Do NOT run this on an
existing conversation with follow-up questions.

```
(() => {
    console.log('[ABX-diag] Button present at start:', !!document.getElementById('brave-export-btn'));
    new MutationObserver(muts => muts.forEach(m => m.removedNodes.forEach(n => {
        if (n.nodeType !== 1) return;
        if (n.id === 'brave-export-btn' || (n.querySelector && n.querySelector('#brave-export-btn'))) {
            console.log('[ABX-diag] Button REMOVED at', new Date().toISOString());
            console.trace();
        }
    }))).observe(document.documentElement, { childList: true, subtree: true });
    console.log('[ABX-diag] Watching. Type your first question and submit.');
})();
```

---

## Greasemonkey — unsupported manager

**Status:** Greasemonkey is not a supported target by owner decision (ADR 0022). Do not ask
reporters to debug manager-specific behavior or treat the legacy clipboard fallback as a
compatibility promise. If the reporter can reproduce under an intended, tested
Tampermonkey/Violentmonkey + browser combination, triage that reproduction instead.

The diagnostic userscript `abx-gm-diagnostic.user.js` and the results below are retained as
historical evidence only; they do not define current support:

| Property | Greasemonkey 4.14 | Violentmonkey 2.49.0 |
|---|---|---|
| `window.fetch` writable | No | Yes |
| `unsafeWindow.fetch` writable | Yes | n/a |
| `wrappedJSObject.eval` works | No — CSP | n/a |
| Inline `<script>` works | No — CSP | No — CSP |

Three Greasemonkey bridge approaches were tried historically: direct assignment,
`unsafeWindow.fetch`, and `exportFunction`. Do not attempt another bridge; this manager is
outside scope. The runtime warning in the current userscript is still manager-specific and
will be generalized only in a separately tested userscript patch.

---

## What to do with the output

1. Paste console output into the issue as text.
2. Do not paste screenshots — copy the text.
3. If the snippet throws its own error, paste that.

</BDS:create_file>
</BDS:LONG_WORK>

---

## Migration guide (historical 2026-10-10)

The following ZIP and v1.5.3 migration steps are retained for historical reference only; they are not current release instructions. The current support and test policy is in ADR 0022 and `docs/STATE.md`.

```bash
# Create directories
mkdir -p build docs/decisions docs/playbooks docs/archive

# Move existing files to their new homes
git mv CHECKPOINT.md docs/STATE.md     # then replace contents with the new STATE.md
git mv TECHNICAL.md  docs/TECHNICAL.md
git mv diagnostics.md docs/diagnostics.md  # then replace contents
git mv patch-v1.5.3.js build/patch-v1.5.3.js  # then replace contents

# The new files drop in as-is:
# - AGENTS.md (root, replaces existing)
# - CLAUDE.md (root, new)
# - docs/README.md (new)
# - docs/decisions/0001..0006 (new)
# - docs/playbooks/*.md (new)
# - docs/archive/README.md (new)

# GLOSSARY.md stays at root (unchanged from what you have)
# README.md stays at root (already updated in a previous message)

If you have older checkpoint files lying around, move them to `docs/archive/`.

---

## Closing replies — for issues #8, #9, #10

The replies below are historical. The old Issue #10 v1.5.3 explanation and the pre-bump 2026-10-24 draft are superseded; use `docs/issue-reply-draft-2026-10-24-v1.5.10.md` only after the new release is public. Do not claim v1.5.10 is available before it is published.

### Issue #8

```
Thanks for the detailed report. The behavior points to a race in the exporter's download cleanup, not to Fedora.

The script creates a blob URL, clicks a download link, and revokes the blob URL immediately. `a.click()` only starts the download; it doesn't wait for Firefox to finish reading the blob. When Firefox pauses at the Open/Save prompt, choosing Save can happen after the URL has already been revoked, leaving the random `.part` file. Choosing Open works because Firefox consumes the blob sooner.

**Fixed in v1.5.3.** Blob URL revocation is now delayed by 60 seconds, which covers the Open/Save dialog window while still releasing the URL afterwards.

Please try the new version and confirm:
1. Markdown only → choose Save → no `.part` file remains
2. HTML only → choose Save → no `.part` file remains
3. Both formats → choose Save for both prompts → both download with the correct names
4. Repeat once with Open → still works

If any `.part` file still remains, please share the console log from this snippet (paste it in the DevTools console on the Brave Ask page **before** clicking Export, then click Export and pick Save):

[same snippet as in diagnostics.md §8]
```

### Issue #9

```
Thanks — this exposed a real reconstruction bug and it was the highest-priority issue because it could silently export incorrect content.

**Root cause:** the exporter was scanning every API conversation touched during the last 15 minutes, grouping all turns by numeric turn index, and keeping the longest answer at each index. With multiple recent threads, thread A's turn 0 and thread B's turn 0 competed for the same output slot. Questions still came from the currently visible page, so the export could pair the current question with another thread's answer. This is independent of Fedora, Firefox, or your userscript manager — any recent session with multiple threads reproduced it.

**Fixed in v1.5.3.** `abxRelevantConversations()` now uses a conservative policy:

1. Prefer only the conversation id in the current URL.
2. If no direct capture exists, accept only captures whose first question matches the page's first question.
3. If no safe match exists, fall back to the DOM/clipboard path rather than guessing.

This deliberately prefers missing API metadata over exporting a wrong answer.

**Please verify.** Open three threads with unmistakably different topics, ask at least two questions in each, then — without refreshing or deleting anything — revisit thread 2, export it, and compare every answer and its Sources list against the displayed conversation. Repeat for thread 3. Report any pair where the answer doesn't match its question.
```

### Issue #10

```
Thanks for the report — the leading diagnosis was a SPA lifecycle problem, not a Fedora-specific one.

**Root cause:** Brave Ask navigates and re-renders without a full page reload. The exporter was creating its button under `document.body`, and when Brave replaced that subtree during the transition from an empty ask page to the first conversation, the button was wiped. A hard refresh re-ran the userscript and re-created it, which is why the button appeared after reload.

**Fixed in v1.5.3.** The button now attaches to `document.documentElement` (which Svelte doesn't replace) and a `MutationObserver` re-attaches the same button instance if a render removes it. A related font issue — the button rendering in the browser default because `<button>` doesn't inherit `font-family` from `<html>` — is also fixed by copying the body's computed font onto the button once.

**Please test without refreshing:**

1. Open `https://search.brave.com/ask` with no loaded conversation.
2. Confirm the Export button is visible in the bottom-right corner.
3. Ask your first question and let the answer stream.
4. Navigate to another thread, then use Back and Forward.
5. Confirm exactly one Export button remains and still opens the dialog.

If the button still disappears under any navigation, please share the console output from the snippet in `docs/diagnostics.md` §10.
```

---

## Summary

| Item ↕▾ | Delivered ↕▾ |
|---|---|
| −List-indent fix in v1.5.3 | ✅ Added as patch step 10; new ADR 0006 |
| −Full project structure | ✅ 16 files in the ZIP |
| −Closing replies #8, #9, #10 | ✅ Above, ready to paste |
⚙

**Next steps for you:**

1. Run the updated patcher: `node build/patch-v1.5.3.js "Ask Brave Chat Exporter-1.5.2.js"`. Confirm the report shows 12 lines.
2. (Historical 2026-10-10 migration instruction; not a current release checklist.) Do not install or test Greasemonkey for support. Use only the exact intended manager/browser combinations recorded in `docs/STATE.md`.
3. Verify the numbered-list fix — export any conversation with a numbered list and confirm the numbers are indented.
4. The v1.5.3 publication instruction below is historical and must not be followed for a current release.
5. The old Greasemonkey partial-support reply is superseded by ADR 0022.
6. Do the file moves in the migration guide above.

Any of those failing, paste the output and we fix it.
