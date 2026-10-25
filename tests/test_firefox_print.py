"""Firefox A4/background-graphics print regression for an exported HTML file.

Generate the fixture with test_pdf_workflow.py and an artifact directory, then run:
  ABX_PDF_WORKFLOW_DIR=/tmp/abx-review python3 tests/test_pdf_workflow.py <script.user.js>
  python3 tests/test_firefox_print.py /tmp/abx-review/pagination-fixture.html

Uses Selenium WebDriver's Firefox print command with A4, 0.5in margins,
portrait, and backgrounds enabled. The Chat URL must remain in the HTML but be
hidden in the PDF; contents destinations and selectable text are also checked.
"""
import base64
import glob
import os
import re
import shutil
import sys
import tempfile
import time
from pathlib import Path

import pymupdf
from pypdf import PdfReader
from selenium import webdriver
from selenium.webdriver.common.print_page_options import PrintOptions


def find_firefox():
    configured = os.environ.get("ABX_FIREFOX_BINARY")
    if configured:
        return configured
    found = shutil.which("firefox") or shutil.which("firefox-esr")
    if found:
        return found
    candidates = sorted(glob.glob(os.path.expanduser("~/.cache/ms-playwright/firefox-*/firefox/firefox")))
    return candidates[-1] if candidates else None


