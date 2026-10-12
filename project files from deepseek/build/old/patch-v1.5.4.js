#!/usr/bin/env node
'use strict';

/*
 * patch-v1.5.4.js — Ask Brave Chat Exporter 1.5.3 -> 1.5.4
 *
 * Fixes on top of 1.5.3:
 *   A. List margins: unify block spacing with a lobotomized owl selector
 *   B. Sidebar auto-scroll: keep active TOC link visible
 *   C. Sidebar styling: scope list padding, tighter padding, wrap long titles
 *   D. Greasemonkey: visible UI banner (in addition to console warning)
 *
 * Usage:
 *   node build/patch-v1.5.4.js "Ask Brave Chat Exporter-1.5.3.user.js"
 *   node build/patch-v1.5.4.js input.js output.js
 */

const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const INPUT  = process.argv[2] || 'Ask Brave Chat Exporter-1.5.3.user.js';
const OUTPUT = process.argv[3] || 'Ask Brave Chat Exporter-1.5.4.user.js';

// ---------------------------------------------------------------------------
// A. Spacing rhythm — replace the ad-hoc p margin with a uniform top margin
//    on every block element inside .answer.
// ---------------------------------------------------------------------------
const FIND_P_MARGIN = 'p { margin-bottom: 1.5rem; }';
const REPLACE_P_MARGIN = [
    '/* Uniform block spacing inside answers. Every block element gets the',
    '   same top margin from its previous sibling; nothing relies on',
    '   margin-bottom, so lists, tables, and code blocks all rhythm alike.',
    '   See docs/decisions/0007-block-spacing-owl.md. */',
    'p { margin-bottom: 0; }',
    '.answer > * + * { margin-top: 1rem; }'
].join('\n');

// ---------------------------------------------------------------------------
// C1. Scope the list-indent rule to .answer so the TOC sidebar <ul> is
//     not affected.
// ---------------------------------------------------------------------------
const FIND_LIST_RULE = [
    '/* Restore list indent after the universal reset (list markers live in',
    '   the padding). See docs/decisions/0006-list-indent-after-reset.md. */',
    'ol, ul { padding-inline-start: 1.5em; }'
].join('\n');

const REPLACE_LIST_RULE = [
    '/* Restore list indent inside answers after the universal reset',
    '   (list markers live in the padding). Scoped to .answer so the TOC',
    '   sidebar <ul> is not affected. See ADR 0006 (updated). */',
    '.answer ol, .answer ul { padding-inline-start: 1.5em; }'
].join('\n');

// ---------------------------------------------------------------------------
// C2. Sidebar padding + horizontal overflow guard.
// ---------------------------------------------------------------------------
const FIND_SIDEBAR = [
    '.toc-sidebar {',
    '  background: var(--bg-sidebar); border-right: 1px solid var(--border-color);',
    '  height: 100vh; position: sticky; top: 0; padding: 2rem; overflow-y: auto;',
    '}'
].join('\n');

const REPLACE_SIDEBAR = [
    '.toc-sidebar {',
    '  background: var(--bg-sidebar); border-right: 1px solid var(--border-color);',
    '  height: 100vh; position: sticky; top: 0;',
    '  padding: 1.25rem 1rem;',
    '  overflow-y: auto; overflow-x: hidden;',
    '  scrollbar-width: thin;',
    '  scrollbar-color: var(--border-color) transparent;',
    '}'
].join('\n');

// ---------------------------------------------------------------------------
// C3. Sidebar links wrap long titles instead of overflowing.
// ---------------------------------------------------------------------------
const FIND_TOC_LINK = [
    '.toc-sidebar a {',
    '  display: block; text-decoration: none; color: var(--text-secondary);',
    '  font-size: 0.95rem; padding: 0.5rem 0.75rem;',
    '  border-radius: var(--radius-md); border-left: 3px solid transparent;',
    '  transition: all var(--transition);',
    '}'
].join('\n');

