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

/** Hand-picked cover photos per trend, 2 to 3 each. The automatic
 * covers come from the newest article that mentions a trend, which
 * can show the wrong thing, so curated photos always win when they
 * exist. No two photos for one trend come from the same source.
 * Add one entry per new photo, and one list per new trend. */
export interface CuratedCover {
	imageUrl: string;
	source: string;
}

export const CURATED_COVERS: Record<string, CuratedCover[]> = {
	denim: [
		{
			imageUrl: 'https://cdn.cosmos.so/b6d83ceb-3e28-40bd-9130-6583975a200b?format=webp&w=1200',
			source: 'Cosmos'
		},
		{
			imageUrl: 'https://image.elle.no/840537.webp?imageId=840537&x=0.00&y=0.00&cropw=100.00&croph=100.00&width=960&height=1440&format=jpg',
			source: 'Elle Norway'
		},
		{
			imageUrl: 'https://images.squarespace-cdn.com/content/v1/56e08f834c2f850f604de326/1711462775627-VOBGM0LFO3RRBYLTX8TC/10.+112024.02.06_VOGUE_HK_07_116_finals_2500px+copy.jpg?format=750w',
			source: 'Vogue Hong Kong'
		}
	],
	'forest green': [
		{
			imageUrl: 'https://images.squarespace-cdn.com/content/v1/5952b8632994ca7b0aaf5103/1506710086583-BG64A9MYIVXYVVIBOHDZ/040_065.jpg?format=1000w',
			source: 'Madame Figaro'
		},
		{
			imageUrl: 'https://ellearabia.com/media/cache/ckeditor_photo_thumnail/files/content-body-images/3d2b34606525933aaafbb21bfc768402.jpeg',
			source: 'Elle Arabia'
		},
		{
			imageUrl: 'https://images.squarespace-cdn.com/content/v1/593318afbf629a72e049bfe6/baf60a6e-7153-4fdf-8942-0cd1d70cb6df/DSC00752.jpg?format=2500w',
			source: 'Tony Ward'
		}
	],
	stripes: [
		{
			imageUrl: 'https://cdn.mos.cms.futurecdn.net/whowhatwear/posts/224499/-224499-1495073781285-image.jpg',
			source: 'Who What Wear'
		},
		{
			imageUrl: 'https://iavogue.tmgrup.com.tr/original/16-05/10/vogue_duses_0026.jpg',
			source: 'Vogue Türkiye'
		},
		{
			imageUrl: 'https://i.pinimg.com/originals/9a/26/4c/9a264cf1d49bcf561aac43718e4b9f43.jpg',
			source: 'Pinterest'
		}
	],
	navy: [
		{
			imageUrl: 'https://pah-agency.com/wp-content/uploads/2019/11/style_5b7e2073a63c8-1118x1400-818x1024.jpg',
			source: 'Vogue'
		},
		{
			imageUrl: 'https://hellomagazin.hr/wp-content/uploads/2024/11/Suvremena-zena-koja-moze-biti-sto-god-pozeli-envy-room-hello-magazine-hrvatska-croatia-nova-kolekcija-dizajn-nikica-vijeko-4.webp',
			source: 'Hello Magazine'
		},
		{
			imageUrl: 'https://thumbnews.nateimg.co.kr/view610///news.nateimg.co.kr/orgImg/sh/2023/02/22/6821513_1011358_5537.jpg',
			source: 'Marie Claire'
		}
	],
	'quiet luxury': [
		{
			imageUrl: 'https://i.pinimg.com/originals/ff/57/f5/ff57f5a6831f7684b657f560780fc431.jpg',
			source: 'Pinterest'
		},
		{
			imageUrl: 'https://mediaslide-us.storage.googleapis.com/marilyn-ny/pictures/1151/12882/square-1774035724-4ba830a1f5e9cae1062546bd56091632.jpg',
			source: 'Elle'
		},
		{
			imageUrl: 'https://www.harpersbazaar.rs/wp-content/uploads/2025/12/IMG_5809-819x1024.jpg',
			source: "Harper's Bazaar Serbia"
		}
	],
	'leopard print': [
		{
			imageUrl: 'https://images-prod.dazeddigital.com/1280/azure/dazed-prod/1160/6/1166737.jpg',
			source: 'Dazed'
		},
		{
			imageUrl: 'https://www.fashiongonerogue.com/wp-content/uploads/2013/09/retro-glamour3.jpg',
			source: 'Fashion Gone Rogue'
		},
		{
			imageUrl: 'https://i.tmgrup.com.tr/vogue/original/15-06/07/picture_1080p-62723.jpg',
			source: 'Vogue Türkiye'
		}
	],
	oxblood: [
		{
			imageUrl: 'https://cdn.cosmos.so/836bc4e5-4966-4826-b207-e32ce7c5e104?format=webp&w=1200',
			source: 'Cosmos'
		},
		{
			imageUrl: 'https://images.squarespace-cdn.com/content/v1/55f45174e4b0fb5d95b07f39/1670689539469-TZ9QJQ8L4QPQEUMDFTWE/Valentina-Sampaio-by-Lea-Winkler-Vogue-Scandinavia-Dec-2022-00001.jpeg',
			source: 'Vogue Scandinavia'
		},
		{
			imageUrl: 'https://www.harpersbazaar.rs/wp-content/uploads/2025/11/3-1-768x1024.jpg',
			source: "Harper's Bazaar Serbia"
		}
	],
	sheer: [
		{
			imageUrl: 'https://cdn.cosmos.so/d3e626c0-6e37-4590-af64-a261d234b3d0?format=webp&w=1200',
			source: 'Cosmos'
		},
		{
			imageUrl: 'https://s.lahamag.com/attachments/40/1422016132.878484.original.jpg',
			source: 'Laha Magazine'
		},
		{
			imageUrl: 'https://www.issue-mag.it/wp-content/uploads/2025/08/TRANSPARENCIAS-ETEREAS-9.jpg',
			source: 'Issue Magazine'
		}
	],
	'chocolate brown': [
		{
			imageUrl: 'https://i.pinimg.com/originals/33/7d/c6/337dc6e72f820326b97533e52a9ef179.png',
			source: 'Vogue'
		},
		{
			imageUrl: 'https://i.pinimg.com/originals/d7/18/50/d718505e60e2d05f7a7da50902f6061e.jpg',
			source: 'Pinterest'
		},
		{
			imageUrl: 'https://cassette.sphdigital.com.sg/image/harpersbazaar/bec79200c38931392591fd84282e1d432a633eecbf7c0cb1d41789190e47ad4b?w=530&',
			source: "Harper's Bazaar Singapore"
		}
	],
	'oversized blazer': [
		{
			imageUrl: 'https://i.pinimg.com/originals/e2/f4/42/e2f442542f4673083bf2bce5458d15f5.jpg',
			source: 'Pinterest'
		},
		{
			imageUrl: 'https://files.elle.gr/Content/ImagesDatabase/7f/7fbadf63b00e426ab43701956c135b00.jpg?v=1&maxwidth=800&originalwidth=1365&',
			source: 'Elle Greece'
		},
		{
			imageUrl: 'https://cdn.mos.cms.futurecdn.net/whowhatwear/posts/308891/fall-2023-runway-basics-308891-1692217571033-main-1024-80.jpg.webp',
			source: 'Who What Wear'
		}
	],
	plaid: [
		{
			imageUrl: 'https://blushes.ca/wp-content/uploads/2021/03/SilasTsang_2_Low-final-960x1200.jpg',
			source: 'Blushes'
		},
		{
			imageUrl: 'https://images.squarespace-cdn.com/content/v1/5c3e73bd8f51307e9c226413/1548271684827-L4DRNH3GQTPAPJJR13A2/singles+magazine11.jpeg?format=1000w',
			source: 'Singles Magazine'
		},
		{
			imageUrl: 'https://issue-mag.cl/wp-content/uploads/2025/05/temp-24-1.jpg',
			source: 'Issue Magazine'
		}
	],
	'polka dots': [
		{
			imageUrl: 'https://hollimodels.com.mx/wp-content/uploads/2025/08/2585121-800w-731x1024.jpg',
			source: '5Eleven Magazine'
		},
		{
			imageUrl: 'https://i.mdel.net/i/db/2020/6/1348032/1348032-800w.jpg',
			source: "Harper's Bazaar Arabia"
		},
		{
			imageUrl: 'https://images.squarespace-cdn.com/content/v1/605e3436310d496b1bb3111c/32488a37-8a43-4b49-9cff-313517353ba9/HUB03.jpg?format=1000w',
			source: 'Hube Magazine'
		}
	],
	'eclectic maximalist': [
		{
			imageUrl: 'https://www.thefashionspot.com/wp-content/uploads/sites/11/gallery/dolce-gabbana-fall-2018/dolce-e-gabb-rf18-0964.jpg',
			source: 'The Fashion Spot'
		},
		{
			imageUrl: 'https://static-spur.hpplus.jp/upload/image/manager/159/eTY3YFA-1200.jpg',
			source: 'SPUR'
		},
		{
			imageUrl: 'https://i.pinimg.com/originals/a3/b4/f1/a3b4f11b817e9546eb1d90bd47aa1a22.jpg',
			source: 'Pinterest'
		}
	],
	'moto jacket': [
		{
			imageUrl: 'https://i.pinimg.com/originals/53/42/a9/5342a940cb892cd2f4a284fb048964c3.png',
			source: 'Pinterest'
		},
		{
			imageUrl: 'https://bazaarvietnam.vn/wp-content/uploads/2024/09/BZVN-Jennie-Debut-Solo-Album-3.jpg',
			source: "Harper's Bazaar"
		},
		{
			imageUrl: 'https://images.squarespace-cdn.com/content/v1/5ec84d3b5ab5c07d71957b17/1590217071290-BFVO94KN0BSK82WSIMSQ/vogue+japan.jpg?format=750w',
			source: 'Vogue Japan'
		}
	],
	'ballet flats': [
		{
			imageUrl: 'https://cdn.phia.com/editorial-manager/editorials/3624c7b6d7824d8172a89df09d0aa9ce2a8cf6ef75be70d9aa700a3bd75fab76.jpg',
			source: 'Phia'
		},
		{
			imageUrl: 'https://iavogue.tmgrup.com.tr/original/24-10/23/blu_a99534066.jpg',
			source: 'Vogue Türkiye'
		},
		{
			imageUrl: 'https://www.yesasia.ru/wp-content/uploads/2026/10/image-36-1280x1600.avif',
			source: "Harper's Bazaar Korea"
		}
	],
	'barrel jeans': [
		{
			imageUrl: 'https://buscandoenelarmario.com/wp-content/uploads/2025/04/BARREL-LEG-JEANS-231224-GettyImages-1509951163.jpg',
			source: 'Getty Images'
		},
		{
			imageUrl: 'https://www.thefashionspot.com/wp-content/uploads/sites/11/gallery/paris-fashion-week-street-style-fall-2019/paris-str-a-rf19-5452.jpg',
			source: 'The Fashion Spot'
		},
		{
			imageUrl: 'https://parade.com/.image/ODowMDAwMDAwMDAxMzY0Njk1/street-style-paris-fashion-week-womenswear-spring-summer-2026-day-eight.jpg?profile=w2560&x=50&y=50',
			source: 'Parade'
		}
	],
	'butter yellow': [
		{
			imageUrl: 'https://cdn.cosmos.so/b453a654-adea-407e-924a-355972dd7756?format=webp&w=1200',
			source: 'Cosmos'
		},
		{
			imageUrl: 'https://celebmafia.com/wp-content/uploads/2022/01/grace-elizabeth-us-elle-february-2022-16.jpg',
			source: 'Elle US'
		},
		{
			imageUrl: 'https://media.sheerluxe.me/GiSoQTMEmABjzcbJmmAZVy5xzSc=/900x0/smart/https%3A%2F%2Fsheerluxe.me%2Fsites%2Fsheerluxe-me%2Ffiles%2Farticles%2F2025%2F03%2Ftove-dress.jpg?itok=xVAkDeM-',
			source: 'SheerLuxe'
		}
	],
	gingham: [
		{
			imageUrl: 'https://img-cdn.publive.online/filters:format(webp)/elle-india/media/media_files/2025/06/10/2xMhP4zzH1D0hBrXdLpt.png',
			source: 'Elle India'
		},
		{
			imageUrl: 'https://cdn.mos.cms.futurecdn.net/MeWwwVX3o9CGwTrmaiz4To.jpg',
			source: 'Who What Wear'
		},
		{
			imageUrl: 'https://media.sheerluxe.com/foItnt7Cvm_e5hTwVDbpJzVETEY=/1600x900/smart/https%3A%2F%2Fsheerluxe.com%2Fsites%2Fsheerluxe%2Ffiles%2Farticles%2F2026%2F04%2Fsite-assets-lg-gingham.jpg',
			source: 'SheerLuxe'
		}
	],
	'pencil skirt': [
		{
			imageUrl: 'https://cdn.mos.cms.futurecdn.net/R4L2HFhzeJA3EjnFWGqaHh.jpg',
			source: 'Who What Wear'
		},
		{
			imageUrl: 'https://elle-baltic.com/wp-content/uploads/2025/12/Mugler-clp-S26-097.jpg',
			source: 'Elle Baltic'
		},
		{
			imageUrl: 'https://media.sheerluxe.com/_G8yfZC2-4up-bhTJSxkrIIMmP0=/1600x900/smart/https%3A%2F%2Fsheerluxe.com%2Fsites%2Fsheerluxe%2Ffiles%2Farticles%2F2025%2F09%2Fsl-site-assets-160925-hero-5-trends-to-take-to-the-office.jpg',
			source: 'SheerLuxe'
		}
	],
	'maxi skirt': [
		{
			imageUrl: 'https://cdn.mos.cms.futurecdn.net/xeksSVEbx6ayRmnLNKJKne.jpg',
			source: 'Who What Wear'
		},
		{
			imageUrl: 'https://img-cdn.publive.online/filters:format(webp)/elle-india/media/media_files/2025/09/25/gettyimages-1344763446-2025-09-25-16-58-57.jpg',
			source: 'Elle India'
		},
		{
			imageUrl: 'https://media.sheerluxe.com/fkaiYCfQJLpRfNBbp46uG9D1ers=/1600x900/smart/https%3A%2F%2Fsheerluxe.com%2Fsites%2Fsheerluxe%2Ffiles%2Farticles%2F2025%2F05%2Fsl-site-assets-210525-thumb-hero-white-skirts-3-ways.png',
			source: 'SheerLuxe'
		}
	],
	balletcore: [
		{
			imageUrl: 'https://www.datocms-assets.com/39109/1657829949-ballet-flats-trend-miu-miu.jpg?fm=jpg&w=1200',
			source: 'L\'Officiel USA'
		},
		{
			imageUrl: 'https://cdn.mos.cms.futurecdn.net/6EHUTo9TvvC3xVLmd8W6ZV.jpg',
			source: 'Marie Claire UK'
		},
		{
			imageUrl: 'https://media.sheerluxe.com/7FF5UNxSlCNq6caVq_aQSWHS-9A=/1600x900/smart/https%3A%2F%2Fsheerluxe.com%2Fsites%2Fsheerluxe%2Ffiles%2Farticles%2F2025%2F02%2Fsl-site-assets-060325-hero-the-edit-ballet-core-2.png',
			source: 'SheerLuxe'
		}
	],
	'office siren': [
		{
			imageUrl: 'https://cdn.mos.cms.futurecdn.net/whowhatwear/posts/310783/office-siren-tiktok-trend-310783-1700824054431-image.jpg',
			source: 'Who What Wear UK'
		},
		{
			imageUrl: 'https://imgix.bustle.com/uploads/image/2024/1/3/ee9a62b2-8b64-493d-bd2e-9411d5ce853e-snapinstaapp_412130364_315749524763261_395511305255764285_n_1080.jpg?w=1080&fm=jpg',
			source: 'W Magazine'
		},
		{
			imageUrl: 'https://images-prod.dazeddigital.com/720/657-182-720-480/azure/dazed-prod/1370/4/1374008.jpg',
			source: 'Dazed'
		}
	],
	'zebra print': [
		{
			imageUrl: 'https://cdn.mos.cms.futurecdn.net/sqD4uZcvuW3GTf8zmAHo6H.jpg',
			source: 'Who What Wear'
		},
		{
			imageUrl: 'https://img-cdn.publive.online/filters:format(webp)/elle-india/media/media_files/2025/09/18/shailene-woodley-at-khaite-fashion-show-at-new-york-fashion-week-09-13-2025-4_thumbnail-2025-09-18-11-57-12.jpg',
			source: 'Elle India'
		},
		{
			imageUrl: 'https://assets.vogue.com/photos/6ac8fa5575474d35b1affcde/16:9/w_1280,c_limit/100926_zebraoutfitsholding.jpg',
			source: 'Vogue'
		}
	],
	'coastal grandmother': [
		{
			imageUrl: 'https://cdn.mos.cms.futurecdn.net/whowhatwear/posts/299793/coastal-grandma-aesthetic-299793-1656385961934-main.jpg',
			source: 'Who What Wear'
		},
		{
			imageUrl: 'https://img-cdn.publive.online/filters:format(webp)/elle-india/media/media_files/2026/04/30/4-2026-04-30-16-53-56.png',
			source: 'Elle India'
		},
		{
			imageUrl: 'https://assets.vogue.com/photos/5ba668444b31c82d20683c2a/16:9/w_1280,c_limit/09_milan_street_style_day_3.jpg',
			source: 'Vogue'
		}
	],
	lace: [
		{
			imageUrl: 'https://img-cdn.publive.online/filters:format(webp)/elle-india/media/media_files/2025/10/28/img_1128-2025-10-28-10-31-18.jpeg',
			source: 'Elle India'
		},
		{
			imageUrl: 'https://cdn.mos.cms.futurecdn.net/ta5kkeEdyc8GioJEKCmXcn.jpg',
			source: 'Who What Wear'
		},
		{
			imageUrl: 'https://image.elle.no/977348.jpg?imageId=977348&width=960&height=1280&format=jpg',
			source: 'Elle Norway'
		}
	]
};

