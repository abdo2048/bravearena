"""Controlled Reading/Print-friendly PDF matrix for Chromium and Firefox.

Input HTML is captured from the real userscript's Blob-backed PDF flow by
`test_pdf_workflow.py`, not a separately hand-authored stylesheet. This test
prints each profile with browser background graphics enabled and disabled,
then checks PDF navigation, selectable text, typography, and pagination.

Usage:
  ABX_PDF_WORKFLOW_DIR=/tmp/abx-review python3 tests/test_pdf_workflow.py <script.user.js>
  python3 tests/test_pdf_audit_matrix.py /tmp/abx-review
"""
import base64
import glob
import json
import os
import re
import shutil
import sys
from pathlib import Path

import pymupdf
from pypdf import PdfReader
from playwright.sync_api import sync_playwright
from selenium import webdriver
from selenium.webdriver.common.print_page_options import PrintOptions

PROFILE_NAMES = ("reading", "printing")
CHAT_MARKERS = ("Chat URL", "search.brave.com/ask")
FORBIDDEN_CONTROLS = set(range(1, 9)) | set(range(11, 13)) | set(range(14, 32))
LIGATURE_CODEPOINTS = set(range(0xFB00, 0xFB07))


def find_firefox():
    configured = os.environ.get("ABX_FIREFOX_BINARY")
    if configured:
        return configured
    found = shutil.which("firefox") or shutil.which("firefox-esr")
    if found:
        return found
    candidates = sorted(glob.glob(os.path.expanduser("~/.cache/ms-playwright/firefox-*/firefox/firefox")))
    return candidates[-1] if candidates else None


def classify_spans(doc):
    body_sizes = []
    code_sizes = []
    table_heading_page = None
    header_pages = []
    table_first_rows = []
    code_label_pages = []
    code_block_pages = []
    for page_index, page in enumerate(doc):
        text = page.get_text("text")
        if "Table pagination fixture" in text:
            table_heading_page = page_index
        if "Example code:" in text:
            code_label_pages.append(page_index)
        if "for row in rows:" in text or "print(row)" in text:
            code_block_pages.append(page_index)
        if "Row ID" in text and "Description" in text:
            header_pages.append(page_index)
            table_first_rows.append(bool(re.search(r"ROW\d{3}", text)))
        for block in page.get_text("dict")["blocks"]:
            for line in block.get("lines", []):
                for span in line.get("spans", []):
                    content = span.get("text", "")
                    if "Lead-in paragraph" in content:
                        body_sizes.append(float(span["size"]))
                    if content.strip() == "print" and "mono" in span.get("font", "").lower():
                        code_sizes.append(float(span["size"]))
    return {
        "body_marker_sizes_pt": sorted({round(x, 2) for x in body_sizes}),
        "code_marker_sizes_pt": sorted({round(x, 2) for x in code_sizes}),
        "table_heading_page": table_heading_page,
        "table_header_pages": header_pages,
        "table_header_has_row": table_first_rows,
        "code_label_pages": code_label_pages,
        "code_block_pages": code_block_pages,
    }


def link_summary(reader):
    internal = []
    external = []
    for page in reader.pages:
        for ref in page.get("/Annots", []) or []:
            annot = ref.get_object()
            if annot.get("/Subtype") != "/Link":
                continue
            if annot.get("/Dest") is not None:
                internal.append(str(annot.get("/Dest")))
            action = annot.get("/A")
            if action and action.get("/URI"):
                external.append(str(action.get("/URI")))
    return internal, external


def count_colored_fills(doc, palette):
    """Inspect PDF vector fills directly; raster antialiasing obscures exact RGB pixels."""
    result = {name: {"drawing_count": 0, "area_pt2": 0.0} for name in palette}
    expected = {name: tuple(channel / 255.0 for channel in rgb) for name, rgb in palette.items()}
    for page in doc:
        for drawing in page.get_drawings():
            fill = drawing.get("fill")
            rect = drawing.get("rect")
            if not fill or not rect:
                continue
            for name, color in expected.items():
                if len(fill) >= 3 and max(abs(float(fill[i]) - color[i]) for i in range(3)) < 0.006:
                    result[name]["drawing_count"] += 1
                    result[name]["area_pt2"] += max(0.0, float(rect.width)) * max(0.0, float(rect.height))
                    break
    for stats in result.values():
        stats["area_pt2"] = round(stats["area_pt2"], 1)
    return result


