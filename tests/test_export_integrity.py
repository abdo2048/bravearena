"""
test_export_integrity.py — end-to-end check of a real HTML export.

Injects the userscript at document-start into the live Ask Brave page, plants a
conversation with deliberately awkward headings, drives the real export dialog,
captures the real downloaded .html, and asserts:

  * every TOC href="#x" resolves to an id="x"      (the ADR 0016 bug)
  * no duplicate ids
  * the Export button exists at document-start     (the ADR 0014 bug)
  * Copy diagnostics is previewed locally and never copies without confirmation
  * all synthetic shopping records/offers render as static HTML in the answer

Usage: python3 tests/test_export_integrity.py <path-to.user.js>
"""
import json, os, re, sys, time
from playwright.sync_api import sync_playwright

LATE = os.environ.get('ABX_LATE') == '1'   # inject after load, to sidestep ADR 0014

SCRIPT = sys.argv[1]
raw = open(SCRIPT, encoding="utf-8").read()
body = re.sub(r'^// ==UserScript==.*?// ==/UserScript==\s*', '', raw, flags=re.S)
# The userscript @requires marked; Playwright has no @require support, so load it
# ourselves. Without it generateHTML() hits its "marked not loaded" alert.
MARKED = open('/home/user/marked.min.js', encoding='utf-8').read()
body = MARKED + '\n' + body

# Headings chosen because each one broke a slug algorithm:
AWKWARD = [
    "Alternatives on Free-Tier Platforms (No Credit Card)",  # trailing )
    "1. What is the Google Reader API?",                     # trailing ?
    "Optional: Auto-install (skip web UI)",                  # : and )
    "The `code` heading",                                    # inline code
    "What is **bold** here?",                                # inline bold
    "It's a heading",                                        # apostrophe -> &#39;
    "Duplicate name",                                        # dedupe pair
    "Duplicate name",                                        # dedupe pair
    "Connecting a client",                                   # plain control
]

answer_md = "Intro paragraph.\n\n" + "\n\n".join(
    f"## {h}\n\nBody text for {i}." for i, h in enumerate(AWKWARD))
QUESTION = "How do I deploy this and what are the options?"

PLANT = """
(args) => {
  const { convId, question, answerMd, awkward } = args;
  // Plant the same answer/question round shape the visible-answer collector uses.
  const host = document.createElement('div');
  host.id = 'abx-fixture';
  const round = document.createElement('div');
  round.className = 'tap-round';
  const user = document.createElement('div');
  user.className = 'message user';
  const bubble = document.createElement('div');
  bubble.className = 'user-bubble';
  const questionText = document.createElement('div');
  questionText.className = 'user-bubble-text';
  questionText.textContent = question;
  bubble.appendChild(questionText);
  user.appendChild(bubble);
  const assistant = document.createElement('div');
  assistant.className = 'message assistant';
  const answer = document.createElement('div');
  answer.className = 'answer-content';
  answer.textContent = answerMd;
  assistant.appendChild(answer);
  const footer = document.createElement('div');
  footer.className = 'tap-round-footer-actions';
  const copy = document.createElement('button');
  copy.type = 'button';
  copy.className = 'tap-round-footer-action';
  copy.setAttribute('aria-label', 'Copy');
  copy.textContent = 'Copy';
  copy.addEventListener('click', () => {
    const capture = window.__ABX_clipboardCapture;
    if (capture) { capture.text = answerMd; capture.at = Date.now(); }
  });
  footer.appendChild(copy);
  assistant.appendChild(footer);
  round.appendChild(user);
  round.appendChild(assistant);
  host.appendChild(round);
  document.body.appendChild(host);
  // Plant the captured API conversation.
  const d = window.__braveExporterData;
  d.convs = {};
  d.convs[convId] = {
    turns: [{ index: 0, question: question, answerMd: answerMd,
              citationsById: {}, augmentations: [], ragUrls: [],
              ragQueries: [], followups: [], usage: null, sawText: true,
              shoppingBlocks: [{ query: 'Synthetic products', offset: 'Intro paragraph.\\n\\n'.length,
                results: [
                  { title: 'Studio Headphones', url: 'https://shop-us.example.test/product/one',
                    meta_url: { hostname: 'shop-us.example.test' },
                    product: { offers: [{ price: '99.00', priceCurrency: 'USD', url: 'https://shop-us.example.test/offer/one' }] } },
                  { title: 'Studio Headphones', url: 'https://shop-eu.example.test/product/one',
                    meta_url: { hostname: 'shop-eu.example.test' },
                    product: { offers: [
                      { price: '89.00', priceCurrency: 'EUR', url: 'https://shop-eu.example.test/offer/one' },
                      { price: '89.00', priceCurrency: 'EUR', url: 'https://shop-eu.example.test/offer/one' },
                      { price: '85.00', priceCurrency: 'EUR', url: 'https://shop-eu.example.test/offer/two' }
                    ] } }
                ] }] }],
    updatedAt: Date.now()
  };
  return Object.keys(d.convs).length;
}
"""

