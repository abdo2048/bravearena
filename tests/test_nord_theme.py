"""Offline end-to-end checks for the v1.5.9 draft's code theme, UI contrast, and print profile.

The userscript and its pinned test-time dependencies are loaded into a blank
Chromium document, a small conversation is planted, and the real export dialog
produces a standalone HTML download. The downloaded HTML is then checked in
light, dark, mobile, and print media, including component-level contrast for
citation links, active TOC links, question labels, and accent roles.

Usage:
  python3 tests/test_nord_theme.py "releases/Ask Brave Chat Exporter-1.5.9.user.js"
"""
import http.server
import os
import re
import shutil
import sys
import tempfile
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

SCRIPT = sys.argv[1]
MARKED_PATH = os.environ.get("ABX_MARKED", "/home/user/marked.min.js")
HLJS_PATH = os.environ.get("ABX_HIGHLIGHT", "/home/user/highlight.min.js")
VISUAL_DIR = os.environ.get("ABX_VISUAL_DIR")
KEEP_PDF = os.environ.get("ABX_KEEP_PDF")

raw = Path(SCRIPT).read_text(encoding="utf-8")
body = re.sub(r"^// ==UserScript==.*?// ==/UserScript==\s*", "", raw, flags=re.S)
marked = Path(MARKED_PATH).read_text(encoding="utf-8")
highlight = Path(HLJS_PATH).read_text(encoding="utf-8")

QUESTION = "How does the Nord code palette behave in an export?"
ANSWER = r'''Intro with `inline-code` and a table.

| Mode | Surface |
| --- | --- |
| Light | Nord5 |
| Dark | Nord0 |

### Subheading Three

#### Subheading Four

## YAML sample

```yaml
title: "Nord palette"
enabled: true
```

## JavaScript sample

```javascript
// A comment that must stay readable.
const answer = "hello";
function greet(name) { return `hi ${name}`; }
```

## JSON sample

```json
{"enabled": true, "count": 3}
```

## Diff sample

```diff
+added line
-deleted line
```

## Unknown language sample

```not-a-real-language
<mystery & plain text>
```

## Long mobile line

```text
ThisIsAnIntentionallyLongCodeLineWithoutSpaces_0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz
```
'''


def contrast_ratio(foreground, background):
    def luminance(color):
        if isinstance(color, str):
            parts = [int(x) / 255 for x in re.findall(r"\d+", color)[:3]]
        else:
            parts = [v / 255 for v in color]
        channels = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in parts]
        return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]
    a, b = sorted((luminance(foreground), luminance(background)), reverse=True)
    return (a + 0.05) / (b + 0.05)


def hover_roles(page):
    roles = {}
    menu = page.locator(".table-menu-btn").first
    if menu.count():
        try:
            page.locator(".table-outer").first.hover()
            menu.hover()
            page.wait_for_timeout(200)
            roles["tableMenu"] = menu.evaluate("e => ({color:getComputedStyle(e).color, background:getComputedStyle(e).backgroundColor})")
        except Exception as exc:
            roles["tableMenuError"] = str(exc)
    copy = page.locator(".code-wrapper .copy-btn").first
    if copy.count():
        try:
            page.locator(".code-wrapper").first.hover()
            copy.hover()
            page.wait_for_timeout(200)
            roles["copyButton"] = copy.evaluate("e => ({color:getComputedStyle(e).color, background:getComputedStyle(e).backgroundColor})")
        except Exception as exc:
            roles["copyButtonError"] = str(exc)
    page.evaluate("window.scrollTo({top:0,behavior:'instant'})")
    return roles


