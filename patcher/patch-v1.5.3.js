#!/usr/bin/env node
'use strict';

/*
 * patch-v1.5.3.js — Ask Brave Chat Exporter 1.5.2 -> 1.5.3
 *
 * Fixes:
 *   #8   partial file on Firefox — delayed URL.revokeObjectURL
 *   #9   cross-thread contamination — abxRelevantConversations()
 *   #10  SPA button lifecycle + font inheritance
 *   GM   honest detection (no broken bridge attempt)
 *   --   strip "Show more" from DOM questions
 *   --   restore list indent after the CSS reset
 *
 * Usage:
 *   node patch-v1.5.3.js "Ask Brave Chat Exporter-1.5.2.js"
 *   node patch-v1.5.3.js input.js output.js
 */

const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const INPUT  = process.argv[2] || 'Ask Brave Chat Exporter-1.5.2.js';
const OUTPUT = process.argv[3] || 'Ask Brave Chat Exporter-1.5.3.user.js';

// ---------------------------------------------------------------------------
// Block A — inserted right after 'use strict';
//   Button survival guard + font fix
//   Honest Greasemonkey detection
// ---------------------------------------------------------------------------
const BLOCK_A = [
    '',
    '/* --- ABX guards (added in 1.5.3) --- */',
    '(function abxInstallButtonGuard() {',
    "    var BTN = 'brave-export-btn';",
    '    function start() {',
    '        var root = document.documentElement;',
    '        if (!root || root.__abxGuardOn) return;',
    '        root.__abxGuardOn = true;',
    '        function setFont(b) {',
    '            if (!b || b.__abxFontOn) return;',
    '            try {',
    '                var f = getComputedStyle(document.body).fontFamily;',
    '                if (f) b.style.fontFamily = f;',
    '            } catch (e) {}',
    '            b.__abxFontOn = true;',
    '        }',
    '        function moveLive() {',
    '            var b = document.getElementById(BTN);',
    '            if (b && b.parentNode !== root) root.appendChild(b);',
    '            setFont(b);',
    '        }',
    '        new MutationObserver(function (muts) {',
    '            var removed = null;',
    '            muts.forEach(function (m) {',
    '                m.removedNodes.forEach(function (n) {',
    '                    if (removed || n.nodeType !== 1) return;',
    '                    if (n.id === BTN) removed = n;',
    "                    else if (n.querySelector) removed = n.querySelector('#' + BTN);",
    '                });',
    '            });',
    '            if (removed && !document.getElementById(BTN)) {',
    '                setFont(removed);',
    '                root.appendChild(removed);',
    '            } else {',
    '                moveLive();',
    '            }',
    '        }).observe(root, { childList: true, subtree: true });',
    '        moveLive();',
    '    }',
    '    if (document.documentElement) start();',
    "    else document.addEventListener('readystatechange', start, { once: true });",
    '})();',
    '',
    '(function abxDetectSandbox() {',
    '    try { var p = window.fetch; window.fetch = p; return; } catch (e) {}',
    "    console.warn('[ABX] Greasemonkey detected. API capture is disabled on this page'",
    "        + ' (Brave CSP blocks the required eval). Clipboard-write capture is active.'",
    "        + ' For full features install Tampermonkey or Violentmonkey.');",
    '})();',
    ''
].join('\n');

