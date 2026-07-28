# Remote Jobs Search

Scans 15+ remote job portals for senior/Director+/C-level vacancies in AI, digital transformation, telecom, FinTech, and operations. Uses SearXNG meta-search as primary method, with Camoufox browser and direct curl fallbacks. Scores all vacancies with a 7-parameter compatibility engine.

## Architecture

```
remote-jobs-search/
├── skill/
│   ├── SKILL.md              # Full operational skill (21KB)
│   └── references/           # 3 technical reference docs
│       ├── portal-access-patterns-2026-06-28.md
│       ├── searxng-duckduckgo-captcha-2026-06-29.md
│       └── searxng-setup-2026-06-28.md
├── .gitignore
├── LICENSE
└── README.md
```

## Portals Covered (15 working, 16 dead)

### Working Portals
| Portal | Method | Notes |
|--------|--------|-------|
| remotive.com | RSS feed + HTML detail | Full JDs via `/remote-jobs/feed` + detail page parsing |
| jobgether.com | Camoufox browser | Full JDs via browser_console (body.innerText) |
| dice.com | SearXNG | Listing pages with titles/salaries |
| simplyhired.com | SearXNG | Search results with titles/salaries |
| flexjobs.com | SearXNG | Snippets only (paywall on detail) |
| careervault.io | SearXNG | Search results (Cloudflare on direct) |
| remote.co | SearXNG | Search results with salaries |
| remoterocketship.com | SearXNG | Full JD snippets |
| virtualvocations.com | SearXNG | Titles (Cloudflare on direct) |
| wellfound.com | SearXNG | Titles (login for detail) |
| workingnomads.com | SearXNG | Titles (SPA, no static HTML) |
| bayt.com | SearXNG | Mostly MENA on-site |
| remote.com | SearXNG | Titles |
| reed.co.uk | SearXNG | UK-focused |
| theladders.com | SearXNG | Paywall |

### Dead Portals (16)
weworkremotely.com (Cloudflare), arc.dev (hire-only), powertofly.com (events), workopolis.com (Canada), seek.com.au (geo-blocked), and 11 others with 0 relevant results.

## Search Method Hierarchy

1. **SearXNG meta-search** (PRIMARY) — proxies through SearXNG, bypasses Cloudflare/SPA
2. **Remotive RSS feed** — 34 most recent jobs + detail page HTML parsing
3. **Camoufox browser** — for Jobgether (blocks curl, allows browser)
4. **Direct curl** — for static HTML portals (rarely works)

## Scoring

7-parameter vacancy compatibility engine (max 100):
- P1: Domain/Technical Fit (25)
- P2: Seniority & Experience (15)
- P3: Org Fit (15)
- P4: Education & Credentials (10)
- P5: Language Requirements (10)
- P6: Logistics & Eligibility (10) — US=0, EU/Serbia/WFA=10
- P7: Competitive Realism (15)

Color coding: 🔴 ≥85 APPLY IMMEDIATELY | 🟠 75-84 APPLY | 🟡 65-74 SELECTIVE | 🟢 50-64 REVIEW | 🔵 <50 SKIP

## Hard Filters

- US-only remote → auto-reject (no US work auth)
- On-site only → skip
- Individual contributor roles → skip
- Junior/entry-level → skip

## License

MIT — see [LICENSE](LICENSE)