def main():
    if len(sys.argv) != 2:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    html_path = Path(sys.argv[1]).expanduser().resolve()
    if not html_path.is_file():
        print(f"HTML export not found: {html_path}", file=sys.stderr)
        return 2

    options = webdriver.FirefoxOptions()
    options.add_argument("-headless")
    binary = find_firefox()
    if binary:
        options.binary_location = binary

    driver = webdriver.Firefox(options=options)
    try:
        driver.get(html_path.as_uri())
        expected_title = driver.title
        html_chat_href = driver.execute_script(
            "return document.querySelector('.chat-url a')?.getAttribute('href') || ''"
        )
        if not html_chat_href.startswith("https://search.brave.com/ask?") or "#symmetric-test-key" not in html_chat_href:
            raise AssertionError(f"HTML export lost the full Chat URL query/fragment: {html_chat_href!r}")
        expected_internal_links = driver.execute_script(
            "return Array.from(document.querySelectorAll('.printed-contents a'))"
            ".filter(a => (a.getAttribute('href') || '').startsWith('#')).length"
        )
        driver.set_script_timeout(4)
        try:
            driver.execute_async_script(
                "done => { if (!document.fonts) return done(); "
                "Promise.race([document.fonts.ready, new Promise(r => setTimeout(r, 2500))]).then(done); }"
            )
        except Exception:
            # External font CDNs are optional; do not block the print regression.
            pass
        time.sleep(0.25)

        print_options = PrintOptions()
        print_options.set_page_size(print_options.A4)
        print_options.orientation = "portrait"
        # WebDriver print margins use centimetres; 1.27 cm is 0.5in.
        print_options.margin_top = 1.27
        print_options.margin_bottom = 1.27
        print_options.margin_left = 1.27
        print_options.margin_right = 1.27
        print_options.background = True
        print_options.shrink_to_fit = False

        pdf_bytes = base64.b64decode(driver.print_page(print_options))
    finally:
        driver.quit()

    with tempfile.TemporaryDirectory(prefix="abx-firefox-print-") as tmp:
        pdf_path = Path(tmp) / "a4-export.pdf"
        pdf_path.write_bytes(pdf_bytes)
        reader = PdfReader(str(pdf_path))
        if not reader.pages:
            raise AssertionError("Firefox produced an empty PDF")
        page_texts = [page.extract_text() or "" for page in reader.pages]
        pdf_text = re.sub(r"\s+", " ", " ".join(page_texts))
        if expected_title and expected_title not in pdf_text:
            raise AssertionError("Firefox PDF title is not extractable as selectable text")
        if any("Exported:" in text for text in page_texts):
            raise AssertionError("print PDF still includes the export date/API-capture metadata line")
        if any("Chat URL" in text or "search.brave.com/ask" in text for text in page_texts):
            raise AssertionError("print PDF still exposes the Chat URL or its query/fragment")
        internal_pdf_links = [
            annotation.get_object().get("/Dest")
            for page in reader.pages
            for annotation in (page.get("/Annots", []) or [])
            if annotation.get_object().get("/Subtype") == "/Link"
            and annotation.get_object().get("/Dest") is not None
        ]
        if expected_internal_links and len(internal_pdf_links) < expected_internal_links:
            raise AssertionError(
                f"Firefox preserved {len(internal_pdf_links)} internal PDF links, "
                f"but printed contents has {expected_internal_links} destinations"
            )
        external_chat_links = []
        for page in reader.pages:
            for ref in page.get("/Annots", []) or []:
                annotation = ref.get_object()
                action = annotation.get("/A")
                if action and action.get("/URI") and "search.brave.com/ask" in str(action.get("/URI")):
                    external_chat_links.append(str(action.get("/URI")))
        if external_chat_links:
            raise AssertionError(f"Firefox PDF contains links to the source chat: {external_chat_links}")
        with pymupdf.open(stream=pdf_bytes, filetype="pdf") as copy_doc:
            copy_text = "\n".join(page.get_text("text") for page in copy_doc)
        controls = [hex(ord(char)) for char in copy_text if 0 < ord(char) < 0x20 and char not in "\n\r\t\f"]
        ligatures = [hex(ord(char)) for char in copy_text if 0xFB00 <= ord(char) <= 0xFB06]
        private_use = [hex(ord(char)) for char in copy_text if 0xE000 <= ord(char) <= 0xF8FF]
        if (controls or ligatures or private_use or "Text-copy probe" not in copy_text or
                "efficient, final, fields, finite" not in copy_text or "fifffi flff" not in copy_text):
            raise AssertionError(f"Firefox selectable text-copy probe is corrupted: controls={controls}, ligatures={ligatures}, private_use={private_use}")
        target_pages = [text for text in page_texts if "Table pagination fixture" in text and "Row ID" in text]
        if not target_pages or "ROW001" not in target_pages[0]:
            raise AssertionError("Firefox stranded the table heading or repeated header before the first data row")
        with pymupdf.open(stream=pdf_bytes, filetype="pdf") as visual_doc:
            edge_rails = []
            for page_number, visual_page in enumerate(visual_doc, start=1):
                width_pt = float(visual_page.rect.width)
                for drawing in visual_page.get_drawings():
                    rect = drawing.get("rect")
                    if not rect:
                        continue
                    if (abs(float(rect.height)) > 200 and abs(float(rect.width)) < 3 and
                            (float(rect.x1) < 55 or float(rect.x0) > width_pt - 55)):
                        edge_rails.append((page_number, round(float(rect.x0), 2), round(float(rect.x1), 2)))
        if edge_rails:
            raise AssertionError(f"Firefox print still draws page-edge/table rails: {edge_rails}")
        first = reader.pages[0]
        width = float(first.mediabox.width)
        height = float(first.mediabox.height)
        if abs(width - 596) > 3 or abs(height - 842) > 3:
            raise AssertionError(f"expected portrait A4 pages, got {width:.1f} × {height:.1f}pt")

        header_pages = []
        orphan_pages = []
        for index, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            if "Row ID" in text and "Description" in text:
                header_pages.append(index)
                if not re.search(r"ROW\d{3}", text):
                    orphan_pages.append(index)

        if len(header_pages) < 2:
            raise AssertionError(f"expected repeated table headers on multiple pages, got {header_pages}")
        if orphan_pages:
            raise AssertionError(f"table header was printed without a following row on pages {orphan_pages}")

        keep = os.environ.get("ABX_KEEP_FIREFOX_PDF")
        if keep:
            Path(keep).parent.mkdir(parents=True, exist_ok=True)
            Path(keep).write_bytes(pdf_bytes)

        print("test mode        : Firefox A4, portrait, 0.5in margins, backgrounds on")
        print(f"Firefox binary  : {binary or 'Selenium Manager default'}")
        print(f"page size       : {width:.1f} × {height:.1f}pt")
        print(f"PDF             : {len(reader.pages)} pages, {len(pdf_bytes)} bytes")
        print(f"header pages    : {header_pages}")
        print(f"internal links  : {len(internal_pdf_links)} annotations for {expected_internal_links} printed-contents entries")
        print(f"Chat URL in HTML: preserved ({html_chat_href})")
        print("Chat URL in PDF : hidden")
        print(f"orphan pages    : {orphan_pages or 'none'}")
        print(f"page-edge rails : {edge_rails or 'none'}")
        if keep:
            print(f"saved PDF       : {keep}")
        print("\nRESULT: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