// ---------------------------------------------------------------------------
// Block B — inserted after `window.__ABX = __ABX;`
// ---------------------------------------------------------------------------
const BLOCK_B = [
    '',
    '/* --- Conversation selection (issue #9) --- */',
    'function abxRelevantConversations() {',
    '    var convs = __ABX.convs;',
    '    var values = Object.keys(convs).map(function (k) { return convs[k]; });',
    "    var urlId = new URLSearchParams(location.search).get('conversation');",
    '    var direct = urlId ? convs[urlId] : null;',
    '    function hasData(conv) {',
    '        return !!(conv && Array.isArray(conv.turns) &&',
    '            conv.turns.some(function (turn) {',
    '                return turn && (',
    "                    (typeof turn.answerMd === 'string' && turn.answerMd.trim()) ||",
    '                    Object.keys(turn.citationsById || {}).length',
    '                );',
    '            }));',
    '    }',
    '    if (hasData(direct)) return [direct];',
    "    var firstQ = document.querySelector('.message.user .user-bubble');",
    "    function norm(v) { return String(v || '').replace(/\\s+/g, ' ').trim(); }",
    '    var firstDomQ = norm(firstQ && firstQ.textContent);',
    '    if (!firstDomQ) return [];',
    '    return values.filter(function (conv) {',
    '        if (!hasData(conv)) return false;',
    '        var fq = conv.turns',
    '            .map(function (turn) { return norm(turn && turn.question); })',
    '            .find(Boolean);',
    '        return fq === firstDomQ;',
    '    });',
    '}',
    ''
].join('\n');

// ---------------------------------------------------------------------------
// extractDomQuestions — strip trailing "Show more"
// ---------------------------------------------------------------------------
const FIND_EXTRACT = [
    'function extractDomQuestions() {',
    "    return Array.from(document.querySelectorAll('.message.user .user-bubble'))",
    "        .map(e => (e.textContent || '').trim())",
    '        .filter(t => t);',
    '}'
].join('\n');

const REPLACE_EXTRACT = [
    'function extractDomQuestions() {',
    "    return Array.from(document.querySelectorAll('.message.user .user-bubble'))",
    '        .map(function (e) {',
    "            var t = (e.textContent || '').trim();",
    '            // Brave appends "Show more" to a truncated question bubble.',
    '            // Strip it — it is a UI affordance, not part of the question.',
    "            t = t.replace(/\\s+Show more\\s*$/i, '').trim();",
    '            return t;',
    '        })',
    '        .filter(function (t) { return t; });',
    '}'
].join('\n');

// ---------------------------------------------------------------------------
// List indent fix
//   The universal reset sets `padding: 0` on every element, including <ol>
//   and <ul>. Browser defaults draw the list markers in that padding, so
//   without restoring it the numbers collapse flush-left. `padding-inline-start`
//   matches the browser default while respecting RTL.
// ---------------------------------------------------------------------------
const FIND_RESET = [
    '*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }',
    'html { scroll-behavior: smooth; font-size: 16px; }'
].join('\n');

const REPLACE_RESET = [
    '*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }',
    '/* Restore list indent after the universal reset (list markers live in',
    '   the padding). See docs/decisions/0006-list-indent-after-reset.md. */',
    'ol, ul { padding-inline-start: 1.5em; }',
    'html { scroll-behavior: smooth; font-size: 16px; }'
].join('\n');

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------
function mustReplace(src, find, repl, label) {
    const i = src.indexOf(find);
    if (i === -1) throw new Error('Marker not found: ' + label);
    const j = src.indexOf(find, i + find.length);
    if (j !== -1) throw new Error('Marker ambiguous (multiple matches): ' + label);
    return src.slice(0, i) + repl + src.slice(i + find.length);
}

function mustReplaceAll(src, find, repl, label, min, max) {
    const parts = src.split(find);
    const n = parts.length - 1;
    if (n < min || n > max) {
        throw new Error(label + ': expected ' + min + '-' + max + ' matches, found ' + n);
    }
    return { code: parts.join(repl), count: n };
}

function syntaxCheck(src, filename) {
    try {
        vm.compileFunction(src, [], { filename: filename });
        return null;
    } catch (err) {
        return err;
    }
}

