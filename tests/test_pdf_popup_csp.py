"""Real-browser Blob-iframe PDF popup regression for inherited CSP.

Run both engine paths with a simulated Brave page origin. Native window.print is never
stubbed. A preinstalled test-only Window.close hook keeps the headless popup inspectable long enough
to verify the sandboxed Blob document and, in Chromium, its actual PDF destinations.
"""
import os
import re
import sys
import tempfile
from pathlib import Path

from pypdf import PdfReader
from playwright.sync_api import sync_playwright

SCRIPT = sys.argv[1]
MARKED_PATH = os.environ.get("ABX_MARKED", "/home/user/marked.min.js")
HLJS_PATH = os.environ.get("ABX_HIGHLIGHT", "/home/user/highlight.min.js")
raw = Path(SCRIPT).read_text(encoding="utf-8")
userscript = re.sub(r"^// ==UserScript==.*?// ==UserScript==\s*", "", raw, flags=re.S)
marked = Path(MARKED_PATH).read_text(encoding="utf-8")
highlight = Path(HLJS_PATH).read_text(encoding="utf-8")

CONVERSATION_ID = "abcdef0123456789abcdef0123456789"
CHAT_URL = f"https://search.brave.com/ask?q=print%20csp&conversation={CONVERSATION_ID}#preview-fragment-key"
QUESTION = "Does the PDF preview work when Brave blocks inline scripts?"
ANSWER = (
    "## CSP-safe preview\n\n"
    "The preview remains readable and its contents links work without page scripts.\n\n"
    "```js\nconst previewReady = true;\n```\n\n"
    "<script>window.__abxAnswerScriptRan = true</script>\n\n"
    "This script is untrusted answer markup and must stay inert."
)

PLANT = """(args) => {
  const host = document.createElement('div');
  host.innerHTML = '<div class="message user"><div class="user-bubble">' +
    '<div class="user-bubble-text">' + args.question + '</div></div></div>';
  document.body.appendChild(host);
  const d = window.__braveExporterData;
  d.convs = {};
  d.convs[args.id] = { turns: [{ index: 0, question: args.question, answerMd: args.answer,
    citationsById: {}, augmentations: [], ragUrls: [], ragQueries: [], followups: [],
    usage: null, sawText: true }], updatedAt: Date.now() };
}
"""

STRICT_CSP = """() => {
  const meta = document.createElement('meta');
  meta.httpEquiv = 'Content-Security-Policy';
  meta.content = "default-src 'self' https: data: blob:; img-src https: data:; " +
    "font-src https: data:; style-src 'self' https: 'unsafe-inline'; " +
    "script-src 'self' https: 'nonce-abx-parent-policy'; object-src 'none'; " +
    "base-uri 'none'; form-action 'none'; connect-src 'none'; frame-src 'self' https: data: blob:";
  document.head.appendChild(meta);
}
"""


