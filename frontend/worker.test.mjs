import assert from 'node:assert/strict';
import test from 'node:test';
import worker, { IMAGE_HOSTS } from './src/worker.js';

const env = {
	API_ORIGIN: 'https://api.example.test',
	PUBLIC_ORIGIN: 'https://bias.example.test',
	ASSETS: {
		fetch: async () => new Response('asset')
	}
};

test('snapshot reads proxy to the API with stale-while-revalidate headers', async () => {
	const originalFetch = globalThis.fetch;
	let requestedUrl = '';
	globalThis.fetch = async (url) => {
		requestedUrl = String(url);
		return Response.json({ trends: [] });
	};

	try {
		const response = await worker.fetch(
			new Request('https://bias.example.test/api/trends?ignored=1'),
			env
		);
		assert.equal(requestedUrl, 'https://api.example.test/api/trends');
		assert.equal(response.status, 200);
		assert.match(response.headers.get('Cache-Control'), /max-age=21600/);
		assert.match(response.headers.get('Cache-Control'), /stale-while-revalidate=604800/);
		assert.equal(response.headers.get('X-Bias-Snapshot'), 'edge');
	} finally {
		globalThis.fetch = originalFetch;
	}
});

test('ingest and write requests are not exposed through the snapshot Worker', async () => {
	const ingest = await worker.fetch(
		new Request('https://bias.example.test/api/ingest/rss', { method: 'POST' }),
		env
	);
	assert.equal(ingest.status, 405);

	const unknown = await worker.fetch(
		new Request('https://bias.example.test/api/ingest/rss'),
		env
	);
	assert.equal(unknown.status, 404);
});

test('non-API requests fall through to static assets', async () => {
	const response = await worker.fetch(new Request('https://bias.example.test/'), env);
	assert.equal(await response.text(), 'asset');
});

test('/api/health answers at the edge without touching the backend', async () => {
	const originalFetch = globalThis.fetch;
	globalThis.fetch = async () => {
		throw new Error('health must not call the backend');
	};
	try {
		const response = await worker.fetch(
			new Request('https://bias.example.test/api/health'),
			env
		);
		assert.equal(response.status, 200);
		const body = await response.json();
		assert.equal(body.status, 'ok');
		assert.match(response.headers.get('Cache-Control') ?? '', /no-store/);
	} finally {
		globalThis.fetch = originalFetch;
	}
});

test('/img/ proxies allowlisted hosts and caches for a year', async () => {
	const originalFetch = globalThis.fetch;
	let requestedUrl = '';
	globalThis.fetch = async (url) => {
		requestedUrl = String(url);
		return new Response('jpeg-bytes', {
			status: 200,
			headers: { 'Content-Type': 'image/jpeg' }
		});
	};
	try {
		const target = 'https://image-cdn.hypb.st/example/cover.jpg';
		const response = await worker.fetch(
			new Request(`https://bias.example.test/img/?url=${encodeURIComponent(target)}`),
			env
		);
		assert.equal(response.status, 200);
		assert.equal(requestedUrl, target);
		assert.match(response.headers.get('Cache-Control') ?? '', /max-age=31536000/);
	} finally {
		globalThis.fetch = originalFetch;
	}
});

test('/img/ refuses non-allowlisted hosts and non-HTTPS URLs', async () => {
	const originalFetch = globalThis.fetch;
	globalThis.fetch = async () => {
		throw new Error('blocked targets must not be fetched');
	};
	try {
		const openProxy = await worker.fetch(
			new Request(
				`https://bias.example.test/img/?url=${encodeURIComponent('https://evil.example/x.png')}`
			),
			env
		);
		assert.equal(openProxy.status, 403);

		const plainHttp = await worker.fetch(
			new Request(`https://bias.example.test/img/?url=${encodeURIComponent('http://i.pinimg.com/x.png')}`),
			env
		);
		assert.equal(plainHttp.status, 403);
	} finally {
		globalThis.fetch = originalFetch;
	}
});

test('trend pages get route-specific meta injected from the snapshot', async () => {
	const originalFetch = globalThis.fetch;
	globalThis.fetch = async (url) => {
		const target = String(url);
		if (target === 'https://api.example.test/api/trends/oxblood') {
			return Response.json({
				trend: {
					canonical_attribute: 'oxblood',
					attribute_type: 'color',
					stage: 'rising',
					score: { trend_score: 91 },
					forecast: { weeks_to_peak: 2, peak_window_start_weeks: 2, peak_window_end_weeks: 5 },
					source_categories: ['editorial', 'search', 'pinterest'],
					cover_image: null
				}
			});
		}
		return new Response('not found', { status: 404 });
	};
	const assetsEnv = {
		...env,
		ASSETS: {
			fetch: async () =>
				new Response('<html><head><!--bias:meta--></head><body></body></html>', {
					headers: { 'Content-Type': 'text/html' }
				})
		}
	};
	try {
		const response = await worker.fetch(
			new Request('https://bias.example.test/trends/oxblood', {
				headers: { Accept: 'text/html' }
			}),
			assetsEnv
		);
		assert.equal(response.status, 200);
		const html = await response.text();
		assert.match(html, /<title>oxblood — Trend Score 91\/100 · Bias<\/title>/);
		assert.match(html, /property="og:url" content="https:\/\/bias\.example\.test\/trends\/oxblood"/);
		assert.match(html, /og-default\.png/);
		assert.doesNotMatch(html, /bias:meta/);
	} finally {
		globalThis.fetch = originalFetch;
	}
});

test('trend page falls back to the untouched shell when the snapshot is down', async () => {
	const originalFetch = globalThis.fetch;
	globalThis.fetch = async () => new Response('bad gateway', { status: 502 });
	const assetsEnv = {
		...env,
		ASSETS: {
			fetch: async () =>
				new Response('<html><head><!--bias:meta--></head><body></body></html>', {
					headers: { 'Content-Type': 'text/html' }
				})
		}
	};
	try {
		const response = await worker.fetch(
			new Request('https://bias.example.test/trends/oxblood', {
				headers: { Accept: 'text/html' }
			}),
			assetsEnv
		);
		assert.equal(response.status, 200);
		const html = await response.text();
		// Placeholder intact: the client-side <svelte:head> still supplies
		// correct meta for humans, so a backend outage must not break HTML.
		assert.match(html, /bias:meta/);
	} finally {
		globalThis.fetch = originalFetch;
	}
});

test('every cover host in trends.ts is allowlisted in the Worker', async () => {
	const { readFileSync } = await import('node:fs');
	const source = readFileSync(new URL('./src/lib/trends.ts', import.meta.url), 'utf8');
	const hosts = new Set();
	for (const match of source.matchAll(/https:\/\/([a-z0-9.-]+)/gi)) {
		hosts.add(match[1].toLowerCase());
	}
	const missing = [...hosts].filter((host) => !IMAGE_HOSTS.includes(host));
	assert.deepEqual(missing, [], `add these hosts to IMAGE_HOSTS: ${missing.join(', ')}`);
});