def edge_rails(doc):
    """Count long vector strokes close to either printable-area edge."""
    result = []
    for i, page in enumerate(doc):
        width = float(page.rect.width)
        hits = []
        for drawing in page.get_drawings():
            rect = drawing.get("rect")
            if not rect:
                continue
            height = abs(float(rect.height))
            x0, x1 = float(rect.x0), float(rect.x1)
            near_left = x1 < 55
            near_right = x0 > width - 55
            if height > 200 and (near_left or near_right) and abs(x1 - x0) < 3:
                hits.append({"x": round((x0 + x1) / 2, 2), "height": round(height, 2)})
        if hits:
            result.append({"page": i + 1, "lines": hits})
    return result


def pdf_checks(path, profile, engine, background):
    reader = PdfReader(str(path))
    doc = pymupdf.open(path)
    pages = [p.get_text("text") for p in doc]
    combined = "\n".join(pages)
    normalized = re.sub(r"\s+", " ", combined)
    first_page_text = re.sub(r"\s+", " ", pages[0] if pages else "")
    forbidden = [(i, hex(ord(ch))) for i, ch in enumerate(combined) if ord(ch) in FORBIDDEN_CONTROLS]
    replacement_count = combined.count("\ufffd")
    ligature_count = sum(combined.count(chr(code)) for code in LIGATURE_CODEPOINTS)
    private_use_count = sum(1 for char in combined if 0xE000 <= ord(char) <= 0xF8FF)
    internal, external = link_summary(reader)
    layout = classify_spans(doc)
    expected_body_pt = 12.0 if profile == "reading" else 9.36
    expected_code_pt = 9.36 if profile == "reading" else 8.6112
    body_sizes = layout["body_marker_sizes_pt"]
    code_sizes = layout["code_marker_sizes_pt"]
    body_size_ok = any(abs(x - expected_body_pt) < 0.4 for x in body_sizes)
    code_size_ok = any(abs(x - expected_code_pt) < 0.4 for x in code_sizes)
    page_size = (float(reader.pages[0].mediabox.width), float(reader.pages[0].mediabox.height))
    palette = {
        "nord5_code": (229, 233, 240),
        "reading_table_header": (224, 231, 255),
        "reading_question": (241, 245, 249),
    }
    accent_fills = count_colored_fills(doc, palette)
    accent_drawing_count = sum(item["drawing_count"] for item in accent_fills.values())
    rails = edge_rails(doc)
    title = "Table pagination fixture"
    target_page = layout["table_heading_page"]
    target_same_page = target_page is not None and (
        "Row ID" in pages[target_page] and "ROW001" in pages[target_page]
    )
    failures = []
    if not pages:
        failures.append("empty PDF")
    if abs(page_size[0] - 596) > 3 or abs(page_size[1] - 842) > 3:
        failures.append(f"not portrait A4: {page_size}")
    if any(marker in combined for marker in CHAT_MARKERS):
        failures.append("Chat URL leaked into printed text")
    if "Exported:" in combined:
        failures.append("print metadata line leaked into PDF")
    if title not in combined:
        failures.append("table pagination fixture heading missing")
    full_question = "How can I keep a multi-page table readable when exporting?"
    if full_question in first_page_text:
        failures.append("contents page contains the full question instead of a compact index label")
    if "How can I keep a multi-page table" not in first_page_text:
        failures.append("compact Q1 contents label missing")
    unique_internal = len(set(internal))
    if unique_internal < 14:
        failures.append(f"expected 14 unique internal contents destinations, found {unique_internal}")
    if any("search.brave.com/ask" in url for url in external):
        failures.append("Chat URL appears as an external PDF annotation")
    if not body_size_ok:
        failures.append(f"expected body font {expected_body_pt:g}pt, marker sizes={body_sizes}")
    if not code_size_ok:
        failures.append(f"expected code font {expected_code_pt:g}pt, marker sizes={code_sizes}")
    if forbidden:
        failures.append(f"control characters in selectable text: {forbidden[:8]}")
    if replacement_count:
        failures.append(f"replacement characters in selectable text: {replacement_count}")
    if ligature_count:
        failures.append(f"Unicode presentation ligatures in selectable text: {ligature_count}")
    if private_use_count:
        failures.append(f"private-use glyph mappings in selectable text: {private_use_count}")
    if "Text-copy probe" not in normalized or "efficient, final, fields, finite" not in normalized:
        failures.append("copy probe text missing or corrupted")
    if "fifffi flff" not in normalized:
        failures.append("ligature-suppression probe did not extract as plain ASCII")
    if profile == "reading":
        if background and any(item["drawing_count"] == 0 for item in accent_fills.values()):
            failures.append(f"Reading fills were expected with backgrounds on: {accent_fills}")
        if not background and accent_drawing_count:
            failures.append(f"Reading fills should be optional with backgrounds off: {accent_fills}")
    elif accent_drawing_count:
        failures.append(f"Print-friendly profile unexpectedly used broad accent fills: {accent_fills}")
    if not target_same_page:
        failures.append(f"heading/table/first row were not kept together: {layout}")
    if len(layout["code_label_pages"]) != 1 or layout["code_label_pages"] != layout["code_block_pages"]:
        failures.append(f"code label and panel were orphaned or split across pages: {layout}")
    if len(layout["table_header_pages"]) < 2 or not all(layout["table_header_has_row"]):
        failures.append(f"repeated table headers were orphaned or missing: {layout}")
    report = {
        "file": str(path),
        "profile": profile,
        "engine": engine,
        "background_graphics": background,
        "page_count": len(reader.pages),
        "page_size_pt": [round(x, 2) for x in page_size],
        "internal_pdf_destinations": internal,
        "unique_internal_pdf_destinations": unique_internal,
        "external_pdf_links": external,
        "font_layout": layout,
        "expected_body_pt": expected_body_pt,
        "expected_code_pt": expected_code_pt,
        "accent_vector_fills": accent_fills,
        "edge_rails": rails,
        "control_characters": forbidden[:16],
        "replacement_characters": replacement_count,
        "unicode_ligatures": ligature_count,
        "private_use_characters": private_use_count,
        "first_page_text": first_page_text[:1200],
        "failures": failures,
    }
    doc.close()
    return report


