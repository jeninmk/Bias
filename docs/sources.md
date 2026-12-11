# Source catalog

What each source contributes, and how to get access. Honest version:
**X and TikTok APIs are gated; resale sites block scraping; WGSN
and Heuritech are paid B2B. Pinterest is now live via the Trends
API.** That is why v1 runs on
curated seed data and manual entry, and why the collectors in
`src/collectors/` are stubs with access notes instead of live
integrations.

Status key: **live** (implemented), **rss** (free feed, implementable
now), **gated** (needs application/approval), **paid** (subscription),
**manual** (human entry only).

| # | Source | Category | Contributes | Access | Status |
|---|---|---|---|---|---|
| 1 | TikTok | tiktok | Trending hashtags, captions, comments; keywords, colors, patterns; engagement velocity | TikTok Research API (gated application) | gated |
| 2 | X / Twitter | twitter | Hashtags, mentions, quote posts; sentiment around runway looks | X API v2 (paid Basic tier) | gated |
| 3 | Instagram | instagram | Reels, hashtags, influencer posts | Instagram Graph API (approved app) | gated |
| 4 | Pinterest | pinterest | Pinterest Trends search terms: weekly search-volume index per keyword, used as a per-term heat index | Pinterest API v5 Trends endpoint (`GET /v5/trends/keywords/{region}/top/{trend_type}`), scope `user_accounts:read`; Trial access is enough (2 trends calls + 1 token refresh per run, far under 1,000/day) | live (Pinterest) |
| 5 | Resale demand: Depop, ThredUp, Vinted, Poshmark, eBay, Grailed | resale | Search keywords, listing counts, sold prices, sell-through velocity — the demand signal people put money behind | eBay Browse API (approved app); Depop/ThredUp/Vinted block scraping | manual + eBay |
| 6 | Runway: Vogue Runway, NY/London/Milan/Paris fashion weeks | runway | Look counts per attribute — the earliest authority signal | Public pages; Tagwalk (licensed) | manual |
| 7 | Editorial: Vogue, ELLE, Harper's Bazaar, BoF, WWD, Hypebeast, Highsnobiety, The Cut, Who What Wear | editorial | Article frequency and framing — the mainstreaming signal | RSS feeds (free) | rss |
| 8 | Color authority: Pantone Color of the Year, Pantone Fashion Color Trend Report, WGSN | color-authority | Seasonal palettes; strongest early signal for colors | Pantone public reports; WGSN paid subscription | manual |
| 9 | Search: Google Trends, Pinterest Trends | search | Keyword interest over time, intent that precedes buying | No official API; collector calls the Trends website endpoints directly (no pytrends) | live (Google Trends) |
| 10 | Retail new-in: Zara, H&M, ASOS, SSENSE, Net-a-Porter, Shopbop | retail | New-arrival attributes and sell-out speed — commercial confirmation | No public API; scraping against ToS | manual |
| 11 | Lyst Index | lyst | Quarterly hottest brands and products | Public quarterly report | manual |
| 12 | Celebrity and street style | celebrity | Red carpet and street-style sightings | Public RSS feeds in the source registry, filtered to person-wearing-a-look articles | live (celebrity RSS) |
| 13 | Reddit: r/femalefashionadvice, r/streetwear, r/fashion | reddit | Discussion volume and sentiment; enthusiast early adoption | Reddit API free tier (rate-limited); subreddit RSS | rss |
| 14 | Music and festival culture | music | Festival outfits, music-video styling; a trend accelerant | No public API | manual |
| 15 | YouTube | youtube | Hauls, trend roundups, try-ons; view counts | YouTube Data API v3 (free tier, quota-limited) | live (YouTube) |
| 16 | E-commerce search: ShopStyle, Lyst | ecommerce-search | Shopping-intent search terms, one step from purchase | No public API | manual |
| 17 | Trend services: Tagwalk, Heuritech | trend-service | Runway search data; AI-tagged attributes in social photos | Paid B2B subscriptions | paid |

## What to wire up first

