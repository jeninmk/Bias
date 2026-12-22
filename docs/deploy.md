# Bias — Deploy guide (v2)

Stack: SvelteKit frontend on a Cloudflare Worker (static assets plus
edge-cached API snapshots), FastAPI backend on Render, PostgreSQL on
Neon, GitHub Actions for scheduled ingestion.
All three hosts have free tiers. Do the steps in order: database
first, then backend, then frontend, then the scheduled job.

## 0. What you need

- A GitHub account with the `jeninmk/Bias` repo (already exists).
- Accounts on Neon, Render, and Cloudflare (create them yourself;
  no account is created by any agent or script here).
- No API keys are needed to deploy. YouTube and eBay keys are
  optional and added later, only in the Render dashboard.

## 1. Database — Neon (PostgreSQL)

1. At [neon.tech](https://neon.tech), create a project (free tier)
   and a database, e.g. `bias`.
2. Copy the connection string. It looks like
   `postgres://<user>:<password>@<host>/<database>?sslmode=require`.
3. Keep it somewhere safe for step 2. Never paste it into chat,
   a file, or the repo.

## 2. Backend — Render (FastAPI)

1. At [render.com](https://render.com), create a **Web Service**
   from the `jeninmk/Bias` repo, branch `main`, root directory
   `backend/`.
2. Or use the `render.yaml` blueprint in the repo root (Render →
   New → Blueprint → select the repo). It declares the free-tier
   web service with the right build and start commands.
3. Build command: `pip install -r requirements.txt`
   Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
4. Set these env vars in the Render dashboard (never in the repo):
   - `DATABASE_URL` — the Neon connection string from step 1.
   - `FRONTEND_ORIGIN` — the Cloudflare Pages URL from step 3
     (set this after the frontend exists; until then the API
     allows only local dev).
   - `INGEST_KEY` — a long random string you generate (e.g.
     `openssl rand -hex 32`). The GitHub Actions job uses the
     same value.
   - Later, when you have them: `YOUTUBE_API_KEY`,
     `EBAY_CLIENT_ID`, `EBAY_CLIENT_SECRET`.
5. Deploy. Note the service URL, e.g.
   `https://bias-api.onrender.com`.
6. Check `GET /health` returns `{"status": "ok"}`. Then seed the
   database once: run the seed script locally with `DATABASE_URL`
   pointed at Neon (see `backend/README.md`), or call the seed
   step from your machine. Render's free tier spins down after
   inactivity, so the first request after a while is slow — that
   is the price of free.

## 3. Frontend — Cloudflare Worker (SvelteKit static build)

The site is **not** on Pages. A Cloudflare Worker serves the static
SvelteKit build (Workers Static Assets with SPA fallback) and adds
three edge behaviors on top, all defined in `frontend/src/worker.js`
and `frontend/wrangler.toml`:

- **Snapshot API** (`/api/*`): allowlisted public GET reads are proxied
  to Render with Workers Cache in front (6 h fresh, 7-day
  stale-while-revalidate). A cron trigger warms every snapshot path
  hourly, so visitors almost never wait for the sleeping Render
  instance. `/api/health` is answered at the edge without touching
  Render.
- **Meta injection** (`/trends/*`): the static shell contains a
  `<!--bias:meta-->` placeholder; document requests get route-specific
  title/description/canonical/OG tags built from the cached snapshot,
  so crawlers and social scrapers see real per-trend metadata despite
  the SPA fallback.
- **Cover image proxy** (`/img/`): magazine-CDN cover photos are
  fetched and cached at the edge for a year, subject to the
  `IMAGE_HOSTS` allowlist. This is not an open proxy — add new cover
  hosts to both `src/lib/trends.ts` and `worker.js` (a unit test
  fails when they drift apart).

Setup:

1. At [dash.cloudflare.com](https://dash.cloudflare.com) → Workers
   & Pages → Create → **import a repository** → connect
   `jeninmk/Bias` (Git-connected Worker build).
2. Settings:
   - Root directory: `frontend/`
   - Build command: `npm run build`
   - Deploy command: `npx wrangler deploy`
   - Node version: 20
   The build runs `scripts/build-seo.mjs` first (npm `prebuild`),
   which fetches the live trends list and writes `sitemap.xml` and
   `robots.txt` into `static/`. If the API is unreachable the build
   still succeeds with static routes only.
3. Runtime vars live in `wrangler.toml` `[vars]`
   (`API_ORIGIN`, `PUBLIC_ORIGIN`) — no dashboard env vars are
   required for the API. To enable analytics, add
   `VITE_CF_BEACON_TOKEN` as a **build variable** (Settings → Build)
   with the token from the Cloudflare dashboard's Web Analytics
   section; without it the snippet is omitted.
4. Deploy. Note the workers.dev URL, e.g.
   `https://bias.jeninmk.workers.dev`.
5. Go back to Render and set `FRONTEND_ORIGIN` to that URL,
   then redeploy the backend so CORS allows the live frontend.

## 4. Scheduled ingestion — GitHub Actions

1. In the repo, go to Settings → Secrets and variables → Actions
   → New repository secret, and add:
   - `BIAS_API_URL` — the Render service URL from step 2.
   - `BIAS_INGEST_KEY` — the same random string you put in
     `INGEST_KEY` on Render.
2. `.github/workflows/ingest.yml` is already in the repo. It runs
   weekly (Sundays 06:00 UTC) and calls
   `POST /api/ingest/rss` with the secret header. You can also run
   it manually from the Actions tab (workflow_dispatch).
3. Check the Actions run log and the backend's `IngestionRun`
   rows to confirm it worked.

## 5. Verify the whole thing

1. Open the workers.dev URL. The home page should list the
   12 seeded trends ranked by score (polka dots at the top).
2. Open a trend detail page; the score breakdown and forecast
   should render. View the page source (or `curl` the URL) — the
   `<head>` should contain trend-specific `<title>`, description,
   canonical, and OG tags injected by the Worker.
3. `GET <workers-url>/api/health` returns `{"status":"ok"}` from the
   edge; `GET <render-url>/health` returns ok from the backend.
4. `GET <workers-url>/sitemap.xml` lists every trend URL;
   `robots.txt` points at it.
5. After the first scheduled ingestion, new editorial observations
   should appear in the database and the scores should move.

## Notes and limits

- Render free tier spins down after ~15 minutes idle. Public reads go
  through the Cloudflare Worker's same-origin `/api/*` snapshot proxy:
  Workers Cache serves the last trend snapshot immediately, refreshes
  it in the background after six hours, and a Worker cron warms the
  snapshot paths every hour, so the cache is at most one hour old.
  Ingest endpoints are not proxied. `/api/health` is answered at the
  edge and never wakes Render.
- If even the hourly-warm cache is not fast enough, keep the Render
  instance awake with a free external pinger (e.g. cron-job.org or
  UptimeRobot) hitting `GET <render-url>/health` every ~10 minutes.
  That removes cold starts entirely — free, and Render tolerates it —
  at the cost of constant free-tier compute usage.
- Neon free tier includes a small amount of storage and compute;
  plenty for this workload.
- If you ever want the frontend on GitHub Pages instead, SvelteKit
  can export a static site and Pages can host it — but Pages is
  static-only, so the backend would still live on Render. The
  security rules do not change: keys stay server-side.