def print_chromium(browser, html_path, output, background):
    context = browser.new_context(viewport={"width": 1280, "height": 900}, color_scheme="light")
    context.route("https://**", lambda route: route.abort())
    page = context.new_page()
    page.goto(html_path.resolve().as_uri(), wait_until="load")
    page.emulate_media(media="print")
    page.evaluate("() => document.fonts && document.fonts.ready")
    pdf = page.pdf(
        path=str(output),
        format="A4",
        print_background=background,
        prefer_css_page_size=True,
        display_header_footer=False,
    )
    page.close()
    context.close()
    return pdf


def configure_firefox_driver():
    options = webdriver.FirefoxOptions()
    options.add_argument("-headless")
    binary = find_firefox()
    if binary:
        options.binary_location = binary
    return webdriver.Firefox(options=options), binary


def print_firefox(driver, html_path, output, background):
    driver.get(html_path.resolve().as_uri())
    driver.set_script_timeout(4)
    try:
        driver.execute_async_script(
            "done => { if (!document.fonts) return done(); "
            "Promise.race([document.fonts.ready, new Promise(r => setTimeout(r, 2000))]).then(done); }"
        )
    except Exception:
        pass
    options = PrintOptions()
    options.set_page_size(options.A4)
    options.orientation = "portrait"
    options.margin_top = options.margin_bottom = options.margin_left = options.margin_right = 1.27
    options.background = bool(background)
    options.shrink_to_fit = False
    data = base64.b64decode(driver.print_page(options))
    Path(output).write_bytes(data)