def exercise(browser_type, name):
    failures = []
    errors = []
    alerts = []
    browser = browser_type.launch(headless=True, args=["--no-sandbox"] if name == "Chromium" else [])
    context = browser.new_context(viewport={"width": 1280, "height": 900}, color_scheme="light")
    context.route("https://**", lambda route: route.abort())
    context.add_init_script("""(() => {
      window.__abxCapturedHtmlBlobs = [];
      const originalCreateObjectURL = URL.createObjectURL.bind(URL);
      URL.createObjectURL = function(blob) {
        if (blob instanceof Blob && String(blob.type).toLowerCase().startsWith('text/html')) {
          blob.text().then(text => window.__abxCapturedHtmlBlobs.push({type: blob.type, text}));
        }
        return originalCreateObjectURL(blob);
      };
      const originalOpen = window.open.bind(window);
      window.open = function(...args) {
        const child = originalOpen(...args);
        if (!child) return child;
        try {
          child.__abxCloseInterceptAvailable = true;
          child.__abxCloseAttempted = false;
          Object.defineProperty(child, 'close', {configurable: true, writable: true,
            value: function() { child.__abxCloseAttempted = true; }});
        } catch (e) {
          try { child.__abxCloseInterceptAvailable = false; } catch (_) {}
        }
        return child;
      };
    })();""")
    context.route("https://search.brave.com/ask**", lambda route: route.fulfill(
        status=200, content_type="text/html", body="<!doctype html><html><head></head><body></body></html>"))
    page = context.new_page()
    page.on("pageerror", lambda e: errors.append("source: " + str(e)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" and "Export failed" in msg.text else None)
    page.on("dialog", lambda dialog: (alerts.append(dialog.message), dialog.dismiss()))
    try:
        page.goto(CHAT_URL, wait_until="load")
        page.add_script_tag(content=marked)
        page.add_script_tag(content=highlight)
        page.add_script_tag(content=userscript)
        page.wait_for_selector("#brave-export-btn", timeout=10000)
        page.evaluate(PLANT, {"id": CONVERSATION_ID, "question": QUESTION, "answer": ANSWER})
        page.click("#brave-export-btn")
        page.wait_for_selector("#export-pdf")
        page.uncheck("#export-markdown")
        page.uncheck("#export-html")
        page.check("#export-pdf")
        page.check("#pdf-profile-reading")
        page.evaluate(STRICT_CSP)

        with page.expect_popup(timeout=10000) as popup_info:
            page.click("#export-download-btn")
        popup = popup_info.value
        popup.on("pageerror", lambda e: errors.append(f"{name} preview: " + str(e)))
        # Let the real native print/afterprint path run, but retain this headless
        # popup temporarily so we can inspect the Blob iframe and PDF annotations.
        popup.wait_for_selector("#abx-print-frame", timeout=10000)
        popup.wait_for_function(
            "() => document.querySelector('#abx-print-frame')?.style.visibility === 'visible'",
            timeout=15000,
        )
        frame = popup.frame_locator("#abx-print-frame")
        frame.locator(".printed-contents").wait_for(state="attached", timeout=10000)
        popup.emulate_media(media="print")
        page.wait_for_selector("#brave-export-overlay", state="hidden", timeout=8000)

        preview = frame.locator("body").evaluate("""body => {
          const f = parent.document.querySelector('#abx-print-frame');
          const chat = document.querySelector('.chat-url a');
          return {
            title: document.title,
            answer: body.textContent.includes('This script is untrusted answer markup'),
            maliciousScriptRan: window.__abxAnswerScriptRan === true,
            scriptNode: !!document.querySelector('.answer script'),
            sameOriginReadable: !!f && !!f.contentDocument.body,
            blobDocument: location.protocol === 'blob:',
            sandbox: f?.getAttribute('sandbox'),
            chatHref: chat?.getAttribute('href'),
            profileRoot: getComputedStyle(document.documentElement).fontSize,
            codeSize: getComputedStyle(document.querySelector('.answer pre')).fontSize,
            contentsLinks: document.querySelectorAll('.printed-contents a[href^="#"]').length,
            brokenContentsLinks: Array.from(document.querySelectorAll('.printed-contents a[href^="#"]'))
              .filter(a => !document.getElementById(a.getAttribute('href').slice(1))).length,
            headerMeta: getComputedStyle(document.querySelector('.header .meta')).display,
            headerBorderTop: getComputedStyle(document.querySelector('.header')).borderTopWidth,
            titleBackground: getComputedStyle(document.querySelector('.header h1')).backgroundImage,
            titleColor: getComputedStyle(document.querySelector('.header h1')).color
          };
        }""")
        expected_url = CHAT_URL
        if not preview["answer"] or preview["maliciousScriptRan"] or not preview["scriptNode"]:
            failures.append(f"{name}: answer did not render as inert content: {preview}")
        if not preview["sameOriginReadable"] or not preview["blobDocument"]:
            failures.append(f"{name}: printable document did not load as a readable Blob iframe")
        if preview["sandbox"] != "allow-same-origin allow-modals":
            failures.append(f"{name}: PDF iframe sandbox changed unexpectedly: {preview}")
        if preview["chatHref"] != expected_url:
            failures.append(f"{name}: full Chat URL was not preserved: {preview['chatHref']}")
        if preview["profileRoot"] != "16px" or abs(float(preview["codeSize"].replace("px", "")) - 12.48) > 0.02:
            failures.append(f"{name}: reading profile type sizes changed: {preview}")
        if preview["contentsLinks"] < 1 or preview["brokenContentsLinks"]:
            failures.append(f"{name}: clickable contents links are missing or dangling: {preview}")
        if preview["headerMeta"] != "none" or preview["headerBorderTop"] != "0px":
            failures.append(f"{name}: print still shows export metadata or the zoom-sensitive header line: {preview}")
        if preview["titleBackground"] != "none" or preview["titleColor"] != "rgb(15, 23, 42)":
            failures.append(f"{name}: print title is not crisp solid text: {preview}")
        if not popup.is_closed():
            try:
                popup.wait_for_function("window.__abxCloseAttempted === true", timeout=10000)
            except Exception:
                failures.append(f"{name}: native afterprint did not reach the close handler")
            if not popup.evaluate("window.__abxCloseInterceptAvailable"):
                failures.append(f"{name}: headless close test hook could not be installed")
        if alerts:
            failures.append(f"{name}: unexpected alert(s): {alerts}")
        if errors:
            failures.extend(f"{name}: browser error: {e}" for e in errors)

        pdf_summary = "not captured"
        if name == "Chromium" and not popup.is_closed():
            with tempfile.TemporaryDirectory(prefix="abx-blob-iframe-pdf-") as tmp:
                pdf_path = Path(tmp) / "blob-iframe.pdf"
                try:
                    popup.pdf(path=str(pdf_path), format="A4", print_background=True,
                              prefer_css_page_size=True, display_header_footer=False)
                    reader = PdfReader(str(pdf_path))
                    pdf_text = "\n".join(p.extract_text() or "" for p in reader.pages)
                    internal = []
                    external = []
                    for pdf_page in reader.pages:
                        for ref in pdf_page.get("/Annots", []) or []:
                            annot = ref.get_object()
                            if annot.get("/Subtype") != "/Link":
                                continue
                            if annot.get("/Dest") is not None:
                                internal.append(str(annot.get("/Dest")))
                            action = annot.get("/A")
                            if action and action.get("/URI"):
                                external.append(str(action.get("/URI")))
                    if not pdf_text or "CSP-safe preview" not in pdf_text:
                        failures.append(f"{name}: PDF printed from the Blob iframe is empty or missing the answer")
                    if not internal:
                        failures.append(f"{name}: Blob-iframe PDF lost its internal contents destinations")
                    if any("search.brave.com/ask" in url for url in external):
                        failures.append(f"{name}: Blob-iframe PDF contains an external Chat URL annotation")
                    keep_pdf = os.environ.get("ABX_KEEP_BLOB_PDF")
                    if keep_pdf:
                        keep_path = Path(keep_pdf).expanduser()
                        keep_path.parent.mkdir(parents=True, exist_ok=True)
                        keep_path.write_bytes(pdf_path.read_bytes())
                    pdf_summary = f"{len(reader.pages)} pages, {len(internal)} internal destinations, {len(external)} external links" + (f", saved {keep_pdf}" if keep_pdf else "")
                except Exception as exc:
                    failures.append(f"{name}: could not export the Blob-iframe PDF: {type(exc).__name__}: {exc}")
        print(f"{name}: preview={preview}; Blob PDF={pdf_summary}; alerts={alerts or 'none'}; errors={errors or 'none'}")
        if not popup.is_closed():
            popup.close()
    except Exception as exc:
        failures.append(f"{name}: {type(exc).__name__}: {exc}")
    finally:
        context.close()
        browser.close()
    return failures


def main():
    with sync_playwright() as p:
        failures = []
        for name, browser_type in (("Chromium", p.chromium), ("Firefox", p.firefox)):
            failures.extend(exercise(browser_type, name))
    print("RESULT:", "FAIL" if failures else "PASS")
    for failure in failures:
        print(" -", failure)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
