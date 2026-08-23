---
name: remote-vacancies-search
description: Scan remote job portals (excluding LinkedIn) for senior/ Director+/ C-level vacancies compatible with User's CV, score using 7-parameter vaccancy-compatibility-scoring-engine V5.0.0, and produce color-coded tracker with source column.
version: "1.2.0"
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
  - vaccancy-compatibility-scoring-engine
  - scrapling
  - camoufox-browser
  - browser-automation-strategy
---

# Remote Vacancies Search Skill

## Objective
Automated scanning of remote job portals (excluding LinkedIn) to find senior/ Director+/ C-level vacancies compatible with the candidate profile, score them using the full 7-parameter vaccancy-compatibility-scoring-engine, and produce a color-coded tracker file with source attribution.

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
- **Location**: Remote — Serbia, EU/EMEA, Worldwide (Work from Anywhere), UK
- **Exclude**: US-only remote (hard filter — no work auth), on-site only, individual contributor roles

## Portal List (from remote_job_portals.md — EXCLUDING LinkedIn)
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
### Recommended Scan Strategy (2026-06-29 lessons — updated after SearXNG DDG CAPTCHA outage)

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

## Workflow

### Phase 0: Setup & Validation
1. Verify Camoufox server running on `http://localhost:9377`
2. Check API health: `curl http://localhost:9377/health`
3. Validate candidate profile loaded (CV_REPOSITORY_DATABASE.md)
4. Load vaccancy-compatibility-scoring-engine skill
5. Create output directory: `~/Downloads/DATA_REPOSITORY/WORKDIR/`

### Phase 1: Portal Scanning (SearXNG-First Strategy)

**Primary method: SearXNG meta-search** — bypasses Cloudflare/SPA issues by proxying through SearXNG.

For each portal in the working list:

#### 1.1 Search via SearXNG
```python
web_search_plus(
    query=f"site:{portal} remote \"director\" OR \"head\" OR \"VP\" \"AI\" OR \"digital transformation\" OR \"telecom\"",
    count=10,
    provider="searxng"
)
```
This returns real job listings with titles, companies, salaries, and snippets.

#### 1.2 Extract from Search Results
Parse the search result content for:
- Job titles (look for senior keywords)
- Company names
- Salary ranges
- URLs to detail pages
- Posted dates

#### 1.3 For Remotive: Use RSS Feed Directly
```python
# Get RSS feed (34 most recent jobs)
# Then fetch each job's detail page for JSON-LD full JD
```

#### 1.4 For Dice: Parse Listing Page HTML
```python
# Fetch listing page, extract from aria-label attributes
# Pattern: aria-label="View Details for {TITLE}" href="{GUID_URL}"
# Also extract salary, company, location from card text
```

**DO NOT attempt browser_navigate for most portals** — it fails on SPA/Cloudflare sites. Only use browser as last resort for specific high-value targets.

### Phase 2: Full JD Extraction
For each job passing triage:

#### 2.1 Navigate to Detail Page
- browser_navigate to job detail URL
- Wait for content load (networkidle)

#### 2.2 Extract Full JD Text
- Use browser_console: `document.querySelector('main').innerText` or portal-specific selectors
- Save full JD to temporary file for scoring

#### 2.3 Handle Portal-Specific Challenges
| Portal | Challenge | Solution |
|--------|-----------|----------|
| flexjobs.com | Paywall on detail | Extract from search results + public preview |
| virtualvocations.com | Cloudflare | Use Camoufox with stealth; retry with delay |
| careervault.io | Cloudflare | Use Camoufox; try API endpoint if exists |
| wellfound.com | Login required | Skip full JD; score from search snippet only |
| theladders.com | Paywall | Skip; score from search only |

### Phase 3: Full 7-Parameter Scoring
For each job with full JD (or substantial snippet):

#### 3.1 Load Scoring Engine
- Load `vaccancy-compatibility-scoring-engine` skill (V5.0.0)
- Parameters:
  - P1: Domain/Technical Fit (max 25)
  - P2: Seniority & Experience Volume (max 15)
  - P3: Org Fit (max 15) — adapted for private sector
  - P4: Education & Credentials (max 10)
  - P5: Language Requirements (max 10)
  - P6: Logistics & Eligibility (max 10) — CRITICAL: US=0, EU/Serbia/WFA=10
  - P7: Competitive Realism (max 15)

#### 3.2 Apply Scoring Rules
- **P6 Logistics & Eligibility HARD RULES**:
  - US-only remote → 0 (auto-reject)
  - US hybrid/onsite → 0 (auto-reject)
  - Work from Anywhere → 10
  - EU/UK remote → 10 (Czech citizenship)
  - Serbia remote → 10 (residence)
  - Worldwide remote → 8 (assume US-heavy)
- **P3 Org Fit** (adapted for non-UN):
  - Private sector strategic commercial = 8
  - Consulting/Professional services = 8
  - Non-profit/NGO = 7
  - Government = 6
