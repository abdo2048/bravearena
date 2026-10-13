import re, sys, time
from playwright.sync_api import sync_playwright

SCRIPT_PATH = sys.argv[1]
raw = open(SCRIPT_PATH).read()
body = re.sub(r'^// ==UserScript==.*?// ==/UserScript==\s*', '', raw, flags=re.S)

def run(page, inject_at_start=True):
    errors, warns = [], []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: warns.append(m.text[:160]) if m.type in ("error","warning") and "ABX" in m.text else None)
    if inject_at_start:
        page.add_init_script(body)
    page.goto("https://search.brave.com/ask", wait_until="domcontentloaded", timeout=90000)
    if not inject_at_start:
        page.evaluate(body)          # simulate document-idle / late injection
    time.sleep(3)
    r = page.evaluate("""() => {
      const btn = document.getElementById('brave-export-btn');
      const st  = document.getElementById('abx-dialog-css');
      const out = { btn: !!btn, btnParent: btn ? btn.parentNode.nodeName : null,
                    btnVisible: btn ? (btn.offsetWidth>0 && btn.offsetHeight>0) : false,
                    styleTag: !!st, styleParent: st ? st.parentNode.nodeName : null };
      if (btn) btn.click();
      const dlg = document.getElementById('brave-export-dialog');
      out.dialogOpened = !!dlg;
      if (dlg) {
        const w = dlg.querySelector('.export-dialog-content');
        const cs = getComputedStyle(w || dlg);
        out.dialogStyled = { pos: getComputedStyle(dlg).position,
                             bg: cs.backgroundColor, radius: cs.borderRadius,
                             maxW: cs.maxWidth };
        out.titleValue = (document.getElementById('export-title')||{}).placeholder;
      }
      return out;
    }""")
    return r, errors, warns

print(f"### {SCRIPT_PATH}\n")
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])

    # A) document-start, 3 repeats (race stability)
    for i in range(3):
        ctx = b.new_context(user_agent="Mozilla/5.0 (X11; Linux x86_64; rv:156.0) Gecko/20100101 Firefox/156.0",
                            viewport={"width":1400,"height":950})
        pg = ctx.new_page()
        r, e, w = run(pg)
        print(f"[start #{i+1}] btn={r['btn']} visible={r.get('btnVisible')} parent={r['btnParent']} "
              f"styleTag={r['styleTag']}({r['styleParent']}) dialog={r['dialogOpened']} "
              f"styled={r.get('dialogStyled',{}).get('pos')}/{r.get('dialogStyled',{}).get('radius')} "
              f"err={len(e)} warn={len(w)}")
        for x in e: print("    pageerror:", x[:120])
        for x in w: print("    warn:", x[:120])
        ctx.close()

    # B) late injection (document-idle equivalent)
    ctx = b.new_context(viewport={"width":1400,"height":950}); pg = ctx.new_page()
    r, e, w = run(pg, inject_at_start=False)
    print(f"[idle     ] btn={r['btn']} visible={r.get('btnVisible')} parent={r['btnParent']} "
          f"styleTag={r['styleTag']}({r['styleParent']}) dialog={r['dialogOpened']} err={len(e)} warn={len(w)}")
    for x in e: print("    pageerror:", x[:120])
    ctx.close()
    b.close()
