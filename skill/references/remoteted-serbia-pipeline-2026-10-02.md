# RemoteTed — Serbia-Viable Ads: Full Enumeration + Scoring Pipeline

**Verified working 2026-10-01 / 2026-10-02.** Two consecutive full runs.

RemoteTed is the highest-yield *Serbia-viable* source found to date: 4,543 ads on the first verified runs,
**5,359** on a later full enumeration (the pool grows continuously — a higher figure is expected, a much
lower one means a truncated crawl), aggregated from 20 upstream sources with de-duplication. Use it as the
**primary** remote source, then use the other portals in SKILL.md for coverage the aggregator misses.

---

## 1. Why the obvious URLs do NOT work

`/poslovi/dostupno-iz-srbije`, `/poslovi/evropa`, `/poslovi/{category}` are **server-rendered but hard-capped
at the 100 newest ads**. There is:
- no `?page=` / `?p=` / `?stranica=` / `?offset=` / `?start=` / `?limit=` pagination (all return the same 100)
- no `/api/*` endpoint (every probe 404s)
- no `sitemap` entry per job, and no per-job detail page on RemoteTed at all — it is an aggregator that
  hands off to the upstream ATS

The **only** way to reach the full set is the root search UI, which is client-rendered:
`https://remoteted.com/?loc=srb`

---

## 2. Enumeration — client-side "Prikaži još" load-more

```
root page  ->  type a single space into input[type=search]   (triggers the full loc=srb list)
           ->  click button "Prikaži još"  repeatedly
           ->  40 ads appear per click
           ->  4,543 ads total  =  ~114 clicks (5,359 ads / ~134 clicks on a later run)
```

- Result cards are `li.job` (NOT `li.sjob` — `li.sjob` is the static 100-newest markup only)
- The load-more button has **no cap**: it keeps loading past 4,000 ads; the loop ends when the button disappears
- Growth is strictly +40 per click; use a stall counter (4 consecutive no-growth reads) as the safety exit
- Extract **incrementally** every N clicks and dump to JSON — a crash at click 100 must not lose 4,000 rows
- Card fields: `h3 a` (title + href to upstream ATS), `.job-company`, `.meta` (location / contract / category),
  `.salary`, `time[dateTime]`

---

## 3. Full JD retrieval — Camoufox serverless

The upstream ATS detail pages are the JD source. **Plain curl does not work for the two biggest sources:**

| Source | Plain curl | Camoufox | Notes |
|---|---|---|---|
| himalayas.app | ❌ "Enable JavaScript and cookies to continue" | ✅ full JD | largest single source |
| workew.com | ✅ works | ✅ | |
| job-boards.greenhouse.io | ✅ works | ✅ | cleanest application flow |
| jobs.lever.co | ✅ works | ✅ | |
| jobicy.com | ✅ but returns **marketing boilerplate** | ✅ same | least reliable source — see pitfalls |
| weworkremotely.com | ❌ 403 | ⚠️ often redirects to homepage when ad is dead | detect and drop |
| careers.nebius.com | ⚠️ cookie banner only | ⚠️ same | use `boards-api.greenhouse.io/v1/boards/nebius/jobs/{id}` instead |

Prefer the **serverless Python context manager** (`from camoufox import Camoufox`) over the HTTP server on :9377:
no port, no stale tabs, no profile bloat, no mid-session restarts. It has handled 1,100+ JD fetches without a restart.

```python
from camoufox import Camoufox
import time

CLEAN = """() => {
    const kill = ['script','style','svg','nav','footer','header','form'];
    const c = document.body.cloneNode(true);
    kill.forEach(t => c.querySelectorAll(t).forEach(e => e.remove()));
    return c.innerText.replace(/\\n{3,}/g,'\\n\\n');
}"""

with Camoufox(headless=True) as browser:
    page = browser.new_page()
    page.set_default_timeout(45000)
    page.goto(url, wait_until='domcontentloaded')
    time.sleep(4.5)
    txt = page.evaluate(CLEAN)
    if 'Enable JavaScript' in txt or len(txt) < 700:   # gated -> retry once
        time.sleep(7); txt = page.evaluate(CLEAN)
```