/** Reader-facing sourcing language for the homepage annotations. These
 * are search suggestions for finding the look, not claims about the
 * exact item in a photograph. */
export interface SearchSuggestion {
	prompt: string;
	keyword: string;
	note: string;
}

export const SEARCH_SUGGESTIONS: Record<string, SearchSuggestion> = {
	oxblood: {
		prompt: 'Want to wear the trend?',
		keyword: 'oxblood leather bag',
		note: 'Deep red is moving from accent to anchor piece.'
	},
	'leopard print': {
		prompt: 'Where to source the look?',
		keyword: 'leopard opera coat',
		note: 'Leopard reads polished when the silhouette stays long and clean.'
	},
	sheer: {
		prompt: 'Love the texture?',
		keyword: 'sheer layered skirt',
		note: 'Sheer layers soften a darker palette without losing drama.'
	},
	'chocolate brown': {
		prompt: 'Want the softer neutral?',
		keyword: 'chocolate brown suede jacket',
		note: 'Brown is taking the place black usually holds.'
	},
	plaid: {
		prompt: 'Where to source the look?',
		keyword: 'brown plaid wool coat',
		note: 'Plaid works best when the rest of the outfit stays quiet.'
	},
	'polka dots': {
		prompt: 'Want to try the print?',
		keyword: 'black and white polka dot dress',
		note: 'The classic print is returning with a sharper silhouette.'
	},
	'oversized blazer': {
		prompt: 'Want the borrowed shape?',
		keyword: 'oversized charcoal blazer',
		note: 'Structure comes from the shoulder, ease from everything else.'
	},
	'ballet flats': {
		prompt: 'Where to source the look?',
		keyword: 'satin ballet flats bow',
		note: 'The flat is delicate, but the styling around it is not.'
	},
	'barrel jeans': {
		prompt: 'Want the new denim shape?',
		keyword: 'barrel leg jeans',
		note: 'Volume through the leg, cropped enough to show the shoe.'
	},
	'butter yellow': {
		prompt: 'Want the soft color hit?',
		keyword: 'butter yellow satin dress',
		note: 'Pale yellow is replacing cream as the gentle neutral.'
	},
	'moto jacket': {
		prompt: 'Where to source the look?',
		keyword: 'vintage leather moto jacket',
		note: 'Worn-in leather keeps the outfit from feeling too polished.'
	},
	'eclectic maximalist': {
		prompt: 'Want more is more?',
		keyword: 'eclectic maximalist outfit',
		note: 'Pattern, texture, and color are layered on purpose.'
	},
	denim: {
		prompt: 'Want the full denim look?',
		keyword: 'dark denim matching set',
		note: 'Denim is being styled as a complete outfit again.'
	},
	lace: {
		prompt: 'Love the texture?',
		keyword: 'lace layering top',
		note: 'Lace is showing up as a layer, not only a dress fabric.'
	},
	stripes: {
		prompt: 'Where to source the look?',
		keyword: 'striped oversized shirt',
		note: 'A stripe gives a simple outfit its graphic line.'
	},
	navy: {
		prompt: 'Want the quieter dark?',
		keyword: 'navy wool coat',
		note: 'Navy softens tailoring without losing authority.'
	},
	'quiet luxury': {
		prompt: 'Want the understated version?',
		keyword: 'quiet luxury cashmere coat',
		note: 'The signal is fabric and fit, not a visible logo.'
	},
	'forest green': {
		prompt: 'Want the deep color?',
		keyword: 'forest green velvet dress',
		note: 'Forest green carries the richness of black with more warmth.'
	},
	gingham: {
		prompt: 'Want to try the print?',
		keyword: 'gingham midi dress',
		note: 'Gingham is moving away from sweet and toward graphic.'
	},
	'maxi skirt': {
		prompt: 'Where to source the look?',
		keyword: 'satin maxi skirt',
		note: 'The long skirt is doing the work of a dress.'
	},
	'pencil skirt': {
		prompt: 'Want the sharper silhouette?',
		keyword: 'black pencil skirt outfit',
		note: 'The narrow skirt is back with softer tops.'
	},
	balletcore: {
		prompt: 'Want the ballet reference?',
		keyword: 'balletcore wrap top',
		note: 'Wrap shapes and satin details carry the look.'
	},
	'office siren': {
		prompt: 'Where to source the look?',
		keyword: 'office siren outfit',
		note: 'Tailoring gets a narrower, more deliberate edge.'
	},
	'zebra print': {
		prompt: 'Want the graphic print?',
		keyword: 'zebra print coat',
		note: 'Zebra is the sharper alternative to leopard.'
	},
	'coastal grandmother': {
		prompt: 'Want the relaxed version?',
		keyword: 'linen coastal outfit',
		note: 'Linen, knits, and easy neutrals define the look.'
	}
};

export function searchSuggestionFor(canonicalAttribute: string): SearchSuggestion {
	return (
		SEARCH_SUGGESTIONS[canonicalAttribute] ?? {
			prompt: 'Want to wear the trend?',
			keyword: `${canonicalAttribute} outfit`,
			note: 'Start with the trend name, then narrow by silhouette and fabric.'
		}
	);
}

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
