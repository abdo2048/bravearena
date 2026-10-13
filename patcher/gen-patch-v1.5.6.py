#!/usr/bin/env python3
"""
gen-patch-v1.5.6.py — builds patcher/patch-v1.5.6.data.json from the canonical
v1.5.5 source.

Every `find` marker is extracted from (and asserted unique against) the real
1.5.5 file, so the runner's mustReplace() cannot silently mis-target.

Usage:  python3 patcher/gen-patch-v1.5.6.py <path-to-1.5.5.user.js>
"""
import json, sys, os

SRC = sys.argv[1] if len(sys.argv) > 1 else "releases/Ask Brave Chat Exporter-1.5.5.user.js"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "patch-v1.5.6.data.json")

src = open(SRC, encoding="utf-8").read()
plan = []


def add(label, find, replace):
    n = src.count(find)
    assert n == 1, f"{label}: marker count={n} (must be exactly 1)"
    plan.append({"label": label, "find": find, "replace": replace})
    print(f"  OK  {label}")


# ── 01 — shared helpers (issue #10 / #9 / #11 / TOC slugs) ──────────────────
HELPERS = r'''/* =========================================================================
 * SHARED HELPERS (v1.5.6)
 * ========================================================================= */

/* Append a node to <head>/<body>, falling back to <html>, and retrying once
   the document grows one. At @run-at document-start NONE of them may exist
   yet, and an unguarded document.head.appendChild() used to throw and abort
   init() — which is why the Export button sometimes never appeared (issue
   #10; see ADR 0014). appendChild on an already-attached node moves it, so
   retries can never duplicate. */
function abxAppendToDoc(node, preferHead) {
    function attempt() {
        var parent = preferHead ? (document.head || document.documentElement)
                                : (document.body || document.documentElement);
        if (!parent) return false;
        parent.appendChild(node);
        return true;
    }
    if (attempt()) return;
    var done = false;
    function retry() { if (!done && attempt()) done = true; }
    document.addEventListener('readystatechange', retry);
    document.addEventListener('DOMContentLoaded', function () { retry(); }, { once: true });
}

/* The ONE question normaliser. extractDomQuestions() used to strip Brave's
   "Show more" affordance while abxRelevantConversations() did not, so the two
   disagreed and the exact-equality match against the API question failed —
   silently discarding every captured answer. See ADR 0015. */
function abxNormQuestion(v) {
    return String(v == null ? '' : v)
        .replace(/\s+Show more\s*$/i, '')
        .replace(/\s+/g, ' ')
        .trim();
}

/* Rendered inline HTML -> plain text. Must run BEFORE entity decoding so a
   decoded '&lt;' cannot be mistaken for a tag. */
function abxHtmlToText(html) {
    return String(html == null ? '' : html)
        .replace(/<[^>]*>/g, ' ')
        .replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>')
        .replace(/&quot;/g, '"').replace(/&#0*39;/g, "'").replace(/&#x0*27;/gi, "'")
        .replace(/&nbsp;/g, ' ');
}

/* The ONE slug function. The heading renderer and the TOC used to run two
   different algorithms, so any heading ending in ) ? : . — or containing
   `code`/`**bold**` — got an id the TOC could not link to, and the scrollspy
   silently dropped it. See ADR 0016. */
function abxSlug(text) {
    var s = String(text == null ? '' : text).toLowerCase()
        .replace(/[^\w\s-]/g, ' ')
        .replace(/[\s_-]+/g, '-')
        .replace(/^-+|-+$/g, '');
    return s || 'section';
}

/* Heading ids recorded while marked renders, so the TOC reuses the very same
   ids instead of recomputing them. Populated by the heading renderer and
   consumed by generateTOCHTML(); reset at the top of generateHTML(). */
var __abxTocHeadings = [];
var __abxSlugSeen = Object.create(null);
var __abxCurMsgIdx = -1;

function abxResetSlugs() {
    __abxTocHeadings = [];
    __abxSlugSeen = Object.create(null);
    __abxCurMsgIdx = -1;
}

function abxUniqueSlug(text) {
    var base = abxSlug(text), s = base, n = 2;
    while (__abxSlugSeen[s]) { s = base + '-' + n; n++; }
    __abxSlugSeen[s] = true;
    return s;
}

/* =========================================================================
 * MAIN EXPORT BUTTON
 * ========================================================================= */
function createExportButton() {'''

