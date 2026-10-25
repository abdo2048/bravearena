"""Offline PDF/dialog regressions for the unshipped v1.5.9 draft.

The test exercises the real dialog/export generator in Chromium, then checks:
- all approved dialog refinements and selectable Markdown/HTML/PDF formats;
- combined Markdown + HTML + PDF output and the no-stub sandboxed preview under inherited CSP;
- both print profiles, their sources/type/color rules, and preserved Chat URL;
- clickable contents anchors in standalone HTML and generated Chromium PDF;
- an A4 PDF with a multi-page table (repeated headers never orphaned);
- the TOC sidebar returns to exactly scrollTop 0 when the document returns to top.

Usage:
  python3 tests/test_pdf_workflow.py "releases/Ask Brave Chat Exporter-1.5.9.user.js"
"""
import http.server
import os
import re
import shutil
import sys
import tempfile
import threading
import time
from pathlib import Path

from playwright.sync_api import sync_playwright
from pypdf import PdfReader

SCRIPT = sys.argv[1]
MARKED_PATH = os.environ.get("ABX_MARKED", "/home/user/marked.min.js")
HLJS_PATH = os.environ.get("ABX_HIGHLIGHT", "/home/user/highlight.min.js")
KEEP_PDFS = os.environ.get("ABX_PDF_WORKFLOW_DIR")
DIALOG_VISUAL_DIR = os.environ.get("ABX_DIALOG_VISUAL_DIR")

raw = Path(SCRIPT).read_text(encoding="utf-8")
body = re.sub(r"^// ==UserScript==.*?// ==UserScript==\s*", "", raw, flags=re.S)
marked = Path(MARKED_PATH).read_text(encoding="utf-8")
highlight = Path(HLJS_PATH).read_text(encoding="utf-8")

QUESTION = "How can I keep a multi-page table readable when exporting?"

# Keep the table late enough to exercise page-boundary decisions, and long
# enough that the table header has to repeat on multiple A4 pages.
paragraphs = [
    f"Lead-in paragraph {i:02d}: " +
    ("This short explanation helps position a wide table in a realistic document. " * 4)
    for i in range(1, 8)
]
sections = [
    f"## Section {i:02d}\n\nSection {i:02d} has a compact explanation for the printed contents list."
    for i in range(1, 12)
]
rows = ["| Row ID | Description |", "| --- | --- |"]
rows.extend(f"| ROW{i:03d} | Table body content for row {i:03d} |" for i in range(1, 76))
ANSWER = (
    "\n\n".join(paragraphs) + "\n\n" +
    "Example code:\n\n```python\nfor row in rows:\n    print(row)\n```\n\n" +
    "Text-copy probe: efficient, final, fields, finite; fifffi flff; braces ()[]{} and arrows ->.\n\n" +
    "## 2. Google Reader API vs. Fever API\n\n" +
    "| | **Google Reader API** | **Fever API** | Other |\n|---|---|---|---|\n| Protocol | GReader | Fever | N/A |\n\n" +
    "\n\n".join(sections) + "\n\n" +
    "## Table pagination fixture\n\n" + "\n".join(rows) +
    "\n\nThe table continues beyond this page."
)

PLANT = """(args) => {
  const host = document.createElement('div');
  host.id = 'abx-fixture';
  host.innerHTML = '<div class="message user"><div class="user-bubble">' +
                   '<div class="user-bubble-text">' + args.question + '</div></div></div>';
  document.body.appendChild(host);
  const d = window.__braveExporterData;
  d.convs = {};
  d.convs['abcdef0123456789abcdef0123456789'] = {
    turns: [{ index: 0, question: args.question, answerMd: args.answer,
      citationsById: {source1: {title: 'Workflow source', url: 'https://example.com/workflow-source', favicon: ''}},
      augmentations: [], ragUrls: [], ragQueries: [], followups: [], usage: null, sawText: true }],
    updatedAt: Date.now()
  };
}
"""