- **P7 Competitive Realism**:
  - Rare intersection (candidate's unique combo) = 13-15
  - Strong match = 10-12
  - Good match = 8-9
  - Generic = 5-7

#### 3.3 Calculate Verdict
| Score | Verdict | Emoji |
|-------|---------|-------|
| ≥85 | APPLY IMMEDIATELY | 🔴 |
| 75-84 | APPLY | 🟠 |
| 65-74 | APPLY SELECTIVELY | 🟡 |
| 50-64 | REVIEW / OPPORTUNISTIC | 🟢 |
| <50 | SKIP | 🔵 |

### Phase 4: Tracker File Generation
Output: `~/Downloads/DATA_REPOSITORY/WORKDIR/REMOTE_VACANCIES_TRACKER.TXT`

Format:
```
========================================================================================================================
REMOTE VACANCIES TRACKER — User (Full JD Scoring via Vacancy-Compatibility-Scoring-Engine V5.0.0)
Generated: YYYY-MM-DD | Sources: [portal list]
Total unique jobs scanned: N | Deep-scored with full JDs: M | New this session: +X
========================================================================================================================

SCORING: 7-Parameter Engine (max 100)
  P1 Domain/Technical Fit (25) + P2 Seniority/Experience (15) + P3 Org Fit (15)
+ P4 Education/Credentials (10) + P5 Language (10) + P6 Logistics/Eligibility (10)
+ P7 Competitive Realism (15) = TOTAL
Priority: Serbia/EU/EMEA remote, Director+/C-level, AI/Telecom/FinTech/Digital Transformation/Operations

LEGEND: 🔴 ≥85 APPLY IMMEDIATELY | 🟠 75-84 APPLY | 🟡 65-74 APPLY SELECTIVELY | 🟢 50-64 REVIEW/OPPORTUNISTIC | 🔵 <50 SKIP

--------------------------------------------------------------------------------------------------------------------------------------------------------
#   Score  Position Title                                         Company                    Location                     Source          Deadline
--------------------------------------------------------------------------------------------------------------------------------------------------------
1    92    Executive Advisor – AI Business Transformation       DATAHEAD                   European Union (Remote)      flexjobs.com    Not specified
...

DETAILED ENTRIES (sorted by score)
========================================================================================================================

1. 🔴 [92/100] Position Title
   Company: Company Name
   Location: Location
   Source: portal.com
   URL: https://...
   Contract: Full-time, $X-Y/yr
   Deadline: Not specified / YYYY-MM-DD
   
   SCORE ARITHMETIC
   P1 (25) + P2 (15) + P3 (8) + P4 (10) + P5 (10) + P6 (10) + P7 (14) = TOTAL: 92
   
   | Parameter                    | Max | Score | Reasoning |
   |------------------------------|-----|-------|-----------|
   | 1. Domain / Technical Fit    | 25  | 25    | Detailed reasoning... |
   ...
   
   FLAGS: HIGH_STRATEGIC_VALUE, WORK_FROM_ANYWHERE, SERBIA_ADVANTAGE, WORK_AUTH_RISK
   VERDICT: APPLY IMMEDIATELY
   TRACKER_WRITE: true
```

### Phase 5: Rate Limiting & API Management
- **LLM API calls**: Max 20 per minute (enforce with sleep/batching)
- **Browser requests**: Max 10 concurrent, 2 second delay between page loads
- **Portal requests**: Rotate portals to avoid rate limits
- **Camoufox**: Restart server every 10-15 operations (known crash issue)

### Phase 6: Output & Cleanup
- Write tracker file
- Save JSON backup: `scored_vacancies_YYYYMMDD.json`
- Log summary to console
- Clean up temporary JD files

## Configuration

### Required Files
- `~/CV_REPOSITORY_DATABASE.md` — candidate profile
- `~vicgoran/Downloads/DATA_REPOSITORY/WORKDIR/remote_job_portals.md` — portal list

### Required Skills (auto-loaded)
- `vaccancy-compatibility-scoring-engine` — unified v7.0.0 scoring (8-param, all tracks)
- `scrapling` — fast HTTP scraping fallback
- `camoufox-browser` — stealth browser for JS portals
- `browser-automation-strategy` — browser selection logic

### Environment
- Camoufox server: `camofox server start` on port 9377
- Python: 3.13+ with uv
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
  3. Score using 7-parameter vaccancy-compatibility-scoring-engine V5.0.0
  4. Update REMOTE_VACANCIES_TRACKER.TXT with color coding + source column
  5. Limit LLM API calls to max 20 per minute
  6. Deliver results via Telegram
deliver: "telegram"
skills: ["remote-vacancies-search", "vaccancy-compatibility-scoring-engine", "scrapling", "camoufox-browser"]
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

## Version History
- v1.1.0 (2026-06-28): Major update based on live scan of 34 portals. Corrected portal list (14 working, 16 dead). Changed primary scan method from browser to SearXNG meta-search. Added reference file with access patterns. Fixed workflow to reflect SPA/Cloudflare realities.
- v1.0.0 (2026-06-28): Initial creation based on live scanning of 12 portals, 30 deep-scored vacancies