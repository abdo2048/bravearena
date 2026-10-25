"""
test_font_sliders.py — proves each export-dialog font control moves something.

Exports the same planted conversation at the default scale and with each of the
five controls adjusted independently (Base, Questions, Answers, Headings, Code).
It loads the generated HTML files in clean pages and compares computed sizes.
A slider that writes a variable nothing reads shows up as "no change".

Usage: python3 tests/test_font_sliders.py <path-to.user.js>
"""
import json, os, re, sys, time
LATE = os.environ.get('ABX_LATE') == '1'
from playwright.sync_api import sync_playwright

SCRIPT = sys.argv[1]
raw = open(SCRIPT, encoding="utf-8").read()
body = re.sub(r'^// ==UserScript==.*?// ==/UserScript==\s*', '', raw, flags=re.S)
body = open('/home/user/marked.min.js', encoding='utf-8').read() + '\n' + body
if os.path.exists('/home/user/highlight.min.js'):
    body = open('/home/user/highlight.min.js', encoding='utf-8').read() + '\n' + body

QUESTION = "Font slider probe question?"
ANSWER = ("Intro with `inline code`.\n\n## Heading Two (with paren)\n\nBody.\n\n"
          "### Heading Three\n\nBody.\n\n#### Heading Four\n\nBody.\n\n"
          "```javascript\nconst code = 'sample';\n```\n")

MEASURE = """() => {
  const cs = s => { const e = document.querySelector(s);
                    return e ? getComputedStyle(e).fontSize : null; };
  return { h1: cs('.header h1'), h2: cs('.answer h2'), h3: cs('.answer h3'),
           h4: cs('.answer h4'),
           body: getComputedStyle(document.body).fontSize,
           question: cs('.question pre.question-text'),
           inlineCode: cs('.answer > p code'),
           blockCode: cs('.answer pre'),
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
        const round = document.createElement('div');
        round.className = 'tap-round';
        const user = document.createElement('div');
        user.className = 'message user';
        const bubble = document.createElement('div');
        bubble.className = 'user-bubble';
        const question = document.createElement('div');
        question.className = 'user-bubble-text';
        question.textContent = a.q;
        bubble.appendChild(question);
        user.appendChild(bubble);
        const assistant = document.createElement('div');
        assistant.className = 'message assistant';
        const answer = document.createElement('div');
        answer.className = 'answer-content';
        answer.textContent = a.a;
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
            if (capture) { capture.text = a.a; capture.at = Date.now(); }
        });
        footer.appendChild(copy);
        assistant.appendChild(footer);
        round.appendChild(user);
        round.appendChild(assistant);
        host.appendChild(round);
        document.body.appendChild(host);
        const d = window.__braveExporterData; d.convs = {};
        d.convs[a.id] = { turns: [{ index: 0, question: a.q, answerMd: a.a,
            citationsById: {}, augmentations: [], ragUrls: [], ragQueries: [],
            followups: [], usage: null, sawText: true }], updatedAt: Date.now() };
    }""", {"id": "fontprobe0001", "q": QUESTION, "a": ANSWER})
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
    pg.goto("https://search.brave.com/ask?conversation=fontprobe0001", wait_until="domcontentloaded", timeout=90000)
    if LATE:
        time.sleep(2); pg.evaluate(body)
    time.sleep(3)

    cases = {
        "default": None,
        "base": {"base": 18},
        "question": {"questionScale": 1.3},
        "answer": {"answerScale": 1.3},
        "heading": {"headingScale": 1.5},
        "code": {"codeScale": 1.5},
    }
    paths = {tag: export(pg, settings, tag) for tag, settings in cases.items()}

    results = {}
    for tag, path in paths.items():
        m = b.new_context(viewport={"width": 1400, "height": 950}).new_page()
        m.goto("file://" + path, wait_until="load")
        results[tag] = m.evaluate(MEASURE)
        m.close()

    default = results["default"]
    checks = {
        "base": all(default[k] != results["base"][k] for k in ("body", "h1", "h2", "h3", "h4", "question", "inlineCode", "blockCode")),
        "question": default["question"] != results["question"]["question"] and all(default[k] == results["question"][k] for k in ("body", "h2", "inlineCode", "blockCode")),
        "answer": default["body"] != results["answer"]["body"] and all(default[k] == results["answer"][k] for k in ("h2", "question", "inlineCode", "blockCode")),
        "heading": all(default[k] != results["heading"][k] for k in ("h1", "h2", "h3", "h4")) and default["question"] == results["heading"]["question"],
        "code": default["inlineCode"] != results["code"]["inlineCode"] and default["blockCode"] != results["code"]["blockCode"] and all(default[k] == results["code"][k] for k in ("body", "question", "h2")),
    }
    expected = {"body": "16px", "h1": "24px", "h2": "22px", "h3": "20px", "h4": "18px", "question": "16px", "inlineCode": "12.48px", "blockCode": "12.48px"}
    defaults_ok = all(default[k] == value for k, value in expected.items())

    print(f"script : {SCRIPT}")
    print(f"inject : {'late' if LATE else 'document-start'}")
    print(f"alerts : {alerts if alerts else 'none'}")
    print("\ndefault computed sizes:", default)
    print("\nslider target checks:")
    for name, ok in checks.items():
        print(f"  {name:10} {'PASS' if ok else 'FAIL'}")
    print("default scale:", "PASS" if defaults_ok else "FAIL")

    ok = (not alerts) and defaults_ok and all(checks.values())
    print("\nRESULT:", "PASS" if ok else "FAIL")
    b.close()
    sys.exit(0 if ok else 1)
