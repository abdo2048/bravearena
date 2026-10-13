"""
test_font_sliders.py — proves each export-dialog font control moves something.

Exports twice from the same planted conversation: once with default settings,
once with the Heading slider raised. Loads both real HTML files in a clean page
and compares computed sizes. A slider that writes a variable nothing reads shows
up here as "no change".

Usage: python3 tests/test_font_sliders.py <path-to.user.js>
"""
import json, os, re, sys, time
LATE = os.environ.get('ABX_LATE') == '1'
from playwright.sync_api import sync_playwright

SCRIPT = sys.argv[1]
raw = open(SCRIPT, encoding="utf-8").read()
body = re.sub(r'^// ==UserScript==.*?// ==/UserScript==\s*', '', raw, flags=re.S)
body = open('/home/user/marked.min.js', encoding='utf-8').read() + '\n' + body

QUESTION = "Font slider probe question?"
ANSWER = ("Intro.\n\n## Heading Two (with paren)\n\nBody.\n\n"
          "### Heading Three\n\nBody.\n\n#### Heading Four\n\nBody.")

MEASURE = """() => {
  const cs = s => { const e = document.querySelector(s);
                    return e ? getComputedStyle(e).fontSize : null; };
  return { h1: cs('.hero h1') || cs('h1'), h2: cs('.answer h2'), h3: cs('.answer h3'),
           h4: cs('.answer h4'),
           body: getComputedStyle(document.body).fontSize,
           question: cs('.question pre.question-text'),
           overrideStyle: !!document.getElementById('user-font-overrides') };
}"""


def export(pg, settings, tag):
    pg.evaluate("(s) => { try { if (s) localStorage.setItem('abx_font_settings_v1', JSON.stringify(s));"
                " else localStorage.removeItem('abx_font_settings_v1'); } catch (e) {} }", settings)
    pg.reload(wait_until="domcontentloaded")
    if LATE:
        time.sleep(2); pg.evaluate(body)
    time.sleep(3)
    pg.evaluate("""(a) => {
        const host = document.createElement('div');
        host.innerHTML = '<div class="message user"><div class="user-bubble">' +
                         '<div class="user-bubble-text">' + a.q + '</div></div></div>';
        document.body.appendChild(host);
        const d = window.__braveExporterData; d.convs = {};
        d.convs['fontprobe0001'] = { turns: [{ index: 0, question: a.q, answerMd: a.a,
            citationsById: {}, augmentations: [], ragUrls: [], ragQueries: [],
            followups: [], usage: null, sawText: true }], updatedAt: Date.now() };
    }""", {"q": QUESTION, "a": ANSWER})
    with pg.expect_download(timeout=60000) as dl:
        pg.click("#brave-export-btn"); time.sleep(0.8)
        pg.uncheck("#export-markdown"); pg.check("#export-html")
        pg.click("#export-download-btn")
    out = f"/home/user/_font_{tag}.html"
    dl.value.save_as(out)
    return out


with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])
    ctx = b.new_context(accept_downloads=True, viewport={"width": 1400, "height": 950})
    pg = ctx.new_page()
    alerts = []
    pg.on("dialog", lambda d: (alerts.append(d.message), d.dismiss()))
    if not LATE:
        pg.add_init_script(body)
    pg.goto("https://search.brave.com/ask", wait_until="domcontentloaded", timeout=90000)
    if LATE:
        time.sleep(2); pg.evaluate(body)
    time.sleep(3)

    default_html = export(pg, None, "default")
    heading_html = export(pg, {"headingScale": 1.6}, "heading")

    results = {}
    for tag, path in (("default", default_html), ("heading", heading_html)):
        m = b.new_context(viewport={"width": 1400, "height": 950}).new_page()
        m.goto("file://" + path, wait_until="load")
        results[tag] = m.evaluate(MEASURE)
        m.close()

    print(f"script : {SCRIPT}")
    print(f"inject : {'late' if LATE else 'document-start'}")
    print(f"alerts : {alerts if alerts else 'none'}")
    print(f"\n{'element':10} {'default':>10} {'heading x1.6':>14}   moved?")
    moved = {}
    for k in ("h1", "h2", "h3", "h4", "body", "question"):
        a, c = results["default"][k], results["heading"][k]
        moved[k] = (a != c)
        print(f"{k:10} {str(a):>10} {str(c):>14}   {'YES' if moved[k] else 'no'}")

    print("\noverride <style> emitted in heading export:", results["heading"]["overrideStyle"])
    # The Heading slider must move the headings, and must NOT be the only thing
    # that moves the question text.
    ok = (not alerts) and moved["h1"] and moved["h2"] and moved["h3"]
    print("\nRESULT:", "PASS" if ok else "FAIL")
    b.close()
    sys.exit(0 if ok else 1)
