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
			'https://images.pexels.com/photos/10596847/pexels-photo-10596847.jpeg?auto=compress&cs=tinysrgb&h=627&fit=crop&w=1200',
		source: 'Pexels'
	},
	'forest green': {
		imageUrl:
			'https://images.pexels.com/photos/18090074/pexels-photo-18090074/free-photo-of-woman-in-green-dress-walking-in-forest.jpeg?auto=compress&cs=tinysrgb&w=600',
		source: 'Pexels'
	},
	stripes: {
		imageUrl: 'https://static-my.zacdn.com/p/obstyle-3706-2659604-1.jpg',
		source: 'Zalora'
	},
	navy: {
		imageUrl: 'https://woman-trend.com/wp-content/uploads/2024/05/17-11.jpg',
		source: 'Woman Trend'
	},
	'quiet luxury': {
		imageUrl: 'https://shopverve.com/cdn/shop/articles/Quiet_Luxury.jpg?v=1725970537&width=800',
		source: 'ShopVerve'
	},
	'leopard print': {
		imageUrl:
			'https://images.pexels.com/photos/20657040/pexels-photo-20657040.jpeg?auto=compress&cs=tinysrgb&w=600&loading=lazy',
		source: 'Pexels'
	},
	oxblood: {
		imageUrl:
			'https://media.sheerluxe.me/au15sOUiuJwsR_ShGaHp7bd5MZc=/600x800/smart/https%3A%2F%2Fsheerluxe.me%2Fsites%2Fsheerluxe-me%2Ffiles%2Farticles%2F2025%2F09%2Fsl-me-160925-site-assets-burgundy-thumb.jpg',
		source: 'SheerLuxe'
	},
	sheer: {
		imageUrl:
			'https://images.pexels.com/photos/7716931/pexels-photo-7716931.jpeg?auto=compress&cs=tinysrgb&w=600&loading=lazy',
		source: 'Pexels'
	},
	'chocolate brown': {
		imageUrl:
			'https://www.staedterstyle.com/wp-content/uploads/2025/11/Brown-Fall-Outfits-That-Prove-Minimalist-Chic-is-Everything.jpg',
		source: 'StaedterStyle'
	},
	'oversized blazer': {
		imageUrl:
			'https://roamquest.net/wp-content/uploads/2025/12/fashion-outfit-studio-fashion-photo-of-a-woman-wearing-an-oversiz-0.webp',
		source: 'RoamQuest'
	},
	plaid: {
		imageUrl:
			'https://assets.myntassets.com/h_1440,q_95,w_1080/assets/images/2024/SEPTEMBER/18/KFusATOf_6d66a2d51a424e30b1e9c80c685ae981.jpg',
		source: 'Myntra'
	},
	'polka dots': {
		imageUrl: 'https://www.fashionacy.com/wp-content/uploads/2023/04/how-to-wear-polka-dots-women.jpg',
		source: 'Fashionacy'
	},
	'eclectic maximalist': {
		imageUrl:
			'https://cassette.sphdigital.com.sg/image/herworld/a93dd0ad7be9da5fb0811ed5a0c79216628713846b103ac640eaba7267ff2ed4?w=660&q=85',
		source: 'Her World'
	},
	'moto jacket': {
		imageUrl:
			'https://images.pexels.com/photos/15231601/pexels-photo-15231601.jpeg?auto=compress&cs=tinysrgb&w=600',
		source: 'Pexels'
	},
	'ballet flats': {
		imageUrl:
			'https://cdn.shopify.com/s/files/1/0193/9085/7315/files/ballet_flat_blog_image_3_1024x1024.jpg?v=1662368133',
		source: 'Bloch'
	},
	'barrel jeans': {
		imageUrl: 'https://media.stylist.co.uk/app/uploads/2025/03/albaray-1120x1120.jpg',
		source: 'Stylist'
	},
	'butter yellow': {
		imageUrl: 'https://style2bloom.com/outfits/look-107.webp',
		source: 'Style2Bloom'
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
