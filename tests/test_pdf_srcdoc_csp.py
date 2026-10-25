"""Srcdoc PDF-preview/CSP regression for the v1.5.9 patched review candidate.

This candidate-specific page-injection test excludes `blob:` from the parent
CSP, exercises the preview's print/afterprint and manual-close paths, and checks
same-origin srcdoc loading, inert answer scripts, target IDs, preservation
of ordinary answer links, and the HTML-only source and shopping print controls. It verifies that both appear only
when HTML export is selected; downloaded HTML keeps shopping on screen and follows
the shopping checkbox only in print; Print-friendly PDFs always hide shopping,
while Reading PDFs keep it regardless of the HTML-only setting. It logs live srcdoc fragment resolution/clicks as diagnostics
only: those DOM URLs do not establish how native printing encodes links in the
PDF. Chromium also prints a standalone copy of the captured HTML; that copy is
not proof of native printing from the nested iframe. This test does not certify
Tampermonkey/Violentmonkey manager behavior.

Usage:
  python3 tests/test_pdf_srcdoc_csp.py /path/to/patched4.user.js
"""
import os
import re
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright
from pypdf import PdfReader

if len(sys.argv) != 2:
    print(__doc__.strip(), file=sys.stderr)
    raise SystemExit(2)

SCRIPT = Path(sys.argv[1]).expanduser().resolve()
if not SCRIPT.is_file():
    raise SystemExit(f"Userscript not found: {SCRIPT}")
raw = SCRIPT.read_text(encoding="utf-8-sig")
userscript = re.sub(r"^// ==UserScript==.*?// ==UserScript==\s*", "", raw, flags=re.S)
if not re.search(r"\bframe\.srcdoc\s*=", userscript):
    raise SystemExit("Candidate does not assign the PDF iframe's srcdoc property")

MARKED_PATH = Path(os.environ.get("ABX_MARKED", "/home/user/marked.min.js"))
HLJS_PATH = Path(os.environ.get("ABX_HIGHLIGHT", "/home/user/highlight.min.js"))
if not MARKED_PATH.is_file() or not HLJS_PATH.is_file():
    raise SystemExit("Set ABX_MARKED and ABX_HIGHLIGHT to the local browser bundles")
marked = MARKED_PATH.read_text(encoding="utf-8")
highlight = HLJS_PATH.read_text(encoding="utf-8")

CONVERSATION_ID = "abcdef0123456789abcdef0123456789"
CHAT_URL = (
    "https://search.brave.com/ask?q=srcdoc%20csp&conversation="
    f"{CONVERSATION_ID}#preview-fragment-key"
)
QUESTION = "Does the PDF preview use srcdoc when blob frames are blocked?"
ANSWER = (
    "## CSP-safe preview\n\n"
    "Contents links should navigate inside the printable document.\n\n"
    "This ordinary [answer link](https://example.com/preserved-answer-link) must remain.\n\n"
    "```js\nconst previewReady = true;\n```\n\n"
    "<script>window.__abxAnswerScriptRan = true</script>\n\n"
    "The answer script must remain inert.\n\n"
    "## Best for Open-Ear / Value: Synthetic Headphones\n\n"
    "This heading follows the shopping block."
)

PLANT = """(args) => {
  const host = document.createElement('div');
  host.className = 'tap-round';
  host.innerHTML = '<div class="message user"><div class="user-bubble">' +
    '<div class="user-bubble-text"></div></div></div>' +
    '<div class="message assistant"><p>Visible answer fixture</p></div>' +
    '<div class="tap-round-footer-actions"><button type="button" ' +
    'class="tap-round-footer-action" aria-label="Copy">Copy</button></div>';
  host.querySelector('.user-bubble-text').textContent = args.question;
  host.querySelector('.tap-round-footer-action').addEventListener('click', () => {
    const clipboard = window.__ABX_clipboardCapture;
    if (clipboard) { clipboard.text = args.answer; clipboard.at = Date.now(); }
  });
  document.body.appendChild(host);
  const d = window.__braveExporterData;
  d.convs = {};
  d.convs[args.id] = { turns: [{ index: 0, question: args.question, answerMd: args.answer,
    citationsById: { source1: { title: 'Review source', url: 'https://example.com/review-source', favicon: '' } },
    augmentations: [], ragUrls: [], ragQueries: [], followups: [],
    usage: null, sawText: true,
    shoppingBlocks: [{ query: 'Synthetic products', offset: args.answer.indexOf('## Best for Open-Ear / Value: Synthetic Headphones'),
      results: [
        { title: 'Synthetic Headphones', url: 'https://shop-us.example.test/product/one',
          meta_url: { hostname: 'shop-us.example.test' },
          product: { offers: [{ price: '32.00', priceCurrency: 'USD', url: 'https://shop-us.example.test/offer/one' }] } },
        { title: 'Synthetic Headphones', url: 'https://shop-eu.example.test/product/one',
          meta_url: { hostname: 'shop-eu.example.test' },
          product: { offers: [
            { price: '29.00', priceCurrency: 'EUR', url: 'https://shop-eu.example.test/offer/one' },
            { price: '29.00', priceCurrency: 'EUR', url: 'https://shop-eu.example.test/offer/one' },
            { price: '25.00', priceCurrency: 'EUR', url: 'https://shop-eu.example.test/offer/alternate' }
          ] } }
      ] }] }], updatedAt: Date.now() };
}
"""

