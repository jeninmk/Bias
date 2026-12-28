/**
 * Bias edge Worker.
 *
 * Three responsibilities, all on Cloudflare's free tier:
 *
 * 1. Static assets: the SvelteKit site is built with adapter-static and
 *    served from Workers Static Assets with SPA fallback.
 *
 * 2. Snapshot API (`/api/*`): the FastAPI backend runs on a free Render
 *    instance that sleeps after inactivity. Trend rankings only change
 *    when ingestion runs, so public read endpoints are served through
 *    this Worker and cached by Workers Cache. A visitor gets the last
 *    snapshot immediately; after the fresh window, Cloudflare serves
 *    that snapshot while refreshing it in the background. Only public
 *    GET reads are proxied: ingest endpoints are deliberately not
 *    exposed. `/api/health` is answered at the edge without waking
 *    Render at all.
 *
 * 3. Per-route meta injection: the static build serves the same HTML
 *    shell for every route (SPA fallback), which leaves crawlers and
 *    social scrapers with one generic <title>. The shell contains a
 *    `<!--bias:meta-->` placeholder; for document requests the Worker
 *    replaces it with route-specific title, description, canonical,
 *    and Open Graph tags built from the cached trend snapshot. Humans
 *    get the same treatment client-side via <svelte:head>.
 *
 * 4. Cover image proxy (`/img/`): magazine CDNs serve the cover photos
 *    and sometimes block cross-site hotlinking or disappear. The
 *    frontend routes cover URLs through this proxy, which caches them
 *    at the edge for a year. Only hostnames in IMAGE_HOSTS are fetched.
 *    this is not an open proxy.
 */

/** @typedef {{ API_ORIGIN?: string, PUBLIC_ORIGIN?: string, ASSETS: { fetch: (request: Request) => Promise<Response> } }} WorkerEnv */

const DEFAULT_API_ORIGIN = 'https://bias-api-t76p.onrender.com';
const DEFAULT_PUBLIC_ORIGIN = 'https://bias.jeninmk.workers.dev';
const FRESH_SECONDS = 6 * 60 * 60;
const STALE_SECONDS = 7 * 24 * 60 * 60;
const META_PLACEHOLDER = '<!--bias:meta-->';

/**
 * Hostnames allowed through the cover image proxy. Must cover every
 * cover CDN used by `CURATED_COVERS` in `src/lib/trends.ts` plus the
 * article-image CDN the backend emits in `cover_image.image_url`
 * (image-cdn.hypb.st). `worker.test.mjs` fails when trends.ts contains
 * a host that is missing here: update both together.
 * @type {readonly string[]}
 */
export const IMAGE_HOSTS = [
	'image-cdn.hypb.st',
	'imgix.bustle.com',
	'www.datocms-assets.com',
	'elle-baltic.com',
	'img-cdn.publive.online',
	'assets.vogue.com',
	'media.sheerluxe.com',
	'bazaarvietnam.vn',
	'blushes.ca',
	'buscandoenelarmario.com',
	'cassette.sphdigital.com.sg',
	'cdn.cosmos.so',
	'cdn.mos.cms.futurecdn.net',
	'cdn.phia.com',
	'celebmafia.com',
	'ellearabia.com',
	'files.elle.gr',
	'hellomagazin.hr',
	'hollimodels.com.mx',
	'i.mdel.net',
	'i.pinimg.com',
	'i.tmgrup.com.tr',
	'iavogue.tmgrup.com.tr',
	'image.elle.no',
	'images-prod.dazeddigital.com',
	'images.squarespace-cdn.com',
	'issue-mag.cl',
	'media.sheerluxe.me',
	'mediaslide-us.storage.googleapis.com',
	'pah-agency.com',
	'parade.com',
	's.lahamag.com',
	'static-spur.hpplus.jp',
	'thumbnews.nateimg.co.kr',
	'www.fashiongonerogue.com',
	'www.harpersbazaar.rs',
	'www.issue-mag.it',
	'www.thefashionspot.com',
	'www.yesasia.ru'
];

const SNAPSHOT_PATHS = new Set([
	'/api/trends',
	'/api/colors',
	'/api/methodology',
	'/api/sources',
	'/api/issues',
	'/api/accuracy'
]);

