/**
 * Build-time SEO files.
 *
 * Runs automatically before `vite build` (npm `prebuild` hook). Fetches
 * the ranked trends list and writes:
 *
 *   - static/sitemap.xml  — home, secondary pages, one URL per trend
 *   - static/robots.txt   — allow everything, point at the sitemap
 *
 * Both files are plain static assets: the Worker serves them as-is (they
 * live outside /trends/*, so no meta injection is needed), and crawlers
 * read them without executing JavaScript.
 *
 * Sources, in order of preference:
 *   PUBLIC_SITE_URL/api/trends  — the live edge-cached snapshot (default)
 *   PUBLIC_API_URL/api/trends   — direct backend (local dev / CI)
 *
 * When every source is unreachable the script still writes both files
 * with the static routes only, so a network outage never breaks the
 * build. Exit code is always 0; failures are logged to stderr.
 */

import { mkdirSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const STATIC_DIR = join(dirname(fileURLToPath(import.meta.url)), '..', 'static');

const siteUrl = (process.env.PUBLIC_SITE_URL ?? 'https://bias.jeninmk.workers.dev').replace(/\/$/, '');
const apiCandidates = [
	...(process.env.PUBLIC_API_URL ? [process.env.PUBLIC_API_URL.replace(/\/$/, '')] : []),
	...(process.env.PUBLIC_SITE_URL ? [] : [siteUrl]) // Default site URL is the edge proxy; only use it if no explicit API was given.
];

const STATIC_ROUTES = ['/', '/colors', '/issues', '/methodology', '/about'];


/** @returns {Promise<Array<{slug: string, name: string, score: number, stage: string, computedAt: string}>>} ranked trends. */
async function fetchTrends() {
	for (const base of apiCandidates) {
		try {
			const response = await fetch(`${base}/api/trends`, {
				headers: { Accept: 'application/json' },
				signal: AbortSignal.timeout(30_000)
			});
			if (!response.ok) continue;
			const payload = await response.json();
			const trends = Array.isArray(payload?.trends) ? payload.trends : [];
			const seen = new Set();
			const list = [];
			for (const trend of trends) {
				const name = trend?.canonical_attribute;
				if (typeof name !== 'string' || !name.trim()) continue;
				const slug = name.trim().toLowerCase().replace(/\s+/g, '-');
				if (seen.has(slug)) continue;
				seen.add(slug);
				list.push({
					slug,
					name: name.trim(),
					score: Number(trend?.score?.trend_score ?? 0),
					stage: String(trend?.stage ?? ''),
					computedAt: String(trend?.computed_at ?? '')
				});
			}
			return list;
		} catch {
			// Try the next candidate.
		}
	}
	return [];
}

function escapeXml(value) {
	return value
		.replace(/&/g, '&amp;')
		.replace(/</g, '&lt;')
		.replace(/>/g, '&gt;')
		.replace(/"/g, '&quot;');
}

function buildSitemap(routes) {
	const today = new Date().toISOString().slice(0, 10);
	const entries = routes
		.map(
			(route) => `  <url><loc>${escapeXml(`${siteUrl}${route}`)}</loc><lastmod>${today}</lastmod></url>`
		)
		.join('\n');
	return `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${entries}
</urlset>
`;
}

/** RSS 2.0 feed of the current ranking — one item per trend, so
 * subscribers get a fresh "issue" whenever the ranking moves. */
function buildFeed(trends) {
	const buildDate = new Date().toUTCString();
	const items = trends
		.slice(0, 12)
		.map((trend) => {
			const pubDate = Number.isNaN(Date.parse(trend.computedAt))
				? buildDate
				: new Date(trend.computedAt).toUTCString();
			return `    <item>
      <title>${escapeXml(`${trend.name} — Trend Score ${trend.score}${trend.stage ? ` (${trend.stage})` : ''}`)}</title>
      <link>${escapeXml(`${siteUrl}/trends/${trend.slug}`)}</link>
      <guid>${escapeXml(`${siteUrl}/trends/${trend.slug}`)}</guid>
      <pubDate>${pubDate}</pubDate>
    </item>`;
		})
		.join('\n');
	return `<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>Bias — The Trend File</title>
    <link>${escapeXml(siteUrl)}</link>
    <description>Fashion trend forecasting: every trend scored 0-100 from live signals, with a projected peak window.</description>
    <language>en-us</language>
    <lastBuildDate>${buildDate}</lastBuildDate>
${items}
  </channel>
</rss>
`;
}

async function main() {
	const trends = await fetchTrends();
	if (trends.length === 0) {
		console.warn('[build-seo] No trends reachable; writing static routes only.');
	}
	const routes = [...STATIC_ROUTES, ...trends.map((trend) => `/trends/${trend.slug}`)];

	mkdirSync(STATIC_DIR, { recursive: true });
	writeFileSync(join(STATIC_DIR, 'sitemap.xml'), buildSitemap(routes));
	writeFileSync(join(STATIC_DIR, 'feed.xml'), buildFeed(trends));
	writeFileSync(
		join(STATIC_DIR, 'robots.txt'),
		`User-agent: *
Allow: /
Sitemap: ${siteUrl}/sitemap.xml
`
	);
	console.log(`[build-seo] Wrote sitemap.xml (${routes.length} URLs), feed.xml, robots.txt`);
}

main().catch((error) => {
	// Never fail the build over SEO files; a missing sitemap is better
	// than a missing site.
	console.warn('[build-seo] Failed; skipping:', error?.message ?? error);
});
