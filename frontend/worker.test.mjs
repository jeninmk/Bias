import assert from 'node:assert/strict';
import test from 'node:test';
import worker from './src/worker.js';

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
