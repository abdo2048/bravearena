"""
capture_ui.py — screenshot the export dialog and an inline-code paragraph.

Planning aid for the type-scale and dialog-UX review. Not a pass/fail test.
Saves:
  /home/user/shots/dialog.png          the export dialog, both themes
  /home/user/shots/inline-code.png     body text with inline code, zoomed
  /home/user/shots/code-block.png      a code block + neighbouring body text

Usage: python3 tools/capture_ui.py <path-to.user.js>
"""
import os, re, sys, time
from playwright.sync_api import sync_playwright

os.environ["LD_LIBRARY_PATH"] = "/home/user/libs/extract/usr/lib/x86_64-linux-gnu"
LATE = os.environ.get('ABX_LATE') == '1'
SCRIPT = sys.argv[1] if len(sys.argv) > 1 else \
    "/home/user/arena/releases/Ask Brave Chat Exporter-1.5.6.user.js"
OUT = "/home/user/shots"
os.makedirs(OUT, exist_ok=True)

raw = open(SCRIPT, encoding="utf-8").read()
body = re.sub(r'^// ==UserScript==.*?// ==/UserScript==\s*', '', raw, flags=re.S)
body = open('/home/user/marked.min.js', encoding='utf-8').read() + '\n' + body

ANSWER_MD = (
    "To install it, run `npm install marked` and then add `--text-scale-base` to your\n"
    "CSS. The flag `--enable-thing` matters here too.\n\n"
    "```python\n"
    "def f(x):\n"
    "    return x + 1\n"
    "```\n\n"
    "Paragraph after the code block, normal size, for comparison.\n"
)
QUESTION = "How do I compare inline code size to body text?"

PLANT = """
(args) => {
  const { convId, question, answerMd } = args;
  const host = document.createElement('div');
  host.id = 'abx-fixture';
  host.innerHTML = '<div class="message user"><div class="user-bubble">' +
                   '<div class="user-bubble-text">' + question + '</div></div></div>';
  document.body.appendChild(host);
  const d = window.__braveExporterData;
  d.convs = {};
  d.convs[convId] = {
    turns: [{ index: 0, question: question, answerMd: answerMd,
              citationsById: {}, augmentations: [], ragUrls: [],
              ragQueries: [], followups: [], usage: null, sawText: true }],
    updatedAt: Date.now()
  };
  return Object.keys(d.convs).length;
}
"""

with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])
    ctx = b.new_context(accept_downloads=True, viewport={"width": 1400, "height": 950},
        user_agent="Mozilla/5.0 (X11; Linux x86_64; rv:156.0) Gecko/20100101 Firefox/156.0")
    pg = ctx.new_page()
    pg.on("dialog", lambda d: d.dismiss())
    if not LATE:
        pg.add_init_script(body)
    pg.goto("https://search.brave.com/ask", wait_until="domcontentloaded", timeout=90000)
    if LATE:
        time.sleep(2); pg.evaluate(body)
    time.sleep(3)

    # ---- 1. the export dialog itself -------------------------------
    pg.click("#brave-export-btn")
    time.sleep(1)
    dlg = pg.query_selector("#brave-export-dialog .export-dialog-content")

    def shot(el, name):
        if el is None:
            print(f"SKIP  {name} (element not found)"); return
        try:
            el.screenshot(path=f"{OUT}/{name}.png")
            print(f"saved {OUT}/{name}.png")
        except Exception as e:
            print(f"SKIP  {name} ({type(e).__name__})")

    shot(dlg, "dialog")

    def try_click(sel):
        try:
            pg.click(sel, timeout=2000); return True
        except Exception as e:
            print(f"SKIP  click {sel} ({type(e).__name__})"); return False

    try_click("#font-reset-btn")
    try_click("#font-settings-block summary")
    time.sleep(0.4)
    shot(dlg, "dialog-fonts")
    try_click("#export-cancel-btn")
    time.sleep(0.4)

    pg.evaluate(PLANT, {"convId": "captureui00000001", "question": QUESTION, "answerMd": ANSWER_MD})
    with pg.expect_download(timeout=60000) as dl:
        pg.click("#brave-export-btn"); time.sleep(1)
        pg.uncheck("#export-markdown"); pg.check("#export-html")
        pg.click("#export-download-btn")
    path = "/home/user/_capture_ui.html"
    dl.value.save_as(path)

    # ---- 2. inline code in body copy, and a code block -------------
    pg.goto("file://" + path, wait_until="domcontentloaded")
    p_el = pg.query_selector(".answer p")
    pre = pg.query_selector(".answer pre")
    shot(p_el, "inline-code")
    shot(pre, "code-block")

    # ---- 3. print preview emulation, to see print layout -----------
    try:
        pg.emulate_media(media="print")
        pg.screenshot(path=f"{OUT}/print-full.png", full_page=True)
        print(f"saved {OUT}/print-full.png")
    except Exception as e:
        print(f"SKIP  print-full ({type(e).__name__})")
