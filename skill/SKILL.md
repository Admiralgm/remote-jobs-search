---
name: remote-vacancies-search
description: Scan remote job portals (excluding LinkedIn) for senior/Director+/C-level vacancies compatible with User's CV, score with new-scoring-engine V6.0.0, and produce a color-coded tracker.
version: "2.2.4"
author: Hermes Agent
tags:
  - job-search
  - remote-jobs
  - vacancy-scoring
  - automation
  - browser-automation
  - scrapling
  - camoufox
requires:
  - new-scoring-engine
  - scrapling
  - camoufox-browser
  - browser-automation-strategy
---

# Remote Vacancies Search Skill

## When to Use
Use when running the daily / on-demand remote-vacancy scan, or when asked to find remote senior,
Director+, Head-of or C-level roles compatible with User's CV. The default first source is **RemoteTed**
(`/?loc=srb`), which pre-filters the Serbia-viable pool. Treat the ad count as a measurement, not a
completeness signal: it moves materially in both directions between runs (5,291 ads one run, 3,847 three
days later, with a clean crawl and the load-more control exhausted). The only completeness signal is
`Prikaži još` disappearing from the page. Record the count in the run report and do not re-crawl because
it fell. The remaining portals in the
working list then add coverage the aggregator misses. Full daily pipeline: this file, "Workflow — DAILY RUN".

## Objective
Automated scanning of remote job portals (excluding LinkedIn) to find senior/ Director+/ C-level vacancies compatible with the candidate profile, score them with new-scoring-engine V6.0.0 (7 parameters, manual), and produce a colour-coded tracker file with source attribution.

## Candidate Profile (from CV_REPOSITORY_DATABASE.md)
- **Name**: User
- **Location**: Belgrade, Serbia
- **Citizenship**: Dual — Serbian + Czech Republic (EU)
- **Work Authorization**: EU/Serbia only — NO US work authorization
- **Experience**: 26+ years international
- **Key Roles**: COO (€3.5M P&L, 86 staff), Group Director Tetra Pak (11 countries), ISP Founder/BD Manager (Uganda/Rwanda/Zambia, 127 staff, $3.5M/mo), Solution Architect, AI/ML practitioner
- **Education**: MSc + MPhil Elec Eng / Telecom
- **Languages**: Serbian (native), English (fluent/business), Russian (fluent/business)
- **Tech Stack**: Hermes Agent, CMUX, OCR, scraping, DGX-B200, OpenClaw, MCP servers, AI agents, Olivia Education AI/LMS
- **Domains**: Telecom/ISP/Infrastructure, FinTech/Payments, Digital Transformation, AI/ML, Operations, Solution Architecture, MVNO/MVNE

## Target Role Criteria
- **Seniority**: Director, VP, C-level, Head of, Senior Director, Group Director, Chief X Officer
- **Domains**: AI/ML, Digital Transformation, Telecom/Infrastructure, FinTech, Operations, Solution Architecture, Product (AI/Technical), Engineering Leadership
- **Location**: Remote — Serbia, EU/EMEA, Worldwide (Work from Anywhere). **UK and US are sponsorship-required, not eligible by default**: the Czech passport carries EU/EEA/CH rights only. Read the JD's own residence/work-authorisation clause before counting a London- or US-remote role as a fit.
- **Exclude**: US-only or UK-only remote without sponsorship (hard filter — no work rights there), on-site only, and production-engineering IC roles (software/backend/frontend/DevOps/ML engineer).
- **Do NOT blanket-exclude commercial IC roles.** Solutions Engineer/Architect, Technical Account Manager, Partner/Alliances, Sales/Revenue Enablement and Developer Relations are senior IC lanes and often the only realistic commercial entry for this profile; an "individual contributors excluded" filter deletes the best matches. Exclude quota-carrying AE/hunter roles (no quota record in the repository) and daily production coding, not the IC label.

## Portal List (from remote_job_portals.md — EXCLUDING LinkedIn)

### TIER 0 — PRIMARY SOURCE: RemoteTed (Serbia-viable aggregator)

`remoteted.com` aggregates 20 upstream sources (Himalayas, Greenhouse, Lever, Jobicy, WeWorkRemotely, Workew,
Remotive, Remote OK, Working Nomads …), de-duplicates them, and pre-filters to ads workable from Serbia.
It is the fastest full-coverage route to the Serbia-viable pool and must be scanned **first**.

| What | How |
|---|---|
| Full enumeration | root `https://remoteted.com/?loc=srb` + client-side `Prikaži još` load-more (40/click; total varies by run — ~3,800–5,400 observed) |
| Static category pages | `/poslovi/{category}` — capped at 100 newest, use only for spot checks |
| Detail JD | **no RemoteTed detail page** — always hands off to the upstream ATS |
| JD via Camoufox | ✅ required for himalayas.app (JS-gated); curl works for Greenhouse/Lever/Jobicy/Workew |
| JD via Greenhouse API | `boards-api.greenhouse.io/v1/boards/{co}/jobs/{id}` — best fallback |

**Full mechanics, load-more loop, parallel fetch, JD caching and pitfalls:**
`references/remoteted-serbia-pipeline-2026-10-02.md` — read it before the first run.

### ACTUALLY WORKING (Verified via 2026-06-28 scan — updated with 2026-06-29 live results)

| Portal | Method | What Works | What Doesn't |
|--------|--------|------------|---------------|
| `remotive.com` | RSS feed + HTML detail parsing | Full JDs via `/remote-jobs/feed` + detail page HTML parsing (Role Description section) | API returns only 34 recent jobs; no search endpoint |
| `jobgether.com` | **Camoufox browser** | Full JDs accessible via browser_navigate + browser_console (body.innerText). **Works despite Cloudflare** — the offer detail pages are not blocked. | SearXNG search results are blocked; direct curl returns 403 Forbidden |
| `dice.com` | web_search_plus (SearXNG) | Listing pages with title/company/salary/summary via SearXNG proxy | Detail pages are SPA (React), no curl extraction |
| `simplyhired.com` | web_search_plus (SearXNG) | Search results with titles, companies, salaries | 403 on direct curl; needs SearXNG proxy |
| `flexjobs.com` | web_search_plus (SearXNG) | Search result snippets | Paywall on detail pages |
| `careervault.io` | web_search_plus (SearXNG) | Search results with titles/snippets | Cloudflare on direct access |
| `remote.co` | web_search_plus (SearXNG) | Search results with titles, salaries, snippets | Dropdown/geo-filter fights browser automation |
| `remoterocketship.com` | web_search_plus (SearXNG) | Search results with full JD snippets | Detail pages may be SPA |
| `virtualvocations.com` | web_search_plus (SearXNG) | Search results with titles | Cloudflare on direct access |
| `wellfound.com` | web_search_plus (SearXNG) | Search results with titles | Login required for detail |
| `workingnomads.com` | web_search_plus (SearXNG) | Search results with titles | SPA (Angular), no static HTML |
| `bayt.com` | web_search_plus (SearXNG) | Search results with titles | Mostly MENA on-site roles |
| `remote.com` | web_search_plus (SearXNG) | Search results with titles | |
| `reed.co.uk` | web_search_plus (SearXNG) | Search results with titles | UK-focused |
| `theladders.com` | web_search_plus (SearXNG) | Search results | Paywall |