// ---------------------------------------------------------------------------
// Main
// ---------------------------------------------------------------------------
function main() {
    console.log('Reading: ' + INPUT);
    let src = fs.readFileSync(INPUT, 'utf8');
    const startSize = src.length;
    const steps = [];

    if (!/\/\/\s*@version\s+1\.5\.2/.test(src)) {
        throw new Error('Input is not 1.5.2.');
    }
    src = src.replace(/\/\/\s*@version\s+1\.5\.2/, '// @version      1.5.3');
    steps.push('@version 1.5.2 -> 1.5.3');

    src = mustReplace(
        src,
        "(function () {\n'use strict';",
        "(function abxMain() {\n'use strict';\n" + BLOCK_A,
        'top-level IIFE'
    );
    steps.push('Renamed IIFE, injected button guard + sandbox detection');

    {
        const r = mustReplaceAll(
            src,
            'Object.values(__ABX.convs)',
            'abxRelevantConversations()',
            'conversation selection',
            1, 8
        );
        src = r.code;
        steps.push('Replaced ' + r.count + ' conversation selection call(s)');
    }

    src = mustReplace(
        src,
        'window.__ABX = __ABX;',
        'window.__ABX = __ABX;\n' + BLOCK_B,
        'ABX init line'
    );
    steps.push('Inserted abxRelevantConversations()');

    {
        const r = mustReplaceAll(
            src,
            'URL.revokeObjectURL(url);',
            'setTimeout(() => URL.revokeObjectURL(url), 60000);',
            'blob revocation',
            1, 4
        );
        src = r.code;
        steps.push('Delayed ' + r.count + ' revokeObjectURL call(s)');
    }

    src = mustReplace(
        src,
        'window.fetch = function (input, init) {',
        'var __abxFetchWrapper = function (input, init) {',
        'fetch wrapper assignment'
    );
    steps.push('Renamed fetch wrapper function');

    src = mustReplace(
        src,
        '};\n\n/* --- XHR backup --- */\nconst OrigXHR = window.XMLHttpRequest;',
        [
            '};',
            '',
            'try { window.fetch = __abxFetchWrapper; }',
            "catch (e) { console.warn('[ABX] fetch wrapper not installable here.'); }",
            '',
            '/* --- XHR backup --- */',
            'const OrigXHR = window.XMLHttpRequest;'
        ].join('\n'),
        'fetch wrapper install'
    );
    steps.push('Guarded fetch wrapper install');

    src = mustReplace(
        src,
        'PatchedXHR.prototype = OrigXHR.prototype;\nwindow.XMLHttpRequest = PatchedXHR;',
        [
            'PatchedXHR.prototype = OrigXHR.prototype;',
            'try { window.XMLHttpRequest = PatchedXHR; }',
            "catch (e) { console.warn('[ABX] XHR wrapper not installable here.'); }"
        ].join('\n'),
        'XHR install'
    );
    steps.push('Guarded XHR wrapper install');

    src = mustReplace(src, FIND_EXTRACT, REPLACE_EXTRACT, 'extractDomQuestions');
    steps.push('Stripped trailing "Show more" from DOM questions');

    src = mustReplace(src, FIND_RESET, REPLACE_RESET, 'CSS reset');
    steps.push('Restored list indent after the universal CSS reset');

    {
        const hs = src.indexOf('function abxRelevantConversations()');
        if (hs !== -1) {
            const he = src.indexOf('\n}', hs);
            const body = src.slice(hs + 38, he);
            if (/\babxRelevantConversations\s*\(/.test(body)) {
                throw new Error('Recursion self-check failed.');
            }
        }
    }
    steps.push('Recursion self-check passed');

    {
        const err = syntaxCheck(src, path.basename(OUTPUT));
        if (err) {
            const dbg = OUTPUT + '.debug.js';
            fs.writeFileSync(dbg, src);
            console.error('');
            console.error('SYNTAX ERROR:');
            console.error(err.message);
            if (err.stack) console.error(err.stack);
            console.error('Debug file: ' + dbg);
            process.exit(1);
        }
    }
    steps.push('Syntax check passed');

    fs.writeFileSync(OUTPUT, src);

    console.log('');
    steps.forEach(function (s) { console.log('  OK  ' + s); });
    console.log('');
    console.log('Wrote: ' + OUTPUT);
    console.log('Size:  ' + src.length + ' bytes (was ' + startSize + ')');
    console.log('');
    console.log('Install in Tampermonkey and Violentmonkey for full support.');
    console.log('Greasemonkey will log a warning and use clipboard capture only.');
}

try {
    main();
} catch (err) {
    console.error('');
    console.error('Patch failed: ' + err.message);
    process.exit(1);
}
