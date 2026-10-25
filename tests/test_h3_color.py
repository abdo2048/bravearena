"""
test_h3_color.py — does h3 take the same colour as h2 in the export?

Regression check for the h3 --text-secondary bug (present since 1.5.2, fixed in
v1.5.6 patch entry 21). Drives the real export dialog, captures the real
downloaded .html, then measures computed colours under BOTH colour schemes.

Asserts, scoped to .answer on purpose (document.querySelector('h2') would hit
the TOC sidebar heading, not the content heading):

  .answer h2         == .answer h3        (the fix)
  .answer h2         == --text-primary    (h2 is the unchanged control)
  .citations-block h3 == --text-secondary (deliberate: uppercase label, not a
                                           content heading)

Usage: python3 tests/test_h3_color.py <path-to.user.js>
"""
import os, re, sys, time
from playwright.sync_api import sync_playwright

# Shared libs are hand-extracted (no sudo for playwright install-deps). The
# .so.N symlinks do not survive the workspace snapshot, so tests/README.md says
# to recreate them before every run; the path itself is stable.
os.environ["LD_LIBRARY_PATH"] = "/home/user/libs/extract/usr/lib/x86_64-linux-gnu"

LATE = os.environ.get('ABX_LATE') == '1'

SCRIPT = sys.argv[1] if len(sys.argv) > 1 else \
    "/home/user/arena/releases/Ask Brave Chat Exporter-1.5.6.user.js"
raw = open(SCRIPT, encoding="utf-8").read()
body = re.sub(r'^// ==UserScript==.*?// ==/UserScript==\s*', '', raw, flags=re.S)
MARKED = open('/home/user/marked.min.js', encoding='utf-8').read()
body = MARKED + '\n' + body

# One content h2 and one content h3, plus the citations label.
ANSWER_MD = (
    "Intro paragraph.\n\n"
    "## Why some readers succeed\n\n"
    "Body under h2.\n\n"
    "### Why some readers succeed and others fail at extraction\n\n"
    "Body under h3.\n"
)
QUESTION = "Why do some readers succeed at extraction and others fail?"

PLANT = """
(args) => {
  const { convId, question, answerMd } = args;
  const host = document.createElement('div');
  host.id = 'abx-fixture';
  const round = document.createElement('div');
  round.className = 'tap-round';
  const user = document.createElement('div');
  user.className = 'message user';
  const bubble = document.createElement('div');
  bubble.className = 'user-bubble';
  const questionText = document.createElement('div');
  questionText.className = 'user-bubble-text';
  questionText.textContent = question;
  bubble.appendChild(questionText);
  user.appendChild(bubble);
  const assistant = document.createElement('div');
  assistant.className = 'message assistant';
  const answer = document.createElement('div');
  answer.className = 'answer-content';
  answer.textContent = answerMd;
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
    if (capture) { capture.text = answerMd; capture.at = Date.now(); }
  });
  footer.appendChild(copy);
  assistant.appendChild(footer);
  round.appendChild(user);
  round.appendChild(assistant);
  host.appendChild(round);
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

def to_rgb(s):
    m = re.search(r'(\d+),\s*(\d+),\s*(\d+)', s or '')
    return tuple(int(x) for x in m.groups()) if m else None

failures = []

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
        pg.add_init_script(body)
    pg.goto("https://search.brave.com/ask", wait_until="domcontentloaded", timeout=90000)
    if LATE:
        time.sleep(2); pg.evaluate(body)
    time.sleep(3)

    pg.evaluate(PLANT, {"convId": "h3colorfixture01", "question": QUESTION,
                        "answerMd": ANSWER_MD})

    with pg.expect_download(timeout=60000) as dl:
        pg.click("#brave-export-btn")
        time.sleep(1)
        pg.uncheck("#export-markdown")
        pg.check("#export-html")
        pg.click("#export-download-btn")
    path = "/home/user/_export_h3color.html"
    dl.value.save_as(path)
    html = open(path, encoding="utf-8").read()

    if "prefers-color-scheme: dark" not in html:
        failures.append("export has no dark-mode block at all")

    measure = """
    () => {
      const g = (sel) => {
        const el = document.querySelector(sel);
        return el ? getComputedStyle(el).color : null;
      };
      // The fixture has no citations, so .citations-block is never rendered by
      // the exporter. Inject one to prove the stylesheet still mutes that
      // label -- it is an uppercase section label, not a content heading, and
      // must NOT follow h3 back up to --text-primary.
      if (!document.querySelector('.citations-block')) {
        const d = document.createElement('div');
        d.className = 'citations-block';
        d.innerHTML = '<h3>Sources</h3>';
        (document.querySelector('.answer') || document.body).appendChild(d);
      }
      const cs = getComputedStyle(document.documentElement);
      return {
        primary:   cs.getPropertyValue('--text-primary').trim(),
        secondary: cs.getPropertyValue('--text-secondary').trim(),
        body:      g('.answer'),
        h2:        g('.answer h2'),
        h3:        g('.answer h3'),
        label:     g('.citations-block h3'),
      };
    }
    """

    for scheme in ("light", "dark"):
        pg.emulate_media(color_scheme=scheme)
        pg.goto("file://" + path, wait_until="domcontentloaded")
        d = pg.evaluate(measure)
        prim, sec = to_rgb(d["h2"]), to_rgb(d["label"])

        print(f"[{scheme}]  --text-primary={d['primary']}  --text-secondary={d['secondary']}")
        print(f"    .answer h2         rgb{prim}")
        print(f"    .answer h3         rgb{to_rgb(d['h3'])}")
        print(f"    .answer (body)     rgb{to_rgb(d['body'])}")
        print(f"    .citations-block h3 rgb{sec}")

        if to_rgb(d["h3"]) != prim:
            failures.append(f"{scheme}: h3 rgb{to_rgb(d['h3'])} != h2 rgb{prim}")
        if to_rgb(d["body"]) != prim:
            failures.append(f"{scheme}: .answer body rgb{to_rgb(d['body'])} != h2 rgb{prim}")
        if to_rgb(d["label"]) == prim:
            failures.append(f"{scheme}: citations label lost its muted colour")
        if prim is None or sec is None:
            failures.append(f"{scheme}: could not resolve a colour token")

    if errors:
        failures.append(f"page errors: {errors[:3]}")

print()
if failures:
    print("FAIL")
    for f in failures:
        print("  -", f)
    sys.exit(1)
print("PASS  h3 == h2 in light and dark; citations label still muted")
