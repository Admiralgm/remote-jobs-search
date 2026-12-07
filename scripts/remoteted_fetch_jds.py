import json, time, os, sys, re, hashlib
from camoufox import Camoufox

JDDIR = 'jds'
os.makedirs(JDDIR, exist_ok=True)
targets = json.load(open(sys.argv[1]))
print(f"targets {len(targets)}", flush=True)

CLEAN = """() => {
    const kill = ['script','style','svg','nav','footer','header','form'];
    const c = document.body.cloneNode(true);
    kill.forEach(t => c.querySelectorAll(t).forEach(e => e.remove()));
    return c.innerText.replace(/\\n{3,}/g,'\\n\\n');
}"""

with Camoufox(headless=True) as browser:
    page = browser.new_page()
    page.set_default_timeout(45000)
    for t in targets:
        url = t['url']
        f = os.path.join(JDDIR, f"{t['id']}_{hashlib.md5(url.encode()).hexdigest()[:12]}.txt")
        if os.path.exists(f) and os.path.getsize(f) > 800:
            continue
        try:
            page.goto(url, wait_until='domcontentloaded', timeout=45000)
            time.sleep(4.5)
            txt = page.evaluate(CLEAN)
            if 'Enable JavaScript' in txt or len(txt) < 700:
                time.sleep(7); txt = page.evaluate(CLEAN)
            open(f, 'w').write(txt)
            print(f"OK  {len(txt):6} {t['title'][:56]}", flush=True)
        except Exception as e:
            print(f"ERR {url[:66]} :: {str(e)[:80]}", flush=True)
    page.close()
print("DONE", flush=True)