**Parallelism:** 4–6 sharded processes (`targets[i::N]`) each with its own Camoufox instance.
1,065 JDs ≈ 25 min serially → ≈ 5 min at 6-way. Shard logs separately (`fetch_s{i}.log`).

---

## 4. Reuse cached JDs across daily runs (critical for speed)

A daily run must not re-fetch unchanged ads. Cache JDs on disk keyed by URL:

```python
# jds/{target_id}_{md5(url)[:12]}.txt
# Build url -> file map from the previous run's indexed targets, copy what still exists,
# fetch ONLY the URLs not already on disk.
```

Day-2 result: **1,001 reused, 117 fetched** instead of 1,118 — a ~90% saving.
Keep the previous `all_srb_jobs.json` as `prev_all_srb_jobs.json` so the run can diff added/removed ids too.

**Cold start (no previous run on this machine): do not fetch the whole senior pool.** With an empty `jds/`
the hit rate is 0%, and T1+T2 ran to 565 targets on a 5,359-ad pool — an hour of Camoufox for ads that will
never be scored. Apply the title-lane funnel in SKILL.md → D3.5 first, then fetch only that subset (~60 on the
verified run) and read the rest from the aggregator APIs. Treat cold-start coverage as "the lane-filtered
senior set", not "every senior ad".

---

## 5. JD text is single-line — anchor slicing, not line parsing

Camoufox `innerText` on these ATS pages returns **one long line** (CSS layout, not `\n`-separated sections).
Line-based section splitting fails silently (empty `REQ`/`RESP` blocks).

Instead use **anchor slicing**:

```python
REQ = re.compile(r'(Requirements?|Qualifications?|Must[- ]have|What you.{0,15}bring|'
                 r'Your profile|Who you are|Minimum|Essential|We expect you to have|'
                 r'You (should|must) have|Ideal candidate|What You Bring)', re.I)
END = re.compile(r'(Benefits|What we offer|Perks|Compensation|Equal [Oo]pportunit|'
                 r'How to apply|Interview process|About (us|the company))', re.I)

def slice_block(t, start_re, end_re, maxlen=2000):
    m = start_re.search(t)
    if not m: return ''
    m2 = end_re.search(t, m.end())
    e = m2.start() if m2 else min(len(t), m.start()+maxlen)
    return t[m.start():e][:maxlen]
```

Then `re.sub(r'\s+', ' ', t)` before printing, and cut a fixed window (~1,400 chars) for the dossier.

---

## 6. Pipeline order (daily)

### State-file chain (scripts read/write these names — run all stages from ONE working directory)

The shipped `scripts/*.py` use relative paths and carry a `_v2` suffix from the run they were written on.
Keep that naming, or rename consistently in all stages:

```
remoteted_crawl.py        -> all_srb_jobs.json            (rename previous run's to prev_all_srb_jobs.json FIRST)
remoteted_triage.py       -> triage_v2.json               (reads all_srb_jobs_v2.json)
remoteted_build_targets.py-> targets_v2.json              (reads triage_v2.json + all_srb_jobs.json)
remoteted_reuse_cache.py  -> targets_v2_indexed.json      (reads targets_indexed.json = PREVIOUS run)
                             + need_fetch.json
remoteted_fetch_jds.py    -> jds/{id}_{urlhash}.txt       (argv[1] = shard json)
remoteted_prescan.py      -> prescan_v2.json
remoteted_rank.py         -> candidates_v2.json           (reads shortlist_v2.json)
remoteted_dossier.py      -> prints dossier for ids in candidates.json
```

So the crawl output must be copied to `all_srb_jobs_v2.json` before triage, and the previous run's indexed
targets must be present as `targets_indexed.json`. Verify each hand-off file exists before the next stage —
the failure mode is a silent empty result, not an error.

### Order

1. **Crawl** root `/?loc=srb` load-more → `all_srb_jobs.json` (~22 min, background + notify)
2. **Diff** vs previous snapshot → added / removed counts (this is what surfaces genuinely new matches)
3. **Triage** → `triage_v2.json`, which is a **dict keyed `T1` / `T2` / `T3` / `EXCLUDED` / `UNCLASSIFIED`**,
   not a list — iterate `d['T1'] + d['T2']`, never the object itself. Then apply the title-lane funnel
   (SKILL.md D3.5) and dedupe against the tracker before any fetch