const SITE_TITLE = 'Bias: The Trend File';
const SITE_DESCRIPTION =
	'Bias scores fashion trends, colors, patterns, silhouettes, items, fabrics, aesthetics, ' +
	'from editorial, search, video, celebrity, and resale signals, and projects when each one will peak.';

/** @param {string} pathname */
function isSnapshotPath(pathname) {
	if (SNAPSHOT_PATHS.has(pathname)) return true;
	return /^\/api\/trends\/[a-z0-9]+(?:-[a-z0-9]+)*$/.test(pathname);
}

/** @param {string} pathname */
function isTrendPagePath(pathname) {
	return /^\/trends\/[a-z0-9]+(?:-[a-z0-9]+)*\/?$/.test(pathname);
}

/** @param {number} status @param {string} message */
function jsonError(status, message) {
	return new Response(JSON.stringify({ detail: message }), {
		status,
		headers: {
			'Content-Type': 'application/json; charset=utf-8',
			'Cache-Control': 'no-store'
		}
	});
}

/** @param {WorkerEnv} env */
function apiOrigin(env) {
	return (env.API_ORIGIN || DEFAULT_API_ORIGIN).replace(/\/$/, '');
}

/** @param {WorkerEnv} env */
function publicOrigin(env) {
	return (env.PUBLIC_ORIGIN || DEFAULT_PUBLIC_ORIGIN).replace(/\/$/, '');
}

/** Fetch a snapshot path from the backend, returning parsed JSON or null.
 * @param {string} pathname @param {WorkerEnv} env */
async function fetchUpstreamJson(pathname, env) {
	let upstream;
	try {
		upstream = await fetch(`${apiOrigin(env)}${pathname}`, {
			headers: { Accept: 'application/json' }
		});
	} catch {
		return null;
	}
	if (!upstream.ok) return null;
	return upstream.json().catch(() => null);
}

/** @param {string} pathname @param {WorkerEnv} env */
async function fetchSnapshot(pathname, env) {
	const upstream = await fetch(`${apiOrigin(env)}${pathname}`, {
		headers: { Accept: 'application/json' }
	}).catch(() => null);

	if (!upstream || !upstream.ok) {
		return jsonError(502, 'Bias snapshot is temporarily unavailable');
	}

	const headers = new Headers();
	headers.set(
		'Content-Type',
		upstream.headers.get('Content-Type') || 'application/json; charset=utf-8'
	);
	headers.set(
		'Cache-Control',
		`public, max-age=${FRESH_SECONDS}, stale-while-revalidate=${STALE_SECONDS}, stale-if-error=${STALE_SECONDS}`
	);
	headers.set('Cache-Tag', 'bias-api');
	headers.set('X-Bias-Snapshot', 'edge');

	return new Response(upstream.body, {
		status: upstream.status,
		headers
	});
}

/** Escape text for safe interpolation into an HTML <head> fragment.
 * @param {unknown} value */