def main():
    failures = []
    errors = []
    alerts = []
    with tempfile.TemporaryDirectory(prefix="abx-pdf-workflow-") as tmp:
        with sync_playwright() as p:
            browser = p.chromium.launch(args=["--no-sandbox"])
            context = browser.new_context(
                accept_downloads=True,
                viewport={"width": 1400, "height": 950},
                color_scheme="light",
            )
            context.route("https://**", lambda route: route.abort())  # external fonts are optional
            context.route("https://search.brave.com/ask**", lambda route: route.fulfill(
                status=200, content_type="text/html", body="<!doctype html><html><head></head><body></body></html>"))
            page = context.new_page()
            page.add_init_script("""(() => {
              window.__abxCapturedHtmlBlobs = [];
              const originalCreateObjectURL = URL.createObjectURL.bind(URL);
              URL.createObjectURL = function(blob) {
                if (blob instanceof Blob && String(blob.type).toLowerCase().startsWith('text/html')) {
                  blob.text().then(text => window.__abxCapturedHtmlBlobs.push({type: blob.type, text}));
                }
                return originalCreateObjectURL(blob);
              };
            })();""")
            page.on("pageerror", lambda e: errors.append("source: " + str(e)))
            page.on("dialog", lambda dlg: (alerts.append(dlg.message), dlg.dismiss()))
            page.goto("https://search.brave.com/ask?q=pdf%20workflow&conversation=abcdef0123456789abcdef0123456789#symmetric-test-key", wait_until="load")
            page.add_script_tag(content=marked)
            page.add_script_tag(content=highlight)
            page.add_script_tag(content=body)
            page.wait_for_selector("#brave-export-btn", timeout=10000)
            page.evaluate(PLANT, {"question": QUESTION, "answer": ANSWER})

            # Inspect the approved dialog controls before downloading HTML.
            page.click("#brave-export-btn")
            page.wait_for_selector("#export-pdf")
            if DIALOG_VISUAL_DIR:
                os.makedirs(DIALOG_VISUAL_DIR, exist_ok=True)
                page.screenshot(path=os.path.join(DIALOG_VISUAL_DIR, "dialog-light.png"), full_page=True)
            dialog = page.evaluate("""() => {
              const dlg = document.querySelector('#brave-export-dialog');
              const wrapper = document.querySelector('.export-dialog-wrapper');
              const radio = document.querySelector('input[type="radio"]');
              const status = document.querySelector('.export-dialog-status');
              const titleLabel = Array.from(dlg.querySelectorAll('label')).find(x => x.htmlFor === 'export-title');
              const groups = Array.from(dlg.querySelectorAll('fieldset.export-dialog-group')).map(g => ({
                label: g.getAttribute('aria-labelledby'),
                legend: g.querySelector('legend')?.id,
                text: g.querySelector('legend')?.textContent.trim()
              }));
              const summary = dlg.querySelector('#font-settings-block summary');
              return {
                oldLabelClass: !!dlg.querySelector('.export-dialog-checkbox-label'),
                radioMargin: radio ? getComputedStyle(radio).marginRight : null,
                segmented: !!dlg.querySelector('.export-dialog-segmented input[type="radio"]'),
                titleLabelled: !!titleLabel,
                groups: groups,
                sourceStatusClass: !!status,
                sourceStatusColor: status ? getComputedStyle(status).color : null,
                sourceStatusInlineStyle: status ? status.getAttribute('style') : null,
                summaryText: summary?.textContent.trim(),
                summaryTitle: summary?.title,
                formatText: Array.from(dlg.querySelectorAll('.export-dialog-option--format')).map(x => x.textContent.trim()),
                formatChecks: ['export-markdown', 'export-html', 'export-pdf'].map(id => !!dlg.querySelector('#' + id)?.checked),
                pdfProfile: {
                  role: dlg.querySelector('#pdf-profile-group')?.getAttribute('role'),
                  label: dlg.querySelector('#pdf-profile-group')?.getAttribute('aria-labelledby'),
                  labelId: dlg.querySelector('#pdf-profile-label')?.id,
                  hiddenByDefault: !!dlg.querySelector('#pdf-profile-group')?.hidden,
                  options: Array.from(dlg.querySelectorAll('input[name="pdf-profile"]')).map(x => x.value)
                },
                submitLabel: dlg.querySelector('#export-download-btn')?.textContent.trim(),
                focusVisibleRule: document.getElementById('abx-dialog-css')?.textContent.includes(':focus-visible'),
                ownsColors: getComputedStyle(wrapper).getPropertyValue('--abx-dialog-surface').trim() === '#ffffff',
                dialogRole: dlg.querySelector('[role="dialog"]')?.getAttribute('aria-modal')
              };
            }""")
            if dialog["oldLabelClass"]:
                failures.append("old checkbox-label class remains instead of the shared option class")
            if dialog["radioMargin"] != "8px":
                failures.append(f"capture radio spacing is {dialog['radioMargin']!r}, expected 8px")
            if not dialog["segmented"]:
                failures.append("capture-method radios are not inside the segmented control")
            if not dialog["titleLabelled"]:
                failures.append("export title input has no associated label")
            if len(dialog["groups"]) != 2 or any(g["label"] != g["legend"] for g in dialog["groups"]):
                failures.append("export format and capture-method groups are not semantically labelled")
            if not dialog["sourceStatusClass"] or dialog["sourceStatusInlineStyle"] is not None:
                failures.append("source status still relies on an inline/inherited page color")
            if dialog["summaryText"] != "⚙️ Font size" or "saved" not in (dialog["summaryTitle"] or "").lower():
                failures.append("font settings summary/tooltip does not match the concise design")
            if dialog["formatText"] != ["Markdown", "HTML", "PDF"]:
                failures.append(f"Markdown, HTML, and PDF are not selectable together: {dialog['formatText']}")
            if dialog["formatChecks"] != [True, True, False]:
                failures.append(f"default format selection changed unexpectedly: {dialog['formatChecks']}")
            profile = dialog["pdfProfile"]
            if profile != {"role": "group", "label": "pdf-profile-label", "labelId": "pdf-profile-label", "hiddenByDefault": True, "options": ["reading", "printing"]}:
                failures.append(f"the accessible PDF profile selector is missing or malformed: {profile}")
            if dialog["submitLabel"] != "Export selected formats":
                failures.append(f"export action is not labelled for multiple formats: {dialog['submitLabel']}")
            if not dialog["focusVisibleRule"] or not dialog["ownsColors"] or dialog["dialogRole"] != "true":
                failures.append("dialog focus-visible/private-theme/accessibility rule is missing")

            # Verify that the dialog owns its dark palette instead of borrowing Brave's tokens.
            page.emulate_media(color_scheme="dark")
            page.wait_for_timeout(250)
            if DIALOG_VISUAL_DIR:
                page.screenshot(path=os.path.join(DIALOG_VISUAL_DIR, "dialog-dark.png"), full_page=True)
            dark_dialog = page.evaluate("""() => {
              const w = document.querySelector('.export-dialog-wrapper');
              return {
                surface: getComputedStyle(w).getPropertyValue('--abx-dialog-surface').trim(),
                colorScheme: getComputedStyle(w).colorScheme,
                statusColor: getComputedStyle(document.querySelector('.export-dialog-status')).color,
                downloadColor: getComputedStyle(document.querySelector('.export-dialog-btn-download')).color
              };
            }""")
            if dark_dialog["surface"] != "#1e293b" or dark_dialog["colorScheme"] != "dark":
                failures.append("dialog did not switch to its own dark surface/color-scheme")

            # Download a standalone HTML export for print-preview and PDF layout checks.
            page.emulate_media(color_scheme="light")
            page.uncheck("#export-markdown")
            page.check("#export-html")
            with page.expect_download(timeout=30000) as download_info:
                page.click("#export-download-btn")
            html_path = os.path.join(tmp, "pagination-fixture.html")
            download_info.value.save_as(html_path)
            html = Path(html_path).read_text(encoding="utf-8")
            if KEEP_PDFS:
                os.makedirs(KEEP_PDFS, exist_ok=True)
                shutil.copyfile(html_path, os.path.join(KEEP_PDFS, "pagination-fixture.html"))
            if "printed-contents" not in html:
                failures.append("standalone HTML lacks the print-only contents section")
            chat_href = 'href="https://search.brave.com/ask?q=pdf%20workflow&amp;conversation=abcdef0123456789abcdef0123456789#symmetric-test-key"'
            if "Chat URL ↗" not in html or chat_href not in html:
                failures.append("HTML export omitted the Chat URL label or truncated its fragment")
            if 'href="#Q1"' not in html or 'href="#2-google-reader-api-vs-fever-api"' not in html:
                failures.append("printed contents entries are not clickable question/section anchors")
            if 'class="table-heading-group"' not in html:
                failures.append("heading followed by a table was not grouped for print pagination")
            if '.header .chat-url { display: none !important; }' not in html:
                failures.append("print CSS does not hide the Chat URL while retaining its HTML link")
            if "print-color-adjust: exact" in html:
                failures.append("print CSS still forces colored fills when Background graphics is disabled")

            # The selected file formats survive reopening the dialog (unlike the PDF profile).
            page.click("#brave-export-btn")
            page.wait_for_selector("#export-pdf")
            saved_formats = page.evaluate("""() => ['export-markdown', 'export-html', 'export-pdf']
              .map(id => !!document.getElementById(id)?.checked)""")
            if saved_formats != [False, True, False]:
                failures.append(f"format checkbox state did not persist across dialog opens: {saved_formats}")
            page.click("#export-cancel-btn")

            # Test the exact-top sidebar reset in a deliberately scrollable TOC.
            class Handler(http.server.BaseHTTPRequestHandler):
                payload = html.encode("utf-8")
                def do_GET(self):
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.send_header("Content-Length", str(len(self.payload)))
                    self.end_headers()
                    self.wfile.write(self.payload)
                def log_message(self, *_args):
                    pass

            server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            exported = context.new_page()
            exported.on("pageerror", lambda e: errors.append("export: " + str(e)))
            exported.goto(f"http://127.0.0.1:{server.server_address[1]}/pagination.html", wait_until="load")
            printed_links = exported.evaluate("""() => {
              const links = Array.from(document.querySelectorAll('.printed-contents a[href^="#"]'));
              return {
                count: links.length,
                missing: links.filter(a => !document.getElementById(a.getAttribute('href').slice(1))).map(a => a.href),
                question: links.some(a => a.getAttribute('href') === '#Q1'),
                section: links.some(a => a.getAttribute('href') === '#2-google-reader-api-vs-fever-api')
              };
            }""")
            if printed_links["count"] < 2 or printed_links["missing"] or not printed_links["question"] or not printed_links["section"]:
                failures.append(f"printed contents links do not resolve to the question and section: {printed_links}")
            index_text = exported.locator('.printed-contents').inner_text()
            if QUESTION in index_text or "How can I keep a multi-page table…" not in index_text:
                failures.append(f"printed contents does not use a compact Word-style question label: {index_text!r}")
            toc_result = exported.evaluate("""async () => {
              const sidebar = document.querySelector('.toc-sidebar');
              sidebar.style.height = '180px';
              sidebar.scrollTop = 0;
              const firstLink = document.querySelector('.toc-sidebar a');
              document.documentElement.style.scrollBehavior = 'auto';
              window.scrollTo(0, document.documentElement.scrollHeight);
              await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
              const away = sidebar.scrollTop;
              window.scrollTo(0, 0);
              await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
              return { away, top: sidebar.scrollTop, firstActive: firstLink.classList.contains('active'), pageY: window.pageYOffset };
            }""")
            if toc_result["away"] <= 0:
                failures.append(f"TOC fixture did not scroll away from its top: {toc_result}")
            if toc_result["top"] != 0 or not toc_result["firstActive"] or toc_result["pageY"] != 0:
                failures.append(f"TOC did not reset to exact scrollTop 0 at document top: {toc_result}")

            # A4 PDF regression: header is repeated and never occupies a page alone.
            exported.emulate_media(media="print")
            print_rules = exported.evaluate("""() => {
              const head = getComputedStyle(document.querySelector('thead'));
              const first = getComputedStyle(document.querySelector('tbody tr:first-child'));
              return {breakAfter: head.breakAfter, pageBreakAfter: head.pageBreakAfter,
                      firstRowBreakBefore: first.breakBefore, firstRowPageBreakBefore: first.pageBreakBefore,
                      contents: getComputedStyle(document.querySelector('.printed-contents')).display,
                      source: getComputedStyle(document.querySelector('.citations-block')).display};
            }""")
            if print_rules["breakAfter"] not in ("avoid", "avoid-page") or print_rules["pageBreakAfter"] != "avoid":
                failures.append(f"thead does not avoid a page break after itself: {print_rules}")
            if print_rules["firstRowBreakBefore"] not in ("avoid", "avoid-page") or print_rules["firstRowPageBreakBefore"] != "avoid":
                failures.append(f"first tbody row does not avoid a break before itself: {print_rules}")
            if print_rules["contents"] != "block" or print_rules["source"] == "none":
                failures.append("HTML print does not show the contents page and configured sources")

            pdf_path = os.path.join(tmp, "spanning-table-a4.pdf")
            pdf_bytes = exported.pdf(path=pdf_path, format="A4", print_background=True, prefer_css_page_size=True)
            if KEEP_PDFS:
                os.makedirs(KEEP_PDFS, exist_ok=True)
                shutil.copyfile(pdf_path, os.path.join(KEEP_PDFS, "spanning-table-a4.pdf"))
            reader = PdfReader(pdf_path)
            page_texts = [p.extract_text() or "" for p in reader.pages]
            pdf_text = re.sub(r"\s+", " ", " ".join(page_texts))
            if "How can I keep a multi-page table readab..." not in pdf_text:
                failures.append("print PDF title is not extractable as selectable text")
            if any("Exported:" in text for text in page_texts):
                failures.append("print PDF still includes the export date/API-capture metadata line")
            if any("Chat URL" in text or "search.brave.com/ask" in text for text in page_texts):
                failures.append("print PDF still includes the Chat URL or its query string")
            header_pages = [i for i, text in enumerate(page_texts) if "Row ID" in text and "Description" in text]
            if len(reader.pages) < 3:
                failures.append(f"table fixture should span several pages, got {len(reader.pages)}")
            if len(header_pages) < 2:
                failures.append(f"repeated table header was not found on multiple pages: {header_pages}")
            for i in header_pages:
                if not re.search(r"ROW\d{3}", page_texts[i]):
                    failures.append(f"table header is alone on PDF page {i + 1}; no following row text on that page")
            internal_pdf_links = []
            for pdf_page in reader.pages:
                for annotation_ref in pdf_page.get("/Annots", []):
                    annotation = annotation_ref.get_object()
                    if annotation.get("/Subtype") == "/Link" and annotation.get("/Dest") is not None:
                        internal_pdf_links.append(str(annotation.get("/Dest")))
            if not internal_pdf_links:
                failures.append("printed contents links did not survive Chromium PDF output")
            if not any("Q1" in dest for dest in internal_pdf_links) or not any("2-google-reader-api-vs-fever-api" in dest for dest in internal_pdf_links):
                failures.append(f"PDF internal links do not target Q1 and the API comparison heading: {internal_pdf_links}")

            # A PDF checkbox joins the file formats. Empty selection keeps the dialog open.
            page.click("#brave-export-btn")
            page.wait_for_selector("#export-pdf")
            page.uncheck("#export-markdown")
            page.uncheck("#export-html")
            page.uncheck("#export-pdf")
            page.click("#export-download-btn")
            if not alerts or "at least one format" not in alerts[-1].lower():
                failures.append("empty format selection did not explain the available formats")
            if not page.locator("#brave-export-dialog").count():
                failures.append("invalid format selection unexpectedly closed the dialog")

            # Brave's document CSP is inherited by about:blank/srcdoc descendants. Model the
            # production case: inline scripts are not generally permitted, but inline styles are.
            page.evaluate("""() => {
              const policy = document.createElement('meta');
              policy.httpEquiv = 'Content-Security-Policy';
              policy.content = "default-src 'self' https: data: blob:; img-src https: data:; " +
                "font-src https: data:; style-src 'self' https: 'unsafe-inline'; " +
                "script-src 'self' https: 'nonce-abx-parent-policy'; object-src 'none'; " +
                "base-uri 'none'; form-action 'none'; connect-src 'none'; frame-src 'self' https: data: blob:";
              document.head.appendChild(policy);
            }""")

            # Combined Markdown + HTML + PDF (no window.print stub): the real
            # headless print event should close the script-opened preview tab.
            page.check("#export-markdown")
            page.check("#export-html")
            page.check("#export-pdf")
            page.check("#pdf-profile-reading")
            combined_downloads = []
            page.on("download", lambda download: combined_downloads.append(download))
            with page.expect_popup(timeout=10000) as reading_popup_info:
                page.click("#export-download-btn")
            reading_popup = reading_popup_info.value
            if not reading_popup.is_closed():
                reading_popup.on("pageerror", lambda e: errors.append("reading PDF: " + str(e)))
            page.wait_for_function(
                "() => (window.__abxCapturedHtmlBlobs || []).some(x => x.text.includes('Content-Security-Policy'))",
                timeout=15000,
            )
            try:
                page.wait_for_selector("#brave-export-overlay", state="detached", timeout=10000)
            except Exception:
                failures.append("reading PDF print flow did not finish under the inherited-CSP case")
            if not reading_popup.is_closed():
                try:
                    close_preview_visible = reading_popup.locator("#abx-print-close").is_visible()
                except Exception:
                    close_preview_visible = False
                if close_preview_visible:
                    reading_popup.locator("#abx-print-close").click()
                    try:
                        reading_popup.wait_for_event("close", timeout=5000)
                    except Exception:
                        failures.append("manual Close preview fallback did not close the print tab")
                else:
                    failures.append("print tab remained open without a visible Close preview fallback")
            reading_auto_closed = reading_popup.is_closed()

            combined_paths = {}
            for download in combined_downloads:
                extension = Path(download.suggested_filename).suffix.lower()
                if extension in (".md", ".html"):
                    combined_path = os.path.join(tmp, "combined-export" + extension)
                    download.save_as(combined_path)
                    combined_paths[extension] = combined_path
            if set(combined_paths) != {".md", ".html"}:
                failures.append(f"combined Markdown/HTML/PDF action did not produce both file downloads: {list(combined_paths)}")
            markdown_text = Path(combined_paths[".md"]).read_text(encoding="utf-8") if ".md" in combined_paths else ""
            html_text = Path(combined_paths[".html"]).read_text(encoding="utf-8") if ".html" in combined_paths else ""
            if "Chat URL" not in markdown_text or "#symmetric-test-key" not in markdown_text:
                failures.append("combined Markdown output did not preserve the full Chat URL fragment")
            if "Chat URL ↗" not in html_text or "#symmetric-test-key" not in html_text:
                failures.append("combined HTML output did not preserve the full Chat URL fragment")
            reading_preview_html = page.evaluate("""() => {
              const blobs = window.__abxCapturedHtmlBlobs || [];
              const match = [...blobs].reverse().find(x => x.text.includes('Content-Security-Policy'));
              return match ? match.text : '';
            }""")
            if not reading_preview_html:
                failures.append("the real Reading preview did not load from its captured Blob document")
                reading_preview_html = "<!doctype html><html><body></body></html>"
            if KEEP_PDFS:
                os.makedirs(KEEP_PDFS, exist_ok=True)
                Path(KEEP_PDFS, "reading-profile.html").write_text(reading_preview_html, encoding="utf-8")
            reading_page = context.new_page()
            reading_page.set_content(reading_preview_html, wait_until="load")
            reading_page.emulate_media(media="print")
            reading_metrics = reading_page.evaluate("""() => {
              const css = s => { const e = document.querySelector(s); return e ? getComputedStyle(e) : null; };
              return {
                root: getComputedStyle(document.documentElement).fontSize,
                body: getComputedStyle(document.body).fontSize,
                code: css('.answer pre')?.fontSize,
                codeBg: css('.answer pre')?.backgroundColor,
                codeBorder: css('.answer pre')?.borderTopWidth,
                sources: css('.citations-block')?.display,
                contents: css('.printed-contents')?.display,
                sidebar: css('.toc-sidebar')?.display,
                tableBg: css('thead')?.backgroundColor,
                tableColor: css('thead')?.color,
                tableWrapperCount: document.querySelectorAll('.table-wrapper').length,
                tableBreakInside: css('table')?.breakInside,
                tableWrapperBreakInside: css('.table-wrapper')?.breakInside,
                tableHeadingGroupCount: document.querySelectorAll('.answer .table-heading-group').length,
                tableHeadingGroupShapes: Array.from(document.querySelectorAll('.answer .table-heading-group')).map(g =>
                  Array.from(g.children).map(c => c.tagName).join('+')),
                tableHeadingGroupDisplay: css('.answer .table-heading-group')?.display,
                questionTextBorder: css('.question pre.question-text')?.borderTopWidth,
                questionTextPadding: css('.question pre.question-text')?.paddingTop,
                questionTextFont: css('.question pre.question-text')?.fontFamily,
                questionTextWeight: css('.question pre.question-text')?.fontWeight,
                headerMeta: css('.header .meta')?.display,
                headerBorderTop: css('.header')?.borderTopWidth,
                titleBackground: css('.header h1')?.backgroundImage,
                titleFill: css('.header h1')?.webkitTextFillColor,
                chatHref: document.querySelector('.chat-url a')?.getAttribute('href'),
                chatPrintDisplay: css('.header .chat-url')?.display,
                printedContentsLinkCount: document.querySelectorAll('.printed-contents a[href^="#"]').length,
                headerStrongCount: document.querySelectorAll('.answer table thead th strong').length,
                headerStrongWeight: css('.answer table thead th strong')?.fontWeight,
                neighboringHeaderWeight: css('.answer table thead th:nth-child(4)')?.fontWeight,
                headerWeights: Array.from(document.querySelectorAll('.answer table thead th')).map(th => getComputedStyle(th).fontWeight),
                hasFullContents: document.querySelector('.printed-contents')?.textContent.includes('Section 10'),
                printFont: css('.answer p')?.fontFamily,
                codeFont: css('.answer pre')?.fontFamily,
                bodyBackground: css('body')?.backgroundColor,
                bodyLineHeight: css('body')?.lineHeight,
                headerBackground: css('.header')?.backgroundColor,
                headerRadius: css('.header')?.borderTopLeftRadius,
                headerShadow: css('.header')?.boxShadow,
                contentBackground: css('.content')?.backgroundColor,
                contentPadding: css('.content')?.paddingTop,
                ligatures: css('.answer p')?.fontVariantLigatures,
                printColorAdjust: css('body')?.printColorAdjust
              };
            }""")
            if reading_metrics["root"] != "16px" or reading_metrics["body"] != "16px" or reading_metrics["code"] != "12.48px":
                failures.append(f"reading PDF profile does not use screen type sizes: {reading_metrics}")
            if reading_metrics["codeBg"] != "rgb(229, 233, 240)" or reading_metrics["sources"] == "none":
                failures.append(f"reading PDF did not preserve Nord5 code and sources: {reading_metrics}")
            if reading_metrics["contents"] != "block" or reading_metrics["sidebar"] != "none" or not reading_metrics["hasFullContents"]:
                failures.append(f"reading PDF is missing its contents page or still shows the sidebar: {reading_metrics}")
            if reading_metrics["tableBreakInside"] != "auto":
                failures.append(f"Reading print must allow multi-page tables to fragment: {reading_metrics}")
            if reading_metrics["tableHeadingGroupCount"] < 1 or not all(
                shape == "H2+TABLE" for shape in reading_metrics["tableHeadingGroupShapes"]
            ) or reading_metrics["tableHeadingGroupDisplay"] != "block":
                failures.append(f"table headings were not grouped only with their adjacent tables: {reading_metrics}")
            if reading_metrics["questionTextBorder"] != "0px" or reading_metrics["questionTextPadding"] != "0px":
                failures.append(f"question text still has the spurious inner pre outline: {reading_metrics}")
            if "Inter" not in reading_metrics["questionTextFont"] or reading_metrics["questionTextWeight"] != "600":
                failures.append(f"Reading question text does not use the HTML font stack at weight 600: {reading_metrics}")
            if (reading_metrics["headerMeta"] != "none" or reading_metrics["headerBorderTop"] != "1px"
                    or reading_metrics["headerBackground"] != "rgb(255, 255, 255)"
                    or reading_metrics["headerRadius"] != "16px" or reading_metrics["headerShadow"] == "none"):
                failures.append(f"Reading PDF lost the HTML-like header card or shows export metadata: {reading_metrics}")
            if (reading_metrics["bodyBackground"] != "rgb(248, 250, 252)"
                    or reading_metrics["contentBackground"] != "rgb(255, 255, 255)"
                    or reading_metrics["contentPadding"] != "24px"
                    or reading_metrics["bodyLineHeight"] != "27.2px"):
                failures.append(f"Reading PDF did not retain the HTML light reader surfaces/spacing: {reading_metrics}")
            if reading_metrics["titleBackground"] != "none" or reading_metrics["titleFill"] != "rgb(15, 23, 42)":
                failures.append(f"print title is not crisp solid selectable text: {reading_metrics}")
            expected_chat_href = "https://search.brave.com/ask?q=pdf%20workflow&conversation=abcdef0123456789abcdef0123456789#symmetric-test-key"
            if reading_metrics["chatHref"] != expected_chat_href or reading_metrics["chatPrintDisplay"] != "none":
                failures.append(f"Reading print did not hide but retain the full Chat URL: {reading_metrics}")
            if reading_metrics["printedContentsLinkCount"] < 2:
                failures.append(f"reading profile contents page has no clickable navigation: {reading_metrics}")
            if reading_metrics["headerStrongCount"] != 2:
                failures.append(f"source-style API header fixture must preserve both strong labels: {reading_metrics}")
            if reading_metrics["headerStrongWeight"] != reading_metrics["neighboringHeaderWeight"] or len(set(reading_metrics["headerWeights"])) != 1:
                failures.append(f"strong-marked table headers do not match the plain sibling weights: {reading_metrics}")
            if ("Inter" not in reading_metrics["printFont"] or "JetBrains Mono" not in reading_metrics["codeFont"]
                    or reading_metrics["ligatures"] != "none"):
                failures.append(f"Reading print did not restore the HTML font stacks with ligatures suppressed: {reading_metrics}")
            if reading_metrics["printColorAdjust"] != "economy":
                failures.append(f"Reading print does not let the browser Background graphics option control fills: {reading_metrics}")
            if not reading_auto_closed:
                failures.append("the native headless afterprint path did not close the script-opened preview tab")
            reading_page.close()

            # Print-friendly profile remains a radio choice under the PDF checkbox.
            page.click("#brave-export-btn")
            page.wait_for_selector("#export-pdf")
            page.uncheck("#export-markdown")
            page.uncheck("#export-html")
            page.check("#export-pdf")
            page.check("#pdf-profile-printing")
            with page.expect_popup(timeout=10000) as printing_popup_info:
                page.click("#export-download-btn")
            printing_popup = printing_popup_info.value
            if not printing_popup.is_closed():
                printing_popup.on("pageerror", lambda e: errors.append("printing PDF: " + str(e)))
            page.wait_for_function(
                "() => (window.__abxCapturedHtmlBlobs || []).filter(x => x.text.includes('Content-Security-Policy')).length >= 2",
                timeout=15000,
            )
            try:
                page.wait_for_selector("#brave-export-overlay", state="detached", timeout=10000)
            except Exception:
                failures.append("print-friendly PDF print flow did not finish under the inherited-CSP case")
            if not printing_popup.is_closed():
                try:
                    close_preview_visible = printing_popup.locator("#abx-print-close").is_visible()
                except Exception:
                    close_preview_visible = False
                if close_preview_visible:
                    printing_popup.locator("#abx-print-close").click()
                    try:
                        printing_popup.wait_for_event("close", timeout=5000)
                    except Exception:
                        failures.append("print-friendly Close preview fallback did not close the print tab")
                else:
                    failures.append("print-friendly preview remained open without a Close preview fallback")
            printing_auto_closed = printing_popup.is_closed()
            printing_preview_html = page.evaluate("""() => {
              const blobs = (window.__abxCapturedHtmlBlobs || []).filter(x => x.text.includes('Content-Security-Policy'));
              return blobs.length ? blobs[blobs.length - 1].text : '';
            }""")
            if not printing_preview_html:
                failures.append("the real Print-friendly preview did not load from its captured Blob document")
                printing_preview_html = "<!doctype html><html><body></body></html>"
            if KEEP_PDFS:
                os.makedirs(KEEP_PDFS, exist_ok=True)
                Path(KEEP_PDFS, "printing-profile.html").write_text(printing_preview_html, encoding="utf-8")
            printing_page = context.new_page()
            printing_page.set_content(printing_preview_html, wait_until="load")
            printing_page.emulate_media(media="print")
            printing_metrics = printing_page.evaluate("""() => {
              const css = s => { const e = document.querySelector(s); return e ? getComputedStyle(e) : null; };
              return {
                root: getComputedStyle(document.documentElement).fontSize,
                body: getComputedStyle(document.body).fontSize,
                code: css('.answer pre')?.fontSize,
                codeBg: css('.answer pre')?.backgroundColor,
                codeBorder: css('.answer pre')?.borderTopWidth,
                sources: css('.citations-block')?.display,
                contents: css('.printed-contents')?.display,
                sidebar: css('.toc-sidebar')?.display,
                tableHeadingGroupCount: document.querySelectorAll('.answer .table-heading-group').length,
                tableHeadingGroupShapes: Array.from(document.querySelectorAll('.answer .table-heading-group')).map(g =>
                  Array.from(g.children).map(c => c.tagName).join('+')),
                tableHeadingGroupDisplay: css('.answer .table-heading-group')?.display,
                questionTextBorder: css('.question pre.question-text')?.borderTopWidth,
                questionTextPadding: css('.question pre.question-text')?.paddingTop,
                questionTextFont: css('.question pre.question-text')?.fontFamily,
                questionTextWeight: css('.question pre.question-text')?.fontWeight,
                tableBg: css('thead')?.backgroundColor,
                tableColor: css('thead')?.color,
                tableBreakInside: css('table')?.breakInside,
                headerMeta: css('.header .meta')?.display,
                headerBorderTop: css('.header')?.borderTopWidth,
                chatPrintDisplay: css('.header .chat-url')?.display,
                printFont: css('.answer p')?.fontFamily,
                ligatures: css('.answer p')?.fontVariantLigatures,
                printColorAdjust: css('body')?.printColorAdjust
              };
            }""")
            if abs(float(printing_metrics["root"].replace("px", "")) - 12.48) > 0.03 or abs(float(printing_metrics["body"].replace("px", "")) - 12.48) > 0.03:
                failures.append(f"printing PDF body/root scale is not 0.78: {printing_metrics}")
            if abs(float(printing_metrics["code"].replace("px", "")) - 11.48) > 0.04:
                failures.append(f"printing PDF code size is not the selected 0.92 coefficient: {printing_metrics}")
            if printing_metrics["sources"] != "none" or printing_metrics["codeBg"] != "rgb(255, 255, 255)" or printing_metrics["codeBorder"] != "1px":
                failures.append(f"printing PDF did not hide sources or flatten code to toner-friendly white: {printing_metrics}")
            if printing_metrics["contents"] != "block" or printing_metrics["sidebar"] != "none" or printing_metrics["tableBg"] != "rgb(255, 255, 255)":
                failures.append(f"printing PDF is missing contents/white table profile: {printing_metrics}")
            if printing_metrics["tableBreakInside"] != "auto":
                failures.append(f"Print-friendly must allow multi-page tables to fragment: {printing_metrics}")
            if printing_metrics["tableHeadingGroupCount"] < 1 or not all(
                shape == "H2+TABLE" for shape in printing_metrics["tableHeadingGroupShapes"]
            ) or printing_metrics["tableHeadingGroupDisplay"] != "block":
                failures.append(f"Print-friendly headings were not grouped only with adjacent tables: {printing_metrics}")
            if printing_metrics["questionTextBorder"] != "0px" or printing_metrics["questionTextPadding"] != "0px":
                failures.append(f"Print-friendly question text has the spurious inner pre outline: {printing_metrics}")
            if "system-ui" not in printing_metrics["questionTextFont"] or printing_metrics["questionTextWeight"] != "600":
                failures.append(f"Print-friendly question is not system-ui weight 600: {printing_metrics}")
            if printing_metrics["headerMeta"] != "none" or printing_metrics["headerBorderTop"] != "0px" or printing_metrics["chatPrintDisplay"] != "none":
                failures.append(f"Print-friendly still shows print metadata, a header rail, or the Chat URL: {printing_metrics}")
            if "system-ui" not in printing_metrics["printFont"] or printing_metrics["ligatures"] != "none" or printing_metrics["printColorAdjust"] != "economy":
                failures.append(f"Print-friendly omitted the copy-safe font or optional-fill policy: {printing_metrics}")
            if not printing_auto_closed:
                failures.append("the Print-friendly native headless afterprint path did not close the script-opened preview tab")
            printing_page.close()

            # PDF is a persisted format checkbox alongside Markdown and HTML.
            page.click("#brave-export-btn")
            page.wait_for_selector("#export-pdf")
            persisted_formats = page.evaluate("""() => ['export-markdown', 'export-html', 'export-pdf']
              .map(id => !!document.getElementById(id)?.checked)""")
            if persisted_formats != [False, False, True]:
                failures.append(f"PDF checkbox did not persist with the Markdown/HTML preferences: {persisted_formats}")
            page.click("#export-cancel-btn")

            print("script            :", SCRIPT)
            print("test mode         : offline dialog + print profiles + Chromium A4 PDF")
            print("dialog            :", "PASS" if not any("dialog" in f for f in failures) else "FAIL")
            print("TOC top reset     :", toc_result)
            print("combined formats  :", "Markdown + HTML downloads and Reading PDF preview" if set(combined_paths) == {".md", ".html"} else f"incomplete: {list(combined_paths)}")
            print("table PDF         :", f"{len(reader.pages)} pages, header pages={ [i + 1 for i in header_pages] }, {len(pdf_bytes)} bytes")
            print("reading profile   :", reading_metrics)
            print("printing profile  :", printing_metrics)
            print("page errors       :", errors if errors else "none")
            print("alerts            :", alerts if alerts else "none")

            if errors:
                failures.extend("browser page error: " + e for e in errors)

            exported.close()
            server.shutdown()
            server.server_close()
            context.close()
            browser.close()

    print("\nRESULT:", "PASS" if not failures else "FAIL")
    for failure in failures:
        print(" -", failure)
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
