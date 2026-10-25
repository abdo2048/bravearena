#!/usr/bin/env python3
"""Generate a guarded v1.5.10 local candidate from the preserved v1.5.9 baseline.

This candidate includes the approved Search-to-Ask host matches and bumps @version to 1.5.10.
It is written outside releases/ by apply-shopping-diagnostics.js; the baseline stays untouched.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SOURCE = ROOT / "releases" / "Ask Brave Chat Exporter-1.5.9.user.js"
OUTPUT = HERE / "shopping-diagnostics.data.json"
EXPECTED_SHA256 = "69aba87c6688fcb5b331560bdf32e6b14ae6024e29fb4794cbacd3f4227e483b"

raw = SOURCE.read_bytes()
source_hash = hashlib.sha256(raw).hexdigest()
if source_hash != EXPECTED_SHA256:
    raise SystemExit(
        "Refusing to patch an unexpected base artifact.\n"
        f"Expected SHA-256: {EXPECTED_SHA256}\n"
        f"Received SHA-256: {source_hash}\n"
        "Review and explicitly update the source guard if the base candidate was intentionally changed."
    )
source = raw.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
if "// @version      1.5.9" not in source:
    raise SystemExit("Expected the unchanged 1.5.9 candidate as the source")

plan: list[dict[str, str]] = []


def add(label: str, find: str, replace: str) -> None:
    count = source.count(find)
    if count != 1:
        raise SystemExit(f"{label}: marker count={count}; expected exactly one")
    plan.append({"label": label, "find": find, "replace": replace})
    print(f"  OK  {label}")


def add_region(label: str, start: str, end: str, replacement: str) -> None:
    begin = source.find(start)
    if begin < 0:
        raise SystemExit(f"{label}: start marker not found")
    finish = source.find(end, begin + len(start))
    if finish < 0:
        raise SystemExit(f"{label}: end marker not found")
    find = source[begin:finish]
    if source.count(find) != 1:
        raise SystemExit(f"{label}: region is ambiguous")
    add(label, find, replacement)


# Bump the published baseline to v1.5.10 so managers offer the Search-to-Ask fix to existing installs.
add(
    "bump-userscript-version-to-1-5-10",
    "// @version      1.5.9",
    "// @version      1.5.10",
)

# Match both Brave Search hosts so the userscript starts before Search-to-Ask SPA navigation.
add(
    "search-host-wide-matches-for-spa-transition",
    "// @match        https://search.brave.com/ask*",
    "// @match        https://search.brave.com/*\n// @match        https://safe.search.brave.com/*",
)

# Include the 49 display-language entries from the owner-supplied label list, plus existing fallbacks.
add(
    "pin-marked-umd-dependency-15-0-12",
    "// @require      https://cdn.jsdelivr.net/npm/marked/marked.min.js",
    "// @require      https://cdn.jsdelivr.net/npm/marked@15.0.12/marked.min.js",
)
COPY_LABELS_BASE = "const COPY_LABEL_CANDIDATES = [\n    'Copy', 'Copiar', 'Kopieren', 'Copia', 'Copie', 'Kopiëren',\n    '复制', '複製', 'コピー', '복사', 'Скопировать', 'Скопіювати', 'نسخ'\n];"
COPY_LABELS_COMPLETE = 'const COPY_LABEL_CANDIDATES = [\n    "Copy",\n    "Copiar",\n    "Kopieren",\n    "Copia",\n    "Copie",\n    "Kopiëren",\n    "复制",\n    "複製",\n    "コピー",\n    "복사",\n    "Скопировать",\n    "Скопіювати",\n    "نسخ",\n    "Kopiyala",\n    "Salin",\n    "Copier",\n    "Kopírovat",\n    "Copïo",\n    "Kopier",\n    "Kopeeri",\n    "Kopirajte",\n    "Kopēt",\n    "Kopijuoti",\n    "Másolás",\n    "Kopiuj",\n    "Kopjoje",\n    "Skopírovať",\n    "Kopioi",\n    "Kopiera",\n    "Sao chép",\n    "Kopyala",\n    "Αντιγραφή",\n    "Копиране",\n    "Копираj",\n    "Копіювати",\n    "დაკოპირება",\n    "คัดลอก",\n    "Копирај",\n];'
add(
    "complete-brave-copy-button-aria-labels",
    COPY_LABELS_BASE,
    COPY_LABELS_COMPLETE,
)

# Distinguish the local test build from the unchanged release candidate in a userscript manager.
add(
    "label-local-development-build",
    "// @name         Ask Brave Chat Exporter",
    "// @name         Ask Brave Chat Exporter (local shopping and diagnostics test)",
)
add(
    "local-build-not-release-comment",
    "// ==/UserScript==\n\n",
    "// ==/UserScript==\n\n// LOCAL DEVELOPMENT BUILD ONLY — not a release artifact.\n",
)

# The candidate's allowlisted local diagnostics report identifies the release version.
add(
    "diagnostics-script-version-constant",
    "const CONFIG = {\n    COPY_DELAY: 200,",
    "const CONFIG = {\n    SCRIPT_VERSION: '1.5.10',\n    COPY_DELAY: 200,",
)
add(
    "shopping-html-print-preference-key",
    "    SOURCES_IN_PRINT_KEY: 'abx_sources_in_print_v1',",
    "    SOURCES_IN_PRINT_KEY: 'abx_sources_in_print_v1',\n    SHOPPING_IN_PRINT_KEY: 'abx_shopping_in_print_v1',",
)
add(
    "shopping-html-print-preference-storage",
    "function saveSourcesInPrint(v) {\n    try { localStorage.setItem(CONFIG.SOURCES_IN_PRINT_KEY, v ? '1' : '0'); } catch (e) {}\n}",
    "function saveSourcesInPrint(v) {\n    try { localStorage.setItem(CONFIG.SOURCES_IN_PRINT_KEY, v ? '1' : '0'); } catch (e) {}\n}\n"
    "function loadShoppingInPrint() {\n"
    "    try { return localStorage.getItem(CONFIG.SHOPPING_IN_PRINT_KEY) === '1'; } catch (e) { return false; }\n"
    "}\n"
    "function saveShoppingInPrint(v) {\n"
    "    try { localStorage.setItem(CONFIG.SHOPPING_IN_PRINT_KEY, v ? '1' : '0'); } catch (e) {}\n"
    "}",
)

# Keep run_tool association state private to this page closure; never add it to localStorage.
add(
    "shopping-capture-and-diagnostics-state",
    "window.__ABX = __ABX;\n\n/* --- Conversation selection (issue #9) --- */",
    "window.__ABX = __ABX;\n"
    "const __ABX_SHOPPING_CAPTURE = {\n"
    "    bySignature: new Map(),\n"
    "    byQuery: new Map(),\n"
    "    orphans: new Map(),\n"
    "    seen: new Set(),\n"
    "    inflight: new Set()\n"
    "};\n"
    "let __ABX_LAST_EXPORT_DIAGNOSTICS = null;\n\n"
    "/* --- Conversation selection (issue #9) --- */",
)

# Preserve the native writer for an explicit, verifiable diagnostics copy; ordinary capture stays unchanged.
add(
    "retain-native-clipboard-writer-for-explicit-diagnostics-copy",
    "const __ABX_CLIP = window.__ABX_clipboardCapture = { text: null, at: 0 };\n\n/* --- Clipboard WRITE tap",
    "const __ABX_CLIP = window.__ABX_clipboardCapture = { text: null, at: 0 };\n"
    "let __ABX_NATIVE_CLIPBOARD_WRITE_TEXT = null;\n\n/* --- Clipboard WRITE tap",
)
add(
    "remember-native-clipboard-writer",
    "            const ow = clip.writeText;\n            if (typeof ow === 'function') {",
    "            const ow = clip.writeText;\n            if (typeof ow === 'function') {\n"
    "                __ABX_NATIVE_CLIPBOARD_WRITE_TEXT = ow;",
)

# A regenerated answer starts a fresh shopping block list; its prior version keeps its own snapshot.
add(
    "clear-shopping-blocks-when-live-answer-resets",
    "        t.answerMd = '';\n        t.citationsById = {};\n        t.augmentations = [];",
    "        t.answerMd = '';\n        t.citationsById = {};\n        t.augmentations = [];\n        t.shoppingBlocks = [];",
)
add(
    "initialize-shopping-blocks-per-turn",
    "            augmentations: [],\n            ragUrls: [],",
    "            augmentations: [],\n            shoppingBlocks: [],\n            ragUrls: [],",
)

SHOPPING_CAPTURE_HELPERS = r'''/* --- Shopping result capture: join passive /run_tool responses to answer-position events. --- */
function abxShoppingQueryKey(convId, query) {
    return JSON.stringify([String(convId || ''), String(query || '')]);
}
function abxShoppingCorrelationKey(query, signature, nonce) {
    if (!signature) return '';
    return JSON.stringify([String(query || ''), String(signature), String(nonce || '')]);
}
function abxShoppingAddRef(map, key, ref) {
    if (!key) return;
    const refs = map.get(key) || [];
    if (refs.indexOf(ref) === -1) refs.push(ref);
    map.set(key, refs);
}
function abxShoppingRemoveRef(map, key, ref) {
    if (!key) return;
    const refs = map.get(key);
    if (!refs) return;
    const kept = refs.filter(item => item !== ref);
    if (kept.length) map.set(key, kept);
    else map.delete(key);
}
function abxShoppingRefMatchesRequest(ref, info) {
    if (!ref || !info || ref.query !== info.query) return false;
    if (ref.eventConversationId && info.convId && ref.eventConversationId !== info.convId) return false;
    if (ref.convId && ref.convId.indexOf('live:') !== 0 && info.convId && ref.convId !== info.convId) return false;
    /* Live stream buckets have a synthetic local key. Only bridge them through the
       signed tool-use conversation id, never through the event's top-level conversation field. */
    if (ref.convId && ref.convId.indexOf('live:') === 0 && info.convId && !ref.eventConversationId) return false;
    return true;
}
function abxShoppingForgetOrphan(key, orphan) {
    const list = __ABX_SHOPPING_CAPTURE.orphans.get(key);
    if (!list) return;
    const kept = list.filter(item => item !== orphan && item.expiresAt > Date.now());
    if (kept.length) __ABX_SHOPPING_CAPTURE.orphans.set(key, kept);
    else __ABX_SHOPPING_CAPTURE.orphans.delete(key);
}
function abxShoppingSetResults(ref, results) {
    if (!ref || !ref.block || ref.block.resultsCaptured || !Array.isArray(results)) return false;
    ref.block.results = results.slice();
    ref.block.resultsCaptured = true;
    abxShoppingRemoveRef(__ABX_SHOPPING_CAPTURE.byQuery, ref.queryKey, ref);
    abxShoppingRemoveRef(__ABX_SHOPPING_CAPTURE.bySignature, ref.signatureKey, ref);
    return true;
}
function abxShoppingTryAttachOrphan(ref) {
    if (!ref || !ref.signatureKey) return false;
    const list = __ABX_SHOPPING_CAPTURE.orphans.get(ref.signatureKey) || [];
    const now = Date.now();
    const fresh = list.filter(item => item && item.expiresAt > now);
    if (fresh.length !== list.length) {
        if (fresh.length) __ABX_SHOPPING_CAPTURE.orphans.set(ref.signatureKey, fresh);
        else __ABX_SHOPPING_CAPTURE.orphans.delete(ref.signatureKey);
    }
    const matches = fresh.filter(item => abxShoppingRefMatchesRequest(ref, item.info));
    if (matches.length !== 1) return false;
    const orphan = matches[0];
    const attached = abxShoppingSetResults(ref, orphan.results);
    if (attached) abxShoppingForgetOrphan(ref.signatureKey, orphan);
    return attached;
}
function abxAddShoppingPlaceholder(convId, turn, evt, query) {
    if (!query) return null;
    if (!Array.isArray(turn.shoppingBlocks)) turn.shoppingBlocks = [];
    const tu = evt && evt.tool_use || {};
    const signed = tu.signed_params || {};
    const signature = typeof signed.sig === 'string' ? signed.sig : '';
    const nonce = typeof signed.nonce === 'string' ? signed.nonce : '';
    const signatureKey = abxShoppingCorrelationKey(query, signature, nonce);
    const eventId = tu.id == null ? '' : String(tu.id);
    const seenKey = signatureKey
        ? JSON.stringify([String(convId || ''), String(turn.index), signatureKey])
        : (eventId ? JSON.stringify([String(convId || ''), String(turn.index), eventId, String(query)]) : '');
    if (seenKey && __ABX_SHOPPING_CAPTURE.seen.has(seenKey)) return null;
    if (seenKey) __ABX_SHOPPING_CAPTURE.seen.add(seenKey);

    const block = {
        query: String(query),
        offset: turn.answerMd.length,
        results: null,
        resultsCaptured: false
    };
    const inlineResults = evt && evt.service_response && evt.service_response.results;
    if (Array.isArray(inlineResults)) {
        block.results = inlineResults.slice();
        block.resultsCaptured = true;
    }
    turn.shoppingBlocks.push(block);
    if (block.resultsCaptured) return block;

    const eventConversationId = typeof signed.conversation === 'string' ? signed.conversation : '';
    const queryKey = abxShoppingQueryKey(convId, query);
    const ref = {
        convId: String(convId || ''),
        eventConversationId,
        query: String(query),
        queryKey,
        signatureKey,
        block,
        turn
    };
    abxShoppingAddRef(__ABX_SHOPPING_CAPTURE.byQuery, queryKey, ref);
    if (signatureKey) {
        abxShoppingAddRef(__ABX_SHOPPING_CAPTURE.bySignature, signatureKey, ref);
        abxShoppingTryAttachOrphan(ref);
    }
    return block;
}
function abxShoppingStoreOrphan(info, results, key) {
    if (!key || !Array.isArray(results)) return;
    const list = __ABX_SHOPPING_CAPTURE.orphans.get(key) || [];
    const duplicate = list.some(item => item.info && item.info.convId === info.convId
        && item.info.query === info.query && item.info.signature === info.signature
        && item.info.nonce === info.nonce);
    if (duplicate) return;
    const orphan = {
        info: { convId: info.convId, query: info.query, signature: info.signature, nonce: info.nonce },
        results: results.slice(),
        expiresAt: Date.now() + 120000
    };
    list.push(orphan);
    __ABX_SHOPPING_CAPTURE.orphans.set(key, list);
    setTimeout(() => abxShoppingForgetOrphan(key, orphan), 120000);
}
function abxAttachShoppingResults(info, results) {
    if (!info || !Array.isArray(results)) return false;
    const signatureKey = abxShoppingCorrelationKey(info.query, info.signature, info.nonce);
    const queryKey = abxShoppingQueryKey(info.convId, info.query);
    const signedRefs = signatureKey
        ? (__ABX_SHOPPING_CAPTURE.bySignature.get(signatureKey) || [])
            .filter(ref => !ref.block.resultsCaptured && abxShoppingRefMatchesRequest(ref, info))
        : [];
    if (signedRefs.length === 1) return abxShoppingSetResults(signedRefs[0], results);
    if (signedRefs.length > 1) return false;

    /* A strict query fallback is allowed only when exactly one unresolved block
       exists for this conversation/query. Repeated identical queries stay unpaired. */
    const queryRefs = (__ABX_SHOPPING_CAPTURE.byQuery.get(queryKey) || [])
        .filter(ref => !ref.block.resultsCaptured && abxShoppingRefMatchesRequest(ref, info));
    if (queryRefs.length === 1) return abxShoppingSetResults(queryRefs[0], results);
    if (signatureKey) abxShoppingStoreOrphan(info, results, signatureKey);
    return false;
}
'''
add(
    "shopping-event-and-response-association-helpers",
    "/* --- Event reducer (real Brave stream types) --- */",
    SHOPPING_CAPTURE_HELPERS + "\n/* --- Event reducer (real Brave stream types) --- */",
)

add(
    "shopping-block-placeholder-event-handler",
    "        case 'augment_with_news':\n"
    "        case 'augment_with_discussions':\n"
    "        case 'augment_with_videos':\n"
    "        case 'augment_with_web':\n"
    "        case 'augment_with_images':\n"
    "        case 'augment_with_shopping':\n"
    "        case 'augment_with_places':\n"
    "        case 'augment_with_products':\n"
    "        case 'tool_use': {\n"
    "            let name = evt.type;\n"
    "            let q = evt.query || '';\n"
    "            const tu = evt.tool_use || {};\n"
    "            if (tu.name) name = tu.name;\n"
    "            if (!q && tu.arguments && tu.arguments.q) q = tu.arguments.q;\n"
    "            if (!q && Array.isArray(tu.arguments && tu.arguments.queries) && tu.arguments.queries.length) {\n"
    "                q = tu.arguments.queries[0];\n"
    "            }\n"
    "            turn.augmentations.push({ type: name, query: q });\n"
    "            break;\n"
    "        }",
    "        case 'augment_with_shopping': {\n"
    "            const q = typeof evt.query === 'string' ? evt.query : '';\n"
    "            turn.augmentations.push({ type: 'augment_with_shopping', query: q });\n"
    "            abxAddShoppingPlaceholder(convId, turn, evt, q);\n"
    "            break;\n"
    "        }\n\n"
    "        case 'augment_with_news':\n"
    "        case 'augment_with_discussions':\n"
    "        case 'augment_with_videos':\n"
    "        case 'augment_with_web':\n"
    "        case 'augment_with_images':\n"
    "        case 'augment_with_places':\n"
    "        case 'augment_with_products':\n"
    "        case 'tool_use': {\n"
    "            let name = evt.type;\n"
    "            let q = evt.query || '';\n"
    "            const tu = evt.tool_use || {};\n"
    "            if (tu.name) name = tu.name;\n"
    "            if (!q && tu.arguments && tu.arguments.q) q = tu.arguments.q;\n"
    "            if (!q && Array.isArray(tu.arguments && tu.arguments.queries) && tu.arguments.queries.length) {\n"
    "                q = tu.arguments.queries[0];\n"
    "            }\n"
    "            turn.augmentations.push({ type: name, query: q });\n"
    "            break;\n"
    "        }",
)

RUN_TOOL_HELPERS = r'''/* --- Passive shopping /run_tool response capture. No request is issued or altered. --- */
function abxIsRunToolEndpoint(url) {
    try {
        const base = window.location && window.location.href || 'https://search.brave.com/ask';
        const target = new URL(String(url || ''), base);
        const origin = window.location && window.location.origin || 'https://search.brave.com';
        return target.origin === origin && target.pathname === '/api/tap/v1/run_tool';
    } catch (e) { return false; }
}
function abxReadFetchRequestBody(input, init) {
    if (init && typeof init.body === 'string') return Promise.resolve(init.body);
    if ((!init || init.body == null) && input && typeof input.clone === 'function') {
        try { return input.clone().text().catch(() => null); } catch (e) {}
    }
    return Promise.resolve(null);
}
function abxParseShoppingRequestInfo(url, body) {
    let payload = null;
    try {
        if (body && typeof body === 'object') payload = body;
        else if (typeof body === 'string' && body) payload = JSON.parse(body);
    } catch (e) { return null; }
    if (payload && payload.data && typeof payload.data === 'object') payload = payload.data;
    if (!payload || payload.name !== 'augment_with_shopping') return null;

    const args = payload.arguments && typeof payload.arguments === 'object' ? payload.arguments : {};
    const signed = payload.signed_params && typeof payload.signed_params === 'object' ? payload.signed_params : {};
    const argumentQuery = typeof args.q === 'string' ? args.q : '';
    const signedQuery = typeof signed.q === 'string' ? signed.q : '';
    if (argumentQuery && signedQuery && argumentQuery !== signedQuery) return null;
    const query = argumentQuery || signedQuery;
    if (!query) return null;

    let urlConversation = '';
    try {
        const base = window.location && window.location.href || 'https://search.brave.com/ask';
        urlConversation = new URL(String(url || ''), base).searchParams.get('live_conversation') || '';
    } catch (e) {}
    const signedConversation = typeof signed.conversation === 'string' ? signed.conversation : '';
    if (urlConversation && signedConversation && urlConversation !== signedConversation) return null;
    const convId = signedConversation || urlConversation;
    if (!convId) return null;

    return {
        name: 'augment_with_shopping',
        convId,
        query,
        signature: typeof signed.sig === 'string' ? signed.sig : '',
        nonce: typeof signed.nonce === 'string' ? signed.nonce : ''
    };
}
function abxCaptureRunToolResponse(info, data) {
    if (!info || info.name !== 'augment_with_shopping') return false;
    const payload = data && data.data !== undefined ? data.data : data;
    const events = Array.isArray(payload) ? payload : (payload && typeof payload === 'object' ? [payload] : []);
    const matches = events.filter(evt => evt && evt.type === 'augment_with_shopping' && evt.query === info.query);
    if (matches.length !== 1) return false;
    const service = matches[0].service_response || {};
    if (service.type && service.type !== 'shopping') return false;
    if (!Array.isArray(service.results)) return false;
    return abxAttachShoppingResults(info, service.results);
}
function abxBeginRunToolRequest(infoPromise) {
    let finish;
    const entry = {
        done: false,
        infoPromise: Promise.resolve(infoPromise).catch(() => null),
        donePromise: new Promise(resolve => { finish = resolve; }),
        finish: null
    };
    entry.finish = finish;
    __ABX_SHOPPING_CAPTURE.inflight.add(entry);
    return entry;
}
function abxFinishRunToolRequest(entry) {
    if (!entry || entry.done) return;
    entry.done = true;
    __ABX_SHOPPING_CAPTURE.inflight.delete(entry);
    try { entry.finish(); } catch (e) {}
}
function abxWaitWithTimeout(promise, timeoutMs) {
    const limit = Math.max(0, Number(timeoutMs) || 0);
    return new Promise(resolve => {
        let settled = false;
        const timer = setTimeout(() => {
            if (settled) return;
            settled = true;
            resolve(null);
        }, limit);
        Promise.resolve(promise).then(value => {
            if (settled) return;
            settled = true;
            clearTimeout(timer);
            resolve(value);
        }, () => {
            if (settled) return;
            settled = true;
            clearTimeout(timer);
            resolve(null);
        });
    });
}
async function abxWaitForShoppingRunTools(timeoutMs) {
    const entries = Array.from(__ABX_SHOPPING_CAPTURE.inflight);
    if (!entries.length) return;
    const limit = Math.max(0, Number(timeoutMs) || 5000);
    const deadline = Date.now() + limit;
    const infos = await abxWaitWithTimeout(Promise.all(entries.map(entry => entry.infoPromise)), limit);
    if (!infos) return;
    const relevant = entries.filter((entry, index) => infos[index] && infos[index].name === 'augment_with_shopping');
    if (!relevant.length) return;
    const remaining = Math.max(0, deadline - Date.now());
    if (remaining) await abxWaitWithTimeout(Promise.all(relevant.map(entry => entry.donePromise)), remaining);
}
'''
add(
    "passive-run-tool-capture-helpers",
    "/* --- fetch wrapper --- */",
    RUN_TOOL_HELPERS + "\n/* --- fetch wrapper --- */",
)

FETCH_WRAPPER = r'''var __abxFetchWrapper = function (input, init) {
    const url = (typeof input === 'string') ? input : (input && input.url) || '';
    const isStream = url.indexOf('/api/tap/v1/stream') !== -1;
    const isState  = url.indexOf('/api/tap/v1/get_current_state') !== -1;
    const isRunTool = abxIsRunToolEndpoint(url);

    if (!isStream && !isState && !isRunTool) {
        return arguments.length >= 2 ? origFetch(input, init) : origFetch(input);
    }

    const runToolInfoPromise = isRunTool
        ? abxReadFetchRequestBody(input, init).then(body => abxParseShoppingRequestInfo(url, body)).catch(() => null)
        : Promise.resolve(null);
    const runToolTicket = isRunTool ? abxBeginRunToolRequest(runToolInfoPromise) : null;

    let ctx = null;
    if (isStream) {
        const m = url.match(/[?&]id=([a-f0-9]+)/i);
        if (m) {
            const conv = __ABX.convs[m[1]];
            ctx = { convId: m[1], index: conv ? conv.turns.length : 0 };
        } else {
            ctx = abxLiveCtx();
        }
    }

    const promise = arguments.length >= 2 ? origFetch(input, init) : origFetch(input);

    return promise.then(function (res) {
        try {
            abxRefreshLiveCtx(ctx);
            if (isRunTool) {
                Promise.resolve(runToolInfoPromise)
                    .then(info => {
                        if (!info) return null;
                        return res.clone().json().then(data => {
                            abxCaptureRunToolResponse(info, data);
                        });
                    })
                    .catch(() => {})
                    .then(() => abxFinishRunToolRequest(runToolTicket));
                return res;
            }
            if (isStream && res.body && typeof res.body.tee === 'function') {
                /* tee() instead of clone(): Firefox clone() starves streaming branches. */
                const [pageSide, sniffSide] = res.body.tee();

                (async () => {
                    const rd = sniffSide.getReader();
                    const dc = new TextDecoder();
                    let buf = '';
                    try {
                        while (true) {
                            const { done, value } = await rd.read();
                            if (done) break;
                            buf += dc.decode(value, { stream: true });
                            buf = buf.replace(/\r\n/g, '\n').replace(/\r/g, '\n');
                            let i;
                            while ((i = buf.indexOf('\n')) !== -1) {
                                const line = buf.slice(0, i);
                                buf = buf.slice(i + 1);
                                if (!line.trim()) continue;
                                try {
                                    let s = line.trim();
                                    if (s.indexOf('data:') === 0) s = s.slice(5).trim();
                                    if (!s || s === '[DONE]' || s === '"[DONE]"') continue;
                                    const obj = JSON.parse(s);
                                    if (obj && obj.type) abxHandleEvent(obj, ctx);
                                } catch (e) {}
                            }
                        }
                        if (buf.trim()) {
                            try {
                                let s = buf.trim();
                                if (s.indexOf('data:') === 0) s = s.slice(5).trim();
                                const obj = JSON.parse(s);
                                if (obj && obj.type) abxHandleEvent(obj, ctx);
                            } catch (e) {}
                        }
                    } catch (e) {}
                })();

                const headers = new Headers(res.headers);
                headers.delete('content-encoding');
                headers.delete('content-length');
                return new Response(pageSide, {
                    status: res.status,
                    statusText: res.statusText,
                    headers
                });
            }

            if (isState) {
                res.clone().json().then(j => abxHandleState(url, j)).catch(() => {});
            }
        } catch (e) {
            abxFinishRunToolRequest(runToolTicket);
        }
        return res;
    }, function (error) {
        abxFinishRunToolRequest(runToolTicket);
        throw error;
    });
};

'''
add_region(
    "fetch-wrapper-passively-captures-run-tool-results",
    "var __abxFetchWrapper = function (input, init) {",
    "try { window.fetch = __abxFetchWrapper; }",
    FETCH_WRAPPER,
)

XHR_WRAPPER = r'''/* --- XHR backup --- */
const OrigXHR = window.XMLHttpRequest;
function PatchedXHR() {
    const xhr = new OrigXHR();
    let _url = '';
    let _runToolInfo = null;
    let _runToolTicket = null;
    const oo = xhr.open;
    xhr.open = function (m, u) {
        _url = u || '';
        return oo.apply(xhr, arguments);
    };
    const os = xhr.send;
    xhr.send = function (body) {
        if (abxIsRunToolEndpoint(_url)) {
            _runToolInfo = abxParseShoppingRequestInfo(_url, body);
            if (_runToolInfo) _runToolTicket = abxBeginRunToolRequest(Promise.resolve(_runToolInfo));
        }
        try { return os.apply(xhr, arguments); }
        catch (error) { abxFinishRunToolRequest(_runToolTicket); throw error; }
    };
    xhr.addEventListener('load', function () {
        try {
            if (_url.indexOf('/api/tap/v1/stream') !== -1 && xhr.responseText) {
                const m = _url.match(/[?&]id=([a-f0-9]+)/i);
                let xctx;
                if (m) {
                    const conv = __ABX.convs[m[1]];
                    xctx = { convId: m[1], index: conv ? conv.turns.length : 0 };
                } else {
                    xctx = abxLiveCtx();
                    abxRefreshLiveCtx(xctx);
                }
                abxParseStream(xhr.responseText, xctx);
            } else if (_url.indexOf('get_current_state') !== -1) {
                abxHandleState(_url, JSON.parse(xhr.responseText));
            } else if (_runToolInfo && xhr.responseText) {
                abxCaptureRunToolResponse(_runToolInfo, JSON.parse(xhr.responseText));
            }
        } catch (e) {}
    });
    xhr.addEventListener('loadend', function () {
        abxFinishRunToolRequest(_runToolTicket);
    });
    return xhr;
}
PatchedXHR.prototype = OrigXHR.prototype;
try { window.XMLHttpRequest = PatchedXHR; }
catch (e) { console.warn('[ABX] XHR wrapper not installable here.'); }

'''
add_region(
    "xhr-wrapper-passively-captures-run-tool-results",
    "/* --- XHR backup --- */",
    "function abxParseStream(text, ctx) {",
    XHR_WRAPPER,
)

VISIBLE_CONVERSATION = r'''async function abxBuildVisibleConversation(mode) {
    const searchAtStart = location.search;
    const questions = extractDomQuestions();
    const answers = await copyAIAnswers();
    await abxWaitForShoppingRunTools(5000);
    if (location.search !== searchAtStart || JSON.stringify(extractDomQuestions()) !== JSON.stringify(questions)) {
        throw new Error('The conversation changed during capture. Stay on one conversation and export again.');
    }
    const conversation = [];
    const sources = [];
    let answerCount = 0, matchedCount = 0;
    questions.forEach((question, i) => {
        conversation.push({ type: 'user', content: question, index: i + 1 });
        const answer = answers[i] || '';
        if (!answer.trim()) return;
        answerCount++;
        const match = answers.abxCopied && answers.abxCopied[i] ? abxMatchVisibleAnswer(question, answer) : null;
        const shoppingMatch = abxMatchVisibleShopping(question, answer);
        if (match) matchedCount++;
        const assistantContent = match && mode !== 'clipboard' ? match.answerMd.trim() : answer;
        const shoppingBlocks = shoppingMatch
            ? abxProjectShoppingBlocks(shoppingMatch.answerMd, assistantContent, shoppingMatch.shoppingBlocks)
            : [];
        const assistantMessage = { type: 'assistant', content: assistantContent, index: i + 1 };
        if (shoppingBlocks.length) assistantMessage.shoppingBlocks = shoppingBlocks;
        conversation.push(assistantMessage);
        if (match && Object.keys(match.citationsById || {}).length) {
            sources.push({ index: i + 1, citations: Object.values(match.citationsById || {}),
                augmentations: match.augmentations || [], ragUrls: match.ragUrls || [] });
        }
    });
    if (mode === 'api' && matchedCount !== answerCount) {
        throw new Error('API only: not every visible answer could be verified against captured Brave data. Switch to Auto to keep the answers shown and include cited Sources only for verified matches.');
    }
    if (sources.length) conversation.sourcesByTurn = sources;
    conversation.apiTurnCount = matchedCount;
    return { conversation, usedMode: mode !== 'clipboard' && answerCount > 0 && matchedCount === answerCount ? 'api' : 'clipboard' };
}'''
add_region(
    "visible-answer-shopping-match-and-position-transfer",
    "async function abxBuildVisibleConversation(mode) {",
    "\n\n/* --- Conversation / turn store --- */",
    VISIBLE_CONVERSATION,
)

SHOPPING_MATCH_HELPERS = r'''function abxShoppingCandidateSignature(turn) {
    const blocks = Array.isArray(turn && turn.shoppingBlocks) ? turn.shoppingBlocks : [];
    return JSON.stringify(blocks.map(block => ({
        query: String(block && block.query || ''),
        offset: Number(block && block.offset),
        results: Array.isArray(block && block.results) ? block.results : null
    })));
}
function abxMatchVisibleShopping(question, answer) {
    const key = abxAnswerKey(answer);
    if (!key) return null;
    const matches = abxVisibleCandidates(question).filter(turn => abxAnswerKey(turn.answerMd) === key);
    if (!matches.length) return null;
    /* Identical prose in two captures can still have different product sets. */
    if (new Set(matches.map(abxShoppingCandidateSignature)).size !== 1) return null;
    return matches[0];
}
function abxRawOffsetForKeyOffset(value, keyOffset) {
    const text = String(value == null ? '' : value);
    const target = Math.max(0, Math.floor(Number(keyOffset) || 0));
    if (!target) return text.length - text.trimStart().length;
    let normalized = 0;
    let i = 0;
    let started = false;
    while (i < text.length) {
        if (/\s/.test(text[i])) {
            while (i < text.length && /\s/.test(text[i])) i++;
            if (started && i < text.length) {
                normalized++;
                if (normalized >= target) return i;
            }
        } else {
            i++;
            normalized++;
            started = true;
            if (normalized >= target) return i;
        }
    }
    return text.length;
}
function abxProjectShoppingBlocks(sourceText, targetText, blocks) {
    const source = String(sourceText == null ? '' : sourceText);
    const target = String(targetText == null ? '' : targetText);
    if (abxAnswerKey(source) !== abxAnswerKey(target) || !Array.isArray(blocks)) return [];
    const projected = [];
    blocks.forEach((block, order) => {
        if (!block || !Array.isArray(block.results)) return;
        const rawOffset = Number(block.offset);
        if (!Number.isFinite(rawOffset)) return;
        const safeOffset = Math.max(0, Math.min(source.length, Math.floor(rawOffset)));
        const keyOffset = abxAnswerKey(source.slice(0, safeOffset)).length;
        const targetOffset = source === target
            ? safeOffset
            : Math.max(0, Math.min(target.length, abxRawOffsetForKeyOffset(target, keyOffset)));
        projected.push({ query: String(block.query || ''), offset: targetOffset, results: block.results, order });
    });
    projected.sort((a, b) => a.offset - b.offset || a.order - b.order);
    return projected.map(block => ({ query: block.query, offset: block.offset, results: block.results }));
}
'''
ANSWER_MATCH_REGION = source[
    source.find("function abxMatchVisibleAnswer(question, answer) {"):
    source.find("\nasync function abxBuildVisibleConversation(mode) {")
]
add_region(
    "shopping-answer-match-and-offset-projection",
    "function abxMatchVisibleAnswer(question, answer) {",
    "\nasync function abxBuildVisibleConversation(mode) {",
    ANSWER_MATCH_REGION + "\n\n" + SHOPPING_MATCH_HELPERS.rstrip(),
)

# Retain all answer segments when Brave's Copy action is unavailable; match still gates the API join.
COPY_AI_ANSWERS = r'''async function copyAIAnswers() {
    const answers = [];
    answers.abxCopied = [];
    const rounds = Array.from(document.querySelectorAll('.tap-round'))
        .filter(tr => tr.querySelector('.message.user .user-bubble'));
    for (const tr of rounds) {
        const assistantNodes = Array.from(tr.querySelectorAll('.message.assistant'));
        if (!assistantNodes.length) { answers.push(''); answers.abxCopied.push(false); continue; }
        const button = findCopyButton(tr, 'assistant');
        let text = await clickAndCapture(button);
        const copied = text !== null && !!String(text).trim();
        if (!copied) {
            const segments = assistantNodes.map(ans => {
                const clone = ans.cloneNode(true);
                clone.querySelectorAll('button, [role="toolbar"], .enrichment-carousel-button-left, .enrichment-carousel-button-right, .header-button, .enrichment-button, .logo-row-button').forEach(el => el.remove());
                return (clone.textContent || '').trim();
            }).filter(Boolean);
            text = segments.join('\n\n');
        }
        answers.push(String(text || '').trim());
        answers.abxCopied.push(copied);
    }
    if (answers.length !== extractDomQuestions().length) {
        throw new Error('Question/answer layout could not be aligned safely. No export was created.');
    }
    return answers;
}'''
add_region(
    "dom-fallback-collects-all-assistant-segments",
    "async function copyAIAnswers() {",
    "\n\nfunction buildConversationSimple(userMessages, aiAnswers) {",
    COPY_AI_ANSWERS,
)

SHOPPING_RENDERERS = r'''function abxShoppingHttpUrl(value) {
    if (typeof value !== 'string' || !value.trim()) return '';
    try {
        const url = new URL(value.trim().replace(/&amp;/gi, '&'));
        return (url.protocol === 'http:' || url.protocol === 'https:') ? url.href : '';
    } catch (e) { return ''; }
}
function abxShoppingText(value) {
    return String(value == null ? '' : value).replace(/\s+/g, ' ').trim();
}
function abxEscapeShoppingMarkdown(value) {
    return abxShoppingText(value)
        .replace(/\\/g, '\\\\')
        .replace(/\[/g, '\\[')
        .replace(/\]/g, '\\]')
        .replace(/\|/g, '\\|');
}
function abxShoppingMarkdownLink(label, url) {
    const safeUrl = abxShoppingHttpUrl(url);
    const text = abxEscapeShoppingMarkdown(label);
    if (!safeUrl) return text;
    const destination = safeUrl.replace(/[()|]/g, character => {
        if (character === '(') return '%28';
        if (character === ')') return '%29';
        return '%7C';
    });
    return '[' + text + '](' + destination + ')';
}
function abxShoppingOfferLabel(offer) {
    const currency = abxShoppingText(offer && offer.priceCurrency).toUpperCase();
    const price = offer && offer.price != null ? abxShoppingText(offer.price) : '';
    if (!price) return '';
    if (currency === 'USD') return 'US$' + price;
    return currency ? currency + ' ' + price : price;
}
function abxShoppingPriceKey(value) {
    const raw = abxShoppingText(value);
    if (!raw) return '';
    const numeric = Number(raw);
    return Number.isFinite(numeric) ? 'number:' + String(numeric) : 'text:' + raw;
}
function abxShoppingUrlKey(value) {
    const safeUrl = abxShoppingHttpUrl(value);
    if (!safeUrl) return '';
    try {
        const url = new URL(safeUrl);
        const hostname = url.hostname.replace(/^www\./i, '').toLowerCase();
        const port = url.port ? ':' + url.port : '';
        return url.protocol + '//' + hostname + port + url.pathname + url.search + url.hash;
    } catch (e) { return ''; }
}
function abxShoppingHasWww(value) {
    const safeUrl = abxShoppingHttpUrl(value);
    if (!safeUrl) return false;
    try { return /^www\./i.test(new URL(safeUrl).hostname); }
    catch (e) { return false; }
}
function abxShoppingIsGenericListingUrl(value) {
    const safeUrl = abxShoppingHttpUrl(value);
    if (!safeUrl) return false;
    try {
        const url = new URL(safeUrl);
        const path = url.pathname.toLowerCase();
        if (/(?:^|\/)(?:products?|items?|dp|itm|sku)(?:\/|$)/.test(path)) return false;
        if (/(?:^|\/)(?:category|categories|collection|collections|search|browse|listing|listings)(?:\/|$)/.test(path)) return true;
        if (/\/shop\/(?:all(?:-products|-accessories)?|accessories\/all|categories?|collections?)(?:\/|$)/.test(path)) return true;
        const searchKeys = new Set(['q', 'query', 'search', 'keyword', '_nkw']);
        for (const key of url.searchParams.keys()) {
            if (searchKeys.has(key.toLowerCase())) return true;
        }
        return false;
    } catch (e) { return false; }
}
function abxShoppingChooseProductUrl(item) {
    item = item && typeof item === 'object' ? item : {};
    const product = item.product && typeof item.product === 'object' ? item.product : {};
    const itemUrl = abxShoppingHttpUrl(item.url);
    const productUrl = abxShoppingHttpUrl(product.url);
    if (!itemUrl) return productUrl;
    if (!productUrl) return itemUrl;
    const itemKey = abxShoppingUrlKey(itemUrl);
    const productKey = abxShoppingUrlKey(productUrl);
    if (itemKey && itemKey === productKey) {
        return !abxShoppingHasWww(itemUrl) && abxShoppingHasWww(productUrl) ? productUrl : itemUrl;
    }
    if (abxShoppingIsGenericListingUrl(itemUrl)
        && !abxShoppingIsGenericListingUrl(productUrl)) return productUrl;
    return itemUrl;
}
function abxShoppingDeduplicateResults(results) {
    const source = Array.isArray(results) ? results : [];
    const kept = [];
    const positions = new Map();
    source.forEach((item, index) => {
        const productUrl = abxShoppingPrepareItem(item, index).productUrl;
        const key = abxShoppingUrlKey(productUrl);
        if (!key || !positions.has(key)) {
            if (key) positions.set(key, kept.length);
            kept.push({ item, productUrl });
            return;
        }
        const position = positions.get(key);
        const current = kept[position];
        if (!abxShoppingHasWww(current.productUrl) && abxShoppingHasWww(productUrl)) {
            kept[position] = { item, productUrl };
        }
    });
    return kept.map(record => record.item);
}
function abxShoppingOfferIdentityKey(offer) {
    const rawUrl = abxShoppingText(offer && offer.url);
    const destination = abxShoppingHttpUrl(rawUrl) || rawUrl;
    const price = abxShoppingPriceKey(offer && offer.price);
    const currency = abxShoppingText(offer && offer.priceCurrency).toUpperCase();
    return JSON.stringify([destination, price, currency]);
}
function abxShoppingDeduplicateOffers(offers, primaryOffer) {
    /* The primary price already represents this destination; show only alternate offer URLs. */
    const primaryDestination = abxShoppingUrlKey(primaryOffer && primaryOffer.url);
    const seen = new Set();
    const output = [];
    (Array.isArray(offers) ? offers : []).forEach(offer => {
        const destination = abxShoppingUrlKey(offer && offer.url);
        if (primaryDestination && destination === primaryDestination) return;
        const key = abxShoppingOfferIdentityKey(offer);
        if (seen.has(key)) return;
        seen.add(key);
        output.push(offer);
    });
    return output;
}
function abxShoppingOtherOfferGroups(entry) {
    const item = entry && typeof entry === 'object' ? entry : {};
    const offers = Array.isArray(item.otherOffers) ? item.otherOffers : [];
    const groups = [];
    const byDestination = new Map();
    offers.forEach(offer => {
        const destination = abxShoppingHttpUrl(offer && offer.url);
        if (!destination) {
            groups.push({ destination: '', offers: [offer], sameDestination: false });
            return;
        }
        let group = byDestination.get(destination);
        if (!group) {
            group = { destination, offers: [], sameDestination: false };
            byDestination.set(destination, group);
            groups.push(group);
        }
        group.offers.push(offer);
    });
    return groups.map(group => ({
        destination: group.destination,
        offers: group.offers,
        sameDestination: !!group.destination && group.offers.length > 1
    }));
}

function abxShoppingDomainInfo(item, selectedUrl) {
    const productUrl = abxShoppingHttpUrl(selectedUrl || (item && item.url) || (item && item.product && item.product.url));
    const rawHost = abxShoppingText(item && item.meta_url && item.meta_url.hostname);
    let hostname = '';
    try {
        if (rawHost) {
            const candidate = /^https?:\/\//i.test(rawHost) ? rawHost : 'https://' + rawHost;
            const parsed = new URL(candidate);
            if (parsed.protocol === 'http:' || parsed.protocol === 'https:') hostname = parsed.hostname;
        }
    } catch (e) {}
    if (!hostname && productUrl) {
        try { hostname = new URL(productUrl).hostname; } catch (e) {}
    }
    let rootUrl = '';
    if (productUrl) {
        try { rootUrl = new URL(productUrl).origin + '/'; } catch (e) {}
    }
    if (!rootUrl && hostname) rootUrl = 'https://' + hostname + '/';
    return { label: hostname.replace(/^www\./i, ''), url: rootUrl };
}
function abxShoppingPrimaryPrice(product, offers) {
    const rawPrice = product && product.price != null ? abxShoppingText(product.price) : '';
    let matchedOfferIndex = -1;
    const numericPrice = rawPrice ? Number(rawPrice) : NaN;
    if (Number.isFinite(numericPrice)) {
        matchedOfferIndex = offers.findIndex(offer => offer && offer.price != null
            && Number.isFinite(Number(offer.price)) && Number(offer.price) === numericPrice);
    }
    /* The bare product.price field can omit currency; display only an offer price/currency. */
    if (matchedOfferIndex < 0) matchedOfferIndex = offers.findIndex(offer => !!abxShoppingOfferLabel(offer));
    if (matchedOfferIndex >= 0) {
        return { label: abxShoppingOfferLabel(offers[matchedOfferIndex]), matchedOfferIndex };
    }
    return { label: '', matchedOfferIndex: -1 };
}
function abxShoppingPrepareItem(item, index) {
    item = item && typeof item === 'object' ? item : {};
    const product = item.product && typeof item.product === 'object' ? item.product : {};
    const productUrl = abxShoppingChooseProductUrl(item);
    const offers = Array.isArray(product.offers) ? product.offers : [];
    const primaryPrice = abxShoppingPrimaryPrice(product, offers);
    const primaryOffer = primaryPrice.matchedOfferIndex >= 0 ? offers[primaryPrice.matchedOfferIndex] : null;
    const otherOffers = abxShoppingDeduplicateOffers(
        offers.filter((offer, offerIndex) => offerIndex !== primaryPrice.matchedOfferIndex), primaryOffer
    );
    return {
        title: abxShoppingText(item.title || product.name || ('Shopping result ' + (index + 1))),
        productUrl,
        domain: abxShoppingDomainInfo(item, productUrl),
        price: primaryPrice.label,
        otherOffers
    };
}
function abxRenderShoppingMarkdown(block) {
    const rawResults = Array.isArray(block && block.results) ? block.results : [];
    const results = abxShoppingDeduplicateResults(rawResults);
    let md = '### Shopping results\n\n';
    if (!results.length) return md + '_No items were returned._\n';
    md += '_Brave-reported prices may be cached and may not match current retailer prices; they are not verified against retailer listings._\n\n';
    md += '| Product | Product | Product |\n| --- | --- | --- |\n';
    for (let rowStart = 0; rowStart < results.length; rowStart += 3) {
        const cells = [];
        for (let column = 0; column < 3; column++) {
            const index = rowStart + column;
            if (index >= results.length) {
                cells.push('');
                continue;
            }
            const entry = abxShoppingPrepareItem(results[index], index);
            const parts = [];
            if (entry.price) parts.push(abxEscapeShoppingMarkdown(entry.price));
            if (entry.domain.label) parts.push(abxEscapeShoppingMarkdown(entry.domain.label));
            parts.push(abxShoppingMarkdownLink(entry.title, entry.productUrl));
            let cell = (index + 1) + '. ' + parts.join(' — ');
            abxShoppingOtherOfferGroups(entry).forEach(group => {
                const prefix = group.sameDestination
                    ? 'Other Brave-reported prices at this alternate destination (not separate verified live offers): '
                    : 'Other Brave-reported offers: ';
                const offers = group.offers.map(offer =>
                    abxShoppingMarkdownLink(abxShoppingOfferLabel(offer) || 'Offer', offer && offer.url));
                cell += ' · ' + prefix + offers.join('; ');
            });
            cells.push(cell);
        }
        md += '| ' + cells.join(' | ') + ' |\n';
    }
    return md + '\n';
}
function abxRenderShoppingHTML(block) {
    const rawResults = Array.isArray(block && block.results) ? block.results : [];
    const results = abxShoppingDeduplicateResults(rawResults);
    let html = '<section class="shopping-block" aria-label="Shopping results">';
    html += '<h3 class="shopping-block-title">Shopping results</h3>';
    if (!results.length) return html + '<p class="shopping-empty">No items were returned.</p></section>';
    html += '<p class="shopping-price-disclaimer">Brave-reported prices may be cached and may not match current retailer prices; they are not verified against retailer listings.</p>';
    const renderLink = (label, url, className) => {
        const text = escapeHtml(label);
        const safeUrl = abxShoppingHttpUrl(url);
        const linkClass = className ? ' class="' + className + '"' : '';
        const textClass = className ? ' class="' + className + '-text"' : '';
        return safeUrl
            ? '<a' + linkClass + ' href="' + escapeHtml(safeUrl) + '" target="_blank" rel="noopener noreferrer">' + text + '</a>'
            : '<span' + textClass + '>' + text + '</span>';
    };
    html += '<ol class="shopping-grid" aria-label="Shopping results">';
    results.forEach((item, index) => {
        const entry = abxShoppingPrepareItem(item, index);
        const parts = [];
        if (entry.price) parts.push('<span class="shopping-price">' + escapeHtml(entry.price) + '</span>');
        if (entry.domain.label) parts.push('<span class="shopping-merchant">' + escapeHtml(entry.domain.label) + '</span>');
        parts.push('<span class="shopping-product-title">' + renderLink(entry.title, entry.productUrl, 'shopping-title-link') + '</span>');
        html += '<li class="shopping-item"><article><div class="shopping-item-line"><span class="shopping-number">' + (index + 1) + '.</span> ' + parts.join(' <span class="shopping-separator">—</span> ') + '</div>';
        abxShoppingOtherOfferGroups(entry).forEach(group => {
            const prefix = group.sameDestination
                ? 'Other Brave-reported prices at this alternate destination (not separate verified live offers): '
                : 'Other Brave-reported offers: ';
            html += '<p class="shopping-extra-offers">' + prefix;
            html += group.offers.map(offer => renderLink(
                abxShoppingOfferLabel(offer) || 'Offer', offer && offer.url, 'shopping-offer-link'
            )).join('; ');
            html += '</p>';
        });
        html += '</article></li>';
    });
    return html + '</ol></section>';
}
function abxInsertShoppingBlocks(content, blocks, renderBlock, normalizeMarkdownGap) {
    const text = String(content == null ? '' : content);
    if (!Array.isArray(blocks) || !blocks.length) return text;
    const valid = blocks.map((block, order) => ({ block, order, offset: Number(block && block.offset) }))
        .filter(item => item.block && Array.isArray(item.block.results) && Number.isFinite(item.offset))
        .map(item => ({ block: item.block, order: item.order, offset: Math.max(0, Math.min(text.length, Math.floor(item.offset))) }))
        .sort((a, b) => a.offset - b.offset || a.order - b.order);
    if (!valid.length) return text;
    let output = '';
    let cursor = 0;
    valid.forEach(item => {
        output += text.slice(cursor, item.offset);
        const rendered = String(renderBlock(item.block) || '');
        if (normalizeMarkdownGap) {
            output += '\n\n' + rendered.replace(/\n+$/, '') + '\n\n';
            const followingText = text.slice(item.offset);
            const leadingBlankLines = followingText.match(/^(?:[ \t]*\r?\n)+/);
            cursor = item.offset + (leadingBlankLines ? leadingBlankLines[0].length : 0);
        } else {
            output += '\n\n' + rendered + '\n\n';
            cursor = item.offset;
        }
    });
    return output + text.slice(cursor);
}
function abxMarkdownWithShopping(content, blocks) {
    return abxInsertShoppingBlocks(content, blocks, abxRenderShoppingMarkdown, true);
}
function abxHtmlMarkdownWithShopping(content, blocks) {
    return abxInsertShoppingBlocks(content, blocks, abxRenderShoppingHTML, false);
}
'''
add(
    "static-markdown-and-html-shopping-renderers",
    "function generateMarkdown(title, conversation, usedMode, chatUrl) {",
    SHOPPING_RENDERERS + "\nfunction generateMarkdown(title, conversation, usedMode, chatUrl) {",
)
add(
    "markdown-shopping-blocks-at-answer-offsets",
    "            md += m.content + '\\n\\n';",
    "            const shoppingMarkdown = abxMarkdownWithShopping(m.content, m.shoppingBlocks);\n"
    "            if (Array.isArray(m.shoppingBlocks) && m.shoppingBlocks.some(block => Array.isArray(block && block.results))) {\n"
    "                md += shoppingMarkdown.replace(/\\n+$/, '') + '\\n\\n';\n"
    "            } else {\n"
    "                md += shoppingMarkdown + '\\n\\n';\n"
    "            }",
)
add(
    "html-and-pdf-shopping-blocks-at-answer-offsets",
    "            contentHTML += marked.parse(m.content);",
    "            contentHTML += marked.parse(abxHtmlMarkdownWithShopping(m.content, m.shoppingBlocks));",
)

SHOPPING_CSS = r'''.shopping-block {
  margin: 1.5rem 0;
  padding: 1rem 1.15rem;
  border: 1px solid var(--border-color);
  border-left: 4px solid var(--accent);
  border-radius: 10px;
  background: var(--bg-blockquote-note);
  color: var(--text-primary);
}
.shopping-block-title { margin: 0 0 0.6rem; padding: 0; border: 0; color: var(--text-accent); }
.shopping-price-disclaimer { margin: 0 0 0.75rem; color: var(--text-secondary); font-size: 0.9em; line-height: 1.45; }
.shopping-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 0.65rem;
  list-style: none;
  margin: 0;
  padding: 0;
}
.shopping-item {
  min-width: 0;
  margin: 0;
  padding: 0.7rem;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  background: var(--bg-surface);
}
.shopping-item article { min-width: 0; }
.shopping-item-line { line-height: 1.5; overflow-wrap: anywhere; }
.shopping-number, .shopping-price { font-weight: 650; }
.shopping-merchant { color: var(--text-secondary); }
.shopping-title-link, .shopping-offer-link {
  color: var(--text-accent);
  text-decoration: underline;
  text-underline-offset: 0.12em;
  overflow-wrap: anywhere;
}
.shopping-separator { color: var(--text-secondary); }
.shopping-extra-offers { margin: 0.3rem 0 0; color: var(--text-secondary); font-size: 0.9em; line-height: 1.45; overflow-wrap: anywhere; }
.shopping-extra-offers a { color: var(--text-accent); }
.shopping-empty { margin: 0; }
@media screen and (max-width: 720px) {
  .shopping-grid { grid-template-columns: minmax(0, 1fr); }
}
@media print {
  .shopping-block { background: transparent !important; border-color: #cbd5e1 !important; border-left-color: #475569 !important; break-inside: auto; page-break-inside: auto; }
  .shopping-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 0.4rem; }
  .shopping-item { padding: 0.5rem; break-inside: avoid-page; page-break-inside: avoid; }
}
'''
add(
    "print-friendly-pdf-hides-shopping-results",
    "  .citations-block { background: #ffffff !important; }\n  ` : ''}",
    "  .citations-block { background: #ffffff !important; }\n  .shopping-block { display: none !important; }\n  ` : ''}",
)

add(
    "static-shopping-content-styles",
    "p { margin-bottom: 0; }\n.answer > * + * { margin-top: 1.5rem; }",
    "p { margin-bottom: 0; }\n.answer > * + * { margin-top: 1.5rem; }\n\n" + SHOPPING_CSS.rstrip(),
)

HTML_PRINT_PREFERENCES = r'''    const includeSourcesInPrint = pdfMode === 'reading' ? true : (pdfMode === 'printing' ? false : sourcesInPrint);
    const hideSourcesPrintCSS = includeSourcesInPrint ? '' : `
<style id="hide-sources-print">
@media print { .citations-block { display: none !important; } }
</style>`;
    const includeShoppingInPrint = pdfMode === 'reading' ? true : (pdfMode === 'printing' ? false : (options.shoppingInPrint === undefined ? loadShoppingInPrint() : !!options.shoppingInPrint));
    const hideShoppingPrintCSS = includeShoppingInPrint ? '' : `
<style id="hide-shopping-print">
@media print { .shopping-block { display: none !important; } }
</style>`;'''
add_region(
    "downloaded-html-shopping-print-checkbox-preference",
    "    const includeSourcesInPrint = ",
    "\n\n    const sourcesByTurn = {};",
    HTML_PRINT_PREFERENCES,
)
add(
    "inject-shopping-print-style-into-downloaded-html",
    "${hideSourcesPrintCSS}",
    "${hideSourcesPrintCSS}\n${hideShoppingPrintCSS}",
)

# Copy diagnostics are generated from a strict allowlist and never serialize runtime errors or transcript data.
DIAGNOSTICS_HELPERS = r'''/* --- Local-only Copy diagnostics. Only the allowlisted settings, category, elapsed time, and counts leave this function. --- */
function abxSafeDiagnosticMode(value) {
    return ['auto', 'api', 'clipboard'].indexOf(value) !== -1 ? value : 'auto';
}
function abxSafeDiagnosticProfile(value) {
    return value === 'reading' || value === 'printing' ? value : 'not-selected';
}
function abxSafeDiagnosticCount(value) {
    const number = Number(value);
    return Number.isFinite(number) && number >= 0 ? Math.min(1000000000, Math.floor(number)) : 0;
}
function abxEmptyDiagnosticCounts() {
    return { questions: 0, visibleAnswers: 0, matches: 0, citations: 0, shoppingBlocks: 0, shoppingItems: 0 };
}
function abxBeginExportDiagnostics(settings) {
    const picked = settings && typeof settings === 'object' ? settings : {};
    const formats = picked.formats && typeof picked.formats === 'object' ? picked.formats : {};
    const selectedFormats = { markdown: !!formats.markdown, html: !!formats.html, pdf: !!formats.pdf };
    const attempt = {
        startedAt: Date.now(),
        mode: abxSafeDiagnosticMode(picked.mode),
        formats: selectedFormats,
        pdfProfile: selectedFormats.pdf ? abxSafeDiagnosticProfile(picked.pdfProfile) : 'not-selected',
        failureCategory: 'in-progress',
        elapsedMs: null,
        counts: abxEmptyDiagnosticCounts()
    };
    __ABX_LAST_EXPORT_DIAGNOSTICS = attempt;
    return attempt;
}
function abxUpdateExportDiagnostics(attempt, conversation) {
    if (!attempt || !Array.isArray(conversation)) return;
    const users = conversation.filter(message => message && message.type === 'user');
    const assistants = conversation.filter(message => message && message.type === 'assistant');
    const sources = Array.isArray(conversation.sourcesByTurn) ? conversation.sourcesByTurn : [];
    const blocks = assistants.reduce((all, message) => all.concat(Array.isArray(message.shoppingBlocks) ? message.shoppingBlocks : []), []);
    const availableBlocks = blocks.filter(block => block && Array.isArray(block.results));
    attempt.counts = {
        questions: users.length,
        visibleAnswers: assistants.length,
        matches: abxSafeDiagnosticCount(conversation.apiTurnCount),
        citations: sources.reduce((sum, source) => sum + (Array.isArray(source && source.citations) ? source.citations.length : 0), 0),
        shoppingBlocks: availableBlocks.length,
        shoppingItems: availableBlocks.reduce((sum, block) => sum + block.results.length, 0)
    };
}
function abxFinishExportDiagnostics(attempt, category) {
    if (!attempt) return;
    const allowed = ['none', 'answer-capture', 'markdown-export', 'html-export', 'pdf-preview', 'unexpected'];
    attempt.failureCategory = allowed.indexOf(category) !== -1 ? category : 'unexpected';
    attempt.elapsedMs = abxSafeDiagnosticCount(Date.now() - attempt.startedAt);
}
function abxBuildDiagnosticsReport(selection) {
    const picked = selection && typeof selection === 'object' ? selection : {};
    const formats = picked.formats && typeof picked.formats === 'object' ? picked.formats : {};
    const selectedFormats = {
        markdown: !!formats.markdown,
        html: !!formats.html,
        pdf: !!formats.pdf
    };
    const last = __ABX_LAST_EXPORT_DIAGNOSTICS;
    const storedCounts = last && last.counts && typeof last.counts === 'object' ? last.counts : {};
    const report = {
        scriptVersion: CONFIG.SCRIPT_VERSION,
        selectedMode: abxSafeDiagnosticMode(picked.mode),
        selectedFormats,
        selectedPdfProfile: selectedFormats.pdf ? abxSafeDiagnosticProfile(picked.pdfProfile) : 'not-selected',
        lastAttempt: {
            mode: last ? abxSafeDiagnosticMode(last.mode) : 'not-run',
            formats: last && last.formats ? {
                markdown: !!last.formats.markdown,
                html: !!last.formats.html,
                pdf: !!last.formats.pdf
            } : { markdown: false, html: false, pdf: false },
            pdfProfile: last && last.formats && last.formats.pdf ? abxSafeDiagnosticProfile(last.pdfProfile) : 'not-selected',
            failureCategory: last && ['in-progress', 'none', 'answer-capture', 'markdown-export', 'html-export', 'pdf-preview', 'unexpected'].indexOf(last.failureCategory) !== -1
                ? last.failureCategory : 'not-run',
            elapsedMs: last && Number.isFinite(Number(last.elapsedMs)) ? abxSafeDiagnosticCount(last.elapsedMs) : null,
            counts: {
                questions: abxSafeDiagnosticCount(storedCounts.questions),
                visibleAnswers: abxSafeDiagnosticCount(storedCounts.visibleAnswers),
                matches: abxSafeDiagnosticCount(storedCounts.matches),
                citations: abxSafeDiagnosticCount(storedCounts.citations),
                shoppingBlocks: abxSafeDiagnosticCount(storedCounts.shoppingBlocks),
                shoppingItems: abxSafeDiagnosticCount(storedCounts.shoppingItems)
            }
        }
    };
    return JSON.stringify(report, null, 2);
}
function abxReadDiagnosticsSelection(dialog) {
    const selectedMode = dialog && dialog.querySelector('input[name="export-mode"]:checked');
    const markdown = dialog && dialog.querySelector('#export-markdown');
    const html = dialog && dialog.querySelector('#export-html');
    const pdf = dialog && dialog.querySelector('#export-pdf');
    const profile = dialog && dialog.querySelector('input[name="pdf-profile"]:checked');
    return {
        mode: selectedMode ? selectedMode.value : 'auto',
        formats: { markdown: !!(markdown && markdown.checked), html: !!(html && html.checked), pdf: !!(pdf && pdf.checked) },
        pdfProfile: profile ? profile.value : loadPdfProfile()
    };
}
async function abxCopyDiagnosticsReport(reportText) {
    const text = String(reportText || '');
    try {
        const clipboard = navigator.clipboard;
        if (clipboard && typeof __ABX_NATIVE_CLIPBOARD_WRITE_TEXT === 'function') {
            await __ABX_NATIVE_CLIPBOARD_WRITE_TEXT.call(clipboard, text);
            return true;
        }
    } catch (e) {}
    let textarea = null;
    try {
        textarea = document.createElement('textarea');
        textarea.value = text;
        textarea.setAttribute('aria-hidden', 'true');
        textarea.style.position = 'fixed';
        textarea.style.left = '-10000px';
        textarea.style.top = '0';
        document.body.appendChild(textarea);
        textarea.focus();
        textarea.select();
        return !!document.execCommand('copy');
    } catch (e) {
        return false;
    } finally {
        if (textarea && textarea.parentNode) textarea.parentNode.removeChild(textarea);
    }
}
function showDiagnosticsPreview(selection) {
    const report = abxBuildDiagnosticsReport(selection);
    const overlay = document.createElement('div');
    overlay.className = 'export-dialog-wrapper abx-diagnostics-preview';
    overlay.setAttribute('data-abx-local-only', 'true');

    const panel = document.createElement('div');
    panel.className = 'export-dialog-content abx-diagnostics-content';
    panel.setAttribute('role', 'dialog');
    panel.setAttribute('aria-modal', 'true');
    panel.setAttribute('aria-labelledby', 'abx-diagnostics-title');

    const heading = document.createElement('h2');
    heading.id = 'abx-diagnostics-title';
    heading.textContent = 'Copy diagnostics';
    const intro = document.createElement('p');
    intro.className = 'export-dialog-hint';
    intro.textContent = 'Generated locally in this tab. Nothing is sent. Review the allowlisted settings, coarse failure category, elapsed time, and counts below.';
    const preview = document.createElement('pre');
    preview.className = 'abx-diagnostics-report';
    preview.textContent = report;
    const warning = document.createElement('p');
    warning.className = 'abx-diagnostics-warning';
    warning.textContent = 'Copying this report will replace whatever is currently on your clipboard.';
    const status = document.createElement('p');
    status.className = 'export-dialog-hint';
    status.setAttribute('role', 'status');
    status.setAttribute('aria-live', 'polite');
    const actions = document.createElement('div');
    actions.className = 'export-dialog-buttons abx-diagnostics-actions';
    const cancel = document.createElement('button');
    cancel.type = 'button';
    cancel.className = 'export-dialog-btn export-dialog-btn-cancel';
    cancel.textContent = 'Cancel';
    const copy = document.createElement('button');
    copy.type = 'button';
    copy.id = 'copy-diagnostics-confirm';
    copy.className = 'export-dialog-btn export-dialog-btn-download';
    copy.textContent = 'Copy report';

    actions.appendChild(cancel);
    actions.appendChild(copy);
    panel.appendChild(heading);
    panel.appendChild(intro);
    panel.appendChild(preview);
    panel.appendChild(warning);
    panel.appendChild(status);
    panel.appendChild(actions);
    overlay.appendChild(panel);
    document.body.appendChild(overlay);

    const close = () => overlay.remove();
    cancel.addEventListener('click', close);
    overlay.addEventListener('click', event => { if (event.target === overlay) close(); });
    overlay.addEventListener('keydown', event => { if (event.key === 'Escape') close(); });
    copy.addEventListener('click', async () => {
        copy.disabled = true;
        const copied = await abxCopyDiagnosticsReport(report);
        if (copied) {
            status.textContent = 'Copied. Your clipboard was replaced. Nothing was sent.';
            copy.textContent = 'Copied';
        } else {
            status.textContent = 'Copy failed. No data was sent.';
            copy.disabled = false;
        }
    });
    copy.focus();
    return overlay;
}
'''
add(
    "local-only-strict-allowlist-copy-diagnostics-ui-helpers",
    "function showExportDialog() {",
    DIAGNOSTICS_HELPERS + "\nfunction showExportDialog() {",
)

# Make the opt-in preview discoverable without coupling it to Export or transmitting anything.
add(
    "export-dialog-opt-in-diagnostics-preview-control",
    "        <div class=\"export-dialog-note\">\n            <span>Need something? </span>",
    "        <div class=\"export-dialog-diagnostics\" aria-labelledby=\"diagnostics-option-title\">\n"
    "            <div id=\"diagnostics-option-title\" class=\"export-dialog-label\">Optional Copy diagnostics</div>\n"
    "            <p class=\"export-dialog-hint\">The report is generated locally and is never sent. It contains only the script version, selected settings, a coarse failure category, elapsed time, and counts.</p>\n"
    "            <button type=\"button\" id=\"review-diagnostics-btn\" class=\"export-dialog-btn export-dialog-btn-cancel export-dialog-btn-small\">Review diagnostics</button>\n"
    "        </div>\n\n"
    "        <div class=\"export-dialog-note\">\n            <span>Need something? </span>",
)
add_region(
    "compact-reordered-export-format-options",
    "            <div class=\"export-dialog-formats\">",
    "\n        </fieldset>",
    r'''            <div class="export-dialog-formats">
                <label class="export-dialog-option export-dialog-option--format" for="export-markdown" title="Download Markdown.">
                    <input type="checkbox" id="export-markdown" ${formatPrefs.markdown ? 'checked' : ''}><span>Markdown</span>
                </label>
                <label class="export-dialog-option export-dialog-option--format" for="export-html" title="Download a standalone HTML file.">
                    <input type="checkbox" id="export-html" ${formatPrefs.html ? 'checked' : ''}><span>HTML</span>
                </label>
                <label class="export-dialog-option export-dialog-option--format" for="export-pdf" title="Choose a PDF style and open the print preview.">
                    <input type="checkbox" id="export-pdf" aria-controls="pdf-profile-group" aria-expanded="${formatPrefs.pdf ? 'true' : 'false'}" ${formatPrefs.pdf ? 'checked' : ''}><span>PDF</span>
                </label>
            </div>
            <div id="pdf-profile-group" class="export-dialog-pdf-profile" role="group" aria-labelledby="pdf-profile-label" aria-describedby="pdf-profile-help" hidden>
                <div id="pdf-profile-label" class="export-dialog-label">PDF style</div>
                <div class="export-dialog-profile-options" role="radiogroup" aria-labelledby="pdf-profile-label" aria-describedby="pdf-profile-help">
                    <label class="export-dialog-option export-dialog-option--profile" for="pdf-profile-reading" title="Keep the HTML-like reader look, available Sources, and captured shopping.">
                        <input type="radio" id="pdf-profile-reading" name="pdf-profile" value="reading" ${loadPdfProfile() === 'reading' ? 'checked' : ''}>
                        <span class="export-dialog-profile-copy"><strong>Reading</strong><small>HTML-like look · Sources + shopping</small></span>
                    </label>
                    <label class="export-dialog-option export-dialog-option--profile" for="pdf-profile-printing" title="Use smaller text and hide Sources and shopping for paper.">
                        <input type="radio" id="pdf-profile-printing" name="pdf-profile" value="printing" ${loadPdfProfile() === 'printing' ? 'checked' : ''}>
                        <span class="export-dialog-profile-copy"><strong>Print-friendly</strong><small>Smaller type · hides Sources + shopping</small></span>
                    </label>
                </div>
                <p id="pdf-profile-help" class="export-dialog-hint">Opens the browser print preview. Choose Save as PDF. Turn on Background graphics to keep color fills.</p>
            </div>
            <div id="html-print-options" class="export-dialog-html-print" role="group" aria-labelledby="html-print-label" aria-describedby="html-print-help" hidden>
                <div id="html-print-label" class="export-dialog-label">HTML print options</div>
                <label class="export-dialog-option export-dialog-option--sources" for="sources-in-print">
                    <input type="checkbox" id="sources-in-print" ${loadSourcesInPrint() ? 'checked' : ''}>
                    <span>Include Sources</span>
                </label>
                <label class="export-dialog-option export-dialog-option--sources" for="shopping-in-print">
                    <input type="checkbox" id="shopping-in-print" ${loadShoppingInPrint() ? 'checked' : ''}>
                    <span>Include shopping results</span>
                </label>
                <p id="html-print-help" class="export-dialog-hint">For Ctrl+P from the downloaded HTML only—not its screen view or PDF. Shopping appears only when matching results were captured.</p>
            </div>''',
)

add(
    "concise-export-answer-capture-status-copy",
    "    let sourceStatus;\n"
    "    if (CONFIG.EXPORT_MODE === 'clipboard') {\n"
    "        sourceStatus = 'Clipboard only: exports the answers shown. Cited Sources are included only when captured data verifies a match.';\n"
    "    } else if (coveredTurns > 0) {\n"
    "        sourceStatus = 'Captured Brave answer data found (' + coveredTurns + ' records). Auto matches it to the answers shown before using it or adding cited Sources.';\n"
    "    } else {\n"
    "        sourceStatus = 'No captured Brave answer data yet. Auto can still export the answers shown; unverified Sources are left out.';\n"
    "    }",
    "    let sourceStatus;\n"
    "    if (CONFIG.EXPORT_MODE === 'clipboard') {\n"
    "        sourceStatus = 'Clipboard capture uses the answers shown. Sources need a verified match.';\n"
    "    } else if (coveredTurns > 0) {\n"
    "        sourceStatus = 'Captured answer data: ' + coveredTurns + ' records. Auto uses it only when an answer matches.';\n"
    "    } else {\n"
    "        sourceStatus = 'No captured answer data. Auto still exports visible answers; Sources need a verified match.';\n"
    "    }",
)

add(
    "show-local-shopping-capture-count-in-export-dialog",
    "    const fs = getDisplayFontSettings();",
    "    let shoppingStatus = 'No shopping results captured for this conversation.';\n"
    "    try {\n"
    "        let itemCount = 0;\n"
    "        let pendingBlock = false;\n"
    "        const now = Date.now();\n"
    "        relevant.forEach(conv => {\n"
    "            const updatedAt = Number(conv && conv.updatedAt);\n"
    "            if (!conv || !Array.isArray(conv.turns) || !Number.isFinite(updatedAt) || now - updatedAt > 12 * 60 * 60 * 1000) return;\n"
    "            conv.turns.forEach(turn => {\n"
    "                (Array.isArray(turn.shoppingBlocks) ? turn.shoppingBlocks : []).forEach(block => {\n"
    "                    if (Array.isArray(block && block.results)) itemCount += block.results.length;\n"
    "                    else pendingBlock = true;\n"
    "                });\n"
    "            });\n"
    "        });\n"
    "        if (itemCount > 0) shoppingStatus = itemCount + (itemCount === 1 ? ' shopping result captured.' : ' shopping results captured.');\n"
    "        else if (pendingBlock) shoppingStatus = 'Shopping results still loading.';\n"
    "    } catch (e) {}\n\n"
    "    const fs = getDisplayFontSettings();",
)
add(
    "show-shopping-capture-status-in-dialog",
    "        <div class=\"export-dialog-status\" role=\"status\" aria-live=\"polite\">${sourceStatus}</div>",
    "        <div class=\"export-dialog-status\" role=\"status\" aria-live=\"polite\">${sourceStatus}<span id=\"shopping-capture-status\" class=\"export-dialog-shopping-status\">${shoppingStatus}</span></div>",
)

add(
    "reading-pdf-uses-html-light-page-ground",
    "    const pageBg = '#ffffff';",
    "    const pageBg = reading ? '#f8fafc' : '#ffffff';",
)
add(
    "scope-system-font-comment-to-non-reading-print",
    "  /* Use platform fonts in PDF output. Firefox/Cairo's ToUnicode mapping can\n     corrupt some glyphs in the custom variable fonts; suppress ligatures too. */",
    "  /* Use platform fonts for standalone HTML printing and Print-friendly PDF.\n"
    "     Firefox/Cairo ToUnicode mapping can corrupt some glyphs in custom variable fonts;\n"
    "     Reading opts into the HTML font stack below, with ligatures suppressed. */",
)

READING_PROFILE_CSS = r"""  /* Reading keeps the HTML light-reader presentation; print mechanics remain. */
  html, body, body * {
    font-family: var(--font-base) !important;
    font-variant-ligatures: none !important;
    font-feature-settings: "liga" 0, "clig" 0, "dlig" 0 !important;
  }
  pre, pre *, code, kbd, samp {
    font-family: var(--font-mono) !important;
    font-variant-ligatures: none !important;
    font-feature-settings: "liga" 0, "clig" 0, "dlig" 0 !important;
  }
  .question pre.question-text {
    font-family: var(--font-base) !important;
    font-variant-ligatures: none !important;
    font-feature-settings: "liga" 0, "clig" 0, "dlig" 0 !important;
  }
  html, body { background: #f8fafc !important; }
  body { line-height: 1.7 !important; }
  .main-content { padding: 1.25rem 1.4rem !important; max-width: 100% !important; }
  .header {
    padding: 1.5rem 1.75rem !important;
    margin: 0 0 1.1rem !important;
    background: var(--bg-surface) !important;
    box-shadow: var(--shadow-md) !important;
    border: 1px solid var(--border-color) !important;
    border-radius: var(--radius-lg) !important;
    outline: 0 !important;
    text-align: center !important;
  }
  /* The body card spans pages, so keep its screen surface/padding but avoid page-edge rails. */
  .content {
    padding: 1.5rem !important;
    background: var(--bg-surface) !important;
    box-shadow: none !important;
    border: 0 !important;
    border-radius: 0 !important;
    outline: 0 !important;
  }
  .shopping-block {
    background: var(--bg-blockquote-note) !important;
    border-color: var(--border-color) !important;
    border-left-color: var(--accent) !important;
    border-radius: 10px !important;
    color: var(--text-primary) !important;
  }
  .shopping-item {
    background: var(--bg-surface) !important;
    border-color: var(--border-color) !important;
  }"""

add(
    "reading-pdf-restores-html-reader-fonts-and-surfaces",
    "  /* Preserve concise linked text in PDF; the anchor href remains clickable. */",
    "  /* Preserve concise linked text in PDF; the anchor href remains clickable. */\n"
    "  ${reading ? `\n" + READING_PROFILE_CSS + "\n  ` : ''}",
)

add(
    "persist-downloaded-html-shopping-print-option",
    "    syncHtmlPrintVisibility();\n\n    const pdfCheckbox = document.getElementById('export-pdf');",
    "    syncHtmlPrintVisibility();\n\n"
    "    const shoppingPrintCheckbox = document.getElementById('shopping-in-print');\n"
    "    if (shoppingPrintCheckbox) shoppingPrintCheckbox.addEventListener('change', () => saveShoppingInPrint(shoppingPrintCheckbox.checked));\n\n"
    "    const pdfCheckbox = document.getElementById('export-pdf');",
)

add(
    "reveal-pdf-style-with-reduced-motion-aware-scroll",
    "    const pdfCheckbox = document.getElementById('export-pdf');\n"
    "    const pdfProfileGroup = document.getElementById('pdf-profile-group');\n"
    "    const syncPdfProfileVisibility = () => {\n"
    "        if (pdfProfileGroup) pdfProfileGroup.hidden = !(pdfCheckbox && pdfCheckbox.checked);\n"
    "    };\n"
    "    if (pdfCheckbox) pdfCheckbox.addEventListener('change', syncPdfProfileVisibility);\n"
    "    document.querySelectorAll('input[name=\"pdf-profile\"]').forEach(radio => {\n"
    "        radio.addEventListener('change', () => { if (radio.checked) savePdfProfile(radio.value); });\n"
    "    });\n"
    "    syncPdfProfileVisibility();",
    "    const pdfCheckbox = document.getElementById('export-pdf');\n"
    "    const pdfProfileGroup = document.getElementById('pdf-profile-group');\n"
    "    const mainScroll = dialog.querySelector('.export-dialog-main-scroll');\n"
    "    const scrollPdfStyleIntoView = () => {\n"
    "        if (!mainScroll || !pdfProfileGroup) return;\n"
    "        requestAnimationFrame(() => {\n"
    "            const view = mainScroll.getBoundingClientRect();\n"
    "            const group = pdfProfileGroup.getBoundingClientRect();\n"
    "            let delta = 0;\n"
    "            if (group.bottom > view.bottom) delta = group.bottom - view.bottom + 8;\n"
    "            else if (group.top < view.top) delta = group.top - view.top - 8;\n"
    "            if (!delta) return;\n"
    "            let reduceMotion = false;\n"
    "            try { reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) {}\n"
    "            mainScroll.scrollTo({ top: Math.max(0, mainScroll.scrollTop + delta), behavior: reduceMotion ? 'auto' : 'smooth' });\n"
    "        });\n"
    "    };\n"
    "    const syncPdfProfileVisibility = (reveal) => {\n"
    "        const visible = !!(pdfCheckbox && pdfCheckbox.checked);\n"
    "        if (pdfProfileGroup) pdfProfileGroup.hidden = !visible;\n"
    "        if (pdfCheckbox) pdfCheckbox.setAttribute('aria-expanded', String(visible));\n"
    "        if (visible && reveal) scrollPdfStyleIntoView();\n"
    "    };\n"
    "    if (pdfCheckbox) pdfCheckbox.addEventListener('change', () => syncPdfProfileVisibility(true));\n"
    "    document.querySelectorAll('input[name=\"pdf-profile\"]').forEach(radio => {\n"
    "        radio.addEventListener('change', () => { if (radio.checked) savePdfProfile(radio.value); });\n"
    "    });\n"
    "    syncPdfProfileVisibility(!!(pdfCheckbox && pdfCheckbox.checked));",
)

add(
    "concise-capture-method-dynamic-help",
    "    const captureMethodHelpText = {\n"
    "        auto: 'Keeps the answer versions currently shown. Matching captured Brave data supplies the answer text and cited Sources; unmatched answers stay visible without unverified Sources.',\n"
    "        api: 'Every visible answer must match captured Brave data. If any answer cannot be verified, nothing is exported.',\n"
    "        clipboard: 'Uses the visible answer text from Brave’s Copy buttons. Cited Sources are included only when the copied answer matches captured data.'\n"
    "    };",
    "    const captureMethodHelpText = {\n"
    "        auto: 'Uses the answer shown. Sources appear only for verified matches.',\n"
    "        api: 'Every answer must match captured data, or export stops.',\n"
    "        clipboard: 'Uses Brave’s Copy buttons. Sources require a verified match.'\n"
    "    };",
)

add(
    "wire-diagnostics-review-button-to-current-selections",
    "    document.body.appendChild(dialog);\n\n    const captureMethodHelp = dialog.querySelector('#capture-method-help');",
    "    document.body.appendChild(dialog);\n\n"
    "    const diagnosticsReviewButton = dialog.querySelector('#review-diagnostics-btn');\n"
    "    if (diagnosticsReviewButton) diagnosticsReviewButton.addEventListener('click', () => {\n"
    "        showDiagnosticsPreview(abxReadDiagnosticsSelection(dialog));\n"
    "    });\n\n"
    "    const captureMethodHelp = dialog.querySelector('#capture-method-help');",
)

add(
    "export-dialog-scroll-body-and-fixed-actions",
    "    <div class=\"export-dialog-content\" role=\"dialog\" aria-modal=\"true\" aria-labelledby=\"export-dialog-title\">\n",
    "    <div class=\"export-dialog-content export-dialog-main-content\" role=\"dialog\" aria-modal=\"true\" aria-labelledby=\"export-dialog-title\">\n"
    "        <div class=\"export-dialog-main-scroll\">\n",
)
add(
    "pin-export-cancel-and-export-buttons-outside-scroll-body",
    "        <div class=\"export-dialog-buttons\">",
    "        </div>\n\n        <div class=\"export-dialog-buttons\">",
)
add(
    "save-shopping-print-setting-when-confirming-export",
    "        const sourcesInPrint = !!(sourcesCheckbox && sourcesCheckbox.checked);\n        saveSourcesInPrint(sourcesInPrint);",
    "        const sourcesInPrint = !!(sourcesCheckbox && sourcesCheckbox.checked);\n        saveSourcesInPrint(sourcesInPrint);\n"
    "        const shoppingCheckbox = document.getElementById('shopping-in-print');\n"
    "        const shoppingInPrint = !!(shoppingCheckbox && shoppingCheckbox.checked);\n"
    "        saveShoppingInPrint(shoppingInPrint);",
)
add(
    "return-downloaded-html-shopping-print-setting",
    "            sourcesInPrint: sourcesInPrint,\n            pdfProfile: pdfProfile",
    "            sourcesInPrint: sourcesInPrint,\n            shoppingInPrint: shoppingInPrint,\n            pdfProfile: pdfProfile",
)

DIALOG_LAYOUT_CSS = r'''.export-dialog-main-content {
  display: flex;
  flex-direction: column;
  height: min(760px, 90vh);
  max-height: calc(100vh - 24px);
  min-height: 0;
  padding: 0;
  overflow: hidden;
}
@supports (height: 100dvh) {
  .export-dialog-main-content {
    height: min(760px, calc(100dvh - 24px));
    max-height: calc(100dvh - 24px);
  }
}
.export-dialog-shopping-status { display: block; margin-top: 4px; font-size: 12px; }
.export-dialog-main-scroll {
  flex: 1 1 auto;
  min-height: 0;
  overflow-x: hidden;
  overflow-y: auto;
  overscroll-behavior: contain;
  overflow-anchor: none;
  scrollbar-gutter: stable;
  scroll-behavior: smooth;
  padding: 26px 26px 0;
}
.export-dialog-main-content .export-dialog-buttons {
  display: flex;
  flex-wrap: wrap;
  flex: 0 0 auto;
  margin: 0;
  padding: 12px 26px 18px;
  border-top: 1px solid var(--abx-dialog-border);
  background: var(--abx-dialog-surface);
}
.export-dialog-content.export-dialog-main-content { padding: 0; }
@media (max-width: 540px) {
  .export-dialog-main-scroll { padding: 20px 20px 0; }
  .export-dialog-main-content .export-dialog-buttons { padding: 12px 20px 16px; }
}
@media (max-height: 680px) {
  .export-dialog-main-scroll { padding-top: 14px; }
  .export-dialog-content h2 { margin-bottom: 10px; padding-bottom: 8px; font-size: 20px; }
  .export-dialog-status { margin-bottom: 10px; }
  .export-dialog-shopping-status { margin-top: 3px; font-size: 11px; }
  .export-dialog-field { margin-bottom: 12px; }
  .export-dialog-group { margin-bottom: 12px; }
  .export-dialog-html-print, .export-dialog-pdf-profile { margin-top: 8px; padding-top: 8px; }
  .export-dialog-main-content .export-dialog-buttons { padding-top: 8px; padding-bottom: 10px; }
}
@media (prefers-reduced-motion: reduce) {
  .export-dialog-main-scroll { scroll-behavior: auto; }
}
'''

PDF_PROFILE_CSS = r'''.export-dialog-profile-options {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 8px;
}
.export-dialog-option--profile {
  align-items: flex-start;
  justify-content: flex-start;
  gap: 8px;
  min-width: 0;
  min-height: 64px;
  padding: 9px;
  border: 1px solid var(--abx-dialog-border);
  border-radius: 9px;
  background: var(--abx-dialog-surface-muted);
  white-space: normal;
}
.export-dialog-option--profile:has(input:checked) {
  border-color: var(--abx-dialog-accent);
  background: var(--abx-dialog-selected);
}
.export-dialog-option--profile input[type="radio"] {
  width: 16px;
  height: 16px;
  margin: 2px 0 0;
}
.export-dialog-profile-copy {
  display: flex;
  flex-direction: column;
  gap: 3px;
  min-width: 0;
}
.export-dialog-profile-copy strong { font-size: 13px; line-height: 1.2; }
.export-dialog-profile-copy small {
  color: var(--abx-dialog-muted);
  font-size: 11px;
  line-height: 1.35;
}
.export-dialog-pdf-profile .export-dialog-hint { margin-top: 6px; }
@media (max-width: 390px) {
  .export-dialog-option--profile { min-height: 72px; padding: 8px; }
  .export-dialog-profile-copy small { font-size: 10.5px; }
}
'''

DIAGNOSTICS_CSS = r'''.export-dialog-diagnostics {
  margin: 0 0 14px;
  padding: 12px;
  border: 1px solid var(--abx-dialog-border);
  border-radius: 8px;
  background: var(--abx-dialog-surface-muted);
}
.export-dialog-diagnostics .export-dialog-label { margin-bottom: 0; }
.export-dialog-diagnostics .export-dialog-hint { margin: 5px 0 8px; }
.abx-diagnostics-report {
  max-height: 42vh;
  overflow: auto;
  margin: 12px 0;
  padding: 12px;
  border: 1px solid var(--abx-dialog-border);
  border-radius: 8px;
  background: var(--abx-dialog-surface-muted);
  color: var(--abx-dialog-text);
  white-space: pre-wrap;
  overflow-wrap: anywhere;
  font: 12px/1.5 ui-monospace, SFMono-Regular, Consolas, monospace !important;
}
.abx-diagnostics-warning {
  margin: 0 0 10px;
  padding: 10px 12px;
  border-left: 4px solid #b45309;
  border-radius: 4px;
  background: #fff7ed;
  color: #7c2d12;
  font-size: 13px;
  line-height: 1.45;
}
.abx-diagnostics-actions { margin-top: 14px; }
@media (prefers-color-scheme: dark) {
  .abx-diagnostics-warning { background: #431407; color: #ffedd5; border-left-color: #fb923c; }
}
'''
add(
    "capture-method-summary-matches-font-details-spacing",
    "details#font-settings-block[open] > summary { margin-bottom: 14px; }",
    "details#font-settings-block[open] > summary, details#capture-method-block[open] > summary { margin-bottom: 14px; }",
)
add(
    "diagnostics-preview-local-warning-and-report-styles",
    ".export-dialog-note { margin: 2px 0 16px; color: var(--abx-dialog-muted); font-size: 13px; }",
    ".export-dialog-note { margin: 2px 0 16px; color: var(--abx-dialog-muted); font-size: 13px; }\n\n" + DIALOG_LAYOUT_CSS.rstrip() + "\n\n" + PDF_PROFILE_CSS.rstrip() + "\n\n" + DIAGNOSTICS_CSS.rstrip(),
)

add(
    "shorten-font-size-help-title",
    "title=\"Base size plus Questions, Answers, Headings, and Code scales. Settings apply to exported HTML and PDF and are saved for future exports.\"",
    "title=\"Adjust base, question, answer, heading, and code sizes; settings are saved.\"",
)
add(
    "use-sentence-case-export-dialog-title",
    "        <h2 id=\"export-dialog-title\">Export Conversation</h2>",
    "        <h2 id=\"export-dialog-title\">Export conversation</h2>",
)

CAPTURE_METHOD_DETAILS = r'''        <details id="capture-method-block" class="export-dialog-field" aria-labelledby="capture-method-label" aria-describedby="capture-method-help capture-method-note">
            <summary id="capture-method-label" class="export-dialog-summary" title="Choose how answers are captured.">Capture method</summary>
            <div class="export-dialog-segmented" role="radiogroup" aria-labelledby="capture-method-label">
                <label class="export-dialog-option" title="Uses the answer shown. Sources require a verified match.">
                    <input type="radio" name="export-mode" value="auto" checked><span>Auto</span>
                </label>
                <label class="export-dialog-option" title="Requires every answer to match captured data; otherwise export stops.">
                    <input type="radio" name="export-mode" value="api"><span>API only</span>
                </label>
                <label class="export-dialog-option" title="Uses Brave’s Copy buttons. Sources require a verified match.">
                    <input type="radio" name="export-mode" value="clipboard"><span>Clipboard only</span>
                </label>
            </div>
            <p id="capture-method-help" class="export-dialog-hint" aria-live="polite">Auto uses the answer shown. Sources appear only for verified matches.</p>
            <p id="capture-method-note" class="export-dialog-hint">Brave’s Copy buttons may change your clipboard. Longer chats take longer to check.</p>
        </details>'''
add_region(
    "make-capture-method-collapsible",
    "        <fieldset class=\"export-dialog-group\" aria-labelledby=\"capture-method-label\"",
    "\n\n        <details id=\"font-settings-block\"",
    CAPTURE_METHOD_DETAILS,
)

# Keep time and counts in memory only; never retain conversation content or raw exceptions in diagnostics.
START_EXPORT = r'''async function startExport(title, exportMd, exportHtml, modeOverride, sourcesInPrint, pdfMode, printWindow, selectedPdfProfile, shoppingInPrint) {
    showOverlay();
    const mode = modeOverride || CONFIG.EXPORT_MODE || 'auto';
    const diagnosticAttempt = abxBeginExportDiagnostics({
        mode,
        formats: { markdown: !!exportMd, html: !!exportHtml, pdf: !!pdfMode },
        pdfProfile: selectedPdfProfile || pdfMode || 'not-selected'
    });
    let failureCategory = 'answer-capture';
    try {
        updateOverlay('Capturing visible answers and verifying API sources...');
        const captured = await abxBuildVisibleConversation(mode);
        const conversation = captured.conversation;
        const usedMode = captured.usedMode;
        abxUpdateExportDiagnostics(diagnosticAttempt, conversation);

        const chatUrl = getCurrentChatURL();

        if (exportMd) {
            failureCategory = 'markdown-export';
            updateOverlay('Generating Markdown...');
            const md = generateMarkdown(title, conversation, usedMode, chatUrl);
            downloadFile(md, sanitizeFilename(title) + '.md', 'text/markdown');
        }
        if (exportHtml) {
            failureCategory = 'html-export';
            updateOverlay('Generating HTML...');
            const html = generateHTML(title, conversation, usedMode, sourcesInPrint, { chatUrl: chatUrl, shoppingInPrint: shoppingInPrint });
            if (html) downloadFile(html, sanitizeFilename(title) + '.html', 'text/html');
        }
        if (pdfMode) {
            failureCategory = 'pdf-preview';
            updateOverlay(pdfMode === 'reading' ? 'Preparing reading PDF preview...' : 'Preparing print PDF preview...');
            const pdfHTML = generateHTML(title, conversation, usedMode, sourcesInPrint, { pdfMode: pdfMode, chatUrl: chatUrl });
            if (!pdfHTML) throw new Error('PDF preview HTML could not be generated.');
            await printHTMLInPopup(printWindow, pdfHTML);
        }

        updateOverlay(pdfMode ? 'Print dialog ready.' : 'Export complete! ✓');
        await sleep(pdfMode ? 300 : 900);
        hideOverlay();
        abxFinishExportDiagnostics(diagnosticAttempt, 'none');
    } catch (err) {
        abxFinishExportDiagnostics(diagnosticAttempt, failureCategory);
        console.error('Export failed:', err);
        if (printWindow && !printWindow.closed) printWindow.close();
        alert('Export failed. Check console for details.');
        hideOverlay();
    }
}'''
add_region(
    "export-flow-records-only-allowlisted-diagnostic-metrics",
    "async function startExport(title, exportMd, exportHtml, modeOverride, sourcesInPrint, pdfMode, printWindow) {",
    "\n\n/* =========================================================================\n * CLIPBOARD-WRITE CAPTURE (fallback)",
    START_EXPORT,
)

# Allow the DOM fallback to collect multiple Brave assistant segments while preserving the current copy behavior.
add(
    "pass-selected-pdf-and-shopping-print-settings-to-export",
    "        startExport(settings.title, exportMd, exportHtml, settings.chosenMode,\n            settings.sourcesInPrint, exportPdf ? settings.pdfProfile : null, printWindow);",
    "        startExport(settings.title, exportMd, exportHtml, settings.chosenMode,\n            settings.sourcesInPrint, exportPdf ? settings.pdfProfile : null, printWindow, settings.pdfProfile, settings.shoppingInPrint);",
)

manifest = {
    "source_sha256": source_hash,
    "source_version": "1.5.9",
    "output_version": "1.5.10",
    "output": "dev/Ask Brave Chat Exporter-1.5.10-shopping-diagnostics.js",
    "version_policy": "bump preserved 1.5.9 baseline to 1.5.10 for update propagation",
    "patches": plan,
}
OUTPUT.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"\nWrote {OUTPUT} ({len(plan)} guarded patches; base SHA-256 {source_hash})")