### DEAD PORTALS (2026-06-28 — 0 relevant results)
| Portal | Reason |
|--------|--------|
| `weworkremotely.com` | Cloudflare challenge blocks all access |
| `arc.dev` | Hire-only platform, no job listings API |
| `powertofly.com` | Event-focused, no searchable listings |
| `workopolis.com` | Canada-only, no remote AI roles found |
| `seek.com.au` | Australia-only, geo-blocked |
| `workster.co` | No results returned |
| `justremote.co` | Too small, no senior AI roles |
| `gogpac.com` | Recruiting blog, no job listings |
| `zuhausejobs.com` | German-language, no remote AI roles |
| `behance.net/joblist` | Design-only |
| `remotehabits.com` | No relevant listings |
| `remote-jobs.com` | Too small |
| `nodesk.co` | No relevant listings |
| `idealist.org` | Non-profit, volunteer/internship focus |
| `productjobsanywhere.com` | No results |
| `meetfrank.com` | No relevant listings |
| `hirewithnearnear.com` | Hiring blog, no listings |
| `dribbble.com/jobs` | Design-only |

### SOURCES ADDED 2026-10-08 — now REGISTERED permanent scan sources (verified valuable)

Both were promoted from "candidate" to **regular scanning list** on 2026-10-08 after confirming live
Director-level ads matching the CV profile exist on each. Master list: `remote_job_portals.md`
(TIER 0B = euremotejobs, TIER 0C = hiringcafe).

| Portal | Tier | Access | Scan approach |
|--------|------|--------|---------------|
| `euremotejobs.com` | 0B | direct curl → 403; use `web_extract` or browser | keyword searches `https://euremotejobs.com/?s={kw}` (director / operations / transformation / AI / telecom); region index `/job-region/remote-jobs-europe/`; per-company `/company/{name}` |
| `hiringcafe.com` | 0C | **browser only** (JS app) | `/classic` lands **already filtered to "Latest jobs - Serbia"** — skip location setup, type the keyword in the search box → Enter → read `browser_console('document.body.innerText')`; job URLs are `/job/{slug}`; location filter also supports Europe / Remote. Yield skews to sales / marketing / product roles, so one or two keyword sweeps are enough to confirm it adds nothing over the other Tier-0 sources |
| `mojcvsmart.com` | 0D | **JSON API, no auth, no browser** | `POST https://mojcvsmart.com/api/apps/6a8f72ef8e80cea1eece693c/functions/getJobsR7` with header `X-App-Id: 6a8f72ef8e80cea1eece693c` and body `{"page":N,"page_size":60,"mode":"all","query":"","location_filter":"","type_filter":"","min_score":0}` → `{jobs[],total,has_more,mode_counts}`; paging body fields double as the search filter (query / location_filter / type_filter) |

Confirmed live ads 2026-10-08: **euremotejobs** — Docker Director Solutions Engineering (€175–250k, EMEA, AI Governance), Director of AI and Educational Technology (Global Institute), Head/Director of Operations, GitLab Director Platform Operations, Twilio Director LATAM Carrier Relations. **hiringcafe** — Volta Regional Director of Operations EMEA (£185–220k, AI-infrastructure data centres), CoinsPaid Director of Technology Operations (fintech), Holafly Director of Telco Operations (eSIM, 4G/5G).

Also worth a periodic check: `welcometothejungle.com` (EU/UK tech + scale-ups, HTTP 200).
The remaining boards in the source post were already covered, dead, or US-only. The post's two
"companies I'd check" lists (23 product companies) are **company targets, not job boards** —
they contain no actual vacancy listings.

**mojCVSmart** (`mojcvsmart.com`, Base44-built) is a third Serbia-viable aggregator: a Serbian AI CV
builder whose `/poslovi` view is backed by the whole DB in one JSON call (~2,800 listings, majority
remote — `mode_counts` splits remote/hybrid/onsite). It is the cheapest enumeration of the three
Tier-0 sources (no browser, no auth, no load-more loop), so prefer it as a fast first pass. Like
RemoteTed it is a **discovery layer**: every job carries `source` and `source_job_url` pointing at the
upstream ATS (greenhouse, …). **Most rows also carry the full JD inline in `description` (HTML)** — read it straight from the API response and skip the ATS fetch entirely; fall back to `source_job_url` / `career_url` only when `description` comes back empty. Key the diff on `id` alone. **Fetch the pages sequentially, with retries** — `page` is 1-indexed and `page_size: 60` is honoured. A concurrent burst draws HTTP 500 responses and silently truncates the enumeration (838 of 2,773 rows came back before the failures were noticed). **Deep pages fail on their own too**: a purely sequential pull still dies around page 15 of a 3,141-row set, so treat any 500 as a page-level retry, not a fatal abort — sleep 8 s + 6 s per attempt, resume from the exact failed page against the rows already on disk, and only stop after three consecutive hard failures of *different* pages. Accept ~98% coverage (3,081 of 3,141) as complete. Assert the unique-row count against `total` before triaging, and report the shortfall rather than implying a full pull. `scripts/mojcvsmart_fetch.py` does this end to end and is resumable. **`created_date` is the DB-insert stamp, not a posting date** — it is batched
(many thousands of rows share one value), so it cannot rank recency: bucket new arrivals by `posted_date`,
and treat the ~15% of rows with no `posted_date` as "unknown", never as "new". `last_seen_at` marks the
last crawl that still saw the ad live.