def supplied_font_workaround_check():
    evidence = Path(__file__).resolve().parents[1] / "evidence/user-submitted-review/font-tests"
    old_pdf = evidence / "variable-inter-copy.pdf"
    fixed_pdf = evidence / "system-font-liga-off.pdf"
    if not old_pdf.exists() or not fixed_pdf.exists():
        return {"status": "skipped", "reason": "font fixture PDFs not present"}, []
    old_text = "\n".join(p.get_text("text") for p in pymupdf.open(old_pdf))
    fixed_text = "\n".join(p.get_text("text") for p in pymupdf.open(fixed_pdf))
    old_controls = [hex(ord(c)) for c in old_text if ord(c) in FORBIDDEN_CONTROLS]
    old_private = [hex(ord(c)) for c in old_text if 0xE000 <= ord(c) <= 0xF8FF]
    fixed_controls = [hex(ord(c)) for c in fixed_text if ord(c) in FORBIDDEN_CONTROLS]
    fixed_private = [hex(ord(c)) for c in fixed_text if 0xE000 <= ord(c) <= 0xF8FF]
    fixed_ligatures = [hex(ord(c)) for c in fixed_text if ord(c) in LIGATURE_CODEPOINTS]
    result = {
        "baseline_variable_font_controls": old_controls,
        "baseline_variable_font_private_use": old_private,
        "fixed_system_font_controls": fixed_controls,
        "fixed_system_font_private_use": fixed_private,
        "fixed_unicode_ligatures": fixed_ligatures,
    }
    failures = []
    if not old_controls:
        failures.append("supplied variable-font PDF no longer reproduces its known copy-corruption markers")
    if fixed_controls or fixed_private or fixed_ligatures:
        failures.append("supplied system-font/ligatures-off PDF still has copy-corruption markers")
    if "Cloudflare's" not in fixed_text or "efficient, final, fields, and finite" not in fixed_text:
        failures.append("supplied fixed PDF does not extract the repaired text examples")
    return result, failures