STRICT_CSP = """() => {
  const meta = document.createElement('meta');
  meta.httpEquiv = 'Content-Security-Policy';
  meta.content = "default-src 'self' https: data:; img-src https: data:; " +
    "font-src https: data:; style-src 'self' https: 'unsafe-inline'; " +
    "script-src 'self' https: 'nonce-abx-parent-policy'; object-src 'none'; " +
    "base-uri 'none'; form-action 'none'; connect-src 'none'; frame-src 'self' https: data:";
  document.head.appendChild(meta);
}
"""

CLOSE_HOOK = """(() => {
  const originalOpen = window.open.bind(window);
  window.open = function(...args) {
    const child = originalOpen(...args);
    if (!child) return child;
    try {
      child.__abxCloseInterceptAvailable = true;
      child.__abxCloseAttempted = false;
      child.__abxCloseAttemptCount = 0;
      Object.defineProperty(child, 'close', { configurable: true, writable: true,
        value: function() { child.__abxCloseAttempted = true; child.__abxCloseAttemptCount += 1; }});
    } catch (e) {
      try { child.__abxCloseInterceptAvailable = false; } catch (_) {}
    }
    return child;
  };
})();
"""


def check_downloaded_html_sources(context, html, name, expected_print_visible, expected_shopping_print_visible, failures):
    expected = "visible" if expected_print_visible else "hidden"
    html_state = "checked" if expected_print_visible else "unchecked"
    shopping_state = "checked" if expected_shopping_print_visible else "unchecked"
    if 'class="citations-block"' not in html or "Review source" not in html:
        failures.append(f"{name}: {html_state} HTML export omitted the formal citation block")
    shopping_match = re.search(r'<section class="shopping-block"[^>]*>[\s\S]*?</section>', html)
    if not shopping_match:
        failures.append(f"{name}: {html_state} HTML export omitted the static shopping block")
    else:
        shopping_html = shopping_match.group(0)
        if (shopping_html.count("Synthetic Headphones") != 2
                or "Other Brave-reported offers:" not in shopping_html
                or shopping_html.count("EUR 29.00") != 1 or shopping_html.count("EUR 25.00") != 1):
            failures.append(f"{name}: HTML export lost a regional record or distinct-destination price")
        if "Brave-reported prices may be cached and may not match current retailer prices" not in shopping_html:
            failures.append(f"{name}: HTML shopping prices are missing the Brave-reported/cached-price disclosure")
        if "Synthetic products" in shopping_html or re.search(r"items? returned by the shopping API|<https://", shopping_html, re.I):
            failures.append(f"{name}: HTML shopping block included a query/count or angle-bracket URL wrapper")
        if re.search(r'<button\b|enrichment-carousel|View all', shopping_html, re.I):
            failures.append(f"{name}: shopping content is not static/read-only")

    html_page = context.new_page()
    try:
        html_page.set_content(html, wait_until="load")
        html_page.emulate_media(media="screen")
        screen = html_page.evaluate("""() => {
          const block = document.querySelector('.citations-block');
          const shopping = document.querySelector('.shopping-block');
          return {display: block ? getComputedStyle(block).display : 'missing',
                  text: block?.textContent || '',
                  hideStyle: !!document.querySelector('#hide-sources-print'),
                  shoppingDisplay: shopping ? getComputedStyle(shopping).display : 'missing',
                  shoppingText: shopping?.textContent || '',
                  shoppingHideStyle: !!document.querySelector('#hide-shopping-print')};
        }""")
        divider = html_page.evaluate("""() => {
          const shopping = document.querySelector('.shopping-block');
          const heading = Array.from(document.querySelectorAll('.answer > h1, .answer > h2, .answer > h3, .answer > h4'))
            .find(node => node.textContent.includes('Best for Open-Ear / Value: Synthetic Headphones'));
          const style = heading ? getComputedStyle(heading) : null;
          const grid = shopping?.querySelector('.shopping-grid');
          const columns = grid ? getComputedStyle(grid).gridTemplateColumns.trim().split(/\\s+/).length : 0;
          return {
            adjacent: !!shopping && shopping.nextElementSibling === heading,
            columns,
            borderTopWidth: style ? style.borderTopWidth : 'missing',
            borderTopStyle: style ? style.borderTopStyle : 'missing'
          };
        }""")
        if divider["columns"] != 3:
            failures.append(f"{name}: HTML shopping products are not in the selected three-column grid: {divider}")
        html_page.set_viewport_size({"width": 600, "height": 900})
        mobile_columns = html_page.evaluate("""() => {
          const grid = document.querySelector('.shopping-grid');
          return grid ? getComputedStyle(grid).gridTemplateColumns.trim().split(/\\s+/).length : 0;
        }""")
        if mobile_columns != 1:
            failures.append(f"{name}: HTML shopping grid did not collapse to one column on a narrow screen: {mobile_columns}")
        html_page.set_viewport_size({"width": 1280, "height": 900})
        if not divider["adjacent"] or divider["borderTopWidth"] == "0px" or divider["borderTopStyle"] == "none":
            failures.append(f"{name}: HTML shopping block lost the CSS divider immediately before the next answer heading: {divider}")
        html_page.emulate_media(media="print")
        printed = html_page.evaluate("""() => {
          const block = document.querySelector('.citations-block');
          const shopping = document.querySelector('.shopping-block');
          return {display: block ? getComputedStyle(block).display : 'missing',
                  text: block?.textContent || '',
                  hideStyle: !!document.querySelector('#hide-sources-print'),
                  shoppingDisplay: shopping ? getComputedStyle(shopping).display : 'missing',
                  shoppingText: shopping?.textContent || '',
                  shoppingHideStyle: !!document.querySelector('#hide-shopping-print')};
        }""")
        if screen["display"] == "none" or "Review source" not in screen["text"]:
            failures.append(f"{name}: {html_state} setting changed HTML screen citations: {screen}")
        if screen["shoppingDisplay"] == "none" or "Synthetic Headphones" not in screen["shoppingText"]:
            failures.append(f"{name}: {shopping_state} HTML print setting changed the shopping screen view: {screen}")
        print_is_hidden = printed["display"] == "none"
        if print_is_hidden != (not expected_print_visible):
            failures.append(f"{name}: HTML print citations should be {expected}: {printed}")
        expected_hide_style = not expected_print_visible
        if screen["hideStyle"] != expected_hide_style or printed["hideStyle"] != expected_hide_style:
            failures.append(f"{name}: HTML-only print visibility rule did not match the checkbox: screen={screen}, print={printed}")
        if "Review source" not in printed["text"]:
            failures.append(f"{name}: HTML print removed formal citation content instead of applying print visibility: {printed}")
        shopping_print_is_hidden = printed["shoppingDisplay"] == "none"
        if shopping_print_is_hidden != (not expected_shopping_print_visible):
            failures.append(f"{name}: downloaded-HTML shopping print should be {('visible' if expected_shopping_print_visible else 'hidden')}: {printed}")
        expected_shopping_hide_style = not expected_shopping_print_visible
        if screen["shoppingHideStyle"] != expected_shopping_hide_style or printed["shoppingHideStyle"] != expected_shopping_hide_style:
            failures.append(f"{name}: downloaded-HTML shopping print CSS did not match the checkbox: screen={screen}, print={printed}")
        if "Synthetic Headphones" not in printed["shoppingText"]:
            failures.append(f"{name}: HTML print removed shopping content from the DOM instead of applying print visibility: {printed}")
        print(f"{name} HTML print options sources={html_state}, shopping={shopping_state}: screen={screen['shoppingDisplay']}, print={printed['shoppingDisplay']}")
    except Exception as exc:
        failures.append(f"{name}: could not inspect downloaded HTML source visibility: {type(exc).__name__}: {exc}")
    finally:
        html_page.close()