const REPLACE_TOC_LINK = [
    '.toc-sidebar a {',
    '  display: block; text-decoration: none; color: var(--text-secondary);',
    '  font-size: 0.9rem; padding: 0.45rem 0.7rem;',
    '  border-radius: var(--radius-md); border-left: 3px solid transparent;',
    '  transition: all var(--transition);',
    '  overflow-wrap: anywhere;',
    '  word-break: break-word;',
    '  line-height: 1.35;',
    '}'
].join('\n');

// Tighter h2 in the sidebar.
const FIND_TOC_H2 = '.toc-sidebar h2 { font-size: 1.25rem; margin-bottom: 1.5rem; color: var(--primary); }';
const REPLACE_TOC_H2 = '.toc-sidebar h2 { font-size: 1.1rem; margin: 0 0 1rem; color: var(--primary); letter-spacing: -0.01em; }';

// ---------------------------------------------------------------------------
// B. Sidebar auto-scroll — when a TOC link becomes active, make sure it's
//    visible inside the sidebar without scrolling the main window.
// ---------------------------------------------------------------------------
const FIND_OBSERVER = [
    'var observer = new IntersectionObserver(function (entries) {',
    '    entries.forEach(function (entry) {',
    '      if (entry.isIntersecting) {',
    "        tocLinks.forEach(function (l) { l.classList.remove('active'); });",
    "        var al = document.querySelector('.toc-sidebar a[href=\"#' + entry.target.id + '\"]');",
    "        if (al) al.classList.add('active');",
    '      }',
    '    });',
    "  }, { rootMargin: '-20% 0px -70% 0px' });"
].join('\n');

const REPLACE_OBSERVER = [
    'var observer = new IntersectionObserver(function (entries) {',
    '    entries.forEach(function (entry) {',
    '      if (entry.isIntersecting) {',
    "        tocLinks.forEach(function (l) { l.classList.remove('active'); });",
    "        var al = document.querySelector('.toc-sidebar a[href=\"#' + entry.target.id + '\"]');",
    '        if (al) {',
    "          al.classList.add('active');",
    '          // Keep the active link visible inside the sidebar without',
    '          // scrolling the main window.',
    "          var sb = document.querySelector('.toc-sidebar');",
    '          if (sb) {',
    '            var sr = sb.getBoundingClientRect();',
    '            var ar = al.getBoundingClientRect();',
    '            var headroom = 60;',
    '            if (ar.top < sr.top + headroom || ar.bottom > sr.bottom - 12) {',
    '              sb.scrollTop += (ar.top - sr.top - headroom);',
    '            }',
    '          }',
    '        }',
    '      }',
    '    });',
    "  }, { rootMargin: '-20% 0px -70% 0px' });"
].join('\n');

// ---------------------------------------------------------------------------
// D. Greasemonkey: add a visible UI banner in addition to the console warning.
// ---------------------------------------------------------------------------
const FIND_GM_DETECT = [
    '(function abxDetectSandbox() {',
    '    try { var p = window.fetch; window.fetch = p; return; } catch (e) {}',
    "    console.warn('[ABX] Greasemonkey detected. API capture is disabled on this page'",
    "        + ' (Brave CSP blocks the required eval). Clipboard-write capture is active.'",
    "        + ' For full features install Tampermonkey or Violentmonkey.');",
    '})();'
].join('\n');