**Measured 2026-10-10 — yield now assessed (do not re-measure):** 2 789 live listings → 519 domain-lane
candidates → 30 JDs read in full → **20 scored ≥ 65**. The caveat is composition: the pool is dominated by
generic worldwide-remote aggregator ads (himalayas ≈ 874, greenhouse ≈ 594, ashby ≈ 364), so the
senior/Director+ band is thin relative to catalogue size. Use it as the cheapest wide-net first pass
(no browser, no auth), not as a substitute for RemoteTed. Two listings arrived with the JD truncated
mid-document at the source (no requirements section) — score those TENTATIVE and re-verify on the
employer site. API contract: `web-data-extraction/references/spa-api-discovery-js-bundle-2026-08-21.md`.

### SOURCES ADDED 2026-10-27 — from LinkedIn roundup posts (live-probed, 2 kept / 6 rejected)

Three LinkedIn feed posts were triaged as potential source lists (activity ids 7520855020108480513,
7517573123769020416, 7515370662652334080). Only two boards survived probing. Master file: `remote_job_portals.md` → TIER 2.

| Portal | Tier | Access | Scan approach |
|--------|------|--------|---------------|
| `dailyremote.com` | 2 | direct curl (200, server-rendered) | Work-anywhere lane: `/remote-worldwide-jobs?search={kw}`; default US lane: `/remote-jobs?search={kw}`. Parse `<article>` → `h2 a`, 30/page. **Company and Apply URL are premium-gated** (`[Hidden Company]`, apply → `/get-started`) — use as triage, then recover the employer by title search |
| `jobspresso.co` | 2 | direct curl | `/?s={kw}`; detail page JSON-LD `JobPosting` carries full `description` + `hiringOrganization` + **`applicantLocationRequirements`** (exact work-auth country list). Read that field before scoring — it is the cheapest legal gate available |
| `skipthedrive.com` | 2 (low) | direct curl | `/?s={kw}`, 20/page, company + salary + age on the card. US-salary skew and 30+ day stale ads — scan only when volume is needed |

**Rejected, do not re-probe:** underdog.io (signup-gated marketplace), aijobs.ai (IC/engineer skew), remotejobs.ninja
(`?q=` works, creative-skew, ~4 director hits), trulyremote.co / trulyremotework.com (search not honoured),
dynamitejobs.com (SPA, search param ignored). Also note post 7515370662652334080 was a bare 15-name list whose
boards are already in the master file or already dead; post 7517573123769020416 was not a source at all but a
single junior US ad (LiveGirl Program Operations Manager, $63–68k — below profile, US-only).

#### Roundup-post triage rule — HTTP 200 is not a live job board

A "N platforms that actually get you hired" post is a claim list, not a source list: decide it by live probing
every domain (one ~20 s parallel pass), never by the post's framing. **Read the `<title>` of each response,
not its status code** — parked domains answer 200 with `Redirecting…` or `is for sale`, and expired domains get
re-registered as gambling/casino SEO pages in another language. A hijacked domain passes any status-only or
body-size check. `scripts/roundup_domain_probe.py` runs the whole pass in one call (status, final URL, byte
size, `<title>`, senior-title count per domain) — run it, then judge. Also read the comment thread: on these
posts it routinely contains readers who checked the links themselves and found dead or half-built sites, which
is faster confirmation than probing every long-tail domain.

Verified reject list (probed live — do not re-probe): `remotehub.io` (hijacked, now a Korean casino site),
`goremote.io` (domain for sale), `remotejobsclub.com` (parked redirect), `cloudpeeps.com`, `jobscribe.com`,
`outsourcely.com`, `awesomejobs.io`, `techjobs.com`, `remotebaba.com` (no DNS/connection), `remotejobr.com`
(401 gated). Lane-mismatched by design, skip on sight: `jobs.wordpress.net`, `jobs.laravel.io`,
`rubynow.com`, `jobsinpods.com`, `virtualassistantjobs.com`, `outsourcingjobs.ph`, `simply-communicate.com`.
Already covered here or in the master file: powertofly, remotive, idealist, dynamitejobs, remotejobs.com.
Live but zero senior inventory in 240 KB of static HTML: `remoteworkhub.com`, `remoters.net`; `jobmote.com`
now redirects to Scrums.com software-dev jobs (out of lane).

**`remotewoman.com` is the one board from that round worth retaining.** Live WordPress job board, `?s={kw}`
search returning real Director/Head inventory (Technology Operations Director ×5, Senior Director Ecosystem
Product, Director of Product), and job pages carry JSON-LD `JobPosting` with `hiringOrganization` +
`jobLocation` — so the work-auth gate is readable without opening the employer site. **But it is US-skewed**
(the sampled JD resolved to New Jersey Office of Innovation, "Remote US"). Tier 2 at most; never rank it above
the Tier-0 Serbia-viable aggregators, which already cover this pool with the location filter applied for free.

### TIER 0E — JOBICY JSON API (added 2026-10-27, verified: discovery + full JD in one call)

```
GET https://jobicy.com/api/v2/remote-jobs?count=50&geo=europe     -> {jobs[], jobCount, nextCursor}
```
No auth, no browser. Each record carries **`jobDescription` (full JD, HTML)** plus `jobGeo`, `jobLevel`,
`jobIndustry`, salary fields — so this source needs **no Camoufox JD fetch at all**. Cursor pagination:
append `&cursor=<nextCursor>`. Measured 2026-10-27: `geo=europe` → 551 unique ads, 40 Director/Head/VP/Chief.
`geo=serbia` also valid. Do **not** rely on `industry=` (exact-match, brittle) or `tag=` (ignored) — filter titles locally.

### TIER 2C — curated impact/AI newsletters (beehiiv)

`impactai.beehiiv.com` — PCDN's "AI for Impact" newsletter (Craig Zelizer), twice weekly,
~30 curated opportunities per issue. Best free feed of UN/INGO/mission-driven AI and digital
roles outside the UN track itself.

| What | How |
|---|---|
| Issue index | `curl https://impactai.beehiiv.com/` — static HTML, newest issue first; issues are `/p/<slug>` |
| Issue body | plain static HTML, **no browser, no auth**; tag-strip and read in one pass |
| Role layout | one block per role: title line, then `Org · Location · comp/term`, then a 1–2 sentence description — parse those three fields, not prose |
| Promo post → issue | a LinkedIn post promoting an issue links via `lnkd.in/<code>` → resolves to the beehiiv root; pick the issue by matching the post's own feature summary against the archive slugs (each slug is that issue's headline in slug form) |

