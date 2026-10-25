#!/usr/bin/env python3
"""Firefox pagination regression for short Reading tables and long repeated-header tables.

Run after creating the local v1.5.11 candidate:
  python3 tests/test_reading_table_pagination.py "dev/Ask Brave Chat Exporter-1.5.11-question-text-pdf-timeout-reading-table.js"

Requires Selenium, pypdf, Firefox, and geckodriver (Selenium Manager may fetch
geckodriver). ABX_FIREFOX_BINARY can point to a non-system Firefox binary.
The fixture HTML is built from the candidate's actual wrapHeadingTablePairs()
and buildPrintCSS() functions. It prints both the candidate and a control with only
the new class/rule removed, using A4, 0.5in margins, and backgrounds.
"""
import base64
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from pypdf import PdfReader
from selenium import webdriver
from selenium.webdriver.common.print_page_options import PrintOptions


NODE_FIXTURE_BUILDER = r"""
'use strict';
const fs = require('fs');
const vm = require('vm');
const sourcePath = process.env.ABX_CANDIDATE_SOURCE;
const source = fs.readFileSync(sourcePath, 'utf8').replace(/\r\n/g, '\n');
function region(startMarker, endMarker) {
  const start = source.indexOf(startMarker);
  const end = source.indexOf(endMarker, start);
  if (start < 0 || end <= start) throw new Error('function region not found: ' + startMarker);
  return source.slice(start, end).trim();
}
const wrapFn = region('function wrapHeadingTablePairs(html) {', '\nfunction wrapCodeBlockPairs');
const cssFn = region('function buildPrintCSS(userFs, pdfMode) {', '\nfunction buildFontOverridesCSS');
const context = vm.createContext({});
vm.runInContext(wrapFn + '\n' + cssFn, context);
const shortRows = Array.from({length: 7}, (_, i) => {
  const n = String(i + 1).padStart(3, '0');
  return '<tr><td>SHORT' + n + '</td><td>Short-table description for row ' + n + '.</td></tr>';
}).join('');
const longRows = Array.from({length: 45}, (_, i) => {
  const n = String(i + 1).padStart(3, '0');
  return '<tr><td>LONG' + n + '</td><td>Long-table description for row ' + n + ', with enough text to exercise wrapping and pagination.</td></tr>';
}).join('');
const oversizedRows = Array.from({length: 7}, (_, i) => {
  const n = String(i + 1).padStart(3, '0');
  return '<tr><td>OVER' + n + '</td><td>Oversized-table description for row ' + n + '.</td></tr>';
}).join('');
const raw = '<div class="spacer">Pagination probe space</div>' +
  '<h2>Small table pagination probe</h2><table><thead><tr><th>Short ID</th><th>Purpose</th></tr></thead><tbody>' + shortRows + '</tbody></table>' +
  '<h2>Long table pagination probe</h2><table><thead><tr><th>Row ID</th><th>Description</th></tr></thead><tbody>' + longRows + '</tbody></table>' +
  '<h2>Oversized short-table probe</h2><table class="oversized"><thead><tr><th>Oversize ID</th><th>Text</th></tr></thead><tbody>' + oversizedRows + '</tbody></table>';
const wrapped = context.wrapHeadingTablePairs(raw);
const readingCss = context.buildPrintCSS({base: 16}, 'reading');
const printingCss = context.buildPrintCSS({base: 16}, 'printing');
const standaloneCss = context.buildPrintCSS({base: 16}, null);
const classifierProbe = count => '<h2>Classifier probe</h2><table><tbody>' + '<tr><td>x</td></tr>'.repeat(count) + '</tbody></table>';
if (!wrapped.includes('table-heading-group--short-table')) throw new Error('seven-row table was not classified as short');
if (!wrapped.includes('<div class="table-heading-group"><h2>Long table pagination probe</h2>')) throw new Error('long table was incorrectly grouped as short');
if (!context.wrapHeadingTablePairs(classifierProbe(8)).includes('table-heading-group--short-table')) throw new Error('eight-row table missed the short-table threshold');
if (context.wrapHeadingTablePairs(classifierProbe(9)).includes('table-heading-group--short-table')) throw new Error('nine-row table incorrectly received the short-table rule');
if (!readingCss.includes('.table-heading-group--short-table')) throw new Error('Reading PDF CSS lacks the short-table keep-together rule');
if (printingCss.includes('.table-heading-group--short-table') || standaloneCss.includes('.table-heading-group--short-table')) throw new Error('short-table keep-together rule leaked outside the Reading profile');
const html = '<!doctype html><html><head><meta charset="utf-8"><title>Reading table pagination regression</title>' +
  '<style>@page{size:A4;margin:.5in}html,body{margin:0;font:16px/1.38 system-ui,sans-serif;color:#0f172a}' +
  '.spacer{height:8.5in}h2{font-size:1.375rem;margin:0 0 .4em}table{width:100%;table-layout:fixed;border-collapse:collapse;margin:0 0 .75rem}' +
  '.oversized td{height:1.5in}th,td{border:1px solid #555;padding:.3em .45em;vertical-align:top}</style>' + readingCss +
  '</head><body>' + wrapped + '</body></html>';
process.stdout.write(html);
"""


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
        print(f"Usage: {Path(sys.argv[0]).name} candidate.js", file=sys.stderr)
        return 2
    candidate = Path(sys.argv[1]).expanduser().resolve()
    if not candidate.is_file():
        print(f"Candidate script not found: {candidate}", file=sys.stderr)
        return 2

    env = os.environ.copy()
    env["ABX_CANDIDATE_SOURCE"] = str(candidate)
    built = subprocess.run(
        ["node", "-e", NODE_FIXTURE_BUILDER],
        check=True,
        capture_output=True,
        text=True,
        env=env,
    )

    options = webdriver.FirefoxOptions()
    options.add_argument("-headless")
    binary = find_firefox()
    if binary:
        options.binary_location = binary

    with tempfile.TemporaryDirectory(prefix="abx-reading-table-print-") as tmp:
        keep_rule = (
            "  /* Reading-only: keep a compact heading+table together when it can fit;\n"
            "     oversized groups and long tables remain fragmentable. */\n"
            "  .table-heading-group--short-table {\n"
            "    break-inside: avoid-page !important;\n"
            "    page-break-inside: avoid !important;\n"
            "  }"
        )
        if built.stdout.count(keep_rule) != 1 or built.stdout.count(" table-heading-group--short-table") != 2:
            raise AssertionError("could not derive the no-fix control from the candidate fixture")
        baseline_html = built.stdout.replace(keep_rule, "", 1).replace(" table-heading-group--short-table", "")
        fixtures = {
            "baseline": baseline_html,
            "candidate": built.stdout,
        }
        rendered = {}
        driver = webdriver.Firefox(options=options)
        try:
            print_options = PrintOptions()
            print_options.set_page_size(print_options.A4)
            print_options.orientation = "portrait"
            print_options.margin_top = 1.27
            print_options.margin_bottom = 1.27
            print_options.margin_left = 1.27
            print_options.margin_right = 1.27
            print_options.background = True
            print_options.shrink_to_fit = False
            for name, html in fixtures.items():
                html_path = Path(tmp) / f"{name}-reading-table-fixture.html"
                pdf_path = Path(tmp) / f"{name}-reading-table-fixture.pdf"
                html_path.write_text(html, encoding="utf-8")
                driver.get(html_path.as_uri())
                time.sleep(0.2)
                pdf_path.write_bytes(base64.b64decode(driver.print_page(print_options)))
                pages = PdfReader(str(pdf_path)).pages
                rendered[name] = (pages, [page.extract_text() or "" for page in pages])
        finally:
            driver.quit()

        baseline_texts = rendered["baseline"][1]
        baseline_header_pages = [i for i, text in enumerate(baseline_texts, 1) if "Short ID" in text and "Purpose" in text]
        baseline_data_pages = [i for i, text in enumerate(baseline_texts, 1) if re.search(r"SHORT\d{3}", text)]
        if len(baseline_data_pages) < 2 or len(baseline_header_pages) < 2:
            raise AssertionError(
                f"control fixture did not split the short table as expected; header pages={baseline_header_pages}, data pages={baseline_data_pages}"
            )

        pages, page_texts = rendered["candidate"]
        short_header_pages = [i for i, text in enumerate(page_texts, 1) if "Short ID" in text and "Purpose" in text]
        short_data_pages = [i for i, text in enumerate(page_texts, 1) if re.search(r"SHORT\d{3}", text)]
        if len(short_header_pages) != 1 or short_data_pages != short_header_pages:
            raise AssertionError(
                f"short table should stay intact on exactly one page; header pages={short_header_pages}, data pages={short_data_pages}"
            )
        short_text = page_texts[short_header_pages[0] - 1]
        if "Small table pagination probe" not in short_text or any(f"SHORT{i:03d}" not in short_text for i in range(1, 8)):
            raise AssertionError("short table heading or one or more of its seven rows were separated/lost")

        long_header_pages = [i for i, text in enumerate(page_texts, 1) if "Row ID" in text and "Description" in text]
        long_orphan_pages = [i for i in long_header_pages if not re.search(r"LONG\d{3}", page_texts[i - 1])]
        all_long_rows = re.findall(r"LONG\d{3}", "\n".join(page_texts))
        expected_long_rows = [f"LONG{i:03d}" for i in range(1, 46)]
        if len(long_header_pages) < 2 or long_orphan_pages:
            raise AssertionError(
                f"long-table headers must repeat with data on every continued page; header pages={long_header_pages}, orphans={long_orphan_pages}"
            )
        if sorted(set(all_long_rows)) != expected_long_rows or len(all_long_rows) != 45:
            raise AssertionError("long table lost or duplicated one or more of its 45 data rows")

        oversized_header_pages = [i for i, text in enumerate(page_texts, 1) if "Oversize ID" in text and "Text" in text]
        oversized_orphan_pages = [i for i in oversized_header_pages if not re.search(r"OVER\d{3}", page_texts[i - 1])]
        all_oversized_rows = re.findall(r"OVER\d{3}", "\n".join(page_texts))
        expected_oversized_rows = [f"OVER{i:03d}" for i in range(1, 8)]
        if len(oversized_header_pages) < 2 or oversized_orphan_pages:
            raise AssertionError(
                f"an oversized seven-row group must still fragment with repeated headers and data; headers={oversized_header_pages}, orphans={oversized_orphan_pages}"
            )
        if sorted(set(all_oversized_rows)) != expected_oversized_rows or len(all_oversized_rows) != 7:
            raise AssertionError("oversized short-table group lost or duplicated one or more data rows")

        first = pages[0].mediabox
        width, height = float(first.width), float(first.height)
        if abs(width - 596) > 3 or abs(height - 842) > 3:
            raise AssertionError(f"expected portrait A4 pages, got {width:.1f} × {height:.1f}pt")
        print(f"Firefox binary     : {binary or 'Selenium Manager default'}")
        print(f"PDF pages          : {len(pages)} (A4 portrait, 0.5in margins, backgrounds on)")
        print(f"control short table: split over pages {baseline_data_pages}")
        print(f"short-table page   : {short_header_pages[0]} (heading + header + 7 rows together)")
        print(f"long-table headers : {long_header_pages} (all repeated with data)")
        print("long rows          : all 45 present exactly once")
        print(f"oversized 7-row headers: {oversized_header_pages} (still fragmented; data on each page)")
        print("RESULT: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