def fetch_download(page, tag, directory):
    page.evaluate(
        """(args) => {
          const host = document.createElement('div');
          host.id = 'abx-fixture';
          const round = document.createElement('div');
          round.className = 'tap-round';
          const user = document.createElement('div');
          user.className = 'message user';
          const bubble = document.createElement('div');
          bubble.className = 'user-bubble';
          const question = document.createElement('div');
          question.className = 'user-bubble-text';
          question.textContent = args.question;
          bubble.appendChild(question);
          user.appendChild(bubble);
          const assistant = document.createElement('div');
          assistant.className = 'message assistant';
          const answer = document.createElement('div');
          answer.className = 'answer-content';
          answer.textContent = args.answer;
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
            if (capture) { capture.text = args.answer; capture.at = Date.now(); }
          });
          footer.appendChild(copy);
          assistant.appendChild(footer);
          round.appendChild(user);
          round.appendChild(assistant);
          host.appendChild(round);
          document.body.appendChild(host);
          const data = window.__braveExporterData;
          data.convs = {};
          data.convs['nordthemefixture0001'] = {
            turns: [{ index: 0, question: args.question, answerMd: args.answer,
              citationsById: {source1: {title: 'Example source', url: 'https://example.com/source', favicon: ''}}, augmentations: [], ragUrls: [], ragQueries: [],
              followups: [], usage: null, sawText: true }],
            updatedAt: Date.now()
          };
        }""",
        {"question": QUESTION, "answer": ANSWER},
    )
    with page.expect_download(timeout=30000) as download:
        page.click("#brave-export-btn")
        page.wait_for_selector("#export-download-btn")
        page.uncheck("#export-markdown")
        page.check("#export-html")
        page.click("#export-download-btn")
    path = os.path.join(directory, f"nord-{tag}.html")
    download.value.save_as(path)
    return Path(path).read_text(encoding="utf-8")