4. **Reuse** cached JDs; **fetch** only new/changed URLs (4–6 shards, or the lane-funneled subset on a cold start)
5. **Pre-scan** — deterministic only: hard filters + language pre-scan (engine S3A / S1)
6. **Rank** for attention (identification only, never scoring)
7. **Score MANUALLY**, one vacancy at a time, full JD vs CV_REPOSITORY_DATABASE.md
8. **Report** — only entries at/above threshold, with per-parameter arithmetic

Steps 1–6 may be scripted. **Step 7 may not** (see Scoring Mandate in SKILL.md).

---

## 7. Hard filters that fire on this corpus

Applied before scoring; ~120 of 1,118 JDs flagged in the verified runs.

| Filter | Regex intent |
|---|---|
| HARD_NO_INTERNSHIP | `internship`, `unpaid`, `stipend only`, `volunteer` |
| HARD_NO_BELOW_P3 | `entry[- ]level`, `0-2 years`, `no experience required` |
| HARD_NO_NATIONALS_ONLY | `nationals only`, `local hire`, `must be citizen of X` |
| HARD_NO_UKRAINE | duty station in Ukraine (skip if Serbia is also in the location list) |

Language pre-scan is mandatory: ~25 JDs per run carry a mandatory language not in the CV
(German, Italian, French, Arabic, Spanish, Polish, Dutch, Portuguese, Japanese, Korean, Mandarin).
A mandatory-language miss caps the score (engine S1) — check it **before** scoring, not after.

---

## 8. Expected yield (calibration)

| Run | Ads | JDs | ≥75 | % of pool |
|---|---|---|---|---|
| 2026-10-01 | 4,319 | 1,064 | 8 | 0.19% |
| 2026-10-02 | 4,543 | 1,118 | 8 | 0.18% |
| later run (lane-funnel, cold cache) | 5,359 | 63 | 6 at ≥70 | — |

Expect **~8 entries at ≥75 per ~4,500 ads**. A run producing 30+ ≥75 scores indicates the engine is being
applied loosely — re-check against the calibration anchors before publishing.

Pool churn is ~5%/day (224 of 4,543 changed in 22h). Day-over-day diff is therefore meaningful: it is how the
Nebius *Network Planning Technical Project Manager* (the only IRU-negotiation ad in the whole pool) was caught
the day it appeared.

---

## 9. Pitfalls

1. **`li.sjob` vs `li.job`.** The static pages use `li.sjob`; the client-rendered root search uses `li.job`.
   Counting the wrong selector returns 0 or 100 and looks like "the site changed".
2. **Stale ads.** RemoteTed serves listings whose upstream ad has already closed. Always confirm the final URL
   resolves before treating a target as live — a WWR link that lands on the homepage means the ad is dead,
   and `boards-api.greenhouse.io/v1/boards/{co}/jobs/{id}` returning `{"status":404}` confirms it.
   (Gusto *Agentic Operations Architect* was scored 77 on day 1 and removed on day 2.)
3. **Jobicy returns boilerplate.** Some Jobicy-syndicated pages return the site's own "PRO preview" marketing
   text instead of the JD. If the requirements block mentions "Your actual assessment will be generated from
   your resume", the JD was not captured — treat the row as JD-missing.
4. **Location inference is broader than reality.** RemoteTed labels a job by the ad's location field; the JD can
   restrict further (e.g. shown "Remote Europe" but the JD requires Spain or UK only). Always read the JD
   logistics section before scoring P6.
5. **Greenhouse boards are the richest fallback.** `boards-api.greenhouse.io/v1/boards/{co}/jobs` and
   `/jobs/{id}` (with `content=true`) give clean full JDs when the aggregator copy is broken — this is how the
   Nebius cookie-banner JDs were recovered.
6. **Don't glob `jds/*.txt` across runs** if old and new files share the directory — old run ids will be
   re-counted and inflate totals. Namespace per run (e.g. `s*` vs `n*`) or filter by the current id list.
7. **Script must exist before launching shards.** Launching detached fetchers in the same command that creates
   the script fails silently with "No such file or directory" in each shard log. Write the script first, verify,
   then launch.