def open_pdf_profile(page, name, profile, sources_in_print, failures, errors, apply_strict_csp=False, shopping_in_print=None):
    page.wait_for_selector("#brave-export-overlay", state="hidden", timeout=15000)
    page.click("#brave-export-btn")
    page.wait_for_selector("#export-pdf", timeout=10000)

    html_checkbox = page.locator("#export-html")
    html_options = page.locator("#html-print-options")
    if not html_checkbox.is_checked():
        html_checkbox.check()
    if html_options.count() != 1 or not html_options.is_visible():
        failures.append(f"{name}: HTML print options did not show while preparing the {profile} PDF case")
    source_checkbox = page.locator("#sources-in-print")
    if source_checkbox.count() != 1:
        failures.append(f"{name}: HTML source checkbox missing while preparing the {profile} PDF case")
    elif source_checkbox.is_checked() != sources_in_print:
        if sources_in_print:
            source_checkbox.check()
        else:
            source_checkbox.uncheck()
    shopping_checkbox = page.locator("#shopping-in-print")
    if shopping_checkbox.count() != 1:
        failures.append(f"{name}: HTML shopping checkbox missing while preparing the {profile} PDF case")
    elif shopping_in_print is not None and shopping_checkbox.is_checked() != shopping_in_print:
        if shopping_in_print:
            shopping_checkbox.check()
        else:
            shopping_checkbox.uncheck()

    html_checkbox.uncheck()
    if html_options.count() == 1 and html_options.is_visible():
        failures.append(f"{name}: HTML print options stayed visible while exporting PDF only")
    page.uncheck("#export-markdown")
    page.check("#export-pdf")
    pdf_profile_group = page.locator("#pdf-profile-group")
    if pdf_profile_group.count() != 1 or not pdf_profile_group.is_visible():
        failures.append(f"{name}: PDF profile controls are not visible for the {profile} case")
    pdf_help = page.locator("#pdf-profile-help").inner_text().lower()
    for phrase in ("browser print preview", "save as pdf", "background graphics", "color fills"):
        if phrase not in pdf_help:
            failures.append(f"{name}: concise PDF help is missing {phrase!r}: {pdf_help!r}")
    profile_copy = pdf_profile_group.inner_text().lower()
    for phrase in ("pdf style", "reading", "html-like look", "sources + shopping",
                   "print-friendly", "smaller type", "hides sources + shopping"):
        if phrase not in profile_copy:
            failures.append(f"{name}: PDF style choices are missing {phrase!r}: {profile_copy!r}")
    order = page.evaluate("""() => {
      const pdf = document.querySelector('#pdf-profile-group');
      const html = document.querySelector('#html-print-options');
      return !!pdf && !!html && !!(pdf.compareDocumentPosition(html) & Node.DOCUMENT_POSITION_FOLLOWING);
    }""")
    if not order:
        failures.append(f"{name}: PDF style choices must appear before HTML print options")
    page.check(f"#pdf-profile-{profile}")

    if apply_strict_csp:
        page.evaluate(STRICT_CSP)
    with page.expect_popup(timeout=10000) as popup_info:
        page.click("#export-download-btn")
    popup = popup_info.value
    popup.on("pageerror", lambda error: errors.append(f"{name} {profile} preview: " + str(error)))
    popup.wait_for_selector("#abx-print-frame", timeout=10000)
    popup.wait_for_function(
        "() => document.querySelector('#abx-print-frame')?.style.visibility === 'visible'",
        timeout=20000,
    )
    frame = popup.frame_locator("#abx-print-frame")
    frame.locator(".container").wait_for(state="attached", timeout=10000)
    popup.emulate_media(media="print")
    page.wait_for_selector("#brave-export-overlay", state="hidden", timeout=15000)
    return popup, frame


