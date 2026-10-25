/*
 * Brave Ask shopping API capture — paste this whole file into DevTools Console.
 *
 * Run it on an Ask Brave conversation page BEFORE generating/regenerating the
 * shopping answer. It records future same-page `/api/tap/v1/*` fetch/XHR calls,
 * including request/response bodies and the rendered shopping DOM at export.
 * It does not capture HTTP headers/cookies. Obvious auth/session fields are
 * redacted recursively; conversation and product fields are kept for matching.
 *
 * After the shopping results finish:
 *   window.__ABX_SHOPPING_API_CAPTURE__.status()
 *   window.__ABX_SHOPPING_API_CAPTURE__.finish()
 *
 * `finish()` stops the hooks, waits briefly for response bodies, and downloads
 * one JSON report. Capture a fresh run for each conversation (AirPods, Xiaomi).
 * Existing/past requests cannot be recovered by this script; generate them
 * again after installing it. This is a DevTools diagnostic, not a userscript.
 */
(() => {
  'use strict';

  const CAPTURE_LABEL = 'airpods'; // Change to 'xiaomi' for the Xiaomi conversation.
  const GLOBAL_NAME = '__ABX_SHOPPING_API_CAPTURE__';
  const MAX_BODY_CHARS = 15_000_000;
  const WAIT_FOR_BODIES_MS = 12_000;

  if (!/\/ask(?:\/|$|\?)/.test(location.pathname + location.search)) {
    console.warn('[ABX capture] This does not look like an Ask Brave page.');
  }
  const previous = window[GLOBAL_NAME];
  if (previous && previous.active) {
    console.warn('[ABX capture] Already active. Run the existing capture.finish() before installing again.');
    return;
  }

  const SENSITIVE_KEYS = new Set([
    'authorization', 'cookie', 'setcookie', 'symmetrickey', 'nonce', 'sig',
    'signature', 'csrf', 'csrftoken', 'session', 'sessionid', 'accesstoken',
    'refreshtoken', 'apikey', 'clientsecret', 'password', 'secret'
  ]);
  const SECRET_INLINE_RE = /((?:symmetric[_-]?key|nonce|sig|signature|authorization|cookie|set-cookie|csrf|session(?:[_-]?id)?|access[_-]?token|refresh[_-]?token|api[_-]?key|client[_-]?secret|password)\s*[=:]\s*)(["']?)[^\s&,"'}]+/ig;
  const URL_SECRET_RE = /^(?:authorization|cookie|set-cookie|symmetric[_-]?key|nonce|sig|signature|csrf|session(?:[_-]?id)?|access[_-]?token|refresh[_-]?token|api[_-]?key|client[_-]?secret|password|secret)$/i;
  const SENSITIVE_ATTR_RE = /(authorization|cookie|symmetric|nonce|signature|(^|[-_])sig($|[-_])|csrf|session|token|secret|password)/i;
  const URL_ATTRS = new Set(['href', 'src', 'poster', 'action', 'xlink:href']);

  function normalizedKey(key) {
    return String(key).toLowerCase().replace(/[^a-z0-9]/g, '');
  }
  function isSensitiveKey(key) {
    const normalized = normalizedKey(key);
    return SENSITIVE_KEYS.has(normalized) || URL_SECRET_RE.test(String(key));
  }
  function redactObject(value) {
    if (Array.isArray(value)) return value.map(redactObject);
    if (!value || typeof value !== 'object') return value;
    const result = {};
    for (const [key, child] of Object.entries(value)) {
      result[key] = isSensitiveKey(key) ? '[REDACTED]' : redactObject(child);
    }
    return result;
  }
  function redactInline(text) {
    return String(text).replace(SECRET_INLINE_RE, '$1[REDACTED]');
  }
  function parseBody(text) {
    const original = String(text == null ? '' : text);
    const clipped = original.length > MAX_BODY_CHARS;
    const source = clipped ? original.slice(0, MAX_BODY_CHARS) : original;
    const trimmed = source.trim();
    if (!trimmed) return { format: 'empty', data: '', truncated: clipped };

    try {
      return { format: 'json', data: redactObject(JSON.parse(trimmed)), truncated: clipped };
    } catch (_) {}

    const lines = trimmed.split(/\r?\n/).filter(line => line.trim());
    if (lines.length > 1) {
      const events = [];
      let parsedCount = 0;
      for (const line of lines) {
        const content = line.trim().replace(/^data:\s*/, '');
        try {
          events.push(redactObject(JSON.parse(content)));
          parsedCount++;
        } catch (_) {
          events.push({ text: redactInline(content) });
        }
      }
      if (parsedCount > 0) return { format: 'ndjson-or-lines', events, truncated: clipped };
    }

    // Form-encoded requests are less common, but preserve their fields while
    // redacting any auth/session-like value.
    if (trimmed.includes('=') && !trimmed.startsWith('<')) {
      try {
        const params = new URLSearchParams(trimmed);
        if ([...params.keys()].length) {
          const data = {};
          for (const [key, value] of params) {
            const safeValue = isSensitiveKey(key) ? '[REDACTED]' : redactInline(value);
            if (Object.prototype.hasOwnProperty.call(data, key)) {
              data[key] = Array.isArray(data[key]) ? data[key].concat([safeValue]) : [data[key], safeValue];
            } else data[key] = safeValue;
          }
          return { format: 'form-urlencoded', data, truncated: clipped };
        }
      } catch (_) {}
    }

    return { format: 'text', data: redactInline(source), truncated: clipped };
  }
  function cleanUrl(raw) {
    try {
      const url = new URL(raw, location.href);
      const query = {};
      for (const [key, value] of url.searchParams) {
        const safeValue = isSensitiveKey(key) ? '[REDACTED]' : redactInline(value);
        if (Object.prototype.hasOwnProperty.call(query, key)) {
          query[key] = Array.isArray(query[key]) ? query[key].concat([safeValue]) : [query[key], safeValue];
        } else query[key] = safeValue;
      }
      return { origin: url.origin, pathname: url.pathname, query };
    } catch (_) {
      return { pathname: redactInline(String(raw || '')) };
    }
  }
  function apiUrlInfo(raw) {
    try {
      const url = new URL(raw, location.href);
      return url.pathname.startsWith('/api/tap/v1/') ? cleanUrl(url.href) : null;
    } catch (_) {
      return null;
    }
  }
  function errorInfo(error) {
    return {
      name: String(error && error.name || 'Error'),
      message: redactInline(String(error && error.message || error || 'Unknown error'))
    };
  }
  function track(task) {
    let tracked;
    tracked = Promise.resolve(task)
      .catch(() => {})
      .finally(() => pending.delete(tracked));
    pending.add(tracked);
    return tracked;
  }
  function addEntry(source, method, rawUrl, requestBody) {
    const endpoint = apiUrlInfo(rawUrl);
    if (!endpoint) return null;
    const entry = {
      sequence: calls.length + 1,
      source,
      method: String(method || 'GET').toUpperCase(),
      endpoint,
      startedAt: new Date().toISOString(),
      requestBody: requestBody == null ? null : requestBody,
      status: null,
      responseType: null,
      contentType: null,
      durationMs: null,
      responseBody: null,
      error: null,
      complete: false
    };
    calls.push(entry);
    return entry;
  }
  function bodyFromInit(input, init) {
    try {
      if (init && init.body !== undefined && init.body !== null) {
        const body = init.body;
        if (typeof body === 'string') return Promise.resolve(parseBody(body));
        if (body instanceof URLSearchParams) return Promise.resolve(parseBody(body.toString()));
        if (body instanceof Blob) return body.text().then(parseBody).catch(error => ({ readError: errorInfo(error) }));
        if (body instanceof FormData) {
          const data = {};
          for (const [key, value] of body.entries()) {
            const safe = value instanceof File ? { fileName: value.name, size: value.size, type: value.type } : String(value);
            const clean = isSensitiveKey(key) ? '[REDACTED]' : safe;
            if (Object.prototype.hasOwnProperty.call(data, key)) {
              data[key] = Array.isArray(data[key]) ? data[key].concat([clean]) : [data[key], clean];
            } else data[key] = clean;
          }
          return Promise.resolve({ format: 'form-data', data });
        }
        if (body instanceof ArrayBuffer) return Promise.resolve(parseBody(new TextDecoder().decode(body)));
        if (ArrayBuffer.isView(body)) return Promise.resolve(parseBody(new TextDecoder().decode(body)));
        return Promise.resolve({ format: 'unparsed-body', data: redactInline(String(body)) });
      }
      if (input instanceof Request) return input.clone().text().then(parseBody).catch(error => ({ readError: errorInfo(error) }));
    } catch (error) {
      return Promise.resolve({ readError: errorInfo(error) });
    }
    return Promise.resolve(null);
  }
  async function waitForPending(timeoutMs) {
    const current = Array.from(pending);
    if (!current.length) return;
    await Promise.race([
      Promise.allSettled(current),
      new Promise(resolve => setTimeout(resolve, timeoutMs))
    ]);
  }

  const calls = [];
  const pending = new Set();
  const startedAt = new Date().toISOString();
  const nativeFetch = window.fetch;
  const nativeXhrOpen = XMLHttpRequest.prototype.open;
  const nativeXhrSend = XMLHttpRequest.prototype.send;
  const xhrMetaKey = '__abxShoppingCaptureMeta__';
  let fetchWrapper = null;
  let xhrOpenWrapper = null;
  let xhrSendWrapper = null;
  let active = true;

  if (typeof nativeFetch === 'function') {
    fetchWrapper = function(input, init) {
      let rawUrl = '';
      let method = 'GET';
      try {
        rawUrl = input instanceof Request ? input.url : String(input && input.url || input);
        method = (init && init.method) || (input instanceof Request && input.method) || 'GET';
      } catch (_) {}
      const endpoint = apiUrlInfo(rawUrl);
      if (!endpoint) return nativeFetch.apply(this, arguments);

      const entry = addEntry('fetch', method, rawUrl, null);
      const requestTask = bodyFromInit(input, init).then(body => { entry.requestBody = body; });
      track(requestTask);
      const requestStarted = performance.now();
      let result;
      try { result = nativeFetch.apply(this, arguments); }
      catch (error) {
        entry.error = errorInfo(error);
        entry.complete = true;
        entry.durationMs = Math.round(performance.now() - requestStarted);
        throw error;
      }
      const captureTask = Promise.resolve(result).then(response => {
        entry.status = response.status;
        entry.responseType = response.type;
        entry.contentType = response.headers ? response.headers.get('content-type') : null;
        entry.durationMs = Math.round(performance.now() - requestStarted);
        let clone;
        try { clone = response.clone(); }
        catch (error) {
          entry.responseBody = { readError: errorInfo(error) };
          entry.complete = true;
          return;
        }
        return clone.text().then(text => {
          entry.responseBody = parseBody(text);
          entry.complete = true;
        }, error => {
          entry.responseBody = { readError: errorInfo(error) };
          entry.complete = true;
        });
      }, error => {
        entry.error = errorInfo(error);
        entry.durationMs = Math.round(performance.now() - requestStarted);
        entry.complete = true;
      });
      track(captureTask);
      return Promise.resolve(result).then(response => response, error => { throw error; });
    };
    window.fetch = fetchWrapper;
  } else {
    console.warn('[ABX capture] window.fetch is unavailable; XHR capture will still be attempted.');
  }

  xhrOpenWrapper = function(method, url) {
    try {
      this[xhrMetaKey] = { method: String(method || 'GET'), url: String(url || '') };
    } catch (_) {}
    return nativeXhrOpen.apply(this, arguments);
  };
  xhrSendWrapper = function(body) {
    const meta = this[xhrMetaKey];
    const endpoint = meta && apiUrlInfo(meta.url);
    if (!endpoint) return nativeXhrSend.apply(this, arguments);

    let requestBody = null;
    try {
      if (typeof body === 'string') requestBody = parseBody(body);
      else if (body instanceof URLSearchParams) requestBody = parseBody(body.toString());
      else if (body instanceof FormData) {
        requestBody = { format: 'form-data', data: {} };
        for (const [key, value] of body.entries()) {
          const safe = value instanceof File ? { fileName: value.name, size: value.size, type: value.type } : String(value);
          requestBody.data[key] = isSensitiveKey(key) ? '[REDACTED]' : safe;
        }
      } else if (body != null) requestBody = { format: 'unparsed-body', data: redactInline(String(body)) };
    } catch (_) {}

    const entry = addEntry('xhr', meta.method, meta.url, requestBody);
    const requestStarted = performance.now();
    this.addEventListener('loadend', () => {
      try {
        entry.status = this.status;
        entry.responseType = this.responseType || 'text';
        entry.contentType = this.getResponseHeader('content-type');
        entry.durationMs = Math.round(performance.now() - requestStarted);
        let bodyValue;
        if (this.responseType === 'json') bodyValue = this.response;
        else if (this.responseType === 'arraybuffer' && this.response) bodyValue = new TextDecoder().decode(this.response);
        else if (this.responseType === 'blob' && this.response) {
          track(this.response.text().then(text => { entry.responseBody = parseBody(text); }));
          entry.complete = true;
          return;
        } else bodyValue = this.responseText;
        if (typeof bodyValue === 'string') entry.responseBody = parseBody(bodyValue);
        else entry.responseBody = bodyValue == null ? null : redactObject(bodyValue);
      } catch (error) {
        entry.responseBody = { readError: errorInfo(error) };
      }
      entry.complete = true;
    }, { once: true });
    this.addEventListener('error', () => { entry.error = { name: 'NetworkError', message: 'XHR network error' }; }, { once: true });
    return nativeXhrSend.apply(this, arguments);
  };
  XMLHttpRequest.prototype.open = xhrOpenWrapper;
  XMLHttpRequest.prototype.send = xhrSendWrapper;

  function safeShoppingDom() {
    const allTurns = Array.from(document.querySelectorAll('.tap-round'));
    const selector = '.enrichment-content.shopping';
    const blocks = Array.from(document.querySelectorAll(selector));
    const matchingTurns = allTurns.filter(turn => turn.querySelector(selector));

    function safeUrl(value) {
      try {
        const url = new URL(value, location.href);
        if (url.protocol !== 'http:' && url.protocol !== 'https:') return '[URL redacted]';
        url.search = '';
        url.hash = '';
        return url.href;
      } catch (_) { return '[URL redacted]'; }
    }
    function sanitizedHTML(element) {
      const clone = element.cloneNode(true);
      for (const node of [clone, ...clone.querySelectorAll('*')]) {
        if (node.tagName && node.tagName.toLowerCase() === 'script') {
          node.remove();
          continue;
        }
        for (const attribute of Array.from(node.attributes || [])) {
          const name = attribute.name.toLowerCase();
          if (name.startsWith('on') || SENSITIVE_ATTR_RE.test(name)) node.removeAttribute(attribute.name);
          else if (URL_ATTRS.has(name)) node.setAttribute(attribute.name, safeUrl(attribute.value));
          else if (name === 'srcset') node.setAttribute(attribute.name, '[URLs redacted]');
        }
      }
      return clone.outerHTML;
    }
    function excerpt(element) {
      return String(element.innerText || element.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 400);
    }

    return {
      selector,
      shoppingBlockCount: blocks.length,
      tapRoundCount: allTurns.length,
      turns: matchingTurns.map(turn => {
        const ordered = Array.from(turn.querySelectorAll('.message.assistant, .message.augment, ' + selector));
        return {
          pageTurnNumber: allTurns.indexOf(turn) + 1,
          shoppingBlockCount: turn.querySelectorAll(selector).length,
          answerOrder: ordered.map(node => ({
            tag: node.tagName.toLowerCase(),
            className: node.getAttribute('class') || '',
            shopping: node.matches(selector),
            shoppingBlocksInside: node.querySelectorAll(selector).length,
            textExcerpt: excerpt(node)
          })),
          outerHTML: sanitizedHTML(turn)
        };
      }),
      shoppingBlocksOutsideTapRound: blocks.filter(block => !block.closest('.tap-round')).map(sanitizedHTML)
    };
  }

  async function download() {
    await waitForPending(WAIT_FOR_BODIES_MS);
    const report = {
      schemaVersion: 1,
      captureLabel: CAPTURE_LABEL,
      capturedPage: location.origin + location.pathname,
      captureStartedAt: startedAt,
      exportedAt: new Date().toISOString(),
      endpointsCaptured: '/api/tap/v1/* (fetch and XMLHttpRequest)',
      redaction: 'HTTP headers/cookies omitted; auth/session-like body and URL fields redacted; DOM URL query/fragment removed.',
      callCount: calls.length,
      apiCalls: calls,
      shoppingDom: safeShoppingDom()
    };
    const json = JSON.stringify(report, null, 2);
    const blobUrl = URL.createObjectURL(new Blob([json], { type: 'application/json;charset=utf-8' }));
    const link = document.createElement('a');
    const label = String(CAPTURE_LABEL || 'shopping').toLowerCase().replace(/[^a-z0-9_-]+/g, '-') || 'shopping';
    link.href = blobUrl;
    link.download = `brave-shopping-${label}-api-capture.json`;
    link.style.display = 'none';
    document.body.appendChild(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(blobUrl), 60_000);
    console.info(`[ABX capture] Downloaded ${link.download} with ${calls.length} API call(s).`, report);
    console.table(calls.map(call => ({
      sequence: call.sequence,
      transport: call.source,
      method: call.method,
      endpoint: call.endpoint && call.endpoint.pathname,
      status: call.status,
      complete: call.complete,
      responseFormat: call.responseBody && call.responseBody.format
    })));
    return report;
  }

  function status() {
    console.table(calls.map(call => ({
      sequence: call.sequence,
      transport: call.source,
      method: call.method,
      endpoint: call.endpoint && call.endpoint.pathname,
      status: call.status,
      complete: call.complete,
      requestBody: !!call.requestBody,
      responseBody: !!call.responseBody,
      error: call.error && call.error.name
    })));
    return { active, callCount: calls.length, startedAt, captureLabel: CAPTURE_LABEL };
  }

  function stop() {
    if (!active) return;
    if (window.fetch === fetchWrapper && fetchWrapper) window.fetch = nativeFetch;
    if (XMLHttpRequest.prototype.open === xhrOpenWrapper) XMLHttpRequest.prototype.open = nativeXhrOpen;
    if (XMLHttpRequest.prototype.send === xhrSendWrapper) XMLHttpRequest.prototype.send = nativeXhrSend;
    active = false;
    capture.active = false;
    console.info('[ABX capture] Stopped. Captured ' + calls.length + ' API call(s).');
  }

  const capture = {
    active: true,
    calls,
    status,
    download,
    stop,
    async finish() {
      stop();
      return download();
    }
  };
  Object.defineProperty(window, GLOBAL_NAME, { value: capture, configurable: true, writable: false });
  console.info('[ABX capture] Installed for ' + CAPTURE_LABEL + '. Generate/regenerate the shopping answer, then run window.' + GLOBAL_NAME + '.status() and .finish().');
})();
