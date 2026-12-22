/**
 * Cover image proxying.
 *
 * In production, cover photos are served through the same-origin
 * `/img/?url=<encoded>` endpoint in the Cloudflare Worker, which
 * fetches them from the source magazine CDNs and caches them at the
 * edge (see `src/worker.js`). This removes the hotlink dependency:
 * if a source CDN blocks cross-site embedding or goes down, the
 * cached copy at the edge still serves. In local dev there is no
 * Worker, so the original URL is used as-is.
 */

const isLocalDev =
	typeof window !== 'undefined' &&
	(window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1');

/** Route a cover image URL through the edge proxy. Returns null when
 * the input is null/undefined so callers can fall back cleanly. */
export function proxyImageUrl(url: string | null | undefined): string | null {
	if (!url) return null;
	if (isLocalDev) return url;
	return `/img/?url=${encodeURIComponent(url)}`;
}
