"""
pdf_probe.py — can a print-to-PDF export carry navigable links?

The owner wants "sidebar contents as PDF bookmarks". Chrome's Save-as-PDF does
not generate bookmarks from headings (Chromium issue 40038778, still open;
generateDocumentOutline is CDP-experimental only). The fallback I want to
recommend is a printed TOC page whose entries are internal anchor links.

This checks whether internal links survive into the PDF at all, which is what
that recommendation rests on. Not a pass/fail test - it reports facts.

Usage: python3 tools/pdf_probe.py <path-to.user.js>
"""
import os, re, sys, time
from playwright.sync_api import sync_playwright

os.environ["LD_LIBRARY_PATH"] = "/home/user/libs/extract/usr/lib/x86_64-linux-gnu"
LATE = os.environ.get('ABX_LATE') == '1'
SCRIPT = sys.argv[1] if len(sys.argv) > 1 else \
    "/home/user/arena/releases/Ask Brave Chat Exporter-1.5.6.user.js"

raw = open(SCRIPT, encoding="utf-8").read()
body = re.sub(r'^// ==UserScript==.*?// ==/UserScript==\s*', '', raw, flags=re.S)
body = open('/home/user/marked.min.js', encoding='utf-8').read() + '\n' + body

ANSWER_MD = (
    "Intro.\n\n## Alpha section\n\nText one.\n\n## Beta section\n\nText two.\n"
)
QUESTION = "Do internal links survive PDF generation?"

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

def pdf_facts(path):
    data = open(path, 'rb').read()
    out = {}
    out['bytes'] = len(data)
    out['pages'] = data.count(b'/Type /Page') - data.count(b'/Type /Pages')
    # Link annotations
    out['annots_link'] = len(re.findall(rb'/Subtype\s*/Link', data))
    # Internal (GoTo) vs external (URI) destinations
    out['goto_dests'] = len(re.findall(rb'/S\s*/GoTo', data))
    out['uri_actions'] = len(re.findall(rb'/S\s*/URI', data))
    out['has_outline'] = b'/Outlines' in data or b'/Type /Outlines' in data
    out['tagged_struct'] = b'/MarkInfo' in data or b'/StructTreeRoot' in data
    out['named_dests'] = len(re.findall(rb'/Dests', data))
    return out

with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])
    ctx = b.new_context(viewport={"width": 1400, "height": 950},
        user_agent="Mozilla/5.0 (X11; Linux x86_64; rv:156.0) Gecko/20100101 Firefox/156.0")
    pg = ctx.new_page()
    pg.on("dialog", lambda d: d.dismiss())
    if not LATE:
        pg.add_init_script(body)
    pg.goto("https://search.brave.com/ask", wait_until="domcontentloaded", timeout=90000)
    if LATE:
        time.sleep(2); pg.evaluate(body)
    time.sleep(3)
    pg.evaluate(PLANT, {"convId": "pdfprobe00000001", "question": QUESTION, "answerMd": ANSWER_MD})
    with pg.expect_download(timeout=60000) as dl:
        pg.click("#brave-export-btn"); time.sleep(1)
        pg.uncheck("#export-markdown"); pg.check("#export-html")
        pg.click("#export-download-btn")
    path = "/home/user/_pdf_probe.html"
    dl.value.save_as(path)

    pg.goto("file://" + path, wait_until="domcontentloaded")

    # how many internal anchors does the doc have?
    anchors = pg.evaluate("""() => {
      const ids = [...document.querySelectorAll('[id]')].map(e => e.id).filter(Boolean);
      const internal = [...document.querySelectorAll('a[href^="#"]')].map(a => a.getAttribute('href').slice(1));
      return { ids: ids.length, internalLinks: internal.length,
               sample: internal.slice(0, 6) };
    }""")
    print("document anchors:", anchors)

    # 1. plain page.pdf() - what the browser's Save-as-PDF roughly does
    pg.pdf(path="/home/user/_probe_plain.pdf", format="A4")
    print("\nplain page.pdf():")
    for k, v in pdf_facts("/home/user/_probe_plain.pdf").items():
        print(f"   {k:16} {v}")

    # 2. with outline + tagged (CDP flags - NOT available via the print dialog)
    try:
        pg.pdf(path="/home/user/_probe_outline.pdf", format="A4",
               tagged=True, outline=True)
        print("\npage.pdf(tagged=True, outline=True)  [CDP-only, not the print dialog]:")
        for k, v in pdf_facts("/home/user/_probe_outline.pdf").items():
            print(f"   {k:16} {v}")
    except TypeError as e:
        print("\npage.pdf() has no tagged/outline options in this Playwright:", e)
