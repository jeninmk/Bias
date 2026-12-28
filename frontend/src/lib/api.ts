/**
 * Data layer: thin fetch wrappers over the FastAPI backend.
 *
 * In production the browser calls same-origin `/api/*`, where the
 * Cloudflare Worker serves cached snapshots of the public read API.
 * Local development uses `PUBLIC_API_URL`, defaulting to
 * `http://localhost:8000`. No API keys are used anywhere in the frontend.
 *
 * Every helper returns `{ data, error }` and never throws, so a
 * `+page.ts` load function can render a "backend not reachable" state
 * instead of failing. `npm run build` succeeds with no backend
 * running (no page is prerendered; loads run at request time).
 *
 * The FastAPI backend speaks snake_case (`canonical_attribute`,
 * `trend_score`, `source_categories`, ...); the types in `./types`
 * are the camelCase names ported from the v1 app. Every JSON response
 * is converted with `toCamel` below, so the pages never see the
 * backend's wire format.
 */
import { env } from '$env/dynamic/public';
import type { LifecycleStage, ScoredTrend, SourceBreakdown, TrendDetail, WeeklyVolume } from './types';

const isLocalDev =
	typeof window !== 'undefined' &&
	(window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1');

export const API_BASE = isLocalDev ? (env.PUBLIC_API_URL ?? 'http://localhost:8000') : '';

/** The site's public origin, used to build canonical URLs in head tags.
 * Empty during any server-side rendering (there is none in this static
 * build, but svelte-check needs the guard). */
export const SITE_ORIGIN = typeof window === 'undefined' ? '' : window.location.origin;

export type ApiResult<T> = { data: T | null; error: string | null };

/** Recursively convert snake_case keys to camelCase. The backend's
 * Pydantic schemas are snake_case by design; the frontend's types
 * are camelCase. Without this, every field read (`trendScore`,
 * `sourceCategories`, `canonicalAttribute`, ...) comes back
 * `undefined` and the pages crash on the real data. The character
 * after an underscore may be a digit (e.g. `weeks_in_top_5` becomes
 * `weeksInTop5`), so the pattern covers letters and digits. */
function toCamel(value: unknown): unknown {
	// No em dashes anywhere on the site, including article titles and
	// other text that arrives from external sources.
	if (typeof value === 'string') return value.replace(/\s*\u2014\s*/g, ', ');
	if (Array.isArray(value)) return value.map(toCamel);
	if (value && typeof value === 'object') {
		return Object.fromEntries(
			Object.entries(value as Record<string, unknown>).map(([key, entry]) => [
				key.replace(/_([a-z0-9])/g, (_match, letter: string) => letter.toUpperCase()),
				toCamel(entry)
			])
		);
	}
	return value;
}

/** Cached snapshots should answer immediately. The long timeout only
 * covers the first snapshot fill after a deploy, when the Worker may
 * still need to wake the free Render backend. */
const FETCH_TIMEOUT_MS = 90_000;

async function getJson<T>(path: string): Promise<ApiResult<T>> {
	const controller = new AbortController();
	const timeout = setTimeout(() => controller.abort(), FETCH_TIMEOUT_MS);
	try {
		const res = await fetch(`${API_BASE}${path}`, {
			headers: { Accept: 'application/json' },
			signal: controller.signal
		});
		if (!res.ok) {
			return { data: null, error: `Backend returned ${res.status} for ${path}` };
		}
		return { data: toCamel(await res.json()) as T, error: null };
	} catch (err) {
		if (err instanceof DOMException && err.name === 'AbortError') {
			return {
				data: null,
				error:
					'Trend data is not reachable yet (request timed out after 90 seconds, try reloading)'
			};
		}
		return { data: null, error: 'Trend data is not reachable yet' };
	} finally {
		clearTimeout(timeout);
	}
}

/** Accept either a bare array or an envelope like `{ trends: [...] }`. */
function asArray<T>(value: unknown, key: string): T[] {
	if (Array.isArray(value)) return value as T[];
	if (value && typeof value === 'object' && Array.isArray((value as Record<string, unknown>)[key])) {
		return (value as Record<string, unknown>)[key] as T[];
	}
	return [];
}

function byScoreDesc(a: ScoredTrend, b: ScoredTrend): number {
	return b.score.trendScore - a.score.trendScore;
}

/** GET /api/trends: ranked list (highest Trend Score first). */
export async function fetchTrends(): Promise<ApiResult<ScoredTrend[]>> {
	const { data, error } = await getJson<unknown>('/api/trends');
	if (error || !data) return { data: null, error };
	const trends = asArray<ScoredTrend>(data, 'trends');
	return { data: [...trends].sort(byScoreDesc), error: null };
}

/**
 * GET /api/trends/{slug}: one trend's detail. Accepts a flat
 * ScoredTrend, or an object wrapping it with `breakdown`,
 * `weekly` / `weeklyVolumes`, and `rawTerms` alongside it. The
 * backend names these `source_breakdown` / `weekly_volumes`;
 * `toCamel` in `getJson` has already converted them by the time
 * they arrive here.
 */
export async function fetchTrendDetail(slug: string): Promise<ApiResult<TrendDetail>> {
	const { data, error } = await getJson<unknown>(`/api/trends/${slug}`);
	if (error || !data) return { data: null, error };
	const obj = data as Record<string, unknown>;
	const trend = (obj.trend ?? obj) as ScoredTrend;
	if (!trend || typeof trend.canonicalAttribute !== 'string') {
		return { data: null, error: `Backend returned an unexpected shape for /api/trends/${slug}` };
	}
	return {
		data: {
			trend,
			breakdown: asArray<SourceBreakdown>(obj.breakdown ?? obj.sourceBreakdown, 'breakdown'),
			weekly: asArray<WeeklyVolume>(obj.weekly ?? obj.weeklyVolumes, 'weekly'),
			rawTerms: asArray<string>(obj.rawTerms, 'rawTerms')
		},
		error: null
	};
}

/**
 * GET /api/colors: color trends. Accepts a bare array of trends, an
 * envelope `{ colors: [...] }`, or a `{ trends: [...] }` list (filtered
 * to colors). Falls back to filtering GET /api/trends when the colors
 * endpoint is missing, and also when it answers with its minimal
 * shape, which has no `sourceCategories` / `forecast` / `velocityRate`
 * for the colors page to render.
 */
export async function fetchColors(): Promise<ApiResult<ScoredTrend[]>> {
	const { data, error } = await getJson<unknown>('/api/colors');
	if (!error && data) {
		const colors = asArray<ScoredTrend>(data, 'colors');
		const list = (colors.length ? colors : asArray<ScoredTrend>(data, 'trends')).filter(
			(t) => t.attributeType === 'color'
		);
		// If the endpoint returned color trends without an attributeType
		// set, keep them as-is rather than filtering everything away.
		const kept = list.length ? list : colors;
		if (kept.length && kept[0].sourceCategories === undefined) {
			// Minimal /api/colors shape: use the full trends list instead.
			const trends = await fetchTrends();
			if (trends.error || !trends.data) return { data: null, error: trends.error };
			return { data: trends.data.filter((t) => t.attributeType === 'color'), error: null };
		}
		return { data: [...kept].sort(byScoreDesc), error: null };
	}
	const trends = await fetchTrends();
	if (trends.error || !trends.data) return { data: null, error: trends.error };
	return { data: trends.data.filter((t) => t.attributeType === 'color'), error: null };
}

/** GET /api/methodology: the scoring spec. The methodology page is
 * static content ported from v1, so a failure here is non-fatal: the
 * page renders its built-in copy and ignores the error. */
export async function fetchMethodology(): Promise<ApiResult<Record<string, unknown>>> {
	return getJson<Record<string, unknown>>('/api/methodology');
}

export interface IssueTrend {
	rank: number;
	canonicalAttribute: string;
	attributeType: string;
	trendScore: number;
	stage: LifecycleStage;
}

export interface Issue {
	date: string;
	trends: IssueTrend[];
}

/** GET /api/issues: the weekly archive: every stored ranking, newest first.
 * NOTE: getJson has already converted the response to camelCase. */
export async function fetchIssues(): Promise<ApiResult<Issue[]>> {
	const { data, error } = await getJson<unknown>('/api/issues');
	if (error || !data) return { data: null, error };
	const envelope = data as Record<string, unknown>;
	const issues = asArray<Record<string, unknown>>(envelope, 'issues');
	return {
		data: issues.map((issue) => ({
			date: String(issue.date ?? ''),
			trends: asArray<Record<string, unknown>>(issue, 'trends').map((trend) => ({
				rank: Number(trend.rank ?? 0),
				canonicalAttribute: String(trend.canonicalAttribute ?? ''),
				attributeType: String(trend.attributeType ?? ''),
				trendScore: Number(trend.trendScore ?? 0),
				stage: String(trend.stage ?? 'emerging') as LifecycleStage
			}))
		})),
		error: null
	};
}

export interface Accuracy {
	trendsTracked: number;
	forecastsEvaluated: number;
	withinWindow: number;
	accuracyPct: number | null;
	avgAbsPeakErrorWeeks: number | null;
	trackedSince: string | null;
	note: string;
}

/** GET /api/accuracy: frozen forecasts vs. what actually happened.
 * NOTE: getJson has already converted the response to camelCase. */
export async function fetchAccuracy(): Promise<ApiResult<Accuracy>> {
	const { data, error } = await getJson<unknown>('/api/accuracy');
	if (error || !data) return { data: null, error };
	const obj = data as Record<string, unknown>;
	return {
		data: {
			trendsTracked: Number(obj.trendsTracked ?? 0),
			forecastsEvaluated: Number(obj.forecastsEvaluated ?? 0),
			withinWindow: Number(obj.withinWindow ?? 0),
			accuracyPct: obj.accuracyPct === null || obj.accuracyPct === undefined ? null : Number(obj.accuracyPct),
			avgAbsPeakErrorWeeks:
				obj.avgAbsPeakErrorWeeks === null || obj.avgAbsPeakErrorWeeks === undefined
					? null
					: Number(obj.avgAbsPeakErrorWeeks),
			trackedSince: obj.trackedSince === null || obj.trackedSince === undefined ? null : String(obj.trackedSince),
			note: String(obj.note ?? '')
		},
		error: null
	};
}
