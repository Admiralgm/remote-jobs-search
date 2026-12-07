import json, time, os, sys
from camoufox import Camoufox

OUT = 'all_srb_jobs_v2.json'
state = {}

EXTRACT = """els => els.map(li => {
    const a = li.querySelector('h3 a') || li.querySelector('a[href^="http"]');
    const c = li.querySelector('.job-company');
    const meta = li.querySelector('.meta');
    const sal = li.querySelector('.salary');
    const t = li.querySelector('time');
    return {
      title: a ? a.innerText.trim() : '',
      url: a ? (a.getAttribute('href')||'') : '',
      company: c ? (c.childNodes[0] ? c.childNodes[0].textContent.trim() : '') : '',
      meta: meta ? meta.innerText.replace(/\\s+/g,' ').trim() : '',
      salary: sal ? sal.innerText.trim() : '',
      date: t ? t.getAttribute('dateTime') : ''
    };
})"""

def harvest(page):
    rows = page.eval_on_selector_all("li.job", EXTRACT)
    added = 0
    for r in rows:
        if r['url'] and r['url'] not in state:
            state[r['url']] = r; added += 1
    return len(rows), added

with Camoufox(headless=True) as browser:
    page = browser.new_page()
    page.set_default_timeout(90000)
    page.set_viewport_size({"width": 1400, "height": 1000})
    page.goto("https://remoteted.com/?loc=srb", wait_until="domcontentloaded")
    time.sleep(9)
    inp = page.query_selector("input[type=search]")
    if inp:
        inp.click(); inp.type(" ", delay=30); time.sleep(6)

    total, _ = harvest(page)
    print(f"start cards={total} unique={len(state)}", flush=True)
    stall, last = 0, total
    for i in range(150):
        btn = page.query_selector("text=Prikaži još")
        if not btn:
            print(f"[{i}] end of list. cards={last}", flush=True); break
        try:
            btn.scroll_into_view_if_needed(); btn.click(); time.sleep(2.3)
        except Exception as e:
            stall += 1
            if stall > 3: break
            time.sleep(3); continue
        if i % 10 == 0:
            n, add = harvest(page)
            print(f"[{i}] cards={n} unique={len(state)} (+{add})", flush=True)
            if n == last:
                stall += 1
                if stall >= 4: print("STALLED", flush=True); break
            else: stall = 0
            last = n
            json.dump(list(state.values()), open(OUT,'w'), ensure_ascii=False, indent=1)
    n, add = harvest(page)
    json.dump(list(state.values()), open(OUT,'w'), ensure_ascii=False, indent=1)
    print(f"DONE cards={n} unique={len(state)}", flush=True)
    page.close()