const REPLACE_GM_DETECT = [
    '(function abxDetectSandbox() {',
    '    try { var p = window.fetch; window.fetch = p; return; } catch (e) {}',
    "    console.warn('[ABX] Greasemonkey detected. API capture is disabled on this page'",
    "        + ' (Brave CSP blocks the required eval). Clipboard-write capture is active.'",
    "        + ' For full features install Tampermonkey or Violentmonkey.');",
    '    // Visible UI banner. Keeps users informed even without DevTools open.',
    '    // Auto-dismisses after 12s so it does not block the page.',
    '    function showBanner() {',
    '        var el = document.createElement(\'div\');',
    '        el.setAttribute(\'role\', \'alert\');',
    '        el.style.cssText = [',
    '            \'position:fixed;top:16px;left:50%;transform:translateX(-50%);\',',
    '            \'max-width:560px;width:calc(100% - 32px);\',',
    '            \'padding:12px 16px;background:#dc2626;color:#fff;\',',
    '            \'border-radius:8px;font:14px/1.45 system-ui,-apple-system,Segoe UI,sans-serif;\',',
    '            \'box-shadow:0 8px 24px rgba(0,0,0,0.35);z-index:2147483647;\',',
    '            \'text-align:left;\'',
    '        ].join(\'\');',
    '        el.innerHTML = \'<strong>Greasemonkey: limited mode.</strong> \'',
    '            + \'API capture is disabled on this page — clipboard/DOM fallback is active. \'',
    '            + \'Install <b>Tampermonkey</b> or <b>Violentmonkey</b> for full features \'',
    '            + \'(sources + clean Markdown).\';',
    '        var closeBtn = document.createElement(\'button\');',
    '        closeBtn.textContent = \'\\u00D7\';',
    '        closeBtn.setAttribute(\'aria-label\', \'Dismiss\');',
    '        closeBtn.style.cssText = \'position:absolute;top:6px;right:8px;background:transparent;border:0;color:#fff;font-size:18px;cursor:pointer;line-height:1;padding:4px;\';',
    '        closeBtn.addEventListener(\'click\', function () { el.remove(); });',
    '        el.style.position = \'fixed\';',
    '        el.appendChild(closeBtn);',
    '        document.body.appendChild(el);',
    '        setTimeout(function () { if (el.parentNode) el.remove(); }, 12000);',
    '    }',
    '    if (document.body) showBanner();',
    "    else document.addEventListener('DOMContentLoaded', showBanner, { once: true });",
    '})();'
].join('\n');

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------
function mustReplace(src, find, repl, label) {
    const i = src.indexOf(find);
    if (i === -1) throw new Error('Marker not found: ' + label);
    const j = src.indexOf(find, i + find.length);
    if (j !== -1) throw new Error('Marker ambiguous: ' + label);
    return src.slice(0, i) + repl + src.slice(i + find.length);
}

function syntaxCheck(src, filename) {
    try { vm.compileFunction(src, [], { filename: filename }); return null; }
    catch (err) { return err; }
}

// ---------------------------------------------------------------------------
// Main
// ---------------------------------------------------------------------------
function main() {
    console.log('Reading: ' + INPUT);
    let src = fs.readFileSync(INPUT, 'utf8');
    const startSize = src.length;
    const steps = [];

    if (!/\/\/\s*@version\s+1\.5\.3/.test(src)) {
        throw new Error('Input is not 1.5.3.');
    }
    src = src.replace(/\/\/\s*@version\s+1\.5\.3/, '// @version      1.5.4');
    steps.push('@version 1.5.3 -> 1.5.4');

    src = mustReplace(src, FIND_LIST_RULE, REPLACE_LIST_RULE, 'list-indent rule');
    steps.push('Scoped list-indent rule to .answer');

    src = mustReplace(src, FIND_P_MARGIN, REPLACE_P_MARGIN, 'p margin');
    steps.push('Unified block spacing with owl selector');

    src = mustReplace(src, FIND_SIDEBAR, REPLACE_SIDEBAR, 'sidebar container');
    steps.push('Sidebar: tighter padding + horizontal overflow hidden');

    src = mustReplace(src, FIND_TOC_LINK, REPLACE_TOC_LINK, 'sidebar link');
    steps.push('Sidebar link: wrap long titles');

    src = mustReplace(src, FIND_TOC_H2, REPLACE_TOC_H2, 'sidebar h2');
    steps.push('Sidebar h2: tighter margin');

    src = mustReplace(src, FIND_OBSERVER, REPLACE_OBSERVER, 'observer');
    steps.push('Sidebar auto-scroll on active link');

    src = mustReplace(src, FIND_GM_DETECT, REPLACE_GM_DETECT, 'gm detect');
    steps.push('Greasemonkey: visible UI banner');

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
}

try { main(); } catch (err) {
    console.error('');
    console.error('Patch failed: ' + err.message);
    process.exit(1);
}