add("01-shared-helpers",
    "/* =========================================================================\n"
    " * MAIN EXPORT BUTTON\n"
    " * ========================================================================= */\n"
    "function createExportButton() {",
    HELPERS)

# ── 02 — button append must tolerate an unborn <body> ───────────────────────
add("02-btn-append-tolerant",
    "    btn.onclick = showExportDialog;\n    document.body.appendChild(btn);",
    "    btn.onclick = showExportDialog;\n    abxAppendToDoc(btn, false);")

# ── 03 — dialog CSS injection is idempotent ─────────────────────────────────
add("03-dialog-css-idempotent",
    "function injectDialogCSS() {\n"
    "    const style = document.createElement('style');\n"
    "    style.textContent = `",
    "function injectDialogCSS() {\n"
    "    if (document.getElementById('abx-dialog-css')) return;\n"
    "    const style = document.createElement('style');\n"
    "    style.id = 'abx-dialog-css';\n"
    "    style.textContent = `")

add("04-dialog-css-append-tolerant",
    "    document.head.appendChild(style);\n}",
    "    abxAppendToDoc(style, true);\n}")

# ── 05 — decouple CSS from the button (the structural fix for #10) ──────────
add("05-init-decouple-css-from-button",
    "function init() {\n"
    "    injectDialogCSS();\n"
    "    if (document.readyState === 'loading') {\n"
    "        document.addEventListener('DOMContentLoaded', createExportButton);\n"
    "    } else {\n"
    "        createExportButton();\n"
    "    }\n"
    "}",
    "function init() {\n"
    "    /* Dialog CSS and the Export button are independent. A failure in one\n"
    "       must never take the other down with it — that coupling, not an SPA\n"
    "       re-render, is what made the button vanish (ADR 0014). */\n"
    "    try { injectDialogCSS(); }\n"
    "    catch (e) { console.warn('[ABX] dialog CSS injection failed:', e); }\n"
    "\n"
    "    if (document.getElementById('brave-export-btn')) return;\n"
    "\n"
    "    if (document.readyState === 'loading') {\n"
    "        document.addEventListener('DOMContentLoaded', createExportButton, { once: true });\n"
    "    } else {\n"
    "        createExportButton();\n"
    "    }\n"
    "}")

# ── 06 — extractDomQuestions uses the shared normaliser ─────────────────────
add("06-dom-questions-shared-norm",
    "function extractDomQuestions() {\n"
    "    return Array.from(document.querySelectorAll('.message.user .user-bubble'))\n"
    "        .map(function (e) {\n"
    "            var t = (e.textContent || '').trim();\n"
    "            // Brave appends \"Show more\" to a truncated question bubble.\n"
    "            // Strip it — it is a UI affordance, not part of the question.\n"
    "            t = t.replace(/\\s+Show more\\s*$/i, '').trim();\n"
    "            return t;\n"
    "        })\n"
    "        .filter(function (t) { return t; });\n"
    "}",
    "function extractDomQuestions() {\n"
    "    return Array.from(document.querySelectorAll('.message.user .user-bubble'))\n"
    "        // abxNormQuestion strips Brave's \"Show more\" affordance. It is a UI\n"
    "        // control, not part of the question. Truncation itself is only\n"
    "        // visual (.user-bubble-text is line-clamped), so textContent already\n"
    "        // holds the full question.\n"
    "        .map(function (e) { return abxNormQuestion(e.textContent); })\n"
    "        .filter(function (t) { return t; });\n"
    "}")

