# Portal Access Patterns — Lessons from 2026-06-28 Scan (Updated)

## What Actually Works

### Primary: SearXNG Meta-Search (web_search_plus)
The most reliable method. SearXNG proxies requests through its aggregator, bypassing Cloudflare and SPA issues. Returns listing pages with titles, companies, snippets.

**Template:**
```
web_search_plus(query="site:{portal} remote \"director\" OR \"head\" OR \"VP\" \"AI\" OR \"digital transformation\"", count=10, provider="searxng")
```

**Limits:** `low confidence` on many results; need to verify by visiting listings.

**WORKED FOR (2026-06-28 live scan):**
- remotive.com
- dice.com
- simplyhired.com
- flexjobs.com
- jobgether.com
- careervault.io
- remote.co
- remoterocketship.com

### Secondary: Remotive RSS + HTML Detail Page Parsing
- **RSS feed**: `https://remotive.com/remote-jobs/feed` — returns ~34 recent jobs with title, company, location, URL, category, pubDate
- **Detail page HTML parsing**: Full JD accessible in rendered HTML under `Role Description` section. **No JSON-LD on detail pages** (only Organization and WebSite schemas).
- **Extraction method**: Fetch detail page HTML, search for `Role Description` string, extract content until next major section (`Qualifications`, `Requirements`, `Benefits`)
- **Limitation**: Only returns jobs posted to API; no search/pagination
- **Sample URLs tested (all worked):**
  - `https://remotive.com/remote/jobs/artificial-intelligence/head-of-internal-technology-ai-4714861`
  - `https://remotive.com/remote/jobs/product/senior-director-ai-digital-procurement-transformation-4306738`
  - `https://remotive.com/remote/jobs/artificial-intelligence/director-ai-transformation-management-4357144`
  - `https://remotive.com/remote/jobs/artificial-intelligence/director-ai-transformation-business-operations-5054128`
  - `https://remotive.com/remote/jobs/artificial-intelligence/director-ai-transformation-4783513`

### Tertiary: Direct curl (limited portals)
- Some portals return listing HTML that can be parsed with regex
- Dice listing pages return full card HTML with title/company/salary/summary
- Remotive listing pages return JSON-LD per job

## What Doesn't Work

### SPA-Rendered Portals (no static HTML)
- workingnomads.com (Angular)
- jobgether.com (Next.js SPA) — but search results via SearXNG have good snippets
- dice.com (detail pages)
- remote.com (React)
- SimplyHired (client-rendered)

### Cloudflare-Protected
- weworkremotely.com
- virtualvocations.com
- careervault.io
- wellfound.com (partially)

### Paywalled
- flexjobs.com (detail pages)
- theladders.com

### Dead/Empty (0 relevant results for senior AI/DT remote)
arc.dev, powertofly, workopolis, seek.com.au, workster, justremote, gogpac, zuhausejobs, behance, remotehabits, remote-jobs.com, nodesk, idealist, productjobsanywhere, meetfrank, hirewithnear, dribbble

## Dice Specific Pattern
- **Search pages work**: `https://www.dice.com/jobs?q=AI+director+digital+transformation&radius=30&remote=true`
- **Job cards contain**: `aria-label="View Details for {TITLE}"` with GUID href
- **Also in cards**: salary, location, company, 2-line summary
- **Detail pages don't work**: SPA-rendered, "Job Not Found" on direct GUID links (GUIDs expire/are session-specific)

## Remotive API Pattern
- **API**: `https://remotive.com/api/remote-jobs?category={cat}&limit=50` — only returns ~34 same jobs regardless of category
- **Search endpoint**: Does NOT exist (404)
- **Best approach**: RSS feed + per-page HTML detail parsing
- **JSON-LD extraction**: NOT available on detail pages

## Table Formatting Lessons
- **Emoji width is inconsistent** — don't use emoji in fixed-width columns, use text markers (YES/CON/SRT/LOW)
- **Fixed columns need explicit ljust/rjust** — don't rely on string concatenation
- **Truncate long titles** at fixed character count, append ".."
- **Best pattern**: `f"{i:>3} {score:>3} {fit:<3} {t:<40} {src:<10} {co:<18} {sal:<16} {dl:<12} {fl:<7}"`

## Rate Limiting
- SearXNG: No hard limit observed, but batch requests
- Remotive: No rate limit on RSS/API
- Dice: No rate limit on search results
- Browser: 2s delay between page loads, restart Camoufox every 10-15 ops