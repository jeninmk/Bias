/** Shared labels, styles and helpers ported from the v1 app
 * (`src/engine/lifecycle.ts`, `src/lib/trends.ts`). */
import type { LifecycleStage, SourceCategory } from './types';

export const STAGE_LABELS: Record<LifecycleStage, string> = {
	emerging: 'Emerging',
	rising: 'Rising',
	peak: 'Peak',
	declining: 'Declining',
	dead: 'Dead'
};

export const STAGE_STYLES: Record<LifecycleStage, string> = {
	emerging: 'bg-amber-100 text-amber-800 ring-amber-300',
	rising: 'bg-emerald-100 text-emerald-800 ring-emerald-300',
	peak: 'bg-rose-100 text-rose-800 ring-rose-300',
	declining: 'bg-slate-200 text-slate-700 ring-slate-300',
	dead: 'bg-zinc-200 text-zinc-500 ring-zinc-300'
};

export const CATEGORY_LABELS: Record<SourceCategory, string> = {
	tiktok: 'TikTok',
	twitter: 'X / Twitter',
	instagram: 'Instagram',
	pinterest: 'Pinterest',
	resale: 'Resale demand',
	runway: 'Runway',
	editorial: 'Editorial',
	'color-authority': 'Color authority',
	search: 'Search',
	retail: 'Retail new-in',
	lyst: 'Lyst Index',
	celebrity: 'Celebrity / street style',
	reddit: 'Reddit',
	music: 'Music / festivals',
	youtube: 'YouTube',
	'ecommerce-search': 'E-commerce search',
	'trend-service': 'Trend services'
};

/** Score bands: what a Trend Score means, in the descriptive language
 * of fashion editorial. Shown on the home-page decoder and next to
 * every score. The exact recipe stays private; these are plain words
 * for the ranges, nothing more. */
export interface ScoreBand {
	min: number;
	max: number;
	label: string;
	description: string;
	style: string;
}

export const SCORE_BANDS: ScoreBand[] = [
	{
		min: 90,
		max: 100,
		label: 'Staple Piece',
		description: 'A true wardrobe essential that endures beyond a single season.',
		style: 'bg-rose-100 text-rose-900 ring-rose-300'
	},
	{
		min: 75,
		max: 89,
		label: 'Dominant',
		description: 'Leading the conversation, seen on the runway, the feed, and the street.',
		style: 'bg-amber-100 text-amber-900 ring-amber-300'
	},
	{
		min: 60,
		max: 74,
		label: 'Ascendant',
		description: 'Rising fast and gaining ground every week.',
		style: 'bg-emerald-100 text-emerald-900 ring-emerald-300'
	},
	{
		min: 45,
		max: 59,
		label: 'Emerging',
		description: 'New on the scene, small but growing quickly.',
		style: 'bg-sky-100 text-sky-900 ring-sky-300'
	},
	{
		min: 30,
		max: 44,
		label: 'Niche',
		description: 'A quiet favorite, loved by a few, not yet everywhere.',
		style: 'bg-violet-100 text-violet-900 ring-violet-300'
	},
	{
		min: 0,
		max: 29,
		label: 'Waning',
		description: 'Cooling off, its moment passing.',
		style: 'bg-stone-200 text-stone-600 ring-stone-300'
	}
];

/** The band a score falls in. */
export function bandForScore(score: number): ScoreBand {
	return (
		SCORE_BANDS.find((b) => score >= b.min && score <= b.max) ??
		SCORE_BANDS[SCORE_BANDS.length - 1]
	);
}

/** Display names for the six scoring signals, in the same plain words
 * the decoder and methodology page use. */
export const SIGNAL_LABELS: Record<string, string> = {
	velocity: 'Momentum',
	volume: 'Volume',
	breadth: 'Breadth',
	sentiment: 'Sentiment',
	resale: 'Resale',
	authority: 'Authority'
};

/** One-line plain-words description per signal, for the decoder. */
export const SIGNAL_DESCRIPTIONS: Record<string, string> = {
	velocity: 'Is it picking up speed, week over week?',
	volume: 'How much are people talking about it and searching for it?',
	breadth: 'How many different kinds of sources are seeing it?',
	sentiment: 'Do people like it, or just argue about it?',
	resale: 'Are people paying more than retail for it secondhand?',
	authority: 'Did the runway and the editors get there first?'
};
export const COLOR_HEX: Record<string, string> = {
	oxblood: '#4A0E0E',
	'chocolate brown': '#3B2314',
	'butter yellow': '#F2D492',
	'forest green': '#1B4332',
	navy: '#1B2A4A'
};

