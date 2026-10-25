"""
bulk_probe.py — paced bulk fetch of shared conversations + Brave h3 sizing.

Two jobs, one run, so we only hit the rate limiter once:

1. For each share URL, call get_current_state?source=shared (no auth, no HMAC)
   and reconstruct turns from `user.query` + text_delta. This is the real bulk
   export fetch path, tested against the owner's own five conversations.

2. Measure Brave's h3 on a page that actually has one.

Pacing is deliberate: the endpoint 429s after a short burst and needs ~75s to
recover, so this sleeps between requests and backs off on 429.

Usage: python3 tools/bulk_probe.py
"""
import os, re, json, time, urllib.request
from playwright.sync_api import sync_playwright

os.environ["LD_LIBRARY_PATH"] = "/home/user/libs/extract/usr/lib/x86_64-linux-gnu"
UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64; rv:156.0) Gecko/20100101 Firefox/156.0'}

URLS = [
 "https://search.brave.com/ask?q=https%3A%2F%2Fsheets.works%2Fdata-viz%2Fhow-many-cookies%0Adoes+using+rss+for+news+outlet+in+my+rss+reader+preve...&conversation=09acdce1fc381486e763ad376a84ae7743ef#cIhQMUgubxrEIF_2whtM87SC5LCgok066XJIE03IicY",
 "https://search.brave.com/ask?q=markpad+alternative+https%3A%2F%2Fgithub.com%2Fsftwrdotdev%2FMarkpad+that+supports+open+folder+feature+and+sti...&conversation=09addfa2772d17c799872fe9db0bd546b60b#5ZH0JSmwTt1NQc88o2liPF2uJcHrHBQASl7LUap1ln8",
 "https://search.brave.com/ask?q=software+to+translate+pdf+files&conversation=09ad4d6c646aa108dcda599028ee9f29b658#rSfZR7BgbTBfhQVMgVQEcnis3FWpVBr89uLND68WRbA",
 "https://search.brave.com/ask?q=extensions+that+export+ai+chat+to+markdown+and+pdf%2Cwhat+they+use+for+pdf%3F+Client-side+lib+like+jsPDF...&conversation=09ad47258a8f57acc1697affa5f8215c9f9f#q6gURWPBHMmzNgK4xZPvRSd1FZsTNh_4cQUOw_w_Tug",
 "https://search.brave.com/ask?q=give+me+unicdoe+to+arrow+that+looks+like+point+to+hyper+link%2C+i+guess+unicode+better+to+adaopt+light...&conversation=09ae9cafed76e66af3f583769ad7c1603af7#nfIlPy9-xzzxkoXHTi6g-Uw20G-nXO9QFHcddw_3gkQ",
]

def parse(url):
    m = re.search(r'[?&]conversation=([a-f0-9]+)', url)
    key = url.split('#', 1)[1] if '#' in url else ''
    return m.group(1) if m else None, key

def fetch_state(cid, key, attempt=1):
    u = (f"https://search.brave.com/api/tap/v1/get_current_state"
         f"?id={cid}&symmetric_key={key}&source=shared")
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40) as r:
            return r.status, r.read(), None
    except urllib.error.HTTPError as e:
        return e.code, b'', str(e)
    except Exception as e:
        return 0, b'', str(e)

print("=" * 78)
print("PART 1 — paced bulk fetch (the real bulk-export path)")
print("=" * 78)
results = []
for i, url in enumerate(URLS, 1):
    cid, key = parse(url)
    code, raw, err = fetch_state(cid, key)
    if code == 429:
        print(f"[{i}/5] {cid[:12]}  429 — backing off 80s")
        time.sleep(80)
        code, raw, err = fetch_state(cid, key)

    if code != 200:
        print(f"[{i}/5] {cid[:12]}  HTTP {code}  {err}")
        results.append({'cid': cid, 'ok': False, 'code': code})
    else:
        d = json.loads(raw)
        evlog = d[1] if len(d) > 1 and isinstance(d[1], list) else d[0]
        turns, cur = [], None
        for e in evlog:
            t = e.get('type')
            if t == 'user':
                cur = {'q': e.get('query') or '', 'a': ''}
                turns.append(cur)
            elif t in ('text_delta', 'text_start') and cur is not None:
                cur['a'] += (e.get('text') or e.get('delta') or '')
        q_ok = all(t['q'].strip() for t in turns)
        a_chars = sum(len(t['a']) for t in turns)
        print(f"[{i}/5] {cid[:12]}  HTTP 200  {len(raw):>7} B  {len(evlog):>4} ev  "
              f"{len(turns)} turns  Q_all_present={q_ok}  answer_chars={a_chars}")
        results.append({'cid': cid, 'ok': True, 'turns': len(turns),
                        'q_ok': q_ok, 'answer_chars': a_chars, 'bytes': len(raw)})
    if i < len(URLS):
        time.sleep(6)          # pacing

ok = sum(1 for r in results if r.get('ok'))
print(f"\nbulk result: {ok}/{len(URLS)} conversations fetched and reconstructed")

print()
print("=" * 78)
print("PART 2 — Brave's h3, measured on the page that has one")
print("=" * 78)
PROBE = """
() => {
  const pick = (...s) => { for (const x of s) { const e = document.querySelector(x); if (e) return e; } return null; };
  const read = (el) => el ? {
    size: getComputedStyle(el).fontSize, lh: getComputedStyle(el).lineHeight,
    w: getComputedStyle(el).fontWeight, colour: getComputedStyle(el).color,
    family: getComputedStyle(el).fontFamily.split(',')[0].replace(/["']/g,'')
  } : null;
  return {
    root: getComputedStyle(document.documentElement).fontSize,
    p: read(pick('.llm-output p', 'main p')),
    h2: read(pick('.llm-output h2', 'main h2')),
    h3: read(pick('.llm-output h3', 'main h3')),
    h4: read(pick('.llm-output h4', 'main h4')),
  };
}
"""
with sync_playwright() as pw:
    b = pw.chromium.launch(args=["--no-sandbox"])
    ctx = b.new_context(viewport={"width": 1400, "height": 950}, user_agent=UA['User-Agent'])
    pg = ctx.new_page()
    pg.on("dialog", lambda d: d.dismiss())
    pg.goto(URLS[0], wait_until="domcontentloaded", timeout=90000)
    pg.wait_for_timeout(6000)
    d = pg.evaluate(PROBE)
    print(f"html root = {d['root']}")
    for k in ['p', 'h2', 'h3', 'h4']:
        v = d.get(k)
        if not v:
            print(f"  {k:4} (not found)"); continue
        print(f"  {k:4} {v['size']:>7}  lh {v['lh']:>7}  w{v['w']:>4}  {v['family'][:16]:16} {v['colour']}")
    b.close()
