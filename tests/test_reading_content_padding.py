#!/usr/bin/env python3
"""Firefox regression for the Reading-PDF printed Contents inset.

Run against the local v1.5.11 candidate:
  python3 tests/test_reading_content_padding.py "dev/Ask Brave Chat Exporter-1.5.11-question-text-pdf-timeout-reading-table.js"

The fixture uses the candidate's actual buildPrintCSS() function. It compares the
Reading CSS against a no-new-gutter control, then checks that Print-friendly and
standalone HTML do not inherit the Reading-only rule. PDF text positions are read
with pypdf after printing A4 at 0.5in margins in headless Firefox. Set
ABX_KEEP_READING_CONTENT_PADDING_DIR to retain the three comparison PDFs.
"""
from __future__ import annotations

import base64
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from pypdf import PdfReader
from selenium import webdriver
from selenium.webdriver.common.print_page_options import PrintOptions


NODE_CSS_BUILDER = r"""
'use strict';
const fs = require('fs');
const vm = require('vm');
const sourcePath = process.env.ABX_CANDIDATE_SOURCE;
const source = fs.readFileSync(sourcePath, 'utf8').replace(/\r\n/g, '\n');
const startMarker = 'function buildPrintCSS(userFs, pdfMode) {';
const endMarker = '\nfunction buildFontOverridesCSS';
const start = source.indexOf(startMarker);
const end = source.indexOf(endMarker, start);
if (start < 0 || end <= start) throw new Error('buildPrintCSS() region not found');
const context = vm.createContext({});
vm.runInContext(source.slice(start, end).trim(), context);
process.stdout.write(JSON.stringify({
  reading: context.buildPrintCSS({base: 16}, 'reading'),
  printing: context.buildPrintCSS({base: 16}, 'printing'),
  standalone: context.buildPrintCSS({base: 16}, null)
}));
"""

GUTTER_RULE = """.printed-contents {
    padding: 1.25rem 1.4rem 0.45rem !important;
  }"""

FIXTURE_CONTENTS = """<nav class="printed-contents" aria-labelledby="printed-contents-title">
  <h1 id="printed-contents-title">Contents</h1>
  <p class="printed-contents-intro">Jump to a question or section.</p>
  <ol class="printed-contents-list">
    <li class="printed-contents-item"><a class="printed-contents-question" href="#Q1">
      <span class="printed-contents-number">Q1</span>
      <span class="printed-contents-summary">prompts ideas for space shirt in negative…</span>
    </a></li>
    <li class="printed-contents-item"><a class="printed-contents-question" href="#Q2">
      <span class="printed-contents-number">Q2</span>
      <span class="printed-contents-summary">more ideas for moon. also adjusting it…</span>
    </a></li>
    <li class="printed-contents-item"><a class="printed-contents-question" href="#Q3">
      <span class="printed-contents-number">Q3</span>
      <span class="printed-contents-summary">more complex ideas</span>
    </a></li>
  </ol>
</nav>"""


def find_firefox() -> str | None:
    configured = os.environ.get("ABX_FIREFOX_BINARY")
    if configured:
        return configured
    found = shutil.which("firefox") or shutil.which("firefox-esr")
    if found:
        return found
    candidates = sorted(glob.glob(os.path.expanduser("~/.cache/ms-playwright/firefox-*/firefox/firefox")))
    return candidates[-1] if candidates else None


def text_position(page, exact_text: str) -> tuple[float, float]:
    matches: list[tuple[float, float]] = []

    def visitor(text, cm, tm, font_dict, font_size):
        if text.strip() == exact_text:
            matches.append((float(tm[4]), float(tm[5])))

    page.extract_text(visitor_text=visitor)
    if len(matches) != 1:
        raise AssertionError(f"expected one PDF text run {exact_text!r}, got {matches}")
    return matches[0]


def make_html(css: str) -> str:
    return (
        '<!doctype html><html><head><meta charset="utf-8"><title>Reading Contents padding</title>'
        '<style>@page { size: A4; } '
        '*,:before,:after{box-sizing:border-box;margin:0;padding:0} '
        ':root{--font-base:system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;'
        '--font-mono:ui-monospace,SFMono-Regular,Consolas,monospace;'
        '--text-scale-base:16px;--text-scale-question:16px;--text-scale-code:12.48px} '
        'html,body{margin:0;width:100%;font:16px/1.38 system-ui,sans-serif;color:#0f172a} '
        '</style>'
        + css
        + '</head><body>' + FIXTURE_CONTENTS + '</body></html>'
    )