The free issue is the scannable 30. The paid `PCDN Career Digest` (300+ roles/month) is
upsold inside every issue and is not readable from the free page — its existence is not coverage.

**Composition to expect:** development-sector feed, so Director+ density is low and the
recurring winner is the consultancy/lead lane — `Remote, Europe` or `Remote globally` wording on
an AI/product/programme role. One measured issue: 1 live senior consultancy, 1 live senior
IC/lead, 1 senior role already closed, ~27 rows failing level, lane or work-auth. Scan it for
that lane, not for a Director harvest.

### TIER 1B — company-board pass (NO browser, do this first, ~20 s)
Before any browser work, probe the ATS boards of the target companies directly. Each is one
unauthenticated HTTP call — Greenhouse `boards-api.greenhouse.io/v1/boards/{slug}/jobs`, Ashby
`api.ashbyhq.com/posting-api/job-board/{slug}`, Lever `api.lever.co/v0/postings/{slug}?mode=json`.
On the 2026-10-11 run this single pass took 8 of the 11 roles scoring ≥65. Board slugs that resolve:
supabase, canonical, tide, toast, upstart, cloverhealth, ethoslife, motional, purestorage, ionq,
testlio, lokalise, buildkite (GH); oyster, paddle, zapier, sanity, rogo, juicebox, lightfield, opengov,
gitbook, headway, footprint, crux, rula, tenex, zero (Ashby); xsolla, h1, shieldai (Lever).
Always probe with the **API** host — it is the same for every board, EU or not:
`boards-api.greenhouse.io/v1/boards/{board}/jobs`. Only the public job-board UI splits hosts
(`job-boards.greenhouse.io/{board}` vs the EU variant `job-boards.eu.greenhouse.io/{board}`, used by
saas.group and jetbrains), and that distinction matters only when opening a job in a browser.
Full table: `remote_job_portals.md` → TIER 1B.

A board 404 under the company name means a **different ATS**, not an absent vacancy — probe the careers-page HTML for the ATS host before concluding zero openings (rudderstack → Rippling; alteryx → Workday `alteryx.wd108.myworkdayjobs.com/AlteryxCareers`; estuary, questdb, boomi, chainalysis, datavant, crunchbase and healthcatalyst expose no Greenhouse/Ashby/Lever board at all).
Slugs verified additionally: collibra, neo4j, dataiku, singlestore, yugabyte, edb (GH); datafold, percona, deepnote (Ashby); tinybird (Lever).

A board role is not eligible because its title says EMEA — read the JD's own residence clause before counting it (gate stated in **Quality Gates**).

**When the input is a company list ("N data companies hiring" post), probe → shortlist → read full JDs, never score from titles.** Shortlist only the viable lanes (Senior/Director+, Solutions Engineer/Architect, TAM, Partner/Alliances, Enablement, AI adoption); expect most rows to be engineering IC or US-remote, and report a single-digit shortlist — or none — as the headline rather than padding it. The pass, in order:

1. **Probe slug variants.** A zero on one guessed slug proves nothing — probe the concatenated name AND the bare brand token (`fireworksai` → 0 rows while `fireworks` → 100). Slugs still zero across variants use another ATS → report as not-probeable, do not dig.
2. **Two-pass title triage.** The probe's default senior regex misses the commercial IC lanes this shortlist is supposed to catch: run it again with `--all` and grep titles for `solutions|architect|technical account|TAM|partner|allianc|enablement|adoption`, minus DROP words (marketing/people/legal/accounting/finance/junior…).
3. **Batch-fetch the whole shortlist in two calls per company, no browser.** Greenhouse: `?content=true` on the LIST endpoint returns every job's `content` at once (per-job `/jobs/{id}?content=true` works too). Ashby: `posting-api/job-board/{slug}` returns `descriptionPlain` — the full JD — inline for every job. `scripts/board_jd_fetch.py spec.json OUT_DIR` does both from one spec file; add `--clauses` to re-print only the residence/work-auth lines.
4. **Residence gate — three outcomes, all decided by the JD body:** body clause WIDER than the listing location (a London-listed ad requiring only "Based in EMEA") → eligible on the clause; body clause location-bound ("Based in London or able to relocate", "authorization to work in the United States") → exclude; NO clause anywhere in the body → the listing's location field governs (see Quality Gates).
5. **Quota check before scoring.** Partnership/GTM titles can be quota-carrying AE roles — grep the body for `quota` / "own the number"; quota-carrying roles are excluded by the lane rules regardless of how senior the title reads.

### Recommended Scan Strategy (RemoteTed-first — verified 2026-10-01/02)

**Tier 0 — RemoteTed full enumeration (do this first).** Enumerate `/?loc=srb` via load-more, triage by seniority,
reuse cached JDs, fetch only new URLs (4–6 shards), pre-scan, then score manually. See
`references/remoteted-serbia-pipeline-2026-10-02.md`. This single step covers the Serbia-viable pool across
20 upstream sources; the steps below add coverage for what the aggregator misses or labels loosely.

**Then, for each portal in the working list:**

1. **Primary**: Use `web_search_plus` with `provider: "searxng"` — it proxies through SearXNG and bypasses Cloudflare/SPA issues. **WORKED** for: remotive.com, dice.com, simplyhired.com, flexjobs.com, jobgether.com, careervault.io, remote.co, remoterocketship.com
2. **Secondary**: Remotive RSS feed (`https://remotive.com/remote-jobs/feed`) for 34 most recent jobs + **detail page HTML parsing for full JDs** (Role Description section in HTML). **WORKED** — extracted full JDs for 5 senior AI/transformation roles.
3. **Tertiary**: Direct browser for portals that specifically need it (rarely works)
4. **Query template**: `site:{portal} remote "director" OR "head" OR "VP" "AI" OR "digital transformation" OR "telecom"`
5. **Remotive detail page extraction**: Parse HTML for `Role Description` section — full JD available in rendered HTML (not JSON-LD on detail pages).
6. **Jobgether detail page extraction via Camoufox**: Jobgether blocks direct curl (403 Forbidden) but **Camoufox browser works** — navigate to the offer URL, then extract via `browser_console(expression='document.body.innerText')`. The full JD is rendered in the page. This is the most reliable way to get full JDs from Jobgether.
7. **SearXNG DuckDuckGo CAPTCHA fallback**: When SearXNG returns 0 results due to DDG CAPTCHA, fall back to direct portal APIs (Remotive API, Remotive RSS) and Camoufox browser for Jobgether. Do NOT rely on SearXNG alone — it may silently return empty results.

