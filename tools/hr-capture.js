/* Brave Ask — pre-heading capture (diagnostic for ADR 0012)
 *
 * Run this in the browser console on the conversation:
 * https://search.brave.com/ask?q=...&conversation=09ab54a7ca89a08275c9c63e8dcc9a1710b3
 *
 * It walks every heading (h1-h4) inside assistant answers and records what
 * node precedes it in source order, whether a <hr> exists immediately before,
 * and — when there is no <hr> — the computed layout of the previous element
 * (to catch pseudo-element / background-image divider styling) plus, with
 * DevTools "Show user agent shadow DOM" OFF/ON, the pseudo-elements.
 *
 * The report is copied to the clipboard and logged. It does not modify the page.
 */
(function () {
    'use strict';

    var out = { meta: { url: location.href, capturedAt: new Date().toISOString() }, headings: [] };

    function describe(el) {
        if (!el) return null;
        var cs = getComputedStyle(el, '::after');
        var csBefore = getComputedStyle(el, '::before');
        return {
            tag: el.tagName,
            classes: typeof el.className === 'string' ? el.className : '',
            classNameStartsWith: (typeof el.className === 'string' ? el.className : '').split(/\s+/).filter(c => c.startsWith('svelte-'))[0] || null,
            hasHrChildMarkdown: !!(el.querySelector && el.querySelector('hr')),
            pseudoBeforeContent: csBefore.content,
            pseudoAfterContent: cs.content,
            pseudoAfterBg: cs.backgroundImage,
            pseudoAfterBorder: cs.borderTopWidth + ' ' + cs.borderTopStyle + ' ' + cs.borderTopColor,
            text: (el.textContent || '').slice(0, 60),
            display: getComputedStyle(el).display
        };
    }

    document.querySelectorAll('.message.assistant').forEach(function (ans, ai) {
        var kids = Array.prototype.slice.call(ans.querySelectorAll('h1,h2,h3,h4'));
        kids.forEach(function (h) {
            var entry = { answerIndex: ai, heading: { tag: h.tagName, text: h.textContent.slice(0, 40) }, chain: [] };
            var probes = [
                h.previousElementSibling,       /* 1. in the flow */
                h.parentElement,                 /* 2. parent (hr may be outside if split) */
                h.parentElement && h.parentElement.previousElementSibling,
                h.closest('.tap-round') && h.closest('.tap-round').previousElementSibling
            ];
            probes.forEach(function (p, i) { entry.chain.push({ probe: i + 1, node: describe(p) }); });
            /* Also walk backwards up to 3 previous siblings regardless of type */
            var prev = h.previousElementSibling;
            entry.prevSiblings = [];
            for (var s = 0; s < 3 && prev; s++) { entry.prevSiblings.push(describe(prev)); prev = prev.previousElementSibling; }
            out.headings.push(entry);
        });
    });

    var txt = JSON.stringify(out, null, 2);
    console.log(txt);
    try { navigator.clipboard.writeText(txt); console.log('copied to clipboard'); } catch (e) { console.log('copy failed — select all above'); }
})();