def main():
    errors, alerts = [], []
    failures = []
    with tempfile.TemporaryDirectory(prefix="abx-nord-") as tmp:
        with sync_playwright() as p:
            browser = p.chromium.launch(args=["--no-sandbox"])
            context = browser.new_context(
                accept_downloads=True,
                viewport={"width": 1400, "height": 1000},
                color_scheme="light",
            )
            source_page = context.new_page()
            source_page.on("pageerror", lambda e: errors.append(str(e)))
            source_page.on("dialog", lambda dlg: (alerts.append(dlg.message), dlg.dismiss()))
            source_page.set_content("<!doctype html><html><head></head><body></body></html>")
            source_page.add_script_tag(content=marked)
            source_page.add_script_tag(content=highlight)
            source_page.add_script_tag(content=body)
            source_page.wait_for_selector("#brave-export-btn", timeout=10000)

            export_html = fetch_download(source_page, "light", tmp)
            if "<script src=" in export_html.lower():
                failures.append("export contains an external JavaScript dependency")
            if "<span class=\"hljs-string\">" not in export_html and "hljs-string" not in export_html:
                failures.append("recognized code was not tokenized into Highlight.js spans")

            class Handler(http.server.BaseHTTPRequestHandler):
                payload = export_html.encode("utf-8")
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
            url = f"http://127.0.0.1:{server.server_address[1]}/export.html"
            page = context.new_page()
            page.route("https://**", lambda route: route.abort())  # fonts are optional in tests
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(url, wait_until="load")
            page.wait_for_timeout(250)  # Let initial scrollspy/theme transitions settle.

            def measure():
                return page.evaluate("""() => {
                  const one = (s) => document.querySelector(s);
                  const css = (s) => { const e = one(s); return e ? getComputedStyle(e) : null; };
                  const root = getComputedStyle(document.documentElement);
                  const yaml = one('pre code.language-yaml');
                  const js = one('pre code.language-javascript');
                  const unknown = one('pre code.language-not-a-real-language');
                  return {
                    rootTheme: document.documentElement.getAttribute('data-theme'),
                    inlineBg: css('.answer > p code')?.backgroundColor || css('.answer code')?.backgroundColor,
                    inlineColor: css('.answer > p code')?.color || css('.answer code')?.color,
                    blockBg: css('.answer pre:not(.question-text)')?.backgroundColor,
                    blockColor: css('.answer pre:not(.question-text) code')?.color,
                    stringColor: js && js.querySelector('.hljs-string') ? getComputedStyle(js.querySelector('.hljs-string')).color : null,
                    keywordColor: js && js.querySelector('.hljs-keyword') ? getComputedStyle(js.querySelector('.hljs-keyword')).color : null,
                    yamlString: yaml && !!yaml.querySelector('.hljs-string'),
                    jsString: js && !!js.querySelector('.hljs-string'),
                    jsonToken: !!one('pre code.language-json .hljs-attr'),
                    diffAdd: !!one('pre code.language-diff .hljs-addition'),
                    diffDelete: !!one('pre code.language-diff .hljs-deletion'),
                    unknownHasSpans: unknown ? !!unknown.querySelector('span') : null,
                    unknownText: unknown ? unknown.textContent : null,
                    tableBg: css('thead')?.backgroundColor,
                    tableColor: css('thead')?.color,
                    calloutBg: css('.print-tip')?.backgroundColor,
                    bodyFont: css('body')?.fontSize,
                    h1Font: css('.header h1')?.fontSize,
                    h2Font: css('.answer h2')?.fontSize,
                    h3Font: css('.answer h3')?.fontSize,
                    h4Font: css('.answer h4')?.fontSize,
                    questionFont: css('.question pre.question-text')?.fontSize,
                    questionWeight: css('.question pre.question-text')?.fontWeight,
                    questionLabelColor: css('.question strong')?.color,
                    questionSurface: css('.question blockquote')?.backgroundColor,
                    citationColor: css('.citations-list a')?.color,
                    citationSurface: css('.citations-block')?.backgroundColor,
                    tocActiveColor: css('.toc-sidebar a.active')?.color,
                    tocActiveSurface: css('.toc-sidebar a.active')?.backgroundColor,
                    questionLabelSurface: css('.question blockquote')?.backgroundColor,
                    tableMenuColor: css('.table-menu-btn')?.color,
                    tableMenuSurface: css('.table-menu-btn')?.backgroundColor,
                    copyButtonColor: css('.copy-btn')?.color,
                    copyButtonSurface: css('.copy-btn')?.backgroundColor,
                    mobileTocColor: css('.mobile-menu-btn')?.color,
                    mobileTocSurface: css('.mobile-menu-btn')?.backgroundColor,
                    headerSurface: css('.header')?.backgroundColor,
                    primaryAccent: root.getPropertyValue('--primary').trim(),
                    textAccent: root.getPropertyValue('--text-accent').trim(),
                    textOnPrimary: root.getPropertyValue('--text-on-primary').trim(),
                    headingAccent: root.getPropertyValue('--accent').trim(),
                    pageSurface: root.getPropertyValue('--bg-surface').trim(),
                    pageBackground: root.getPropertyValue('--bg-body').trim(),
                    inlineCodeFont: css('.answer > p code')?.fontSize || css('.answer code')?.fontSize,
                    blockCodeFont: css('.answer pre:not(.question-text)')?.fontSize,
                    tokenVars: ['comment','keyword','attribute','function','type','string','number','name','operator','constant','addition','deletion']
                      .map(k => root.getPropertyValue('--code-' + k).trim()),
                    codeSurface: root.getPropertyValue('--bg-code-block').trim(),
                    scrollWidth: document.documentElement.scrollWidth,
                    clientWidth: document.documentElement.clientWidth,
                    sidebarOpen: one('.toc-sidebar')?.classList.contains('open'),
                    mobileOverlayActive: one('.overlay')?.classList.contains('active'),
                    printTipDisplay: css('.print-tip')?.display,
                    printedContentsDisplay: css('.printed-contents')?.display,
                    tableBreakInside: css('table')?.breakInside,
                    tableWrapperBreakInside: css('.table-wrapper')?.breakInside,
                    pageMargin: (() => {
                      const sheet = one('#print-rules')?.sheet;
                      if (!sheet) return null;
                      const rule = Array.from(sheet.cssRules).find(r => r.type === CSSRule.PAGE_RULE);
                      return rule ? rule.style.margin : null;
                    })(),
                    themeButtonDisplay: css('.theme-toggle')?.display,
                    themeButtonLabel: one('.theme-toggle')?.getAttribute('aria-label'),
                    tocToggleDisplay: css('.toc-toggle')?.display,
                    tocFloatDisplay: css('.toc-toggle--floating')?.display,
                    themeModeStorage: (() => { try { return localStorage.getItem('abx_export_theme_v1'); } catch (e) { return 'blocked'; } })()
                  };
                }""")

            light = measure()
            if VISUAL_DIR:
                os.makedirs(VISUAL_DIR, exist_ok=True)
                page.screenshot(path=os.path.join(VISUAL_DIR, "light-desktop.png"), full_page=True)
            light_hover = hover_roles(page)
            if light["inlineBg"] != "rgb(229, 233, 240)" or light["blockBg"] != "rgb(229, 233, 240)":
                failures.append(f"light code surface is not Nord5: inline={light['inlineBg']}, block={light['blockBg']}")
            if light["inlineColor"] != "rgb(46, 52, 64)":
                failures.append(f"light inline base foreground is not Nord0: {light['inlineColor']}")
            if light["bodyFont"] != "16px" or light["h1Font"] != "24px" or light["h2Font"] != "22px" or light["h3Font"] != "20px" or light["h4Font"] != "18px":
                failures.append("approved default type ladder failed: " + str({k: light[k] for k in ("bodyFont","h1Font","h2Font","h3Font","h4Font")}))
            if light["questionFont"] != "16px" or light["questionWeight"] != "600" or light["inlineCodeFont"] != "12.48px" or light["blockCodeFont"] != "12.48px":
                failures.append("question/code defaults failed: " + str({k: light[k] for k in ("questionFont","questionWeight","inlineCodeFont","blockCodeFont")}))
            if not all((light["yamlString"], light["jsString"], light["jsonToken"], light["diffAdd"], light["diffDelete"])):
                failures.append("one or more YAML/JS/JSON/diff grammars did not produce expected token spans")
            if light["unknownHasSpans"] or light["unknownText"] != "<mystery & plain text>":
                failures.append("unknown-language code did not remain plain, escaped text")
            if contrast_ratio(light["stringColor"], light["blockBg"]) < 4.5:
                failures.append("light string token is below 4.5:1")

            # Contrast-check every configured token variable against the actual ground.
            light_bg = light["codeSurface"]
            def hex_rgb(value):
                value = value.lstrip("#")
                return tuple(int(value[i:i+2], 16) for i in (0, 2, 4))
            for value in light["tokenVars"]:
                if contrast_ratio(hex_rgb(value), hex_rgb(light_bg)) < 4.5:
                    failures.append(f"light syntax token {value} is below 4.5:1 on {light_bg}")

            # Light-theme UI text roles stay accessible on their actual surfaces.
            for label, fg, bg in [
                ("light citation link", light["citationColor"], light["citationSurface"]),
                ("light active TOC link", light["tocActiveColor"], light["tocActiveSurface"]),
                ("light question label", light["questionLabelColor"], light["questionSurface"]),
            ]:
                if not fg or not bg or contrast_ratio(fg, bg) < 4.5:
                    failures.append(f"{label} is below 4.5:1 (fg={fg}, bg={bg})")
            if contrast_ratio(hex_rgb(light["headingAccent"]), light["headerSurface"]) < 4.5 or contrast_ratio(hex_rgb(light["primaryAccent"]), light["headerSurface"]) < 4.5:
                failures.append("light h1 gradient stop is below 4.5:1 on its white header")
            if light["textAccent"].lower() != "#4f46e5" or light["primaryAccent"].lower() != "#4f46e5" or light["textOnPrimary"].lower() != "#ffffff":
                failures.append("light text-role values differ from the selected Indigo palette roles")
            if light["pageSurface"].lower() != "#ffffff" or light["pageBackground"].lower() != "#f8fafc":
                failures.append("light page surfaces changed from the approved Slate/Indigo palette")
            if contrast_ratio(hex_rgb(light["textOnPrimary"]), hex_rgb(light["primaryAccent"])) < 4.5:
                failures.append("light on-primary text is below 4.5:1 on the primary fill")
            for label in ("tableMenu", "copyButton"):
                role = light_hover.get(label)
                if not role or contrast_ratio(role["color"], role["background"]) < 4.5:
                    failures.append(f"light {label} hover text is missing or below 4.5:1: {role}")

            # Default light table header remains unchanged and accessible.
            if contrast_ratio(light["tableColor"], light["tableBg"]) < 4.5:
                failures.append("light table-header contrast is below 4.5:1")

            # Initial Light follows the test OS preference; the control exposes only Light/Dark.
            if light["rootTheme"] != "light" or "auto" in (light["themeButtonLabel"] or "").lower():
                failures.append("theme control did not initialize as a two-state Light/Dark toggle")
            # Toggle Light -> Dark; manual Dark overrides the light OS preference.
            page.locator(".theme-toggle").click()
            page.wait_for_timeout(250)  # Let the sidebar's theme transition settle before measuring.
            dark = measure()
            if VISUAL_DIR:
                page.screenshot(path=os.path.join(VISUAL_DIR, "dark-desktop.png"), full_page=True)
            dark_hover = hover_roles(page)
            if dark["rootTheme"] != "dark" or dark["inlineBg"] != "rgb(46, 52, 64)" or dark["blockBg"] != "rgb(46, 52, 64)":
                failures.append("manual dark mode did not use Nord0 for inline + block code")
            if dark["inlineColor"] != "rgb(216, 222, 233)":
                failures.append(f"dark inline base foreground is not Nord4: {dark['inlineColor']}")
            if contrast_ratio(dark["stringColor"], dark["blockBg"]) < 4.5:
                failures.append("dark string token is below 4.5:1")
            dark_bg = dark["codeSurface"]
            for value in dark["tokenVars"]:
                if contrast_ratio(hex_rgb(value), hex_rgb(dark_bg)) < 4.5:
                    failures.append(f"dark syntax token {value} is below 4.5:1 on {dark_bg}")
            for label, fg, bg in [
                ("dark citation link", dark["citationColor"], dark["citationSurface"]),
                ("dark active TOC link", dark["tocActiveColor"], dark["tocActiveSurface"]),
                ("dark question label", dark["questionLabelColor"], dark["questionSurface"]),
            ]:
                if not fg or not bg or contrast_ratio(fg, bg) < 4.5:
                    failures.append(f"{label} is below 4.5:1 (fg={fg}, bg={bg})")
            if contrast_ratio(hex_rgb(dark["headingAccent"]), dark["headerSurface"]) < 4.5 or contrast_ratio(hex_rgb(dark["primaryAccent"]), dark["headerSurface"]) < 4.5:
                failures.append("dark h1 gradient stop is below 4.5:1 on its slate header")
            if dark["textAccent"].lower() != "#a5b4fc" or dark["textOnPrimary"].lower() != "#0f172a" or dark["primaryAccent"].lower() != "#818cf8":
                failures.append("dark text-role tokens are not the selected high-contrast values")
            if dark["pageSurface"].lower() != "#1e293b" or dark["pageBackground"].lower() != "#0f172a":
                failures.append("dark page surfaces changed from the approved Slate/Indigo palette")
            if contrast_ratio(hex_rgb(dark["textOnPrimary"]), hex_rgb(dark["primaryAccent"])) < 4.5:
                failures.append("dark primary fill does not support its on-fill foreground")
            for label, fg, bg in [
                ("dark table-menu hover", (dark_hover.get("tableMenu") or {}).get("color"), (dark_hover.get("tableMenu") or {}).get("background")),
                ("dark copy-button hover", (dark_hover.get("copyButton") or {}).get("color"), (dark_hover.get("copyButton") or {}).get("background")),
            ]:
                if not fg or not bg or contrast_ratio(fg, bg) < 4.5:
                    failures.append(f"{label} is missing or below 4.5:1 (fg={fg}, bg={bg})")
            if contrast_ratio(dark["tableColor"], dark["tableBg"]) < 4.5:
                failures.append("dark table-header contrast is below 4.5:1")
            if dark["tableColor"] != "rgb(15, 23, 42)":
                failures.append("dark table-header foreground is not the approved dark ink")
            if dark["calloutBg"] == light["calloutBg"]:
                failures.append("print-tip fill did not switch to the dark theme token")
            if dark["themeModeStorage"] != "dark":
                failures.append("dark theme selection was not stored")

            # Persistence across reload; Light remains explicit even when the OS changes to Dark.
            page.reload(wait_until="load")
            persisted_dark = measure()
            if persisted_dark["rootTheme"] != "dark" or persisted_dark["blockBg"] != "rgb(46, 52, 64)":
                failures.append("dark theme choice did not survive reload")
            page.locator(".theme-toggle").click()  # Dark -> Light
            page.emulate_media(color_scheme="dark")
            page.wait_for_timeout(250)
            explicit_light = measure()
            if explicit_light["rootTheme"] != "light" or explicit_light["blockBg"] != "rgb(229, 233, 240)" or explicit_light["themeModeStorage"] != "light":
                failures.append("Light/Dark toggle did not persist Light independently of the OS")

            # Print must ignore a dark reader mode, use the light palette, and preserve code size.
            page.locator(".theme-toggle").click()  # Light -> Dark
            page.emulate_media(media="print", color_scheme="dark")
            printed = measure()
            if printed["blockBg"] != "rgb(229, 233, 240)" or printed["inlineBg"] != "rgb(229, 233, 240)":
                failures.append("print media leaked the dark code surface")
            if printed["stringColor"] != "rgb(81, 105, 60)":
                failures.append(f"print media did not restore light syntax colors: {printed['stringColor']}")
            try:
                body_px = float(printed["bodyFont"].replace("px", ""))
                code_px = float(printed["blockCodeFont"].replace("px", ""))
                if abs(body_px - 12.48) > 0.03:
                    failures.append(f"print body is {body_px}px, expected about 12.48px")
                if abs(code_px - 11.48) > 0.04:
                    failures.append(f"print code is {code_px}px, expected 11.48px at the selected coefficient")
            except Exception as exc:
                failures.append(f"could not measure print type sizes: {exc}")
            if any(printed[k] not in (None, "none") for k in ("themeButtonDisplay", "tocToggleDisplay", "tocFloatDisplay")):
                failures.append("theme or TOC toggle control remains visible in print")
            if printed["printTipDisplay"] not in (None, "none"):
                failures.append("print-tip callout remains visible in print")
            if printed["printedContentsDisplay"] != "block":
                failures.append("print-only contents page is not visible in print media")
            if printed["pageMargin"] != "0.5in":
                failures.append(f"print page margin is {printed['pageMargin']!r}, expected 0.5in")
            if printed["tableBreakInside"] != "auto" or printed["tableWrapperBreakInside"] != "auto":
                failures.append(f"oversized printed table and wrapper must remain fragmentable: table={printed['tableBreakInside']!r}, wrapper={printed['tableWrapperBreakInside']!r}")

            pdf_path = os.path.join(tmp, "nord-print-check.pdf")
            pdf_bytes = page.pdf(path=pdf_path, print_background=True, prefer_css_page_size=True)
            if KEEP_PDF:
                os.makedirs(os.path.dirname(os.path.abspath(KEEP_PDF)), exist_ok=True)
                shutil.copyfile(pdf_path, KEEP_PDF)
            if not pdf_bytes.startswith(b"%PDF") or len(pdf_bytes) < 1000:
                failures.append("Chromium did not produce a non-empty PDF")

            # Return to screen mode and check wrapping in both themes at phone width.
            page.emulate_media(media="screen", color_scheme="dark")
            page.set_viewport_size({"width": 375, "height": 812})
            mobile_dark = measure()
            if mobile_dark["sidebarOpen"] or mobile_dark["mobileOverlayActive"]:
                failures.append(f"dark mobile contents drawer opened without user input: {mobile_dark}")
            if VISUAL_DIR:
                page.screenshot(path=os.path.join(VISUAL_DIR, "dark-mobile.png"), full_page=True)
            if mobile_dark["scrollWidth"] > mobile_dark["clientWidth"]:
                failures.append(f"dark mobile page overflows horizontally: {mobile_dark['scrollWidth']} > {mobile_dark['clientWidth']}")
            if mobile_dark["mobileTocColor"] != "rgb(15, 23, 42)" or contrast_ratio(mobile_dark["mobileTocColor"], mobile_dark["mobileTocSurface"]) < 4.5:
                failures.append(f"dark mobile TOC button foreground lacks contrast on its Indigo fill: {mobile_dark['mobileTocColor']} on {mobile_dark['mobileTocSurface']}")

            page.locator(".theme-toggle").click()  # Dark -> Light
            page.emulate_media(media="screen", color_scheme="light")
            page.wait_for_timeout(250)
            mobile = measure()
            if mobile["sidebarOpen"] or mobile["mobileOverlayActive"]:
                failures.append(f"light mobile contents drawer opened without user input: {mobile}")
            if VISUAL_DIR:
                page.screenshot(path=os.path.join(VISUAL_DIR, "light-mobile.png"), full_page=True)
            if mobile["rootTheme"] != "light":
                failures.append("mobile Light/Dark toggle did not enter explicit light mode")
            if mobile["scrollWidth"] > mobile["clientWidth"]:
                failures.append(f"light mobile page overflows horizontally: {mobile['scrollWidth']} > {mobile['clientWidth']}")
            if mobile["mobileTocColor"] != "rgb(255, 255, 255)" or contrast_ratio(mobile["mobileTocColor"], mobile["mobileTocSurface"]) < 4.5:
                failures.append(f"light mobile TOC button foreground lacks contrast on its Indigo fill: {mobile['mobileTocColor']} on {mobile['mobileTocSurface']}")

            print(f"script       : {SCRIPT}")
            print("test mode    : offline export fixture, Chromium")
            print(f"page errors  : {errors if errors else 'none'}")
            print(f"alerts       : {alerts if alerts else 'none'}")
            print(f"light        : code={light['blockBg']} / {light['inlineBg']}, type={light['bodyFont']}/{light['h1Font']}/{light['h2Font']}/{light['h3Font']}/{light['h4Font']}, code-size={light['inlineCodeFont']}/{light['blockCodeFont']}")
            print(f"grammars     : yaml={light['yamlString']}, js={light['jsString']}, json-key={light['jsonToken']}, diff+={light['diffAdd']}, diff-={light['diffDelete']}, unknown-spans={light['unknownHasSpans']}")
            print(f"dark         : code={dark['blockBg']} / {dark['inlineBg']}, table={dark['tableColor']} on {dark['tableBg']}, callout={dark['calloutBg']}")
            print("light UI     :", {k: light[k] for k in ("citationColor","citationSurface","tocActiveColor","tocActiveSurface","questionLabelColor","questionSurface","tableMenuColor","tableMenuSurface","copyButtonColor","copyButtonSurface","mobileTocColor","mobileTocSurface","primaryAccent","textAccent","textOnPrimary","headingAccent","headerSurface","pageSurface","pageBackground")})
            print("dark UI      :", {k: dark[k] for k in ("citationColor","citationSurface","tocActiveColor","tocActiveSurface","questionLabelColor","questionSurface","tableMenuColor","tableMenuSurface","copyButtonColor","copyButtonSurface","mobileTocColor","mobileTocSurface","primaryAccent","textAccent","textOnPrimary","headingAccent","headerSurface","pageSurface","pageBackground")})
            print("hover roles  :", {"light": light_hover, "dark": dark_hover})
            print(f"print        : body={printed['bodyFont']}, code={printed['blockCodeFont']}, surface={printed['blockBg']}, PDF={len(pdf_bytes)} bytes")
            print(f"mobile       : scrollWidth={mobile['scrollWidth']}, clientWidth={mobile['clientWidth']}")

            if errors:
                failures.extend("browser page error: " + e for e in errors)
            if alerts:
                failures.extend("unexpected browser alert: " + a for a in alerts)

            page.close()
            server.shutdown()
            server.server_close()
            browser.close()

    print("\nRESULT:", "PASS" if not failures else "FAIL")
    for failure in failures:
        print(" -", failure)
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
