"""
test_export_integrity.py — end-to-end check of a real HTML export.

Injects the userscript at document-start into the live Ask Brave page, plants a
conversation with deliberately awkward headings, drives the real export dialog,
captures the real downloaded .html, and asserts:

  * every TOC href="#x" resolves to an id="x"      (the ADR 0016 bug)
  * no duplicate ids
  * the Export button exists at document-start     (the ADR 0014 bug)

Usage: python3 tests/test_export_integrity.py <path-to.user.js>
"""
import os, re, sys, time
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
  // Plant the DOM question bubbles the script reads questions from.
  const host = document.createElement('div');
  host.id = 'abx-fixture';
  host.innerHTML = '<div class="message user"><div class="user-bubble">' +
                   '<div class="user-bubble-text">' + question + '</div></div></div>';
  document.body.appendChild(host);
  // Plant the captured API conversation.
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
    ctx = b.new_context(
        accept_downloads=True,
        user_agent="Mozilla/5.0 (X11; Linux x86_64; rv:156.0) Gecko/20100101 Firefox/156.0",
        viewport={"width": 1400, "height": 950})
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
        pg.uncheck("#export-markdown")             # HTML only
        pg.check("#export-html")
        pg.click("#export-download-btn")
    d = dl.value
    path = "/home/user/_export_test.html"
    d.save_as(path)
    html = open(path, encoding="utf-8").read()

    hrefs = re.findall(r'class="toc-(?:q|h2)"[^>]*href="#([^"]+)"|href="#([^"]+)"[^>]*class="toc-(?:q|h2)"', html)
    hrefs = [a or bb for a, bb in hrefs]
    if not hrefs:
        sb = re.search(r'<div class="toc-sidebar">([\s\S]*?)</div>\s*<div class="main-content">', html)
        hrefs = re.findall(r'href="#([^"]+)"', sb.group(1)) if sb else []
    ids = re.findall(r'\sid="([^"]+)"', html)

    from collections import Counter
    dup = {k: v for k, v in Counter(ids).items() if v > 1}
    dead = [h for h in hrefs if h not in ids]

    print(f"script          : {SCRIPT}")
    print(f"injection       : {'late (idle)' if LATE else 'document-start'}")
    print(f"button at start : {btn_at_start}")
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