## Search Keywords (Priority Order)
```python
SENIOR_KEYWORDS = [
    # C-level / VP / Director
    "chief operating officer", "chief technology officer", "chief ai officer",
    "chief transformation officer", "chief digital officer", "chief product officer",
    "vice president operations", "vice president engineering", "vice president ai",
    "vice president product", "vice president technology", "vp operations", "vp engineering",
    "director operations", "director engineering", "director ai", "director product",
    "director technology", "director digital transformation", "director infrastructure",
    "director platform", "director devops", "director architecture", "director solution",
    "head of operations", "head of engineering", "head of ai", "head of product",
    "head of platform", "head of infrastructure", "head of devops", "head of architecture",
    "group director", "senior director", "managing director",
    # AI/ML specific
    "ai director", "ml director", "machine learning director", "ai product director",
    "ai platform director", "ai enablement director", "ai transformation director",
    # Telecom/Infra specific
    "director infrastructure", "director network", "director connectivity",
    "director telecom", "director isp", "director data center",
    # FinTech/Payments
    "director payments", "director fintech", "director banking",
    # Operations/Transformation
    "director business operations", "director revenue operations", "director revops",
    "director strategy", "director transformation", "director change",
]
```

## Workflow — DAILY RUN (RemoteTed-first, verified pipeline)

This is the operating workflow for the daily run. Steps 1–6 are mechanical and may be scripted.
**Step 7 must be manual** — see Scoring Mandate below.

### Daily Phase D1: Enumerate RemoteTed (background, ~25–30 min)
Crawl root `/?loc=srb` with the `Prikaži još` load-more loop; extract incrementally every 10 clicks.
Launch as a background process with completion notification; do not poll.
The crawler imports `camoufox` **in-process**, so it needs no 9377 server (that server serves the
`browser_*` tools only) — but the interpreter that launches it must have the package installed. Run
`python3 -c 'import camoufox'` first and launch with the interpreter that passes.

Launch the three Tier-0 pulls together — they are independent and each registers its own completion
notification. RemoteTed is the long pole (~25–30 min); `scripts/mojcvsmart_fetch.py` and the Jobicy pull
finish in minutes and need no browser, so their inline JDs are already on disk when the crawl lands.
→ `all_srb_jobs.json` (~3,800–5,400 ads depending on the week; verify only that the load-more control was exhausted, never that the count is "high enough") + `prev_all_srb_jobs.json` copied from the previous run's snapshot.

### Daily Phase D2: Diff against yesterday
```python
added   = [u for u in new if u not in prev]     # new ads
removed = [u for u in prev if u not in new]     # expired / gone
```
Report both. Churn is ~5%/day. The diff is how genuinely new matches (e.g. the only IRU-negotiation ad
in the whole pool) are caught the day they appear.

### Daily Phase D3: Triage by seniority
Exclusions first (intern/junior/assistant/sales-rep/CNA-type), then:
T1 = chief/CTO/CIO/COO/CEO/VP/Head-of/Director/glavni · T2 = director/principal/executive/partner ·
T3 = manager/lead/senior/architect/consultant, gated by domain regex.

### Daily Phase D3.5: Title-lane funnel + new-vs-tracked gate (before ANY JD fetch)

Seniority triage alone is far too wide to fetch from: a 5,359-ad pool produced T1 = 155 and T2 = 410, and
most of those carried correct senior keywords while being marketing, sales, finance, HR or healthcare roles.
Intersect seniority with the CV's operating lanes and subtract the off-lane families **at title level** first —
565 targets collapse to ~63, which is the difference between one short Camoufox pass and half an hour of
fetching JDs nobody will score.

```python
LANE = re.compile(r'(?i)(operations?|operacij|transformation|transformacij|infrastructure|infrastruktur|'
                  r'telecom|telekom|network|mre[zž]|platform|digital|technology|tehnolog|engineer|in[zž]enjer|'
                  r'architect|arhitekt|\bAI\b|artificial|machine learning|\bdata\b|podat|\bICT\b|\bIT\b|'
                  r'delivery|solution|innovation|systems?\b|cloud|devops|security ops)')
SEN  = re.compile(r'(?i)(director|head of|vp\b|vice president|chief|cto|coo|cio|principal (solutions|architect))')
DROP = re.compile(r'(?i)(data partner|co-?founder|talent|recruit|people|\bHR\b|marketing|growth|sales|revenue|'
                  r'finance|accounting|actuar|legal|compliance|regulatory|design|brand|content|SEO|social|'
                  r'affiliate|communications?|public relations|events?|travel|supply chain|procurement|clinical|'
                  r'medical|health|principal (software|backend|frontend|fe|ml|linux|c\+\+|streaming|platform|'
                  r'infrastructure|applied research|engineer)|staff engineer|customer success|account director|'
                  r'executive search|quant)')
keep = [j for j in T1 + T2 if LANE.search(j['title']) and SEN.search(j['title']) and not DROP.search(j['title'])]
```

**Then dedupe against the tracker before calling anything "new".** Grep `REMOTE_VACANCIES_TRACKER.TXT`
for the company and read the row — the same ad returns every run under a different aggregator id, and the
aggregators re-list each other (a RemoteTed card and a mojCVSmart row are routinely the same vacancy).
Dedupe on `(company, title)` and check the tracker; reporting an already-scored role as a fresh find is a
defect the user reads as sloppy. On one pool this gate killed five attractive "finds" that were already
in the tracker at 71–80.

**Dedupe across the Tier-0 sources before building the fetch list — not only against the tracker.** The
cheap aggregators re-list each other, so one vacancy arrives as a RemoteTed card, a mojCVSmart row and a
Jobicy record under three different ids. Merge on `(normalized company, normalized title[:34])` and keep
the source list per row: one merged pool (3,847 RemoteTed + 2,919 mojCVSmart + 460 Jobicy) collapsed to 74
unique candidates, five of which were cross-source duplicates that would otherwise have been fetched and
scored twice. Prefer the copy that already carries the JD inline — mojCVSmart `description`, Jobicy
`jobDescription` — and spend the Camoufox pass only on rows whose sole copy is a RemoteTed card.

### Daily Phase D4: Fetch JDs (reuse cache, 4–6 shards)
Map `url -> cached file` from the previous run; copy hits, fetch only misses with Camoufox.
Expect ~90% cache hit rate after day 1. Shard as `targets[i::N]` for parallel fetch.

