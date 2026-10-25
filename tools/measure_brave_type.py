"""
measure_brave_type.py — what type sizes does Ask Brave itself use?

The owner wants export defaults to match Ask Brave's own sizes, so the export
reads like the page. This measures the live page rather than guessing from
app.css (whose --text-* tokens are UI chrome, not answer content).

Read-only: loads an already-shared conversation and reads computed styles.

Usage: python3 tools/measure_brave_type.py
"""
import os, sys, json
from playwright.sync_api import sync_playwright

os.environ["LD_LIBRARY_PATH"] = "/home/user/libs/extract/usr/lib/x86_64-linux-gnu"

URL = sys.argv[1] if len(sys.argv) > 1 else (
    "https://search.brave.com/ask?q=software+to+translate+pdf+files&"
    "conversation=09ad4d6c646aa108dcda599028ee9f29b658"
    "#rSfZR7BgbTBfhQVMgVQEcnis3FWpVBr89uLND68WRbA")

PROBE = """
() => {
  const out = {};
  const read = (label, el) => {
    if (!el) { out[label] = null; return; }
    const cs = getComputedStyle(el);
    out[label] = {
      fontSize: cs.fontSize,
      lineHeight: cs.lineHeight,
      fontWeight: cs.fontWeight,
      fontFamily: cs.fontFamily.split(',')[0].replace(/["']/g, ''),
      color: cs.color,
      letterSpacing: cs.letterSpacing,
    };
  };
  // The answer content. Brave's wrapper class varies, so fall back to a wider
  // search before giving up — a "not found" here would be a measurement error
  // passed off as a fact.
  const pick = (...sels) => {
    for (const s of sels) {
      const el = document.querySelector(s);
      if (el) return el;
    }
    return null;
  };
  read('answer_container', pick('.llm-output', '.assistant .message', '[class*="llm"]'));
  read('answer_p',        pick('.llm-output p', 'main p', '.message p'));
  read('h2',              pick('.llm-output h2', 'main h2', '.message h2'));
  read('h3',              pick('.llm-output h3', 'main h3', '.message h3'));
  read('h4',              pick('.llm-output h4', 'main h4', '.message h4'));
  read('inline_code',     pick('.llm-output :not(pre) > code', 'main :not(pre) > code'));
  read('code_block',      pick('.llm-output pre', 'main pre'));
  read('code_block_code', pick('.llm-output pre code', 'main pre code'));
  read('table_cell',      pick('.llm-output td', 'main td'));
  read('blockquote',      pick('.llm-output blockquote', 'main blockquote'));
  read('user_bubble',     pick('.user-bubble-text'));
  read('body_html',       document.documentElement);
  // what the root font-size is, so rem can be converted
  out._rootPx = parseFloat(getComputedStyle(document.documentElement).fontSize);
  out._vw = window.innerWidth;
  return out;
}
"""

with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])
    ctx = b.new_context(
        viewport={"width": 1400, "height": 950},
        user_agent="Mozilla/5.0 (X11; Linux x86_64; rv:156.0) Gecko/20100101 Firefox/156.0")
    pg = ctx.new_page()
    pg.on("dialog", lambda d: d.dismiss())
    pg.goto(URL, wait_until="domcontentloaded", timeout=90000)
    pg.wait_for_timeout(6000)

    d = pg.evaluate(PROBE)
    root = d.get("_rootPx")
    print(f"viewport {d.get('_vw')}px   html root = {root}px\n")
    print(f"{'element':18} {'size':>9} {'px':>7} {'line-h':>9} {'w':>5}  {'font':14} colour")
    print("-" * 88)
    for k in ['answer_container','answer_p','h2','h3','h4','inline_code','code_block',
              'code_block_code','table_cell','blockquote','user_bubble','body_html']:
        v = d.get(k)
        if not v:
            print(f"{k:18} {'(not found)':>9}"); continue
        px = ''
        if v['fontSize'].endswith('px'):
            px = f"{float(v['fontSize'][:-2]):.1f}"
        elif v['fontSize'].endswith('rem') and root:
            px = f"{float(v['fontSize'][:-3])*root:.1f}"
        print(f"{k:18} {v['fontSize']:>9} {px:>7} {v['lineHeight']:>9} {v['fontWeight']:>5}  "
              f"{v['fontFamily'][:14]:14} {v['color']}")

    # ratios vs answer paragraph
    def px_of(k):
        v = d.get(k)
        if not v: return None
        if v['fontSize'].endswith('px'): return float(v['fontSize'][:-2])
        if v['fontSize'].endswith('rem') and root: return float(v['fontSize'][:-3])*root
        return None
    base = px_of('answer_p')
    print(f"\nratios vs answer paragraph ({base}px):")
    for k in ['h2','h3','h4','inline_code','code_block','table_cell','blockquote','user_bubble']:
        v = px_of(k)
        if v and base:
            print(f"   {k:18} {v:6.1f}px  = {v/base:5.3f}x")