def exercise(browser_type, name):
    failures = []
    errors = []
    alerts = []
    browser = browser_type.launch(headless=True, args=["--no-sandbox"] if name == "Chromium" else [])
    context = browser.new_context(
        viewport={"width": 1280, "height": 900},
        color_scheme="light",
        accept_downloads=True,
    )
    context.add_init_script(CLOSE_HOOK)
    context.route("https://**", lambda route: route.abort())
    context.route(
        "https://search.brave.com/ask**",
        lambda route: route.fulfill(
            status=200,
            content_type="text/html",
            body="<!doctype html><html><head></head><body></body></html>",
        ),
    )
    page = context.new_page()
    page.on("pageerror", lambda error: errors.append("source: " + str(error)))
    page.on("dialog", lambda dialog: (alerts.append(dialog.message), dialog.dismiss()))
    try:
        page.goto(CHAT_URL, wait_until="load")
        page.add_script_tag(content=marked)
        page.add_script_tag(content=highlight)
        page.add_script_tag(content=userscript)
        page.wait_for_selector("#brave-export-btn", timeout=10000)
        page.evaluate(PLANT, {"id": CONVERSATION_ID, "question": QUESTION, "answer": ANSWER})
        page.set_viewport_size({"width": 320, "height": 620})
        page.click("#brave-export-btn")
        page.wait_for_selector("#export-pdf")
        menu_scroll = page.locator(".export-dialog-main-scroll")
        if menu_scroll.count() != 1:
            failures.append(f"{name}: export dialog does not have a scrollable settings body")
        shopping_status = page.locator("#shopping-capture-status")
        if shopping_status.count() != 1 or shopping_status.inner_text() != "2 shopping results captured.":
            failures.append(f"{name}: local shopping-capture status did not count the two captured result records")
        viewport_width, viewport_height = page.evaluate("[window.innerWidth, window.innerHeight]")
        for button_id in ("export-cancel-btn", "export-download-btn"):
            button = page.locator("#" + button_id)
            bounds = button.bounding_box()
            if (not button.is_visible() or not bounds or bounds["x"] < 0
                    or bounds["x"] + bounds["width"] > viewport_width or bounds["y"] < 0
                    or bounds["y"] + bounds["height"] > viewport_height):
                failures.append(f"{name}: {button_id} is not visible without scrolling the export menu: {bounds}")
            if button.evaluate("el => !!el.closest('.export-dialog-main-scroll')"):
                failures.append(f"{name}: {button_id} is inside the scrollable settings body")
        capture_method = page.locator("#capture-method-block")
        if capture_method.count() != 1 or capture_method.get_attribute("open") is not None:
            failures.append(f"{name}: Capture method should be a collapsed details control like Font size")
        else:
            page.locator("#capture-method-label").click()
            if not page.locator('input[name="export-mode"]').first.is_visible():
                failures.append(f"{name}: Capture method did not reveal its capture choices when expanded")
            page.locator("#capture-method-label").click()
            if page.locator('input[name="export-mode"]').first.is_visible():
                failures.append(f"{name}: Capture method choices stayed open after collapsing")
        page.uncheck("#export-pdf")
        page.check("#export-pdf")
        page.wait_for_function("""() => {
          const scroller = document.querySelector('.export-dialog-main-scroll');
          const group = document.querySelector('#pdf-profile-group');
          if (!scroller || !group || group.hidden) return false;
          const a = scroller.getBoundingClientRect(), b = group.getBoundingClientRect();
          return b.top >= a.top - 2 && b.bottom <= a.bottom + 2;
        }""", timeout=5000)
        if page.locator("#export-pdf").get_attribute("aria-expanded") != "true":
            failures.append(f"{name}: the PDF checkbox does not expose its expanded style choices")
        if not page.locator("#pdf-profile-group").is_visible():
            failures.append(f"{name}: PDF style choices did not appear after selecting PDF")
        page.uncheck("#export-pdf")
        if page.locator("#pdf-profile-group").is_visible() or page.locator("#export-pdf").get_attribute("aria-expanded") != "false":
            failures.append(f"{name}: PDF style choices did not hide when PDF was deselected")
        page.set_viewport_size({"width": 1280, "height": 900})
        html_checkbox = page.locator("#export-html")
        html_print_options = page.locator("#html-print-options")
        if not html_checkbox.is_checked():
            failures.append(f"{name}: HTML export should remain selected by default")
        if html_print_options.count() != 1 or not html_print_options.is_visible():
            failures.append(f"{name}: HTML print options are not visible while HTML export is selected")
        else:
            html_help = html_print_options.inner_text().lower()
            if ("downloaded html" not in html_help or "ctrl+p" not in html_help
                    or "screen view" not in html_help or "pdf" not in html_help
                    or "matching results were captured" not in html_help):
                failures.append(f"{name}: concise HTML print help does not explain scope/captured shopping: {html_help!r}")
        source_label = page.locator('label[for="sources-in-print"]').inner_text().lower()
        if source_label != "include sources":
            failures.append(f"{name}: HTML source option label is not concise: {source_label!r}")
        source_checkbox = page.locator("#sources-in-print")
        if source_checkbox.count() != 1:
            failures.append(f"{name}: HTML print source checkbox is missing")
        elif not source_checkbox.is_checked():
            failures.append(f"{name}: source-print preference should default to checked")
        shopping_label = page.locator('label[for="shopping-in-print"]').inner_text().lower()
        if shopping_label != "include shopping results":
            failures.append(f"{name}: HTML shopping option label is not concise: {shopping_label!r}")
        shopping_checkbox = page.locator("#shopping-in-print")
        if shopping_checkbox.count() != 1:
            failures.append(f"{name}: HTML print shopping checkbox is missing")
        elif shopping_checkbox.is_checked():
            failures.append(f"{name}: shopping-in-HTML-print preference should default to unchecked (opt-in)")
        if not shopping_checkbox.evaluate("el => el.closest('label')?.previousElementSibling?.htmlFor === 'sources-in-print'"):
            failures.append(f"{name}: shopping print checkbox is not directly under the cited-sources checkbox")

        html_checkbox.uncheck()
        if html_print_options.count() == 1 and html_print_options.is_visible():
            failures.append(f"{name}: HTML print options stayed visible when HTML export was disabled")
        html_checkbox.check()
        if html_print_options.count() == 1 and not html_print_options.is_visible():
            failures.append(f"{name}: HTML print options did not reappear when HTML export was re-enabled")

        # Export real downloaded HTML once with the default checked setting.
        page.uncheck("#export-markdown")
        page.uncheck("#export-pdf")
        with page.expect_download(timeout=30000) as checked_download_info:
            page.click("#export-download-btn")
        checked_download = checked_download_info.value
        checked_html = Path(checked_download.path()).read_text(encoding="utf-8")
        check_downloaded_html_sources(context, checked_html, name, True, False, failures)
        page.wait_for_selector("#brave-export-overlay", state="hidden", timeout=15000)

        # The unchecked preference changes downloaded-HTML printing, not its screen view.
        page.click("#brave-export-btn")
        page.wait_for_selector("#export-pdf")
        html_print_options = page.locator("#html-print-options")
        source_checkbox = page.locator("#sources-in-print")
        shopping_checkbox = page.locator("#shopping-in-print")
        if (html_print_options.count() != 1 or not html_print_options.is_visible()
                or not source_checkbox.is_checked() or shopping_checkbox.is_checked()):
            failures.append(f"{name}: HTML print preferences did not retain their expected states on reopening the dialog")
        source_checkbox.uncheck()
        shopping_checkbox.check()
        with page.expect_download(timeout=30000) as unchecked_download_info:
            page.click("#export-download-btn")
        unchecked_download = unchecked_download_info.value
        unchecked_html = Path(unchecked_download.path()).read_text(encoding="utf-8")
        check_downloaded_html_sources(context, unchecked_html, name, False, True, failures)
        page.wait_for_selector("#brave-export-overlay", state="hidden", timeout=15000)

        # Reading profile must keep citations even though the HTML-only checkbox is off.
        popup, frame = open_pdf_profile(page, name, "reading", False, failures, errors, apply_strict_csp=True, shopping_in_print=True)
        keep_screenshot = os.environ.get("ABX_KEEP_SRCDOC_SCREENSHOT")
        if keep_screenshot and name == "Chromium":
            screenshot_path = Path(keep_screenshot).expanduser().resolve()
            screenshot_path.parent.mkdir(parents=True, exist_ok=True)
            popup.screenshot(path=str(screenshot_path), full_page=True)

        preview = frame.locator("body").evaluate("""body => {
          const frame = parent.document.querySelector('#abx-print-frame');
          const anchors = Array.from(document.querySelectorAll('.printed-contents a'));
          const targets = anchors.map(a => {
            const href = a.getAttribute('href') || '';
            const hashAt = href.indexOf('#');
            let id = hashAt < 0 ? '' : href.slice(hashAt + 1);
            try { id = decodeURIComponent(id); } catch (_) {}
            return {href, resolved: a.href, exists: !!id && !!document.getElementById(id)};
          });
          const shopping = document.querySelector('.shopping-block');
          const nextHeading = Array.from(document.querySelectorAll('.answer > h1, .answer > h2, .answer > h3, .answer > h4'))
            .find(node => node.textContent.includes('Best for Open-Ear / Value: Synthetic Headphones'));
          const nextHeadingStyle = nextHeading ? getComputedStyle(nextHeading) : null;
          const shoppingGrid = shopping?.querySelector('.shopping-grid');
          const shoppingColumns = shoppingGrid ? getComputedStyle(shoppingGrid).gridTemplateColumns.trim().split(/\\s+/).length : 0;
          const alternateOfferLink = shopping?.querySelector('.shopping-offer-link');
          return {
            href: location.href,
            frameSrcdoc: frame?.getAttribute('srcdoc') || '',
            sameOriginReadable: !!frame && frame.contentDocument === document,
            answer: body.textContent.includes('The answer script must remain inert.'),
            maliciousScriptRan: window.__abxAnswerScriptRan === true,
            scriptNode: !!document.querySelector('.answer script'),
            ordinaryLink: document.querySelector('.answer a[href="https://example.com/preserved-answer-link"]')?.getAttribute('href'),
            citationsBlock: !!document.querySelector('.citations-block'),
            citationsTitle: document.querySelector('.citations-block')?.textContent.includes('Review source') || false,
            citationsDisplay: document.querySelector('.citations-block') ? getComputedStyle(document.querySelector('.citations-block')).display : 'missing',
            hideSourcesStyle: !!document.querySelector('#hide-sources-print'),
            shoppingBlocks: document.querySelectorAll('.shopping-block').length,
            shoppingItems: document.querySelectorAll('.shopping-block .shopping-item').length,
            shoppingTitleLinks: document.querySelectorAll('.shopping-block .shopping-title-link').length,
            shoppingPriceLinks: document.querySelectorAll('.shopping-block .shopping-price-link').length,
            shoppingDomainLinks: document.querySelectorAll('.shopping-block .shopping-domain-link').length,
            shoppingOffers: document.querySelectorAll('.shopping-block .shopping-offer-link').length,
            alternateOfferHref: alternateOfferLink?.getAttribute('href') || '',
            shoppingHideStyle: !!document.querySelector('#hide-shopping-print'),
            shoppingDisplay: shopping ? getComputedStyle(shopping).display : 'missing',
            shoppingText: shopping?.textContent || '',
            shoppingStatic: !!shopping && !shopping.querySelector('button, .enrichment-carousel'),
            shoppingColumns,
            shoppingDividerAdjacent: !!shopping && shopping.nextElementSibling === nextHeading,
            shoppingDividerWidth: nextHeadingStyle ? nextHeadingStyle.borderTopWidth : 'missing',
            shoppingDividerStyle: nextHeadingStyle ? nextHeadingStyle.borderTopStyle : 'missing',
            anchors: targets,
            aboutSrcdocText: body.textContent.includes('about:srcdoc')
          };
        }""")

        if not preview["href"].startswith("about:") or "srcdoc" not in preview["href"]:
            failures.append(f"{name}: preview did not load as an about:srcdoc document: {preview['href']!r}")
        if not preview["frameSrcdoc"]:
            failures.append(f"{name}: the PDF iframe has no srcdoc content")
        if not preview["sameOriginReadable"]:
            failures.append(f"{name}: opener could not read the sandboxed srcdoc document")
        if not preview["answer"] or not preview["scriptNode"] or preview["maliciousScriptRan"]:
            failures.append(f"{name}: answer markup was missing or its script executed: {preview}")
        if preview["ordinaryLink"] != "https://example.com/preserved-answer-link":
            failures.append(f"{name}: ordinary answer hyperlink was removed or rewritten: {preview['ordinaryLink']!r}")
        if not preview["citationsBlock"] or not preview["citationsTitle"] or preview["citationsDisplay"] == "none" or preview["hideSourcesStyle"]:
            failures.append(f"{name}: unchecking the HTML-only source option hid citations from the Reading PDF: {preview}")
        if (preview["shoppingBlocks"] != 1 or preview["shoppingItems"] != 2
                or preview["shoppingTitleLinks"] != 2 or preview["shoppingPriceLinks"] != 0
                or preview["shoppingDomainLinks"] != 0 or preview["shoppingOffers"] != 1
                or preview["alternateOfferHref"] != "https://shop-eu.example.test/offer/alternate"
                or preview["shoppingDisplay"] == "none" or preview["shoppingHideStyle"]
                or not preview["shoppingStatic"]):
            failures.append(f"{name}: Reading PDF preview lost a product/title link or changed the HTML-only shopping preference: {preview}")
        if (preview["shoppingText"].count("EUR 29.00") != 1
                or preview["shoppingText"].count("EUR 25.00") != 1
                or "Brave-reported" not in preview["shoppingText"]
                or "Other Brave-reported offers:" not in preview["shoppingText"]):
            failures.append(f"{name}: Reading PDF preview lost the alternate source-reported price/disclosure: {preview['shoppingText']!r}")
        if "Synthetic products" in preview["shoppingText"] or re.search(r"items? returned by the shopping API|<https://", preview["shoppingText"], re.I):
            failures.append(f"{name}: PDF shopping block included a query/count or angle-bracket URL wrapper")
        if preview["shoppingColumns"] != 3:
            failures.append(f"{name}: PDF shopping products are not in the selected three-column grid: {preview}")
        if (not preview["shoppingDividerAdjacent"] or preview["shoppingDividerWidth"] == "0px"
                or preview["shoppingDividerStyle"] == "none"):
            failures.append(f"{name}: PDF lost the CSS divider immediately before the next answer heading: {preview}")
        if len(preview["anchors"]) < 2 or any(not item["exists"] for item in preview["anchors"]):
            failures.append(f"{name}: contents links are missing or their fragment IDs have no heading targets: {preview['anchors']}")
        if preview["aboutSrcdocText"]:
            failures.append(f"{name}: synthetic about:srcdoc URL leaked into printable text")
        print(f"{name} srcdoc Contents hrefs (DOM diagnostic, not PDF annotations): {preview['anchors']}")

        # An afterprint event must not consume/disable the manual close control.
        # The chosen behavior is to leave the preview open until the user closes it.
        afterprint_before = popup.evaluate("window.__abxCloseAttemptCount")
        frame.locator("body").evaluate("() => window.dispatchEvent(new Event('afterprint'))")
        popup.wait_for_timeout(100)
        afterprint_after = popup.evaluate("window.__abxCloseAttemptCount")
        print(f"{name} afterprint close attempts: before={afterprint_before}, after={afterprint_after}")
        if afterprint_after != 0:
            failures.append(f"{name}: afterprint automatically attempted to close the preview ({afterprint_after} attempt(s))")

        # Record live-frame link behavior for diagnosis only. Browsers may turn
        # raw fragment links into internal PDF destinations during native print,
        # even when a srcdoc DOM resolves/clicks them against its inherited base URL.
        before_href = frame.locator("body").evaluate("() => location.href")
        clicked_href = frame.locator(".printed-contents a").last.get_attribute("href")
        frame.locator(".printed-contents a").last.evaluate("a => a.click()")
        popup.wait_for_timeout(500)
        after_navigation = frame.locator("body").evaluate("""() => ({
          href: location.href,
          hash: location.hash,
          targetId: location.hash ? decodeURIComponent(location.hash.slice(1)) : '',
          targetExists: !!(location.hash && document.getElementById(decodeURIComponent(location.hash.slice(1))))
        })""")
        print(f"{name} live srcdoc click diagnostic (not native PDF evidence): before={before_href!r}, clicked={clicked_href!r}, after={after_navigation}")
        if name == "Chromium":
            with tempfile.TemporaryDirectory(prefix="abx-srcdoc-pdf-") as tmp:
                pdf_path = Path(tmp) / "srcdoc-preview.pdf"
                print_page = context.new_page()
                print_page.set_content(preview["frameSrcdoc"], wait_until="load")
                print_page.emulate_media(media="print")
                print_page.pdf(
                    path=str(pdf_path),
                    format="A4",
                    print_background=True,
                    prefer_css_page_size=True,
                    display_header_footer=False,
                )
                print_page.close()
                reader = PdfReader(str(pdf_path))
                pdf_text = "\n".join(p.extract_text() or "" for p in reader.pages)
                internal = []
                external = []
                for pdf_page in reader.pages:
                    for ref in pdf_page.get("/Annots", []) or []:
                        annotation = ref.get_object()
                        if annotation.get("/Subtype") != "/Link":
                            continue
                        if annotation.get("/Dest") is not None:
                            internal.append(str(annotation.get("/Dest")))
                        action = annotation.get("/A")
                        if action and action.get("/URI"):
                            external.append(str(action.get("/URI")))
                if not pdf_text or "CSP-safe preview" not in pdf_text:
                    failures.append("Chromium: generated PDF is empty or missing the answer")
                normalized_pdf_text = re.sub(r"\s+", " ", pdf_text)
                if (normalized_pdf_text.count("Synthetic Headphones") != 4
                        or normalized_pdf_text.count("US$32.00") != 1
                        or normalized_pdf_text.count("EUR 29.00") != 1
                        or normalized_pdf_text.count("EUR 25.00") != 1
                        or "Brave-reported" not in normalized_pdf_text
                        or not re.search(r"shop-\s*us\.example\.test", pdf_text)
                        or not re.search(r"shop-\s*eu\.example\.test", pdf_text)):
                    failures.append("Chromium: PDF output omitted a regional product, distinct reported price, domain, or price disclosure")
                if "Review source" not in pdf_text:
                    failures.append("Chromium: Reading PDF lost the citation list when the HTML-only checkbox was unchecked")
                if "(https://example.com/preserved-answer-link)" in pdf_text:
                    failures.append("Chromium: print CSS appended a visible URL after the answer link")
                links_use_srcdoc_targets = all(
                    item["href"].startswith("about:srcdoc#") for item in preview["anchors"]
                )
                if not links_use_srcdoc_targets and len(internal) < 2:
                    failures.append(f"Chromium: standalone printable HTML lost its fragment destinations: {internal}")
                if "https://example.com/preserved-answer-link" not in external:
                    failures.append(f"Chromium: ordinary answer hyperlink did not survive in the standalone PDF: {external}")
                if "https://example.com/review-source" not in external:
                    failures.append(f"Chromium: source-list hyperlink did not survive in the standalone PDF: {external}")
                # A top-level copy does not have the nested iframe's about:srcdoc URL,
                # so about:srcdoc targets cannot be judged as PDF destinations here.
                if CHAT_URL in external:
                    failures.append(f"Chromium: generated Chat URL became an external PDF URI: {external}")
                if "about:srcdoc" in pdf_text:
                    failures.append("Chromium: synthetic about:srcdoc URL leaked into PDF text")
                keep_pdf = os.environ.get("ABX_KEEP_SRCDOC_PDF")
                if keep_pdf:
                    keep_path = Path(keep_pdf).expanduser().resolve()
                    keep_path.parent.mkdir(parents=True, exist_ok=True)
                    keep_path.write_bytes(pdf_path.read_bytes())
                print(
                    "Chromium standalone-printable-HTML PDF:", len(reader.pages), "pages;",
                    len(internal), "internal destinations;",
                    len(external), "external links",
                )

        if not popup.is_closed():
            try:
                if not popup.evaluate("window.__abxCloseInterceptAvailable"):
                    failures.append(f"{name}: could not install the test close hook")
                else:
                    popup.emulate_media(media="screen")
                    close_before = popup.evaluate("window.__abxCloseAttemptCount")
                    close_button = popup.locator("#abx-print-close")
                    popup.wait_for_function("() => { const b = document.querySelector('#abx-print-close'); return !!b && getComputedStyle(b).display !== 'none' && b.getBoundingClientRect().width > 0; }", timeout=5000)
                    close_visible = close_button.is_visible()
                    close_metrics = close_button.evaluate("el => ({display: getComputedStyle(el).display, visibility: getComputedStyle(el).visibility, rect: el.getBoundingClientRect().toJSON()})")
                    if not close_visible:
                        failures.append(f"{name}: Close preview button was not visible after print returned: {close_metrics}")
                    if close_before != 0:
                        failures.append(f"{name}: automatic print handling attempted to close the preview before the manual button ({close_before} attempt(s))")
                    close_button.dispatch_event("click")
                    popup.wait_for_timeout(150)
                    close_after = popup.evaluate("window.__abxCloseAttemptCount")
                    print(f"{name} manual Close preview: visible={close_visible}, before={close_before}, after={close_after}")
                    if close_after <= close_before:
                        failures.append(f"{name}: manual Close preview did not call window.close()")
            except Exception as exc:
                failures.append(f"{name}: could not exercise afterprint and manual close: {type(exc).__name__}: {exc}")

        if alerts:
            failures.append(f"{name}: unexpected alert(s): {alerts}")
        if errors:
            failures.extend(f"{name}: browser error: {error}" for error in errors)
        print(f"{name}: srcdoc={bool(preview['frameSrcdoc'])}; links={len(preview['anchors'])}; errors={errors or 'none'}")
        if not popup.is_closed():
            popup.close()

        # Complete the PDF-profile/HTML-checkbox matrix with both HTML-only
        # print settings; the PDF profile must independently control shopping visibility.
        for profile, sources_in_print, shopping_in_print in (
            ("reading", True, False), ("reading", False, True),
            ("printing", False, False), ("printing", True, True)
        ):
            matrix_popup, matrix_frame = open_pdf_profile(
                page, name, profile, sources_in_print, failures, errors,
                shopping_in_print=shopping_in_print
            )
            matrix_result = matrix_frame.locator("body").evaluate("""body => {
              const block = document.querySelector('.citations-block');
              return {
                exists: !!block,
                title: block?.textContent.includes('Review source') || false,
                display: block ? getComputedStyle(block).display : 'missing',
                hideSourcesStyle: !!document.querySelector('#hide-sources-print'),
                shoppingExists: !!document.querySelector('.shopping-block'),
                shoppingText: document.querySelector('.shopping-block')?.textContent || '',
                shoppingDisplay: document.querySelector('.shopping-block') ? getComputedStyle(document.querySelector('.shopping-block')).display : 'missing',
                hideShoppingStyle: !!document.querySelector('#hide-shopping-print')
              };
            }""")
            expected_visible = profile == "reading"
            if not matrix_result["exists"] or not matrix_result["title"]:
                failures.append(f"{name}: {profile} PDF lost the available citation block with HTML checkbox={sources_in_print}: {matrix_result}")
            if (matrix_result["display"] == "none") == expected_visible:
                failures.append(f"{name}: {profile} PDF citation visibility was affected by HTML checkbox={sources_in_print}: {matrix_result}")
            if matrix_result["hideSourcesStyle"] == expected_visible:
                failures.append(f"{name}: {profile} PDF print rule did not match its profile with HTML checkbox={sources_in_print}: {matrix_result}")
            expected_shopping_visible = profile == "reading"
            if not matrix_result["shoppingExists"] or "Synthetic Headphones" not in matrix_result["shoppingText"]:
                failures.append(f"{name}: {profile} PDF removed shopping markup instead of using print visibility: {matrix_result}")
            if (matrix_result["shoppingDisplay"] == "none") == expected_shopping_visible:
                failures.append(f"{name}: {profile} PDF shopping visibility followed the HTML checkbox instead of its profile: {matrix_result}")
            if matrix_result["hideShoppingStyle"] == expected_shopping_visible:
                failures.append(f"{name}: {profile} PDF shopping print rule did not match the profile: {matrix_result}")
            print(f"{name} PDF profile matrix: {profile}, HTML checkboxes sources={sources_in_print}/shopping={shopping_in_print}: {matrix_result}")
            if name == "Chromium" and profile == "printing" and not shopping_in_print:
                printable_html = matrix_frame.locator("body").evaluate("() => document.documentElement.outerHTML")
                with tempfile.TemporaryDirectory(prefix="abx-print-friendly-pdf-") as tmp:
                    printable_path = Path(tmp) / "print-friendly.pdf"
                    print_page = context.new_page()
                    print_page.set_content(printable_html, wait_until="load")
                    print_page.emulate_media(media="print")
                    print_page.pdf(path=str(printable_path), format="A4", print_background=True,
                                   prefer_css_page_size=True, display_header_footer=False)
                    print_page.close()
                    paper_reader = PdfReader(str(printable_path))
                    paper_text = re.sub(r"\s+", " ", " ".join(p.extract_text() or "" for p in paper_reader.pages))
                    if (paper_text.count("Synthetic Headphones") != 2 or "US$32.00" in paper_text
                            or "EUR 29.00" in paper_text or "EUR 25.00" in paper_text):
                        failures.append(f"Chromium: Print-friendly PDF retained shopping products/offers: {paper_text[:500]!r}")

            matrix_frame.locator("body").evaluate("() => window.dispatchEvent(new Event('afterprint'))")
            matrix_popup.wait_for_timeout(100)
            if matrix_popup.evaluate("window.__abxCloseAttemptCount") != 0:
                failures.append(f"{name}: {profile} afterprint auto-closed the preview")
            matrix_popup.emulate_media(media="screen")
            matrix_close = matrix_popup.locator("#abx-print-close")
            matrix_popup.wait_for_function(
                "() => { const b = document.querySelector('#abx-print-close'); return !!b && getComputedStyle(b).display !== 'none' && b.getBoundingClientRect().width > 0; }",
                timeout=5000,
            )
            matrix_close.dispatch_event("click")
            matrix_popup.wait_for_timeout(100)
            if matrix_popup.evaluate("window.__abxCloseAttemptCount") != 1:
                failures.append(f"{name}: {profile} manual Close preview did not call window.close()")
            if not matrix_popup.is_closed():
                matrix_popup.close()
    except Exception as exc:
        failures.append(f"{name}: {type(exc).__name__}: {exc}")
    finally:
        context.close()
        browser.close()
    return failures


def main():
    with sync_playwright() as playwright:
        failures = []
        for name, browser_type in (("Chromium", playwright.chromium), ("Firefox", playwright.firefox)):
            failures.extend(exercise(browser_type, name))
    print("RESULT:", "FAIL" if failures else "PASS")
    for failure in failures:
        print(" -", failure)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