/** One hand-picked cover photo per trend. The automatic covers come
 * from the newest article that mentions a trend, which can show the
 * wrong thing, so a curated photo always wins when one exists. Add
 * one line per new trend. */
export interface CuratedCover {
	imageUrl: string;
	source: string;
}

export const CURATED_COVERS: Record<string, CuratedCover> = {
	denim: {
		imageUrl:
			'https://cdn.cosmos.so/b6d83ceb-3e28-40bd-9130-6583975a200b?format=webp&w=1200',
		source: 'Cosmos'
	},
	'forest green': {
		imageUrl:
			'https://images.squarespace-cdn.com/content/v1/5952b8632994ca7b0aaf5103/1506710086583-BG64A9MYIVXYVVIBOHDZ/040_065.jpg?format=1000w',
		source: 'Madame Figaro'
	},
	stripes: {
		imageUrl:
			'https://cdn.mos.cms.futurecdn.net/whowhatwear/posts/224499/-224499-1495073781285-image.jpg',
		source: 'Who What Wear'
	},
	navy: {
		imageUrl:
			'https://pah-agency.com/wp-content/uploads/2019/11/style_5b7e2073a63c8-1118x1400-818x1024.jpg',
		source: 'Vogue'
	},
	'quiet luxury': {
		imageUrl:
			'https://i.pinimg.com/originals/ff/57/f5/ff57f5a6831f7684b657f560780fc431.jpg',
		source: 'Pinterest'
	},
	'leopard print': {
		imageUrl:
			'https://images-prod.dazeddigital.com/1280/azure/dazed-prod/1160/6/1166737.jpg',
		source: 'Dazed'
	},
	oxblood: {
		imageUrl:
			'https://cdn.cosmos.so/836bc4e5-4966-4826-b207-e32ce7c5e104?format=webp&w=1200',
		source: 'Cosmos'
	},
	sheer: {
		imageUrl:
			'https://cdn.cosmos.so/d3e626c0-6e37-4590-af64-a261d234b3d0?format=webp&w=1200',
		source: 'Cosmos'
	},
	'chocolate brown': {
		imageUrl:
			'https://i.pinimg.com/originals/33/7d/c6/337dc6e72f820326b97533e52a9ef179.png',
		source: 'Vogue'
	},
	'oversized blazer': {
		imageUrl:
			'https://i.pinimg.com/originals/e2/f4/42/e2f442542f4673083bf2bce5458d15f5.jpg',
		source: 'Pinterest'
	},
	plaid: {
		imageUrl:
			'https://blushes.ca/wp-content/uploads/2021/03/SilasTsang_2_Low-final-960x1200.jpg',
		source: 'Blushes'
	},
	'polka dots': {
		imageUrl:
			'https://hollimodels.com.mx/wp-content/uploads/2025/08/2585121-800w-731x1024.jpg',
		source: '5Eleven Magazine'
	},
	'eclectic maximalist': {
		imageUrl:
			'https://www.thefashionspot.com/wp-content/uploads/sites/11/gallery/dolce-gabbana-fall-2018/dolce-e-gabb-rf18-0964.jpg',
		source: 'The Fashion Spot'
	},
	'moto jacket': {
		imageUrl:
			'https://i.pinimg.com/originals/53/42/a9/5342a940cb892cd2f4a284fb048964c3.png',
		source: 'Pinterest'
	},
	'ballet flats': {
		imageUrl:
			'https://cdn.phia.com/editorial-manager/editorials/3624c7b6d7824d8172a89df09d0aa9ce2a8cf6ef75be70d9aa700a3bd75fab76.jpg',
		source: 'Phia'
	},
	'barrel jeans': {
		imageUrl:
			'https://buscandoenelarmario.com/wp-content/uploads/2025/04/BARREL-LEG-JEANS-231224-GettyImages-1509951163.jpg',
		source: 'Getty Images'
	},
	'butter yellow': {
		imageUrl:
			'https://cdn.cosmos.so/b453a654-adea-407e-924a-355972dd7756?format=webp&w=1200',
		source: 'Cosmos'
	}
};

/** Pantone Color of the Year 2025, shown on the colors page for context. */
export const PANTONE_COTY_2025 = {
	name: 'Mocha Mousse',
	hex: '#A47864',
	year: 2025
};

/** URL-safe slug for a canonical attribute name. */
export function slugify(value: string): string {
	return value
		.toLowerCase()
		.replace(/[^a-z0-9]+/g, '-')
		.replace(/(^-|-$)/g, '');
}

export function formatPercent(rate: number): string {
	const pct = Math.round(rate * 100);
	return `${pct > 0 ? '+' : ''}${pct}%`;
}
