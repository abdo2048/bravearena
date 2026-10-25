/*
 * Extract shopping-relevant Brave API traffic from an already-saved HAR.
 * Paste this into DevTools Console on the matching Ask Brave conversation page.
 * A small file-picker button appears; choose the HAR saved with content from
 * DevTools Network. The script filters to `/api/tap/v1/*`, parses JSON/NDJSON,
 * omits all request/response headers, redacts auth/session-like fields, adds a
 * sanitized snapshot of the current shopping DOM, and downloads a smaller JSON.
 *
 * Set CAPTURE_LABEL to 'airpods' or 'xiaomi' before pasting. This works with
 * requests already in the Network log; unlike the live capture hook, it does
 * not need to be installed before those requests happened.
 */
(() => {
  'use strict';

  const CAPTURE_LABEL = 'airpods'; // Change to 'xiaomi' for the Xiaomi chat.
  const TOOL_ID = '__ABX_SHOPPING_HAR_EXTRACTOR__';
  const SENSITIVE_KEY_RE = /^(?:authorization|cookie|set[-_]?cookie|symmetric[-_]?key|nonce|sig|signature|csrf(?:[-_]?token)?|session(?:[-_]?id)?|access[-_]?token|refresh[-_]?token|api[-_]?key|client[-_]?secret|password|secret)$/i;
  const INLINE_SECRET_RE = /((?:symmetric[_-]?key|nonce|sig|signature|authorization|cookie|set-cookie|csrf|session(?:[_-]?id)?|access[_-]?token|refresh[_-]?token|api[_-]?key|client[_-]?secret|password)\s*[=:]\s*)(["']?)[^\s&,"'}]+/ig;
  const URL_ATTRS = new Set(['href', 'src', 'poster', 'action', 'xlink:href']);
  const SENSITIVE_ATTR_RE = /(authorization|cookie|symmetric|nonce|signature|(^|[-_])sig($|[-_])|csrf|session|token|secret|password)/i;

  function keyIsSensitive(key) {
    return SENSITIVE_KEY_RE.test(String(key));
  }
  function redactInline(text) {
    return String(text).replace(INLINE_SECRET_RE, '$1[REDACTED]');
  }
  function redactObject(value) {
    if (Array.isArray(value)) return value.map(redactObject);
    if (value && typeof value === 'object') {
      const out = {};
      for (const [key, child] of Object.entries(value)) {
        out[key] = keyIsSensitive(key) ? '[REDACTED]' : redactObject(child);
      }
      return out;
    }
    return typeof value === 'string' ? redactInline(value) : value;
  }
  function parseBody(text) {
    if (text == null || text === '') return { format: 'empty', data: '' };
    const source = String(text);
    const trimmed = source.trim();
    try { return { format: 'json', data: redactObject(JSON.parse(trimmed)) }; } catch (_) {}
    const lines = trimmed.split(/\r?\n/).filter(line => line.trim());
    if (lines.length > 1) {
      const events = [];
      let parsed = 0;
      for (const line of lines) {
        const value = line.trim().replace(/^data:\s*/, '');
        try { events.push(redactObject(JSON.parse(value))); parsed++; }
        catch (_) { events.push({ text: redactInline(value) }); }
      }
      if (parsed) return { format: 'ndjson-or-lines', events };
    }
    if (trimmed.includes('=') && !trimmed.startsWith('<')) {
      try {
        const params = new URLSearchParams(trimmed);
        if ([...params.keys()].length) {
          const data = {};
          for (const [key, value] of params) {
            const safe = keyIsSensitive(key) ? '[REDACTED]' : redactInline(value);
            if (Object.prototype.hasOwnProperty.call(data, key)) {
              data[key] = Array.isArray(data[key]) ? data[key].concat([safe]) : [data[key], safe];
            } else data[key] = safe;
          }
          return { format: 'form-urlencoded', data };
        }
      } catch (_) {}
    }
    return { format: 'text', data: redactInline(source) };
  }
  function safeUrl(raw) {
    try {
      const url = new URL(raw, location.href);
      const query = {};
      for (const [key, value] of url.searchParams) {
        const safe = keyIsSensitive(key) ? '[REDACTED]' : redactInline(value);
        if (Object.prototype.hasOwnProperty.call(query, key)) {
          query[key] = Array.isArray(query[key]) ? query[key].concat([safe]) : [query[key], safe];
        } else query[key] = safe;
      }
      return { origin: url.origin, pathname: url.pathname, query };
    } catch (_) { return { pathname: redactInline(String(raw || '')) }; }
  }
  function decodeHarText(content) {
    if (!content || typeof content.text !== 'string') return null;
    if (content.encoding !== 'base64') return content.text;
    try {
      const binary = atob(content.text);
      const bytes = Uint8Array.from(binary, ch => ch.charCodeAt(0));
      return new TextDecoder().decode(bytes);
    } catch (_) { return '[base64 body could not be decoded in browser]'; }
  }
  function countEventTypes(body) {
    const counts = {};
    const visit = item => {
      if (!item || typeof item !== 'object') return;
      if (Array.isArray(item)) { item.forEach(visit); return; }
      if (typeof item.type === 'string') counts[item.type] = (counts[item.type] || 0) + 1;
      for (const value of Object.values(item)) visit(value);
    };
    visit(body);
    return counts;
  }
  function extractApiCalls(har) {
    const entries = har && har.log && Array.isArray(har.log.entries) ? har.log.entries : [];
    return entries.map((entry, index) => {
      const request = entry.request || {};
      const url = String(request.url || '');
      let parsed;
      try { parsed = new URL(url); } catch (_) { return null; }
      if (!parsed.pathname.startsWith('/api/tap/v1/')) return null;

      const post = request.postData || {};
      let requestBody = null;
      if (typeof post.text === 'string') requestBody = parseBody(post.text);
      else if (Array.isArray(post.params)) {
        const data = {};
        for (const param of post.params) {
          const key = String(param.name || '');
          const value = keyIsSensitive(key) ? '[REDACTED]' : redactInline(String(param.value || ''));
          data[key] = value;
        }
        requestBody = { format: 'form-params', data };
      }
      const response = entry.response || {};
      const responseText = decodeHarText(response.content || {});
      const responseBody = responseText == null ? null : parseBody(responseText);
      const eventTypeCounts = countEventTypes(responseBody);
      return {
        sequence: index + 1,
        startedDateTime: entry.startedDateTime || null,
        method: request.method || null,
        endpoint: safeUrl(url),
        requestMimeType: post.mimeType || null,
        requestBody,
        status: response.status == null ? null : response.status,
        responseMimeType: (response.content && response.content.mimeType) || null,
        responseBody,
        responseBodyAvailable: responseText != null,
        responseSize: response.bodySize == null ? null : response.bodySize,
        durationMs: entry.time == null ? null : entry.time,
        eventTypeCounts
      };
    }).filter(Boolean);
  }
  function shoppingDomSnapshot() {
    const selector = '.enrichment-content.shopping';
    const turns = Array.from(document.querySelectorAll('.tap-round'));
    const blocks = Array.from(document.querySelectorAll(selector));
    const matched = turns.filter(turn => turn.querySelector(selector));

    function cleanUrl(value) {
      try {
        const url = new URL(value, location.href);
        if (url.protocol !== 'http:' && url.protocol !== 'https:') return '[URL redacted]';
        url.search = '';
        url.hash = '';
        return url.href;
      } catch (_) { return '[URL redacted]'; }
    }
    function cleanHTML(element) {
      const clone = element.cloneNode(true);
      for (const node of [clone, ...clone.querySelectorAll('*')]) {
        if (node.tagName && node.tagName.toLowerCase() === 'script') { node.remove(); continue; }
        for (const attr of Array.from(node.attributes || [])) {
          const name = attr.name.toLowerCase();
          if (name.startsWith('on') || SENSITIVE_ATTR_RE.test(name)) node.removeAttribute(attr.name);
          else if (URL_ATTRS.has(name)) node.setAttribute(attr.name, cleanUrl(attr.value));
          else if (name === 'srcset') node.setAttribute(attr.name, '[URLs redacted]');
        }
      }
      return clone.outerHTML;
    }
    function excerpt(node) {
      return String(node.innerText || node.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 400);
    }
    return {
      selector,
      shoppingBlockCount: blocks.length,
      tapRoundCount: turns.length,
      turns: matched.map(turn => {
        const order = Array.from(turn.querySelectorAll('.message.assistant, .message.augment, ' + selector));
        return {
          pageTurnNumber: turns.indexOf(turn) + 1,
          shoppingBlockCount: turn.querySelectorAll(selector).length,
          answerOrder: order.map(node => ({
            tag: node.tagName.toLowerCase(),
            className: node.getAttribute('class') || '',
            shopping: node.matches(selector),
            shoppingBlocksInside: node.querySelectorAll(selector).length,
            textExcerpt: excerpt(node)
          })),
          outerHTML: cleanHTML(turn)
        };
      }),
      shoppingBlocksOutsideTapRound: blocks.filter(block => !block.closest('.tap-round')).map(cleanHTML)
    };
  }
  function download(report) {
    const json = JSON.stringify(report, null, 2);
    const objectUrl = URL.createObjectURL(new Blob([json], { type: 'application/json;charset=utf-8' }));
    const link = document.createElement('a');
    const label = String(CAPTURE_LABEL || 'shopping').toLowerCase().replace(/[^a-z0-9_-]+/g, '-') || 'shopping';
    link.href = objectUrl;
    link.download = `brave-shopping-${label}-har-extract.json`;
    link.style.display = 'none';
    document.body.appendChild(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(objectUrl), 60_000);
    return link.download;
  }
  function cleanup() {
    document.getElementById(TOOL_ID)?.remove();
  }

  cleanup();
  const panel = document.createElement('div');
  panel.id = TOOL_ID;
  panel.style.cssText = 'position:fixed;right:18px;bottom:18px;z-index:2147483647;background:#fff;color:#172033;border:1px solid #94a3b8;border-radius:10px;padding:12px;box-shadow:0 8px 28px rgba(0,0,0,.22);font:14px/1.4 system-ui,sans-serif;display:flex;gap:8px;align-items:center';
  const choose = document.createElement('button');
  choose.type = 'button';
  choose.textContent = 'Select saved HAR';
  choose.style.cssText = 'border:0;border-radius:6px;background:#4f46e5;color:#fff;padding:8px 12px;font:600 13px system-ui,sans-serif;cursor:pointer';
  const cancel = document.createElement('button');
  cancel.type = 'button';
  cancel.textContent = 'Cancel';
  cancel.style.cssText = 'border:1px solid #cbd5e1;border-radius:6px;background:#fff;color:#334155;padding:8px 10px;font:500 13px system-ui,sans-serif;cursor:pointer';
  const input = document.createElement('input');
  input.type = 'file';
  input.accept = '.har,application/json,.json';
  input.style.display = 'none';
  panel.append(choose, cancel, input);
  document.body.appendChild(panel);
  choose.addEventListener('click', () => input.click());
  cancel.addEventListener('click', cleanup);
  input.addEventListener('change', async () => {
    const file = input.files && input.files[0];
    if (!file) return;
    try {
      const har = JSON.parse(await file.text());
      const apiCalls = extractApiCalls(har);
      const report = {
        schemaVersion: 1,
        captureLabel: CAPTURE_LABEL,
        sourceHarFileName: file.name,
        importedAt: new Date().toISOString(),
        currentPage: location.origin + location.pathname,
        harEntryCount: (har && har.log && Array.isArray(har.log.entries)) ? har.log.entries.length : 0,
        apiCallCount: apiCalls.length,
        shoppingEventCount: apiCalls.reduce((sum, call) => sum + (call.eventTypeCounts.augment_with_shopping || 0), 0),
        endpointsIncluded: '/api/tap/v1/* only; all others omitted',
        privacy: 'Request/response headers omitted; auth/session-like body and URL fields redacted; DOM URL query/fragment removed.',
        apiCalls,
        shoppingDom: shoppingDomSnapshot()
      };
      const filename = download(report);
      console.info(`[ABX HAR] Saved ${filename}: ${apiCalls.length} Brave API call(s), ${report.shoppingEventCount} augment_with_shopping event(s), ${report.shoppingDom.shoppingBlockCount} shopping DOM block(s).`);
      console.table(apiCalls.map(call => ({
        sequence: call.sequence,
        method: call.method,
        endpoint: call.endpoint.pathname,
        status: call.status,
        responseBody: call.responseBodyAvailable,
        shoppingEvents: call.eventTypeCounts.augment_with_shopping || 0,
        durationMs: call.durationMs
      })));
      if (!apiCalls.length) console.warn('[ABX HAR] No /api/tap/v1/* entries found. Confirm this is a HAR exported with content.');
      if (apiCalls.some(call => !call.responseBodyAvailable)) console.warn('[ABX HAR] One or more API response bodies are absent from the HAR export.');
      cleanup();
    } catch (error) {
      console.error('[ABX HAR] Could not parse/extract the HAR:', error);
      alert('Could not parse this HAR. Make sure you chose a DevTools HAR export saved with content.');
    }
  });
  console.info(`[ABX HAR] Ready for ${CAPTURE_LABEL}. Click “Select saved HAR”, choose a Network HAR exported with content, then attach the downloaded sanitized extract.`);
})();
