/**
 * Bias edge snapshot proxy.
 *
 * The SvelteKit site is static and the FastAPI backend runs on a free
 * Render instance that sleeps after inactivity. Trend rankings only
 * change when ingestion runs, so public read endpoints are served
 * through this Worker and cached by Workers Cache. A visitor gets the
 * last snapshot immediately; after the fresh window, Cloudflare serves
 * that snapshot while refreshing it in the background.
 *
 * Only public GET reads are proxied. Ingest endpoints are deliberately
 * not exposed through the frontend Worker.
 */

/** @typedef {{ API_ORIGIN?: string, PUBLIC_ORIGIN?: string, ASSETS: { fetch: (request: Request) => Promise<Response> } }} WorkerEnv */

const DEFAULT_API_ORIGIN = 'https://bias-api-t76p.onrender.com';
const DEFAULT_PUBLIC_ORIGIN = 'https://bias.jeninmk.workers.dev';
const FRESH_SECONDS = 6 * 60 * 60;
const STALE_SECONDS = 7 * 24 * 60 * 60;

const SNAPSHOT_PATHS = new Set([
	'/api/trends',
	'/api/colors',
	'/api/methodology',
	'/api/sources'
]);

/** @param {string} pathname */
function isSnapshotPath(pathname) {
	if (SNAPSHOT_PATHS.has(pathname)) return true;
	return /^\/api\/trends\/[a-z0-9]+(?:-[a-z0-9]+)*$/.test(pathname);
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

/** @param {string} pathname @param {WorkerEnv} env */
async function fetchSnapshot(pathname, env) {
	const origin = (env.API_ORIGIN || DEFAULT_API_ORIGIN).replace(/\/$/, '');
	let upstream;
	try {
		upstream = await fetch(`${origin}${pathname}`, {
			headers: { Accept: 'application/json' }
		});
	} catch {
		return jsonError(502, 'Bias snapshot is temporarily unavailable');
	}

	if (!upstream.ok) {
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

/** @param {WorkerEnv} env */
async function refreshSnapshots(env) {
	const publicOrigin = (env.PUBLIC_ORIGIN || DEFAULT_PUBLIC_ORIGIN).replace(/\/$/, '');
	const paths = ['/api/trends', '/api/colors', '/api/methodology', '/api/sources'];

	// Requesting a stale snapshot returns it immediately and starts the
	// background refresh. Detail snapshots are warmed from the current
	// ranking so the first click into a trend is also a cache hit.
	const trendsResponse = await fetch(`${publicOrigin}/api/trends`, {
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
			fetch(`${publicOrigin}${path}`, { headers: { Accept: 'application/json' } })
		)
	);
}

export default {
	/** @param {Request} request @param {WorkerEnv} env */
	async fetch(request, env) {
		const url = new URL(request.url);

		if (!url.pathname.startsWith('/api/')) {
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
