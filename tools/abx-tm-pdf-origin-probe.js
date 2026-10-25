// ==UserScript==
// @name         ABX PDF Origin Probe (temporary)
// @namespace    https://ask-brave-exporter.local/
// @version      0.1.0
// @description  Safe, local-only diagnostic for the Tampermonkey Blob PDF preview context
// @match        https://search.brave.com/ask*
// @run-at       document-start
// @noframes
// @grant        none
// ==/UserScript==

(function () {
    'use strict';

    /*
     * Temporary diagnostic only. This deliberately uses @grant none, like the
     * exporter, creates a tiny synthetic Blob document, and never reads or sends
     * chat text, the Chat URL, cookies, or conversation state.
     */
    var BUTTON_ID = 'abx-tm-pdf-origin-probe';
    var BLOB_MARKER = 'ABX_PDF_ORIGIN_PROBE_READY';
    var BLOB_HTML = '<!doctype html><html><head><meta charset="utf-8">' +
        '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; img-src https: data:; font-src https: data:; style-src \'unsafe-inline\' https:; script-src \'none\'; object-src \'none\'; base-uri \'none\'; form-action \'none\'; connect-src \'none\'; frame-src \'none\'">' +
        '<title>ABX PDF origin probe</title></head><body>' +
        '<div class="container"><p id="abx-probe-marker">' + BLOB_MARKER + '</p></div>' +
        '</body></html>';

    function safePageOrigin() {
        try { return location.origin || 'unavailable'; }
        catch (e) { return 'unavailable'; }
    }

    function blobOriginClass(blobURL, pageOrigin) {
        try {
            var parsed = new URL(blobURL);
            var origin = parsed.origin;
            var scheme = origin === 'null' ? 'null' : String(origin).split(':')[0] + ':';
            return {
                blobProtocol: parsed.protocol,
                blobOriginScheme: scheme,
                blobOriginMatchesPage: origin === pageOrigin,
                blobOriginOpaque: origin === 'null'
            };
        } catch (e) {
            return {
                blobProtocol: 'unavailable',
                blobOriginScheme: 'unavailable',
                blobOriginMatchesPage: false,
                blobOriginOpaque: false,
                blobURLParseError: e && e.name ? e.name : 'Error'
            };
        }
    }

    function appendButton() {
        if (!document.documentElement) {
            setTimeout(appendButton, 25);
            return;
        }
        if (document.getElementById(BUTTON_ID)) return;

        var button = document.createElement('button');
        button.id = BUTTON_ID;
        button.type = 'button';
        button.textContent = 'ABX PDF origin probe';
        button.title = 'Opens a tiny local test page; reads no chat content';
        button.style.cssText = [
            'position:fixed', 'top:12px', 'right:12px', 'z-index:2147483647',
            'padding:8px 11px', 'border:1px solid #94a3b8', 'border-radius:7px',
            'background:#fff', 'color:#0f172a', 'font:600 13px/1.25 system-ui,sans-serif',
            'box-shadow:0 2px 8px rgba(15,23,42,.2)', 'cursor:pointer'
        ].join(';');
        button.addEventListener('click', runProbe, false);
        document.documentElement.appendChild(button);
    }

    function runProbe() {
        var report = {
            probe: 'ABX PDF Blob origin probe',
            probeVersion: '0.1.0',
            grantMode: 'none (matches the current exporter header)',
            pageOrigin: safePageOrigin(),
            iframeSandbox: 'allow-same-origin allow-modals',
            popupOpened: false,
            popupOriginMatchesPage: null,
            iframeLoad: 'pending',
            iframeLoadEvents: 0,
            frameLocationReadable: null,
            frameHrefMatchesBlob: null,
            frameDocumentReadable: null,
            expectedContainerFound: null,
            markerFound: null,
            errors: []
        };
        var startedAt = Date.now();
        var popup = null;
        var blobURL = null;
        var timer = null;
        var completed = false;

        function showReport() {
            report.elapsedMs = Date.now() - startedAt;
            var json = JSON.stringify(report, null, 2);
            try {
                var out = popup && popup.document && popup.document.getElementById('abx-probe-report');
                if (out) out.textContent = json;
            } catch (e) {}
            try { console.info('[ABX PDF origin probe]', json); } catch (e) {}
        }

        function finish(status) {
            if (completed) return;
            completed = true;
            report.iframeLoad = status;
            if (timer !== null) clearTimeout(timer);
            showReport();
            if (blobURL) {
                var savedURL = blobURL;
                setTimeout(function () {
                    try { URL.revokeObjectURL(savedURL); } catch (e) {}
                }, 1000);
            }
        }

        try {
            // Called directly from the probe button click so popup blockers see a user gesture.
            popup = window.open('about:blank', '_blank');
            if (!popup) {
                report.errors.push('Popup was blocked. Allow popups for search.brave.com and retry.');
                report.popupOpened = false;
                showReport();
                return;
            }
            report.popupOpened = true;

            var outer = popup.document;
            outer.open();
            outer.write('<!doctype html><html><head><meta charset="utf-8">' +
                '<title>ABX PDF origin probe report</title>' +
                '<style>body{font:14px/1.45 system-ui,sans-serif;color:#0f172a;margin:24px}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f1f5f9;padding:12px;border:1px solid #cbd5e1;border-radius:6px}iframe{width:100%;height:180px;border:1px solid #94a3b8;margin-top:14px}</style>' +
                '</head><body><h1>ABX PDF origin probe</h1>' +
                '<p>This page contains only a tiny synthetic document. It does not include chat data.</p>' +
                '<pre id="abx-probe-report">Probe starting…</pre>' +
                '<div id="abx-probe-frame-host"></div></body></html>');
            outer.close();

            try {
                report.popupOriginMatchesPage = popup.location.origin === report.pageOrigin;
            } catch (e) {
                report.popupOriginMatchesPage = false;
                report.errors.push('Could not read popup origin: ' + (e && e.name ? e.name : 'Error'));
            }

            var blob = new Blob([BLOB_HTML], { type: 'text/html' });
            blobURL = URL.createObjectURL(blob);
            var blobInfo = blobOriginClass(blobURL, report.pageOrigin);
            report.blobProtocol = blobInfo.blobProtocol;
            report.blobOriginScheme = blobInfo.blobOriginScheme;
            report.blobOriginMatchesPage = blobInfo.blobOriginMatchesPage;
            report.blobOriginOpaque = blobInfo.blobOriginOpaque;
            if (blobInfo.blobURLParseError) report.errors.push('Could not parse Blob URL: ' + blobInfo.blobURLParseError);

            var frame = outer.createElement('iframe');
            frame.setAttribute('title', 'Synthetic PDF origin test');
            frame.setAttribute('sandbox', 'allow-same-origin allow-modals');
            frame.addEventListener('load', function () {
                if (completed) return;
                report.iframeLoadEvents++;

                var href = null;
                try {
                    href = frame.contentWindow.location.href;
                    report.frameLocationReadable = true;
                    report.frameHrefMatchesBlob = href === blobURL;
                } catch (e) {
                    report.frameLocationReadable = false;
                    report.frameLocationError = e && e.name ? e.name : 'Error';
                }

                try {
                    var frameDoc = frame.contentDocument;
                    report.frameDocumentReadable = !!frameDoc;
                    report.expectedContainerFound = !!(frameDoc && frameDoc.querySelector('.container'));
                    report.markerFound = !!(frameDoc && frameDoc.getElementById('abx-probe-marker') &&
                        frameDoc.getElementById('abx-probe-marker').textContent === BLOB_MARKER);
                } catch (e) {
                    report.frameDocumentReadable = false;
                    report.frameDocumentError = e && e.name ? e.name : 'Error';
                }

                // Ignore an initial about:blank load; report only the Blob document navigation.
                if (report.frameHrefMatchesBlob) {
                    finish(report.expectedContainerFound && report.markerFound ? 'loaded-and-readable' : 'loaded-but-content-check-failed');
                } else if (report.frameLocationReadable === false) {
                    finish('loaded-but-cross-origin-access-blocked');
                }
            }, false);

            var host = outer.getElementById('abx-probe-frame-host');
            frame.src = blobURL;
            host.appendChild(frame);
            report.iframeLoad = 'waiting-for-Blob-load';
            showReport();
            timer = setTimeout(function () {
                finish(report.iframeLoadEvents ? 'timeout-after-load-event' : 'timeout-no-load-event');
            }, 10000);
        } catch (e) {
            report.errors.push((e && e.name ? e.name : 'Error') + ' during probe setup');
            finish('probe-setup-failed');
        }
    }

    appendButton();
})();