# ── 07 — conversation matching: shared normaliser, prefix-tolerant, loud ────
add("07-relevant-conversations-match",
    "    if (hasData(direct)) return [direct];\n"
    "    var firstQ = document.querySelector('.message.user .user-bubble');\n"
    "    function norm(v) { return String(v || '').replace(/\\s+/g, ' ').trim(); }\n"
    "    var firstDomQ = norm(firstQ && firstQ.textContent);\n"
    "    if (!firstDomQ) return [];\n"
    "    return values.filter(function (conv) {\n"
    "        if (!hasData(conv)) return false;\n"
    "        var fq = conv.turns\n"
    "            .map(function (turn) { return norm(turn && turn.question); })\n"
    "            .find(Boolean);\n"
    "        return fq === firstDomQ;\n"
    "    });\n"
    "}",
    "    if (hasData(direct)) return [direct];\n"
    "    var firstQ = document.querySelector('.message.user .user-bubble');\n"
    "    var firstDomQ = abxNormQuestion(firstQ && firstQ.textContent);\n"
    "    if (!firstDomQ) return [];\n"
    "    var matched = values.filter(function (conv) {\n"
    "        if (!hasData(conv)) return false;\n"
    "        var fq = abxNormQuestion(conv.turns\n"
    "            .map(function (turn) { return turn && turn.question; })\n"
    "            .find(Boolean));\n"
    "        // Prefix-tolerant: a future Brave UI label inside the bubble must not\n"
    "        // be able to invalidate the whole match again.\n"
    "        return !!fq && (fq === firstDomQ ||\n"
    "            firstDomQ.indexOf(fq) === 0 || fq.indexOf(firstDomQ) === 0);\n"
    "    });\n"
    "    // Never discard captured data silently. Turns stored under __unknown__\n"
    "    // have no question to match on, so they can never be selected.\n"
    "    if (!matched.length) {\n"
    "        var stranded = values.filter(hasData).length;\n"
    "        if (stranded) {\n"
    "            console.warn('[ABX] ' + stranded + ' captured conversation(s) not matched to '\n"
    "                + 'this page (conversation id unknown?) — falling back to clipboard capture.');\n"
    "        }\n"
    "    }\n"
    "    return matched;\n"
    "}")

# ── 08 — questions come from the API when available ─────────────────────────
add("08-questions-from-api",
    "        conversation.push({ type: 'user', content: domQs[i], index: i + 1 });",
    "        // Prefer the API question: it is the complete, authoritative text.\n"
    "        // The DOM bubble is only a rendering of it (issue #11).\n"
    "        var apiQ = (apiIdx >= 0 && apiTurns[apiIdx] && apiTurns[apiIdx].question) || null;\n"
    "        conversation.push({ type: 'user', content: apiQ || domQs[i], index: i + 1 });")