On a **cold start** (no prior `targets_indexed.json` / empty `jds/`) there is no cache, so fetch only the
D3.5 lane-funneled set — never every T1+T2 row. Fetching the unfiltered senior pool is an hour of Camoufox
for ads that will not be scored, and the aggregator APIs already carry most of those JDs inline.

### Ready-made scripts
All eight pipeline stages are stored in this skill under `scripts/` (verified compiling, 2026-10-02):

| Stage | Script |
|---|---|
| D1 enumerate (~4,500 ads) | `scripts/remoteted_crawl.py` |
| D3 seniority triage | `scripts/remoteted_triage.py` |
| D3 build target list | `scripts/remoteted_build_targets.py` |
| D4 reuse cached JDs | `scripts/remoteted_reuse_cache.py` |
| D4 fetch missing JDs (shard-aware) | `scripts/remoteted_fetch_jds.py` |
| D5 hard filters + language pre-scan | `scripts/remoteted_prescan.py` |
| D6 rank for attention (no scoring) | `scripts/remoteted_rank.py` |
| D7 compact JD dossier for manual scoring | `scripts/remoteted_dossier.py` |

Run them from a working directory that holds the JSON state (`all_srb_jobs.json`, `targets_indexed.json`, `jds/`).`remoteted_prescan.py` and `remoteted_rank.py` glob `jds/n*.txt` — namespace each run's JD files or point the glob at the current id list, so a previous run's files are not re-counted.

Separate from the RemoteTed pipeline: **`scripts/ats_board_probe.py`** — bulk-probes a list of company
names across Greenhouse / Ashby / Lever and prints per-board counts plus senior-filtered titles. Run it
when the input is a "list of N companies hiring" post. Such posts are COMPANY TARGETS, not job boards and
not a vacancy roundup, so the per-vacancy link loop does not apply; this one call proves which of the
companies actually carry live senior roles — most turn out US-only.

**`scripts/mojcvsmart_fetch.py`** — the whole mojCVSmart Tier-0 pull in one resumable run: sequential
paging, page-level 500 retry with backoff, resume from the rows already on disk, coverage assertion against
`total`, output `mojcvsmart_jobs.json`. Run it before any browser work; it is the cheapest enumeration in
the list.

### Daily Phase D5: Pre-scan (deterministic only)
Hard filters (internship / below-P3 / nationals-only / Ukraine) + mandatory language pre-scan.
Expect ~120 hard-flagged and ~25 language-flagged per run.

### Daily Phase D6: Rank for attention
Identify and order candidates by domain-cap-weighted overlap + seniority. This is **identification only** —
it must never assign a compatibility score.

### Daily Phase D7: Score MANUALLY (never batch)
Score each candidate one at a time, full JD against `~/CV_REPOSITORY_DATABASE.md`,
using `new-scoring-engine` V6.0.0 (7 parameters, 100-point scale, confidence per parameter).
Scripts may enumerate, fetch, filter, rank — they may **not** assign scores.

### Daily Phase D8: Report
Publish only entries at/above the requested threshold with per-parameter arithmetic, gaps and strengths.
Expected yield: **~8 entries at ≥75 per ~4,500 ads (0.18%)**. A run showing 30+ ≥75 scores means the engine
was applied loosely — re-check against the calibration anchors in `new-scoring-engine` before publishing.

### Phase D9: Write to REMOTE_VACANCIES_TRACKER.TXT (only when asked)
The tracker is `…/WORKDIR/REMOTE_VACANCIES_TRACKER.TXT` — a different file from the UN
sector tracker, with its own format. It uses the **same row layout** as the UN tracker (fixed 135-char
rows, score emoji, sections OPEN / ROLLING / DISCARDED / ROSTER, table-only), so the safety rules in the
`tracker-file-format` skill apply in spirit, but the authoritative spec for THIS file, with the exact
reverse-engineered row builder, section layout and write procedure, is
**`references/remote-tracker-write.md`** — read it before ANY write.

Non-negotiables: backup first; the tracker file is **newline-terminated** (split on `"\n"`, never
`splitlines()`, or the trailing `""` is lost); rebuild existing rows and **assert they are byte-identical**
to the originals before writing; write once with `Path().write_text()`.

---

## Portal Sweep Detail (non-RemoteTed portals)

Phases 0–6 for the broader portal sweep — SearXNG query template, per-portal JD extraction,
paywall/Cloudflare handling, P3/P6/P7 scoring rules, tracker file format, rate limiting:

**See `references/legacy-portal-workflow.md`.**

## Configuration

### Required Files
- `~/CV_REPOSITORY_DATABASE.md` — candidate profile
- `~/Downloads/DATA_REPOSITORY/WORKDIR/remote_job_portals.md` — portal list

### Required Skills (auto-loaded)
- `new-scoring-engine` — V6.0.0, 7-parameter/100-point, manual scoring (supersedes vaccancy-compatibility-scoring-engine V5)
- `scrapling` — fast HTTP scraping fallback
- `camoufox-browser` — stealth browser for JS portals
- `browser-automation-strategy` — browser selection logic

### Environment
- Camoufox server: start/recovery procedures live in the `camoufox-ops` skill. Quick form when the
  launchd agent is not available: run
  `cd /opt/homebrew/lib/node_modules/camofox-browser && CAMOFOX_PORT=9377 node dist/src/server.js`
  as a background process, then confirm with `curl -s http://localhost:9377/health`.
  **No CLI tab-seed step is needed before using the Hermes `browser_*` tools** — `browser_navigate`
  triggers the lazy browser launch itself, so the health line still reading `browserConnected:false,
  poolSize:0` is not a fault. Seed with `camofox open` only when driving the server from the CLI.
- Python: use **`/usr/local/bin/python3.13`** — the only interpreter on this box with the `camoufox`
  package. System `python3` (3.14) and Homebrew `python3.13` both fail `import camoufox`, so the
  in-process crawler and JD fetcher must be launched with that path.
- Browser: Camoufox (primary), fallback to Scrapling for static pages

## Usage

### Manual Run
```bash
# In Hermes terminal
# Load skill and run
skill_view(name='remote-vacancies-search')
# Follow workflow phases manually or use execute_code for automation
```