def main():
    if len(sys.argv) < 2:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    workdir = Path(sys.argv[1]).expanduser().resolve()
    output_dir = workdir / "pdf-audit-matrix"
    output_dir.mkdir(parents=True, exist_ok=True)
    profiles = {name: workdir / f"{name}-profile.html" for name in PROFILE_NAMES}
    missing = [str(p) for p in profiles.values() if not p.is_file()]
    if missing:
        print("Missing captured profile HTML files. Run test_pdf_workflow.py first:", *missing, sep="\n - ", file=sys.stderr)
        return 2

    reports = []
    failures = []
    supplied_font_report, supplied_font_failures = supplied_font_workaround_check()
    failures.extend(supplied_font_failures)
    with sync_playwright() as p:
        chromium = p.chromium.launch(args=["--no-sandbox"])
        chromium_version = chromium.version
        for profile, html_path in profiles.items():
            for background in (True, False):
                output = output_dir / f"{profile}-chromium-bg-{'on' if background else 'off'}.pdf"
                print_chromium(chromium, html_path, output, background)
                report = pdf_checks(output, profile, f"Chromium {chromium_version}", background)
                reports.append(report)
                failures.extend(f"{output.name}: {x}" for x in report["failures"])
                print(f"Chromium {chromium_version} {profile} bg={'on' if background else 'off'}: "
                      f"{report['page_count']} pages, size={report['page_size_pt']}, "
                      f"body={report['font_layout']['body_marker_sizes_pt']}, "
                      f"code={report['font_layout']['code_marker_sizes_pt']}pt@{report['font_layout']['code_block_pages']}, "
                      f"fills={report['accent_vector_fills']}, "
                      f"internal={len(report['internal_pdf_destinations'])}/"
                      f"{report['unique_internal_pdf_destinations']} unique, "
                      f"rails={len(report['edge_rails'])}")
        chromium.close()

    driver, firefox_binary = configure_firefox_driver()
    try:
        firefox_version = driver.capabilities.get("browserVersion", "unknown")
        for profile, html_path in profiles.items():
            for background in (True, False):
                output = output_dir / f"{profile}-firefox-bg-{'on' if background else 'off'}.pdf"
                print_firefox(driver, html_path, output, background)
                report = pdf_checks(output, profile, f"Firefox {firefox_version}", background)
                reports.append(report)
                failures.extend(f"{output.name}: {x}" for x in report["failures"])
                print(f"Firefox {firefox_version} {profile} bg={'on' if background else 'off'}: "
                      f"{report['page_count']} pages, size={report['page_size_pt']}, "
                      f"body={report['font_layout']['body_marker_sizes_pt']}, "
                      f"code={report['font_layout']['code_marker_sizes_pt']}pt@{report['font_layout']['code_block_pages']}, "
                      f"fills={report['accent_vector_fills']}, "
                      f"internal={len(report['internal_pdf_destinations'])}/"
                      f"{report['unique_internal_pdf_destinations']} unique, "
                      f"rails={len(report['edge_rails'])}")
    finally:
        driver.quit()

    # Compare like-for-like runs, not user PDFs with unknown print settings.
    browser_parity = []
    for profile in PROFILE_NAMES:
        for background in (True, False):
            pair = [r for r in reports if r["profile"] == profile and r["background_graphics"] == background]
            chrome_report = next(r for r in pair if r["engine"].startswith("Chromium"))
            firefox_report = next(r for r in pair if r["engine"].startswith("Firefox"))
            parity = {
                "profile": profile,
                "background_graphics": background,
                "page_count_equal": chrome_report["page_count"] == firefox_report["page_count"],
                "body_sizes_equal": chrome_report["font_layout"]["body_marker_sizes_pt"] == firefox_report["font_layout"]["body_marker_sizes_pt"],
                "code_sizes_equal": chrome_report["font_layout"]["code_marker_sizes_pt"] == firefox_report["font_layout"]["code_marker_sizes_pt"],
                "heading_page_equal": chrome_report["font_layout"]["table_heading_page"] == firefox_report["font_layout"]["table_heading_page"],
                "table_header_pages_equal": chrome_report["font_layout"]["table_header_pages"] == firefox_report["font_layout"]["table_header_pages"],
                "code_block_page_equal": chrome_report["font_layout"]["code_block_pages"] == firefox_report["font_layout"]["code_block_pages"],
                "chromium_unique_destinations": chrome_report["unique_internal_pdf_destinations"],
                "firefox_unique_destinations": firefox_report["unique_internal_pdf_destinations"],
                "page_size_pt": {"chromium": chrome_report["page_size_pt"], "firefox": firefox_report["page_size_pt"]},
            }
            parity["passed"] = all(parity[key] for key in (
                "page_count_equal", "body_sizes_equal", "code_sizes_equal",
                "heading_page_equal", "table_header_pages_equal", "code_block_page_equal"))
            if not parity["passed"]:
                failures.append(f"controlled Chromium/Firefox pagination or type mismatch: {parity}")
            browser_parity.append(parity)
            print(f"controlled parity {profile} bg={'on' if background else 'off'}: "
                  f"{'PASS' if parity['passed'] else 'FAIL'}; "
                  f"pages {chrome_report['page_count']}/{firefox_report['page_count']}; "
                  f"body/code {chrome_report['font_layout']['body_marker_sizes_pt']}/"
                  f"{chrome_report['font_layout']['code_marker_sizes_pt']}pt; "
                  f"unique destinations {parity['chromium_unique_destinations']}/"
                  f"{parity['firefox_unique_destinations']}")

    # Visual review captures: profile page with question box/code/table colors and
    # the target heading + multi-page table. The full matrix PDFs remain available.
    for key, filename in (
        ("reading-chromium-bg-on", "reading-chromium-bg-on-page2.png"),
        ("reading-firefox-bg-on", "reading-firefox-bg-on-page2.png"),
        ("reading-chromium-bg-off", "reading-chromium-bg-off-page2.png"),
        ("reading-firefox-bg-off", "reading-firefox-bg-off-page2.png"),
        ("printing-chromium-bg-on", "printing-chromium-bg-on-page2.png"),
        ("printing-firefox-bg-on", "printing-firefox-bg-on-page2.png"),
        ("printing-chromium-bg-off", "printing-chromium-bg-off-page2.png"),
        ("printing-firefox-bg-off", "printing-firefox-bg-off-page2.png"),
    ):
        source = output_dir / (key + ".pdf")
        if source.exists():
            doc = pymupdf.open(source)
            if len(doc) > 1:
                doc[1].get_pixmap(matrix=pymupdf.Matrix(1.25, 1.25), alpha=False).save(str(output_dir / filename))
            target_pages = [i for i, pg in enumerate(doc)
                            if "Table pagination fixture" in pg.get_text("text")
                            and "Row ID" in pg.get_text("text")]
            if not target_pages:
                target_pages = [i for i, pg in enumerate(doc) if "Row ID" in pg.get_text("text")]
            if target_pages:
                doc[target_pages[0]].get_pixmap(matrix=pymupdf.Matrix(1.25, 1.25), alpha=False).save(
                    str(output_dir / filename.replace("page2", "table")))
            doc.close()

    summary = {
        "chromium_version": chromium_version,
        "firefox_version": firefox_version,
        "firefox_binary": firefox_binary,
        "font_workaround_supplied_fixture": supplied_font_report,
        "controlled_browser_parity": browser_parity,
        "matrix": reports,
        "failures": failures,
    }
    report_path = output_dir / "summary.json"
    report_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Supplied font workaround fixture:", supplied_font_report)
    print("Full report:", report_path)
    print("RESULT:", "FAIL" if failures else "PASS")
    for failure in failures:
        print(" -", failure)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