json.dump(plan, open(OUT, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
print(f"\nWrote {len(plan)} patches -> {OUT}")

# ── 09..12 — unify heading ids and TOC hrefs (ADR 0016) ─────────────────────
add("09-slug-reset-before-render",
    "    let contentHTML = '';\n    let q = 0;\n",
    "    abxResetSlugs();\n    let contentHTML = '';\n    let q = 0;\n")

add("10-slug-track-answer-index",
    "            contentHTML += '<div class=\"answer\">\\n';\n"
    "            contentHTML += marked.parse(m.content);",
    "            contentHTML += '<div class=\"answer\">\\n';\n"
    "            __abxCurMsgIdx = i;\n"
    "            contentHTML += marked.parse(m.content);")

add("11-slug-renderer",
    "    const renderer = {\n"
    "        heading({ tokens, depth }) {\n"
    "            const text = this.parser.parseInline(tokens);\n"
    "            const slug = text.toLowerCase().replace(/[^\\w]+/g, '-');\n"
    "            return '<h' + depth + ' id=\"' + slug + '\">' + text + '</h' + depth + '>';\n"
    "        }\n"
    "    };",
    "    const renderer = {\n"
    "        heading({ tokens, depth }) {\n"
    "            const text = this.parser.parseInline(tokens);\n"
    "            /* Slug the PLAIN TEXT, with the same function the TOC uses.\n"
    "               Slugging the rendered HTML is what produced ids like\n"
    "               \"the-code-code-code-heading\". Only h2 ids are recorded for\n"
    "               the TOC, because that is the only level it links. */\n"
    "            const plain = abxHtmlToText(text);\n"
    "            const slug = (depth === 2) ? abxUniqueSlug(plain) : abxSlug(plain);\n"
    "            if (depth === 2) __abxTocHeadings.push({ msg: __abxCurMsgIdx, text: plain, id: slug });\n"
    "            return '<h' + depth + ' id=\"' + slug + '\">' + text + '</h' + depth + '>';\n"
    "        }\n"
    "    };")

add("12-toc-reuses-rendered-ids",
    "        if (nextA) {\n"
    "            const headers = extractH2Headers(nextA.content);\n"
    "            headers.forEach(h => {\n"
    "                html += '<li><a href=\"#' + slugify(h) + '\" class=\"toc-h2\">' + escapeHtml(h) + '</a></li>\\n';\n"
    "            });\n"
    "        }",
    "        if (nextA) {\n"
    "            /* Reuse the ids the heading renderer actually assigned, instead of\n"
    "               recomputing them. Recomputing is how the two drifted apart. */\n"
    "            __abxTocHeadings\n"
    "                .filter(h => h.msg === nextAIdx)\n"
    "                .forEach(h => {\n"
    "                    html += '<li><a href=\"#' + h.id + '\" class=\"toc-h2\">' + escapeHtml(h.text) + '</a></li>\\n';\n"
    "                });\n"
    "        }")

add("13-toc-capture-answer-index",
    "        let nextA = null;\n"
    "        for (let k = i + 1; k < conversation.length; k++) {\n"
    "            if (conversation[k].type === 'assistant') { nextA = conversation[k]; break; }\n"
    "        }",
    "        let nextA = null, nextAIdx = -1;\n"
    "        for (let k = i + 1; k < conversation.length; k++) {\n"
    "            if (conversation[k].type === 'assistant') { nextA = conversation[k]; nextAIdx = k; break; }\n"
    "        }")

add("14-remove-dead-slugify",
    "function slugify(text) {\n"
    "    return text.toLowerCase().trim().replace(/[^\\w\\s-]/g, '').replace(/[\\s_-]+/g, '-').replace(/^-+|-+$/g, '');\n"
    "}\n",
    "/* slugify() removed in v1.5.6 — abxSlug() is the single slug function.\n"
    "   Keeping two was the bug: see ADR 0016. */\n")

# ── 15..18 — revive the dead font sliders, no visual change (ADR 0017) ──────
add("15-font-tokens",
    "  --text-scale-base: clamp(1rem, 1vw + 0.8rem, 1.125rem);\n"
    "  --text-scale-h1: clamp(1.8rem, 3.5vw + 0.9rem, 2.7rem);\n"
    "  --text-scale-h2: clamp(1.35rem, 2.7vw + 0.9rem, 2rem);\n"
    "  --text-scale-h3: clamp(1.1rem, 1.8vw + 0.9rem, 1.55rem);",
    "  /* Type scale. h2/h3 were hardcoded by ADR 0013, which orphaned these two\n"
    "     tokens and left the dialog's \"Heading size\" slider writing a variable\n"
    "     nothing read. Values below reproduce the previous rendering exactly;\n"
    "     the redesign itself is ADR 0017. */\n"
    "  --text-scale-base: clamp(1rem, 1vw + 0.8rem, 1.125rem);\n"
    "  --text-scale-h1: clamp(1.8rem, 3.5vw + 0.9rem, 2.7rem);\n"
    "  --text-scale-h2: 1.375rem;\n"
    "  --text-scale-h3: 1.125rem;\n"
    "  /* The quoted question is not a heading. It used to borrow --text-scale-h3,\n"
    "     which made it render LARGER AND BOLDER than h2 (24.8px/700 vs 22px/600\n"
    "     at 1400px). It now has its own token so it can be tuned on its own. */\n"
    "  --text-scale-question: clamp(1.1rem, 1.8vw + 0.9rem, 1.55rem);")

add("16-h2-h3-use-tokens",
    "h2 { font-size: 1.375rem; font-weight: 600; letter-spacing: -0.5px; margin: 2rem 0 1rem; }",
    "h2 { font-size: var(--text-scale-h2); font-weight: 600; letter-spacing: -0.5px; margin: 2rem 0 1rem; }")

add("17-h3-uses-token",
    "h3 { font-size: 1.125rem; font-weight: 600; margin: 1.5rem 0 0.75rem; color: var(--text-secondary); }",
    "h3 { font-size: var(--text-scale-h3); font-weight: 600; margin: 1.5rem 0 0.75rem; color: var(--text-secondary); }")

add("18-question-uses-own-token",
    "  font-size: var(--text-scale-h3); font-weight: 700;",
    "  font-size: var(--text-scale-question); font-weight: 700;")

add("19-heading-slider-emits-rem",
    "    if (hSet) {\n"
    "        rules.push(':root {\\n' +\n"
    "            '  --text-scale-h1: ' + (baseline * userFs.headingScale * 2.2).toFixed(2) + 'px !important;\\n' +\n"
    "            '  --text-scale-h2: ' + (baseline * userFs.headingScale * 1.75).toFixed(2) + 'px !important;\\n' +\n"
    "            '  --text-scale-h3: ' + (baseline * userFs.headingScale * 1.35).toFixed(2) + 'px !important;\\n' +\n"
    "            '}');\n"
    "    }",
    "    if (hSet) {\n"
    "        /* rem, not px: the Base slider owns the root font-size, so heading\n"
    "           sizes must scale with it rather than fight it. Multipliers match\n"
    "           the design sizes above (h1 2.7rem, h2 1.375rem, h3 1.125rem). */\n"
    "        const hs = userFs.headingScale;\n"
    "        rules.push(':root {\\n' +\n"
    "            '  --text-scale-h1: ' + (2.7 * hs).toFixed(3) + 'rem !important;\\n' +\n"
    "            '  --text-scale-h2: ' + (1.375 * hs).toFixed(3) + 'rem !important;\\n' +\n"
    "            '  --text-scale-h3: ' + (1.125 * hs).toFixed(3) + 'rem !important;\\n' +\n"
    "            '}');\n"
    "    }")

add("20-remove-dead-extractH2Headers",
    "function extractH2Headers(md) {\n"
    "    const out = [];\n"
    "    const lines = md.split('\\n');\n"
    "    let inCode = false;\n"
    "    for (const raw of lines) {\n"
    "        const t = raw.trim();\n"
    "        if (t.startsWith('```')) { inCode = !inCode; continue; }\n"
    "        if (inCode) continue;\n"
    "        if (t.startsWith('>')) continue;\n"
    "        if (t.startsWith('## ')) out.push(t.slice(3).trim());\n"
    "    }\n"
    "    return out;\n"
    "}\n",
    "/* extractH2Headers() removed in v1.5.6 — the TOC now reuses the ids the\n"
    "   heading renderer recorded, so nothing re-parses the markdown for headings.\n"
    "   That second parse was the other half of the drift: see ADR 0016. */\n")

# ── 21 — h3 inherits the heading colour like h2 does ────────────────────────
# h3 was the only content heading carrying its own `color`, filing it under
# --text-secondary (muted grey) while h2 inherits --text-primary from body.
# On the live Brave page both are the same colour, so the export invented a
# hierarchy the source does not have. Present since 1.5.2. Fix: drop the
# override so h3 inherits exactly the way h2 does. .citations-block h3 keeps
# its muted colour on purpose -- that one is an uppercase label, not a
# content heading.
#
# Marker deliberately excludes the `font-size:` field: entries 16/17 rewrite
# that field earlier in this same plan, so the full rule line does not exist
# in the 1.5.5 source that `add()` asserts uniqueness against.
add("21-h3-inherits-heading-color",
    "font-weight: 600; margin: 1.5rem 0 0.75rem; color: var(--text-secondary); }",
    "font-weight: 600; margin: 1.5rem 0 0.75rem; }")

json.dump(plan, open(OUT, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
print(f"\nWrote {len(plan)} patches -> {OUT}")