### Cron Job (Daily 6 AM)
```yaml
# config/cron/remote-vacancies-search.yaml
schedule: "0 6 * * *"
prompt: |
  Run the remote-vacancies-search skill:
  1. Scan all portals in remote_job_portals.md (excluding LinkedIn)
  2. Find senior/Director+/C-level remote vacancies
  3. Score manually with new-scoring-engine V6.0.0
  4. Update REMOTE_VACANCIES_TRACKER.TXT with color coding + source column
  5. Limit LLM API calls to max 20 per minute
  6. Deliver results via Telegram
deliver: "telegram"
skills: ["remote-vacancies-search", "new-scoring-engine", "scrapling", "camoufox-browser"]
model: {model: "openrouter/anthropic/claude-sonnet-4", provider: "openrouter"}
```

### Remotive Detail Page Extraction (Discovered 2026-06-28)
- **RSS Feed**: `https://remotive.com/remote-jobs/feed` — returns 34 most recent jobs with title, company, location, URL, category, pubDate
- **Detail Page HTML**: Full JD accessible in rendered HTML under `Role Description` section
- **Extraction method**: Fetch detail page HTML, search for `Role Description` string, extract content until next major section (`Qualifications`, `Requirements`, `Benefits`)
- **No JSON-LD on detail pages**: Only Organization and WebSite schemas present
- **Sample URLs**:
  - `https://remotive.com/remote/jobs/artificial-intelligence/head-of-internal-technology-ai-4714861`
  - `https://remotive.com/remote/jobs/product/senior-director-ai-digital-procurement-transformation-4306738`
  - `https://remotive.com/remote/jobs/artificial-intelligence/director-ai-transformation-management-4357144`
  - `https://remotive.com/remote/jobs/artificial-intelligence/director-ai-transformation-business-operations-5054128`
  - `https://remotive.com/remote/jobs/artificial-intelligence/director-ai-transformation-4783513`

### remote.co
- Search: `https://remote.co/remote-jobs/search?search={keyword}`
- Job cards: `a[href*="/job-details/"]`
- Detail page: Full JD in `main` element

### flexjobs.com
- Search: `https://www.flexjobs.com/search?search={keyword}&location=remote`
- Job cards: `h3 a[href*="/publicjobs/"]`
- Detail page: Paywalled; extract from search result snippet

### remoterocketship.com
- Search: `https://www.remoterocketship.com/?page=1&sort=DateAdded&jobTitle={keyword}`
- Job cards: `button` elements with job data in text
- Detail page: `/publicjobs/company/{company}/jobs/{slug}/`

### remotive.com
- Categories: `/remote-jobs/management`, `/remote-jobs/executive`, `/remote-jobs/operations`, `/remote-jobs/artificial-intelligence`
- Job cards: `a[href*="/remote-jobs/"]` in job list
- Detail page: Full JD accessible

### remotejobs.io
- Search: `https://www.remotejobs.io/search?searchkeyword={keyword}`
- Job cards: `h2 a[href*="/jobs/"]`
- Detail page: Full JD in `main`

### weworkremotely.com
- Categories: `/categories/remote-executive-jobs`, `/categories/remote-management-and-finance-jobs`
- Job cards: `li a[href*="/remote-jobs/"]`
- Detail page: Full JD accessible

### workingnomads.com/jobs
- Search: `https://www.workingnomads.com/jobs?search={keyword}`
- Job cards: `.job-title a`
- Detail page: Full JD accessible

### simplyhired.com
- Search: `https://www.simplyhired.com/search?q={keyword}&l=remote`
- Job cards: `article` with job data
- Detail page: Full JD accessible

### virtualvocations.com
- Search: `https://www.virtualvocations.com/jobs/q-{keyword}/c-information+technology`
- Job cards: `h2 a[href*="/job/"]`
- Detail page: Full JD accessible (after Cloudflare)

