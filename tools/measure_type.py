"""
measure_type.py — read computed type sizes out of a real export.

Not a pass/fail test: it prints a table so a type scale can be designed against
measured numbers instead of guesses. Drives the real export dialog and captures
the real download, same harness as test_export_integrity.py.

Usage: python3 tools/measure_type.py <path-to.user.js> [viewportWidth]
"""
import os, re, sys, time
from playwright.sync_api import sync_playwright

os.environ["LD_LIBRARY_PATH"] = "/home/user/libs/extract/usr/lib/x86_64-linux-gnu"
LATE = os.environ.get('ABX_LATE') == '1'
SCRIPT = sys.argv[1] if len(sys.argv) > 1 else \
    "/home/user/arena/releases/Ask Brave Chat Exporter-1.5.6.user.js"
WIDTH = int(sys.argv[2]) if len(sys.argv) > 2 else 1400

raw = open(SCRIPT, encoding="utf-8").read()
body = re.sub(r'^// ==UserScript==.*?// ==/UserScript==\s*', '', raw, flags=re.S)
body = open('/home/user/marked.min.js', encoding='utf-8').read() + '\n' + body

ANSWER_MD = (
    "Normal body sentence with `inline code` in the middle of it, so both can be\n"
    "compared side by side at the same optical size.\n\n"
    "## Heading two\n\n"
    "### Heading three\n\n"
    "#### Heading four\n\n"
    "```python\n"
    "def f(x):\n"
    "    return x + 1\n"
    "```\n\n"
    "| Col A | Col B |\n|---|---|\n| a1 | b1 |\n\n"
    "> A quoted line\n\n"
    "Final paragraph.\n"
)
QUESTION = "What are the measured type sizes in this export?"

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

MEASURE = """
() => {
  const out = [];
  const add = (label, sel, note) => {
    const el = document.querySelector(sel);
    if (!el) { out.push([label, null, null, null, note || 'NOT FOUND']); return; }
    const cs = getComputedStyle(el);
    out.push([label, cs.fontSize, cs.fontFamily.split(',')[0].replace(/["']/g,''),
              cs.lineHeight, note || '']);
  };
  const root = getComputedStyle(document.documentElement).fontSize;
  add('html (root)', 'html', 'rem basis');
  add('body', '.answer');
  add('h1 (doc title)', '.header h1');
  add('h2', '.answer h2');
  add('h3', '.answer h3');
  add('h4', '.answer h4');
  add('question', '.question pre.question-text');
  add('body paragraph', '.answer p');
  add('INLINE code', '.answer p code');
  add('CODE BLOCK', '.answer pre');
  add('code block inner', '.answer pre code');
  add('table cell', '.answer tbody td');
  add('table header', '.answer thead th');
  add('blockquote', '.answer blockquote');
  add('TOC title', '.toc-sidebar h2');
  add('TOC link', '.toc-sidebar a');
  add('sources list', '.citations-list li');
  return { root, rows: out };
}
"""

with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])
    ctx = b.new_context(accept_downloads=True, viewport={"width": WIDTH, "height": 950},
        user_agent="Mozilla/5.0 (X11; Linux x86_64; rv:156.0) Gecko/20100101 Firefox/156.0")
    pg = ctx.new_page()
    pg.on("dialog", lambda d: d.dismiss())
    if not LATE:
        pg.add_init_script(body)
    pg.goto("https://search.brave.com/ask", wait_until="domcontentloaded", timeout=90000)
    if LATE:
        time.sleep(2); pg.evaluate(body)
    time.sleep(3)
    pg.evaluate(PLANT, {"convId": "measuretype00001", "question": QUESTION, "answerMd": ANSWER_MD})
    with pg.expect_download(timeout=60000) as dl:
        pg.click("#brave-export-btn"); time.sleep(1)
        pg.uncheck("#export-markdown"); pg.check("#export-html")
        pg.click("#export-download-btn")
    path = "/home/user/_measure_type.html"
    dl.value.save_as(path)

    print(f"viewport {WIDTH}px   file {path}")
    for scheme in ("light",):
        pg.emulate_media(color_scheme=scheme)
        pg.goto("file://" + path, wait_until="domcontentloaded")
        d = pg.evaluate(MEASURE)
        print(f"\nhtml root font-size: {d['root']}\n")
        print(f"{'element':22} {'computed':>10}  {'px':>7}  {'family':16} {'line-h':>8}  note")
        print("-" * 92)
        for label, size, fam, lh, note in d['rows']:
            px = ''
            if size:
                m = re.match(r'([\d.]+)px', size)
                if m: px = f"{float(m.group(1)):.1f}"
            print(f"{label:22} {str(size):>10}  {px:>7}  {str(fam)[:16]:16} {str(lh):>8}  {note}")

    # ratio report against body
    print("\nratios vs body paragraph:")
    rows = {r[0]: r[1] for r in d['rows']}
    def px_of(s):
        m = re.match(r'([\d.]+)px', s or '')
        return float(m.group(1)) if m else None
    base = px_of(rows.get('body paragraph'))
    for k in ('INLINE code', 'CODE BLOCK', 'h2', 'h3', 'h4', 'question', 'table cell', 'TOC link', 'sources list'):
        v = px_of(rows.get(k))
        if v and base:
            print(f"  {k:22} {v:6.1f}px  = {v/base:5.3f}x body")