with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])
    ctx = b.new_context(
        accept_downloads=True,
        user_agent="Mozilla/5.0 (X11; Linux x86_64; rv:156.0) Gecko/20100101 Firefox/156.0",
        viewport={"width": 1400, "height": 620})
    pg = ctx.new_page()
    errors, alerts = [], []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.on("dialog", lambda dlg: (alerts.append(dlg.message), dlg.dismiss()))
    if not LATE:
        pg.add_init_script(body)                   # document-start, like @run-at
    pg.goto("https://search.brave.com/ask", wait_until="domcontentloaded", timeout=90000)
    if LATE:
        time.sleep(2); pg.evaluate(body)
    time.sleep(3)

    btn_at_start = pg.evaluate("!!document.getElementById('brave-export-btn')")

    pg.evaluate(PLANT, {"convId": "fixtureconv0001", "question": QUESTION,
                        "answerMd": answer_md, "awkward": AWKWARD})

    with pg.expect_download(timeout=60000) as dl:
        pg.click("#brave-export-btn")
        time.sleep(1)
        viewport_height = pg.evaluate("window.innerHeight")
        for button_id in ("export-cancel-btn", "export-download-btn"):
            button = pg.locator("#" + button_id)
            bounds = button.bounding_box()
            assert button.is_visible() and bounds and bounds["y"] >= 0 and bounds["y"] + bounds["height"] <= viewport_height,                 f"{button_id} should stay visible without scrolling the export menu: {bounds}"
            assert not button.evaluate("el => !!el.closest('.export-dialog-main-scroll')"),                 f"{button_id} should be outside the scrollable settings body"
        capture_method = pg.locator("#capture-method-block")
        assert capture_method.count() == 1 and capture_method.get_attribute("open") is None,             "Capture method should be collapsed like Font size"
        pg.locator("#capture-method-label").click()
        assert pg.locator('input[name="export-mode"]').first.is_visible(), "Capture method opens its choices"
        pg.locator("#capture-method-label").click()
        assert not pg.locator('input[name="export-mode"]').first.is_visible(), "Capture method collapses its choices"
        assert not pg.locator("#shopping-in-print").is_checked(), "downloaded-HTML shopping print should default to opt-in"
        assert pg.locator("#shopping-in-print").evaluate("el => el.closest('label')?.previousElementSibling?.htmlFor === 'sources-in-print'"),             "shopping print option should follow the cited-sources print option"
        assert pg.locator("#review-diagnostics-btn").evaluate("el => !!el.closest('.export-dialog-main-scroll')"),             "Optional Copy diagnostics remains in its existing settings-body location"
        pg.click("#review-diagnostics-btn")
        preview = pg.locator(".abx-diagnostics-preview")
        preview.wait_for(state="visible", timeout=5000)
        report_text = preview.locator(".abx-diagnostics-report").inner_text()
        report = json.loads(report_text)
        assert list(report) == ["scriptVersion", "selectedMode", "selectedFormats", "selectedPdfProfile", "lastAttempt"]
        assert list(report["lastAttempt"]) == ["mode", "formats", "pdfProfile", "failureCategory", "elapsedMs", "counts"]
        assert "replace whatever is currently on your clipboard" in preview.locator(".abx-diagnostics-warning").inner_text().lower()
        assert pg.evaluate("window.__ABX_clipboardCapture.text === null"), "opening the preview must not write to the clipboard"
        preview.locator(".export-dialog-btn-cancel").click()
        assert not pg.locator(".abx-diagnostics-preview").count(), "Cancel closes preview without copying"
        pg.uncheck("#export-markdown")             # HTML only
        pg.check("#export-html")
        pg.click("#export-download-btn")
    d = dl.value
    path = "/home/user/_export_test.html"
    d.save_as(path)
    html = open(path, encoding="utf-8").read()
    shopping_match = re.search(r'<section class="shopping-block"[^>]*>([\s\S]*?)</section>', html)
    assert shopping_match, "HTML export must include the static shopping block"
    shopping_html = shopping_match.group(0)
    assert '<h3 class="shopping-block-title">Shopping results</h3>' in shopping_html
    assert 'class="shopping-grid"' in shopping_html
    assert "Synthetic products" not in shopping_html
    assert not re.search(r"items? returned by the shopping API|<https://", shopping_html, re.I)
    assert shopping_html.count('class="shopping-item"') == 2
    assert shopping_html.count("Studio Headphones") == 2, "same-name regional records must remain separate"
    assert "Other Brave-reported offers:" in shopping_html,         "a nested offer with a different destination remains a Brave-reported alternative"
    assert shopping_html.count("EUR 89.00") == 1 and shopping_html.count("EUR 85.00") == 1,         "the primary-destination duplicate is omitted while a different-destination price remains"
    assert '<a class="shopping-offer-link" href="https://shop-eu.example.test/offer/two" target="_blank" rel="noopener noreferrer">EUR 85.00</a>' in shopping_html,         "the distinct-destination Brave-reported price stays clickable"
    assert "EUR 89.00</a>" not in shopping_html,         "the duplicate nested primary price is not rendered as a second link"
    assert "Brave-reported prices may be cached and may not match current retailer prices" in shopping_html,         "prices are disclosed as source-reported and not verified as current"
    assert 'class="shopping-price">US$99.00</span>' in shopping_html, "the primary price is plain text"
    assert 'class="shopping-merchant">shop-us.example.test</span>' in shopping_html, "the merchant domain is plain text"
    assert '<a class="shopping-title-link" href="https://shop-us.example.test/product/one"' in shopping_html,         "the main product title is the only link in its primary entry"
    assert not re.search(r'<a class="shopping-(?:price|domain)-link"', shopping_html),         "primary prices and merchant domains are never linked"
    first_item = re.search(r'<li class="shopping-item">([\s\S]*?)</li>', shopping_html).group(1)
    first_item_text = re.sub(r"<[^>]+>", "", first_item)
    assert first_item_text.index("US$99.00") < first_item_text.index("shop-us.example.test") < first_item_text.index("Studio Headphones")
    assert 'id="hide-shopping-print"' in html and "@media print" in html,         "unchecked default omits shopping results only from downloaded-HTML print output"
    assert not re.search(r'<button\b|enrichment-carousel|View all', shopping_html, re.I), "shopping export is static read-only content"

    hrefs = re.findall(r'class="toc-(?:q|h2)"[^>]*href="#([^"]+)"|href="#([^"]+)"[^>]*class="toc-(?:q|h2)"', html)
    hrefs = [a or bb for a, bb in hrefs]
    if not hrefs:
        sb = re.search(r'<div class="toc-sidebar">([\s\S]*?)</div>\s*<div class="main-content">', html)
        hrefs = re.findall(r'href="#([^"]+)"', sb.group(1)) if sb else []
    printed_match = re.search(r'<nav class="printed-contents"[^>]*>([\s\S]*?)</nav>', html)
    printed_hrefs = re.findall(r'href="#([^"]+)"', printed_match.group(1)) if printed_match else []
    hrefs.extend(printed_hrefs)
    ids = re.findall(r'\sid="([^"]+)"', html)

    from collections import Counter
    dup = {k: v for k, v in Counter(ids).items() if v > 1}
    dead = [h for h in hrefs if h not in ids]

    print(f"script          : {SCRIPT}")
    print(f"injection       : {'late (idle)' if LATE else 'document-start'}")
    print(f"button at start : {btn_at_start}")
    print(f"diagnostics UI  : redacted preview; clipboard unchanged before confirmation")
    print(f"shopping HTML   : {shopping_html.count('Studio Headphones')} separate records; static offers")
    print(f"page errors     : {len(errors)}" + (f" -> {errors[:2]}" if errors else ""))
    print(f"alerts          : {alerts if alerts else 'none'}")
    print(f"TOC links       : {len(hrefs)}")
    print(f"dead links      : {len(dead)}" + (f" -> {dead}" if dead else ""))
    print(f"duplicate ids   : {len(dup)}" + (f" -> {dup}" if dup else ""))
    print("\nheading ids in document order:")
    for i in re.findall(r'<h2 id="([^"]+)"', html):
        print("   ", i)
    ok = btn_at_start and not errors and not alerts and not dead and not dup
    print("\nRESULT:", "PASS" if ok else "FAIL")
    b.close()
    sys.exit(0 if ok else 1)
