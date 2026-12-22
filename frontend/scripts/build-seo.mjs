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

const STATIC_ROUTES = ['/', '/colors', '/methodology'];

/** @returns {Promise<string[]>} canonical attribute names, ranked order preserved. */
async function fetchTrendNames() {
	for (const base of apiCandidates) {
		try {
			const response = await fetch(`${base}/api/trends`, {
				headers: { Accept: 'application/json' },
				signal: AbortSignal.timeout(30_000)
			});
			if (!response.ok) continue;
			const payload = await response.json();
			const trends = Array.isArray(payload?.trends) ? payload.trends : [];
			const names = trends
				.map((trend) => trend?.canonical_attribute)
				.filter((name) => typeof name === 'string' && name.trim())
				.map((name) => name.trim().toLowerCase().replace(/\s+/g, '-'));
			return [...new Set(names)];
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

async function main() {
	const names = await fetchTrendNames();
	if (names.length === 0) {
		console.warn('[build-seo] No trends reachable; writing static routes only.');
	}
	const routes = [...STATIC_ROUTES, ...names.map((name) => `/trends/${name}`)];

	mkdirSync(STATIC_DIR, { recursive: true });
	writeFileSync(join(STATIC_DIR, 'sitemap.xml'), buildSitemap(routes));
	writeFileSync(
		join(STATIC_DIR, 'robots.txt'),
		`User-agent: *
Allow: /
Sitemap: ${siteUrl}/sitemap.xml
`
	);
	console.log(`[build-seo] Wrote sitemap.xml (${routes.length} URLs) and robots.txt`);
}

main().catch((error) => {
	// Never fail the build over SEO files; a missing sitemap is better
	// than a missing site.
	console.warn('[build-seo] Failed; skipping:', error?.message ?? error);
});