1. **Editorial RSS** — free, stable, no approval. Headlines from
   Vogue, ELLE, BoF, WWD, Hypebeast, Highsnobiety, The Cut, and Who
   What Wear, matched against the synonym map. This alone gives the
   engine a live mainstreaming signal.
2. **YouTube Data API v3** — free tier, one API key. Search a fixed
   keyword list weekly for hauls and trend videos; view counts become
   volume (log-scaled). Implemented: `backend/app/collectors/youtube.py`
   plus `POST /api/ingest/youtube`. One search per tracked keyword
   (25 searches, about 2,500 quota units per run) plus a batched
   `videos.list` call for view counts (1 unit per call).
3. **Google Trends** - free, no key. Calls the Trends website
   endpoints directly (explore, then widgetdata multiline) with the
   standard library only; no pytrends (archived, unmaintained).
   Implemented: `backend/app/collectors/google_trends.py` plus
   `POST /api/ingest/google-trends`. Five keywords per explore
   request (10 API calls per run), daily points bucketed by week,
   volume is a per-term heat index (weekly average divided by the
   keyword's own hottest weekly average). Note the live risk:
   Google rate-limits the widgetdata endpoint for datacenter IPs,
   and Render runs on cloud IPs, so the first live run confirms
   whether Render's IPs get through.
4. **Pinterest Trends API v5** - free, Trial access is enough. Calls
   `GET /v5/trends/keywords/US/top/{trend_type}` for the `growing`
   and `monthly` trend types (2 calls per run), filters the returned
   keywords against the synonym map, and turns each keyword's weekly
   `time_series` (0-100 index) into one observation per (canonical,
   week) with volume as a per-term heat index (weekly index divided
   by the keyword's own hottest weekly index in the last 28 days).
   Implemented: `backend/app/collectors/pinterest.py` plus
   `POST /api/ingest/pinterest`. Auth is OAuth 2.0 Authorization
   Code with a rotating refresh token: Jojo creates a Pinterest
   developer app, requests the `user_accounts:read` scope, does a
   one-time OAuth authorisation to get a refresh token, and sets
   `PINTEREST_APP_ID`, `PINTEREST_APP_SECRET` and
   `PINTEREST_REFRESH_TOKEN` in Render. The collector refreshes the
   token on every run and persists the rotated refresh token in the
   `collector_tokens` DB table, so it stays authorised after the
   first run. Pin search endpoints are NOT used: they cannot search
   public Pinterest by keyword.
5. **Celebrity and street-style RSS** - implemented in
   `backend/app/collectors/celebrity.py` plus
   `POST /api/ingest/celebrity`. Sources live in
   `backend/app/collectors/sources.py`, the registry that also drives
   editorial RSS and is exposed at `GET /api/sources`. Enabled
   celebrity sources are public RSS feeds verified on 2026-12-11:
   Marie Claire, Glamour, Cosmopolitan, Refinery29, Fashionista, Teen
   Vogue, Nylon, Dazed, i-D, and The Zoe Report. Because most are
   general feeds, an article must pass a strict celebrity/outfit
   filter before trend matches count. One article contributes at most
   four observations, with total volume capped at the source authority
   weight. Article provenance is stored separately from scoring rows.
   Hashtag Legend is registered as a disabled candidate: useful
   celebrity coverage, but common RSS paths returned 404 on
   2026-12-11, so Bias does not scrape it.
6. **Reddit RSS** - free per-subreddit feeds for
   r/femalefashionadvice, r/streetwear, r/fashion.
7. **eBay Browse API** - the one automatable resale source. Sold
   listings give real price and sell-through data.
8. **Manual entry habit** - until the gated APIs (TikTok Research,
   X, Pinterest, Instagram) approve access, a weekly 30-minute pass
   over TikTok trends, Depop/Vinted search, and Pinterest Trends,
   logged into the seed file, keeps the data fresh.

## What not to do

- Do not scrape Depop, ThredUp, Vinted, Zara, or H&M. They run bot
  detection and it violates their terms; accounts and IPs get banned.
- Do not rely on pytrends for production: it is an unofficial wrapper
  around Google Trends and breaks without warning.
- Do not pay for WGSN or Heuritech until the free sources are live
  and the engine is validated against a full season of real data.