def main() -> int:
    if len(sys.argv) != 2:
        print(f"Usage: {Path(sys.argv[0]).name} candidate.js", file=sys.stderr)
        return 2
    candidate = Path(sys.argv[1]).expanduser().resolve()
    if not candidate.is_file():
        print(f"Candidate script not found: {candidate}", file=sys.stderr)
        return 2

    env = os.environ.copy()
    env["ABX_CANDIDATE_SOURCE"] = str(candidate)
    result = subprocess.run(
        ["node", "-e", NODE_CSS_BUILDER],
        check=True,
        capture_output=True,
        text=True,
        env=env,
    )
    css = json.loads(result.stdout)
    reading_css = css["reading"]
    printing_css = css["printing"]
    standalone_css = css["standalone"]

    if reading_css.count(GUTTER_RULE) != 1:
        raise AssertionError("Reading CSS must contain exactly one approved Contents gutter rule")
    if GUTTER_RULE in printing_css or GUTTER_RULE in standalone_css:
        raise AssertionError("Reading Contents padding leaked into Print-friendly or standalone CSS")
    control_css = reading_css.replace(GUTTER_RULE, "", 1)
    fixtures = {
        "reading-control": control_css,
        "reading-candidate": reading_css,
        "print-friendly": printing_css,
    }

    options = webdriver.FirefoxOptions()
    options.add_argument("-headless")
    binary = find_firefox()
    if binary:
        options.binary_location = binary

    with tempfile.TemporaryDirectory(prefix="abx-reading-contents-padding-") as tmp:
        pdf_paths: dict[str, Path] = {}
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
            for name, profile_css in fixtures.items():
                html_path = Path(tmp) / f"{name}.html"
                pdf_path = Path(tmp) / f"{name}.pdf"
                html_path.write_text(make_html(profile_css), encoding="utf-8")
                driver.get(html_path.as_uri())
                time.sleep(0.15)
                pdf_path.write_bytes(base64.b64decode(driver.print_page(print_options)))
                pdf_paths[name] = pdf_path
                keep_dir = os.environ.get("ABX_KEEP_READING_CONTENT_PADDING_DIR")
                if keep_dir:
                    destination = Path(keep_dir).expanduser().resolve()
                    destination.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(pdf_path, destination / f"{name}.pdf")
        finally:
            driver.quit()

        positions: dict[str, dict[str, tuple[float, float]]] = {}
        for name, pdf_path in pdf_paths.items():
            reader = PdfReader(str(pdf_path))
            if len(reader.pages) != 1:
                raise AssertionError(f"{name} should remain one page, got {len(reader.pages)}")
            page = reader.pages[0]
            positions[name] = {
                "Contents": text_position(page, "Contents"),
                "Q1": text_position(page, "Q1"),
            }

        control_x = positions["reading-control"]["Contents"][0]
        reading_x = positions["reading-candidate"]["Contents"][0]
        paper_x = positions["print-friendly"]["Contents"][0]
        expected_inset = 1.4 * 16 * 0.75  # rem → CSS px → PDF pt at the 16px base.
        expected_reading_x = 36 + expected_inset
        if abs(control_x - 36) > 1:
            raise AssertionError(f"no-fix control should start at the 0.5in edge (36pt), got {control_x:.2f}pt")
        if abs(reading_x - expected_reading_x) > 1:
            raise AssertionError(f"Reading title should be inset to {expected_reading_x:.2f}pt, got {reading_x:.2f}pt")
        if abs(paper_x - 36) > 1:
            raise AssertionError(f"Print-friendly Contents should remain at 36pt, got {paper_x:.2f}pt")

        control_y = positions["reading-control"]["Contents"][1]
        reading_y = positions["reading-candidate"]["Contents"][1]
        expected_top_inset = 1.25 * 16 * 0.75
        if abs(abs(reading_y - control_y) - expected_top_inset) > 1:
            raise AssertionError(
                f"Reading title should move down by {expected_top_inset:.2f}pt, "
                f"control/candidate text positions are {control_y:.2f}/{reading_y:.2f}"
            )
        q1_control_x = positions["reading-control"]["Q1"][0]
        q1_reading_x = positions["reading-candidate"]["Q1"][0]
        if abs((q1_reading_x - q1_control_x) - expected_inset) > 1:
            raise AssertionError(
                f"Reading question rows should share the {expected_inset:.2f}pt side inset, "
                f"control/candidate x positions are {q1_control_x:.2f}/{q1_reading_x:.2f}"
            )

        print(f"Firefox binary          : {binary or 'Selenium Manager default'}")
        print("PDF settings             : A4 portrait, 0.5in margins, backgrounds on")
        print(f"Control Contents x/y     : {control_x:.2f}/{control_y:.2f}pt")
        print(f"Reading Contents x/y     : {reading_x:.2f}/{reading_y:.2f}pt")
        print(f"Print-friendly Contents x: {paper_x:.2f}pt (unchanged)")
        print("Reading question-row inset: inherited from the same nav padding")
        print("RESULT: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