## Error Handling & Retry Logic
- **2026-08-21 session lessons:**
  - SearXNG can be fully down ("All providers failed") — `web_search_plus` with auto-routing (Serper) is a working fallback; `provider: "searxng"` returned errors all session.
  - Ashby boards: no orgId/API needed — `curl https://jobs.ashbyhq.com/{slug}` HTML contains `"title":"..."` JSON strings (RSC payload); extract senior titles with regex directly. Works for elevenlabs, cohere, clickhouse, synthesia, siena.
  - Lever postings API now returns 401 (v1) — use Google search `site:lever.co/{board}` or company careers pages instead.
  - Remotive category pages (`/remote-jobs/management` etc.) return 404 or empty SPA shells — **RSS feed is the only reliable Remotive source**.
  - Careervault.io: Cloudflare challenge does NOT auto-resolve even in Camoufox (multiple re-navigations, 60s+ waits). Use Google/SearXNG snippets or syndicated copies (startup.jobs, dynamitejobs) for the JD instead.
  - BCD Travel careers (jobs.bcdtravel.com, SuccessFactors) is curl-friendly — direct JD extraction works.
  - Greenhouse boards remain the most reliable ATS source (content=true gives full JDs).
  - Camoufox may be broken by stale profiles after binary update — see camoufox-browser skill "Camoufox binary updated but profiles stale" section for the exact fix (delete ~/.camofox/profiles/* older than current version.json, restart server).
- Browser navigation timeout: 60 seconds
- Retry failed portal: 2x with 30s delay
- Camoufox crash: restart server, continue from last portal
- Rate limit hit: exponential backoff (2s, 4s, 8s)
- Missing JD: score from snippet, flag as `SNIPPET_ONLY`

## Quality Gates
- Minimum 5 portals scanned per run
- Minimum 10 jobs deep-scored per run
- Tracker file must have ≥30 entries total (cumulative)
- All scores must include full arithmetic breakdown
- Source column must be populated for every entry
- US-only roles flagged with `WORK_AUTH_RISK` and P6=0
- **A board's location label is not an eligibility grant.** Aggregators tag roles "Remote in EMEA" /
  "Remote, Europe" far more loosely than the JD body, which routinely narrows the permitted residence
  (observed: a "Remote in EMEA" ad whose JD allowed only USA, UK or Poland). Read the JD's own
  location/eligibility clause before scoring — a title-level EMEA tag never substitutes for it.
  **The error runs both ways:** the same boards also over-restrict, tagging a globally-remote
  consultancy `USA Only` when the JD body opens `remote globally — preferred time overlap with US
  time zones`. A country tag that would exclude a role is a reason to open the body, never a reason
  to drop the role unread. **And silence is not an opening:** when the JD body carries no
  residence/work-authorisation clause at all, the listing's own location field governs — an absent
  clause never widens a London- or US-located role.
- **A newsletter or aggregator pick is not a live vacancy.** Curated digests are assembled days
  before send and are not re-checked at publish, so a role can appear in an issue after its own
  deadline has already passed. Verify every shortlisted role against the employer's own ATS before
  calling it open, and report the deadline separately from the listing date.
- **A withdrawn posting still answers HTTP 200.** Jobvite (`jobs.jobvite.com/{board}/job/{id}`)
  returns a normal 200 whose body reads `The job listing no longer exists.` — status code, body
  size and a rendered title all pass while the vacancy is dead. Test liveness on the ATS's own
  terms: grep the body for that string **and** check the role against the board's current Open
  Positions list; an entry absent from the live board is withdrawn no matter what the old URL
  still serves. **Before invoking this rule, re-check the job id against a fresh board listing:**
  a by-id lookup with one mistyped digit returns a valid JSON of null fields, not an error, and
  reads exactly like a withdrawal. When the employer page is gone but a syndicated mirror
  (jobvoyage, opportunitiesfeed, an aggregator copy) still carries the full JD, recover the JD
  from the mirror, score it and label both the mirror and the withdrawal — the fit score stays
  useful for the record while the decision is `DO_NOT_PURSUE`.

## Version History
- v2.2.4: Company-list pass hardened into a five-step procedure: slug-variant probing (a zero on one
  guessed slug is not evidence), a second `--all` + lane-grep triage pass so the commercial IC lanes
  are not missed by the senior-only regex, two-call batch JD fetching (Greenhouse list `?content=true`,
  Ashby `descriptionPlain` inline) via the new `scripts/board_jd_fetch.py` with a `--clauses` mode for
  residence lines, a three-outcome residence gate, and a quota-language body check for Partnership/GTM
  titles. Quality Gates gained: "silence is not an opening" (no residence clause in the body = listing
  location governs) and job-id verification before invoking the withdrawn-posting rule (a mistyped id
  returns null fields, not an error).
- v2.2.3: Corrected the RemoteTed pool-size claim — the ad total moves materially run to run (5,291 → 3,847
  in three days) and is not a completeness signal; the exhausted `Prikaži još` control is. D1 now launches
  the three Tier-0 pulls concurrently, and D3.5 dedupes across the Tier-0 sources, not only against the tracker.
- v2.2.2: Added TIER 2C — curated beehiiv newsletters (`impactai.beehiiv.com`), the cheapest
  development-lane feed (static HTML, no auth, ~30 roles/issue) and its composition calibration.
  Quality Gates gained two rules: an aggregator country tag that excludes a role is a cue to read
  the JD body (they over-restrict as well as over-grant), and a newsletter pick is not a live
  vacancy — check the employer ATS before calling it open.
- v2.2.1: Added the roundup-post triage rule — probe every domain and read its `<title>`, because a parked or
  hijacked domain answers HTTP 200 (one roundup's `remotehub.io` had become a casino site). Logged that round's
  verified reject list, retained `remotewoman.com` as a US-skewed Tier 2 board with readable JSON-LD
  `jobLocation`, and shipped `scripts/roundup_domain_probe.py` for the one-call probe pass.
- v2.1.2 (2026-10-27): Cold-start rule — with no JD cache, fetch only the D3.5 lane-funneled set (565 senior targets → ~63), never the whole T1+T2 pool. Corrected pool/runtime figures (5,359 ads, ~25–30 min). Tracker-write reference gained two pitfalls: the ROLLING block's trailing separator must be parsed out and re-emitted verbatim, and section counts must be recomputed from the output rows (a stale index offset wrote `Discarded: 9` for five rows).
- v2.1.1 (2026-10-27): Added the title-lane funnel (seniority ∩ lane − off-lane families) that cuts a 565-role T1+T2 pool to ~63 fetch targets, and the mandatory tracker dedupe gate before anything is called new. Corrected the mojCVSmart paging rule: deep pages 500 even on a fully sequential pull, so retry per page and resume; ~98% coverage is complete. Shipped `scripts/mojcvsmart_fetch.py` (resumable, asserts coverage).
- v2.2.0 (2026-10-27): Added TIER 0E Jobicy JSON API — the only source returning the full JD inline with the listing (no browser, no detail fetch), 551 Europe ads / 40 senior measured. Also logged the two LinkedIn "job websites" infographics: 107 + 75 domains checked, everything else already covered, gated (Catalant/BTG/Consultport/Movemeon), Cloudflare-blocked duplicates (Adzuna/Jooble/Lensa/Talent), development-lane field roles (ReliefWeb/Devex — belong to the UN track), or irrelevant niches.
- v2.1.0 (2026-10-27): Added TIER 2 roundup boards from three LinkedIn posts — DailyRemote (work-anywhere lane, premium-gated employer) and Jobspresso (JSON-LD `applicantLocationRequirements` as exact work-auth gate, low volume); SkipTheDrive low priority. Logged six rejected boards so they are not re-probed.
- v2.0.1: Corrected eligibility criteria — UK/US are sponsorship-required (Czech passport covers EU/EEA/CH only); commercial senior IC lanes (SE/TAM/partner/enablement) explicitly not excluded. Added the company-list procedure (probe → shortlist → full JD via board API) and the "board 404 = different ATS, not no vacancy" rule.
- v2.0.0 (2026-10-02): RemoteTed added as **Tier 0 primary source** (Serbia-viable aggregator, ~4,500 ads, 20 upstream sources). Added the verified 8-phase daily pipeline (D1 enumerate → D8 report) with expected yield calibration (~8 entries ≥75 per ~4,500 ads). Corrected scoring engine to new-scoring-engine V6.0.0 (was stale V5/7-param reference). Shipped 8 working pipeline scripts under `scripts/`. Moved legacy phase 0–6 detail to `references/legacy-portal-workflow.md`; added `references/remoteted-serbia-pipeline-2026-10-02.md`.
- v1.2.0 (2026-06-29): SearXNG DDG CAPTCHA fallback lessons.
- v1.1.0 (2026-06-28): Major update based on live scan of 34 portals. Corrected portal list (14 working, 16 dead). Changed primary scan method from browser to SearXNG meta-search. Added reference file with access patterns. Fixed workflow to reflect SPA/Cloudflare realities.
- v1.0.0 (2026-06-28): Initial creation based on live scanning of 12 portals, 30 deep-scored vacancies