function escapeHtml(value) {
	return String(value)
		.replace(/&/g, '&amp;')
		.replace(/</g, '&lt;')
		.replace(/>/g, '&gt;')
		.replace(/"/g, '&quot;');
}

/**
 * Build the <head> meta fragment for one route. `trendData` is the
 * parsed /api/trends/{slug} snapshot, or null to emit site defaults.
 * @param {string} pagePath canonical path, e.g. "/trends/oxblood" or "/"
 * @param {Record<string, any> | null} trendData
 * @param {WorkerEnv} env
 */
function buildMeta(pagePath, trendData, env) {
	const origin = publicOrigin(env);
	const url = `${origin}${pagePath}`;
	const trend = trendData && typeof trendData === 'object' ? (trendData.trend ?? trendData) : null;

	let title = SITE_TITLE;
	let description = SITE_DESCRIPTION;
	let imagePath = '/og-default.png';
	let type = 'website';
	const extra = [];

	if (trend && typeof trend.canonical_attribute === 'string') {
		const name = trend.canonical_attribute;
		const score = trend.score?.trend_score ?? null;
		const stage = trend.stage ?? null;
		const forecast = trend.forecast ?? null;
		const categories = Array.isArray(trend.source_categories) ? trend.source_categories : [];

		title = `${name}: Trend Score ${score ?? 'n/a'}/100 · Bias`;
		description =
			`${name}: ${trend.attribute_type ?? 'fashion'} trend` +
			(score !== null ? ` scored ${score}/100` : '') +
			(stage ? ` (${stage})` : '') +
			(forecast && forecast.weeks_to_peak === 0
				? '. Projected to have peaked.'
				: forecast
					? `. Projected to peak in ${forecast.peak_window_start_weeks}–${forecast.peak_window_end_weeks} weeks.`
					: '.') +
			` Tracked from ${categories.length} signal source${categories.length === 1 ? '' : 's'}.`;
		const cover = trend.cover_image?.image_url;
		if (typeof cover === 'string' && cover.startsWith('https://')) {
			try {
				if (IMAGE_HOSTS.includes(new URL(cover).hostname)) {
					imagePath = `/img/?url=${encodeURIComponent(cover)}`;
				}
			} catch {
				// Unparseable cover URL: keep the default image.
			}
		}
		type = 'article';
		extra.push(`<meta property="article:section" content="${escapeHtml(trend.attribute_type ?? 'fashion')}" />`);
	}

	const image = `${origin}${imagePath}`;
	return [
		`<title>${escapeHtml(title)}</title>`,
		`<meta name="description" content="${escapeHtml(description)}" />`,
		`<link rel="canonical" href="${escapeHtml(url)}" />`,
		`<meta property="og:type" content="${type}" />`,
		`<meta property="og:site_name" content="Bias" />`,
		`<meta property="og:title" content="${escapeHtml(title)}" />`,
		`<meta property="og:description" content="${escapeHtml(description)}" />`,
		`<meta property="og:url" content="${escapeHtml(url)}" />`,
		`<meta property="og:image" content="${escapeHtml(image)}" />`,
		`<meta name="twitter:card" content="summary_large_image" />`,
		...extra
	].join('\n\t\t');
}

/**
 * Serve the SPA shell with route-specific meta injected. Falls back to
 * the untouched asset when the snapshot is unreachable or the built
 * HTML lacks the placeholder (e.g. older deploys).
 * @param {Request} request
 * @param {string} slug
 * @param {WorkerEnv} env
 */
async function fetchTrendPage(request, slug, env) {
	// The SPA shell is served at "/": requesting "/index.html" makes the
	// assets binding 307-redirect, which would leave us with an empty,
	// already-consumed body.
	const assetUrl = new URL('/', request.url);
	const asset = await env.ASSETS.fetch(new Request(assetUrl));
	const html = await asset.text();
	if (!html.includes(META_PLACEHOLDER)) {
		// Older deploys without the placeholder (or a non-HTML answer):
		// serve what we have. The body was already consumed above, so
		// rebuild the response from the text rather than reusing `asset`.
		return new Response(html, {
			status: asset.status,
			headers: { 'Content-Type': 'text/html; charset=utf-8' }
		});
	}

	const data = await fetchUpstreamJson(`/api/trends/${slug}`, env);
	if (!data) {
		return new Response(html, {
			status: asset.status,
			headers: { 'Content-Type': 'text/html; charset=utf-8' }
		});
	}

	const pagePath = `/trends/${slug}`;
	const withMeta = html.replace(META_PLACEHOLDER, buildMeta(pagePath, data, env));
	return new Response(withMeta, {
		status: asset.status,
		headers: { 'Content-Type': 'text/html; charset=utf-8' }
	});
}

/** True when the request looks like a document navigation (browser or
 * crawler), as opposed to a fetch/XHR for JSON or an asset.
 * @param {Request} request */
function isDocumentRequest(request) {
	const accept = request.headers.get('Accept') ?? '';
	return accept.includes('text/html') || accept.includes('*/*');
}

/**
 * Proxy a cover image from an allowlisted magazine CDN and cache it at
 * the edge for a year. Image URLs are immutable, so the long TTL is
 * safe and makes repeat views free.
 * @param {URL} url
 */
async function fetchProxiedImage(url) {
	const raw = url.searchParams.get('url');
	if (!raw) {
		return jsonError(400, 'Missing url parameter');
	}

	let target;
	try {
		target = new URL(raw);
	} catch {
		return jsonError(400, 'Invalid url parameter');
	}
	if (target.protocol !== 'https:' || !IMAGE_HOSTS.includes(target.hostname)) {
		return jsonError(403, 'Image host is not allowlisted');
	}

	/** @type {any} The `cf` property is a Workers extension, not in the standard RequestInit type. */
	const init = {
		headers: {
			// Some CDNs answer differently (or 403) without a browser UA.
			'User-Agent':
				'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36',
			Accept: 'image/avif,image/webp,image/*,*/*;q=0.8'
		},
		cf: { cacheEverything: true }
	};
	const upstream = await fetch(target.toString(), init).catch(() => null);

	if (!upstream || !upstream.ok) {
		return jsonError(502, 'Image is temporarily unavailable');
	}

	const headers = new Headers();
	headers.set('Content-Type', upstream.headers.get('Content-Type') ?? 'image/jpeg');
	headers.set('Cache-Control', 'public, max-age=31536000, immutable');
	headers.set('X-Bias-Image-Proxy', 'edge');
	return new Response(upstream.body, { status: upstream.status, headers });
}

/** @param {WorkerEnv} env */
async function refreshSnapshots(env) {
	const publicBase = publicOrigin(env);
	const paths = [
		'/api/trends',
		'/api/colors',
		'/api/methodology',
		'/api/sources',
		'/api/issues',
		'/api/accuracy'
	];

	// Requesting a stale snapshot returns it immediately and starts the
	// background refresh. Detail snapshots are warmed from the current
	// ranking so the first click into a trend is also a cache hit.
	const trendsResponse = await fetch(`${publicBase}/api/trends`, {
		headers: { Accept: 'application/json' }
	}).catch(() => null);

	if (trendsResponse?.ok) {
		const payload = await trendsResponse.json().catch(() => null);
		const trends = Array.isArray(payload?.trends) ? payload.trends : [];
		for (const trend of trends) {
			const name = trend?.canonical_attribute;
			if (typeof name === 'string' && name.trim()) {
				paths.push(`/api/trends/${name.trim().toLowerCase().replace(/\s+/g, '-')}`);
			}
		}
	}

	await Promise.allSettled(
		[...new Set(paths)].map((path) =>
			fetch(`${publicBase}${path}`, { headers: { Accept: 'application/json' } })
		)
	);
}

export default {
	/** @param {Request} request @param {WorkerEnv} env */
	async fetch(request, env) {
		const url = new URL(request.url);

		if (url.pathname === '/api/health') {
			if (request.method !== 'GET') {
				return jsonError(405, 'Method not allowed');
			}
			// Edge health check: answered without touching the sleeping
			// Render backend. Uptime monitors and the ingest warm-up step
			// can hit this without paying the cold-start cost.
			return Response.json({ status: 'ok', service: 'bias-edge' }, { headers: { 'Cache-Control': 'no-store' } });
		}

		if (url.pathname === '/img/' || url.pathname === '/img') {
			if (request.method !== 'GET') {
				return jsonError(405, 'Method not allowed');
			}
			return fetchProxiedImage(url);
		}

		if (!url.pathname.startsWith('/api/')) {
			// Meta injection only matters for the first hit of a document
			// route (crawlers, shared links); in-app fetches are JSON and
			// static assets live outside /trends/.
			const slugMatch = url.pathname.match(/^\/trends\/([a-z0-9]+(?:-[a-z0-9]+)*)\/?$/);
			if (request.method === 'GET' && slugMatch && isDocumentRequest(request)) {
				return fetchTrendPage(request, slugMatch[1], env);
			}
			return env.ASSETS.fetch(request);
		}

		if (request.method !== 'GET') {
			return jsonError(405, 'Method not allowed');
		}

		if (!isSnapshotPath(url.pathname)) {
			return jsonError(404, 'Not found');
		}

		return fetchSnapshot(url.pathname, env);
	},

	/** @param {unknown} _controller @param {WorkerEnv} env @param {{ waitUntil: (promise: Promise<unknown>) => void }} ctx */
	async scheduled(_controller, env, ctx) {
		ctx.waitUntil(refreshSnapshots(env));
	}
};
