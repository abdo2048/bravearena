// Brave Ask — style extractor
//
// Run this in the browser console on a Brave Ask conversation page with an
// open thread. It walks the DOM, collects computed styles for the elements
// that matter for our HTML export, computes the gaps between adjacent
// elements, logs a structured JSON report, and copies it to the clipboard.
//
// Save the copied JSON as brave-style-report.json and hand it to the
// maintainer. If the copy fails, the report is still logged to the console
// — copy it manually.
//
// The script does not modify the page in any way. It only reads.

(function () {
    'use strict';

    var report = {
        meta: {
            url: location.href,
            ua: navigator.userAgent,
            capturedAt: new Date().toISOString(),
            viewport: { w: window.innerWidth, h: window.innerHeight }
        },
        dom: {},
        elements: {},
        gaps: {},
        ancestorChain: []
    };

    function round(n) { return Math.round(n * 100) / 100; }
    function cs(el, prop) {
        try { return getComputedStyle(el).getPropertyValue(prop).trim(); }
        catch (e) { return ''; }
    }
    function pick(el, props) {
        var o = {};
        for (var i = 0; i < props.length; i++) {
            var v = cs(el, props[i]);
            if (v && v !== 'normal' && v !== 'none' && v !== 'auto') o[props[i]] = v;
        }
        return o;
    }
    function rectOf(el) {
        if (!el) return null;
        var r = el.getBoundingClientRect();
        return { x: round(r.left), y: round(r.top), w: round(r.width), h: round(r.height) };
    }

    var SPACING = [
        'margin-top', 'margin-right', 'margin-bottom', 'margin-left',
        'padding-top', 'padding-right', 'padding-bottom', 'padding-left'
    ];
    var FONT = ['font-family', 'font-size', 'font-weight', 'line-height', 'letter-spacing', 'text-align'];
    var COLOR = ['color', 'background-color', 'border-top', 'border-right', 'border-bottom', 'border-left', 'border-radius', 'box-shadow'];
    var LAYOUT = ['display', 'max-width', 'width', 'gap', 'grid-template-columns'];

    function capture(name, selector, index) {
        index = index || 0;
        var els;
        try { els = document.querySelectorAll(selector); }
        catch (e) { return; }
        var el = els[index];
        if (!el) return;
        report.elements[name] = {
            selector: selector,
            index: index,
            tag: el.tagName.toLowerCase(),
            classes: String(el.className || '').slice(0, 120),
            textSample: (el.textContent || '').trim().slice(0, 60),
            rect: rectOf(el),
            spacing: pick(el, SPACING),
            font: pick(el, FONT),
            color: pick(el, COLOR),
            layout: pick(el, LAYOUT)
        };
    }

    // ---- Detect top-level structure ----------------------------------------
    var turnSelector = null;
    var answerSelector = null;
    var questionSelector = null;
    var questionBubbleSelector = null;

    // Try known selectors; fall back to heuristics if Brave changes the DOM.
    if (document.querySelector('.tap-round')) turnSelector = '.tap-round';
    if (document.querySelector('.message.assistant')) answerSelector = '.message.assistant';
    if (document.querySelector('.message.user')) questionSelector = '.message.user';
    if (document.querySelector('.user-bubble')) questionBubbleSelector = '.user-bubble';

    report.dom.turnSelector = turnSelector || '(not found)';
    report.dom.answerSelector = answerSelector || '(not found)';
    report.dom.questionSelector = questionSelector || '(not found)';
    report.dom.questionBubbleSelector = questionBubbleSelector || '(not found)';
    report.dom.tapRoundCount = document.querySelectorAll('.tap-round').length;
    report.dom.assistantCount = document.querySelectorAll('.message.assistant').length;
    report.dom.userCount = document.querySelectorAll('.message.user').length;
    report.dom.inlineEntityCount = document.querySelectorAll('.inline-entity').length;

    // ---- Elements ----------------------------------------------------------
    capture('turn', '.tap-round', 0);
    capture('question_msg', '.message.user', 0);
    capture('question_bubble', '.user-bubble', 0);

    capture('answer_msg', '.message.assistant', 0);
    capture('answer_p1', '.message.assistant p', 0);
    capture('answer_p2', '.message.assistant p', 1);
    capture('answer_h2', '.message.assistant h2', 0);
    capture('answer_h3', '.message.assistant h3', 0);
    capture('answer_ul', '.message.assistant ul', 0);
    capture('answer_ol', '.message.assistant ol', 0);
    capture('answer_li', '.message.assistant li', 0);
    capture('answer_pre', '.message.assistant pre', 0);
    capture('answer_code_inline', '.message.assistant :not(pre) > code', 0);
    capture('answer_table', '.message.assistant table', 0);
    capture('answer_th', '.message.assistant th', 0);
    capture('answer_td', '.message.assistant td', 0);
    capture('answer_blockquote', '.message.assistant blockquote', 0);
    capture('answer_a', '.message.assistant a', 0);
    capture('answer_hr', '.message.assistant hr', 0);

    // Inline entity (the new dashed-underline clickable feature)
    capture('inline_entity', '.inline-entity', 0);
    capture('inline_entity_inner', '.inline-entity > *', 0);

    // Citation badges if visible
    capture('citation_badge', '[class*="citation"], [class*="source"]', 0);

    // ---- Gaps between adjacent elements ------------------------------------
    function gapBetween(a, b) {
        if (!a || !b) return null;
        var ra = a.getBoundingClientRect();
        var rb = b.getBoundingClientRect();
        return {
            verticalPx: round(rb.top - ra.bottom),
            horizontalPx: round(rb.left - ra.right),
            aBottom: round(ra.bottom),
            bTop: round(rb.top)
        };
    }

    function bySel(sel, idx) { return document.querySelectorAll(sel)[idx || 0] || null; }

    var ans = bySel('.message.assistant', 0);
    if (ans) {
        var kids = ans.querySelectorAll('p, h2, h3, h4, ul, ol, pre, table, blockquote');
        var gaps = [];
        for (var i = 0; i < Math.min(kids.length - 1, 6); i++) {
            var tagA = kids[i].tagName.toLowerCase();
            var tagB = kids[i + 1].tagName.toLowerCase();
            gaps.push({
                from: tagA,
                to: tagB,
                fromText: (kids[i].textContent || '').trim().slice(0, 40),
                toText: (kids[i + 1].textContent || '').trim().slice(0, 40),
                verticalPx: round(kids[i + 1].getBoundingClientRect().top - kids[i].getBoundingClientRect().bottom)
            });
        }
        report.gaps.answer_blocks = gaps;
    }

    report.gaps.question_to_answer = gapBetween(bySel('.message.user', 0), bySel('.message.assistant', 0));
    report.gaps.para_to_para = gapBetween(bySel('.message.assistant p', 0), bySel('.message.assistant p', 1));
    report.gaps.para_to_list = gapBetween(bySel('.message.assistant p', 0), bySel('.message.assistant ul', 0));
    report.gaps.list_to_para = gapBetween(bySel('.message.assistant ul', 0), bySel('.message.assistant ul ~ p', 0));
    report.gaps.para_to_heading = gapBetween(bySel('.message.assistant p', 0), bySel('.message.assistant h2', 0));
    report.gaps.li_to_li = (function () {
        var lis = document.querySelectorAll('.message.assistant li');
        if (lis.length < 2) return null;
        return gapBetween(lis[0], lis[1]);
    })();
    report.gaps.turn_to_turn = (function () {
        var turns = document.querySelectorAll('.tap-round');
        if (turns.length < 2) return null;
        return gapBetween(turns[0], turns[1]);
    })();

    // ---- Ancestor chain of the first answer --------------------------------
    (function () {
        var el = bySel('.message.assistant', 0);
        for (var i = 0; i < 8 && el; i++) {
            report.ancestorChain.push({
                tag: el.tagName.toLowerCase(),
                classes: String(el.className || '').slice(0, 100),
                rect: rectOf(el),
                spacing: pick(el, SPACING),
                layout: pick(el, LAYOUT)
            });
            el = el.parentElement;
        }
    })();

    // ---- Output ------------------------------------------------------------
    var out = JSON.stringify(report, null, 2);
    console.log('%c=== ABX Brave Style Report ===', 'color:#4f46e5;font-weight:bold;font-size:14px');
    console.log(out);
    console.log('%c=== End ===', 'color:#4f46e5;font-weight:bold;font-size:14px');
    try {
        if (navigator.clipboard && navigator.clipboard.writeText) {
            navigator.clipboard.writeText(out).then(function () {
                console.log('[ABX] Report copied to clipboard.');
            }, function () {
                console.log('[ABX] Clipboard write failed — copy the JSON from above manually.');
            });
        } else {
            console.log('[ABX] No clipboard API — copy the JSON manually.');
        }
    } catch (e) {
        console.log('[ABX] Copy failed:', e && e.message);
    }
})();
