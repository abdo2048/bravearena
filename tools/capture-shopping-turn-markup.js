/*
 * Run in the DevTools Console on each Brave conversation page.
 * First run: set CAPTURE_LABEL to 'airpods'; second run: set it to 'xiaomi'.
 * Downloads complete .tap-round outerHTML for every turn containing
 * .enrichment-content.shopping, plus a DOM-order summary.
 *
 * Sanitization: omits the page query/fragment; strips URL query/fragment values,
 * redacts sensitive-looking attributes, and removes inline event handlers/scripts.
 * Visible answer/product text remains, so review it before sharing.
 */
(() => {
  const CAPTURE_LABEL = 'airpods'; // Change to 'xiaomi' before running on the second conversation.
  const SHOPPING_SELECTOR = '.enrichment-content.shopping';
  const turns = Array.from(document.querySelectorAll('.tap-round'));
  const shoppingBlocks = Array.from(document.querySelectorAll(SHOPPING_SELECTOR));
  const matchingTurns = turns.filter(turn => turn.querySelector(SHOPPING_SELECTOR));
  const outsideTurnBlocks = shoppingBlocks.filter(block => !block.closest('.tap-round'));

  function safeUrl(value) {
    try {
      const url = new URL(value, location.href);
      if (url.protocol !== 'http:' && url.protocol !== 'https:') return '[URL redacted]';
      url.search = '';
      url.hash = '';
      return url.href;
    } catch (_) {
      return '[URL redacted]';
    }
  }

  function sanitizedOuterHTML(element) {
    const clone = element.cloneNode(true);
    const nodes = [clone, ...clone.querySelectorAll('*')];
    const urlAttributes = new Set(['href', 'src', 'poster', 'action', 'xlink:href']);
    for (const node of nodes) {
      if (node.tagName && node.tagName.toLowerCase() === 'script') {
        node.remove();
        continue;
      }
      for (const attribute of Array.from(node.attributes || [])) {
        const name = attribute.name.toLowerCase();
        if (name.startsWith('on')) {
          node.removeAttribute(attribute.name);
        } else if (urlAttributes.has(name)) {
          node.setAttribute(attribute.name, safeUrl(attribute.value));
        } else if (name === 'srcset') {
          node.setAttribute(attribute.name, '[URLs redacted]');
        } else if (/(token|nonce|signature|secret|authorization|session|conversation)/i.test(name)) {
          node.setAttribute(attribute.name, '[redacted]');
        }
      }
    }
    return clone.outerHTML;
  }

  function textExcerpt(element) {
    return String(element.innerText || element.textContent || '')
      .replace(/\s+/g, ' ')
      .trim()
      .slice(0, 240);
  }

  const capturedTurns = matchingTurns.map(turn => {
    const orderedNodes = Array.from(turn.querySelectorAll(
      '.message.assistant, .message.augment, .enrichment-content.shopping'
    ));
    return {
      pageTurnNumber: turns.indexOf(turn) + 1,
      shoppingBlockCount: turn.querySelectorAll(SHOPPING_SELECTOR).length,
      answerOrder: orderedNodes.map(node => ({
        tag: node.tagName.toLowerCase(),
        className: node.getAttribute('class') || '',
        isShoppingBlock: node.matches(SHOPPING_SELECTOR),
        shoppingBlocksInside: node.querySelectorAll(SHOPPING_SELECTOR).length,
        textExcerpt: textExcerpt(node)
      })),
      outerHTML: sanitizedOuterHTML(turn)
    };
  });

  const report = {
    captureLabel: CAPTURE_LABEL,
    page: location.origin + location.pathname,
    capturedAt: new Date().toISOString(),
    shoppingSelector: SHOPPING_SELECTOR,
    shoppingBlockCountOnPage: shoppingBlocks.length,
    matchingTurnCount: matchingTurns.length,
    shoppingBlocksOutsideTapRound: outsideTurnBlocks.map(block => sanitizedOuterHTML(block)),
    turns: capturedTurns
  };

  if (shoppingBlocks.length === 0) {
    console.warn('No elements matched ' + SHOPPING_SELECTOR + '. This page may use a different class structure.');
  } else if (matchingTurns.length === 0) {
    console.warn('Shopping blocks were found, but none is inside a .tap-round. Check the downloaded report.');
  }

  const json = JSON.stringify(report, null, 2);
  const blobUrl = URL.createObjectURL(new Blob([json], { type: 'application/json;charset=utf-8' }));
  const link = document.createElement('a');
  const safeLabel = CAPTURE_LABEL.toLowerCase().replace(/[^a-z0-9_-]+/g, '-') || 'shopping';
  link.href = blobUrl;
  link.download = `brave-shopping-${safeLabel}-markup.json`;
  link.style.display = 'none';
  document.body.appendChild(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(blobUrl), 30000);

  console.info(`Saved ${link.download}: ${matchingTurns.length} answer turn(s), ${shoppingBlocks.length} shopping block(s). Review visible text before sharing.`);
  console.table(capturedTurns.map(turn => ({
    turn: turn.pageTurnNumber,
    shoppingBlocks: turn.shoppingBlockCount,
    orderNodes: turn.answerOrder.length
  })));
})();
