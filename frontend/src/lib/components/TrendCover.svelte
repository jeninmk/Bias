<script lang="ts">
	import {
		CATEGORY_LABELS,
		COLOR_HEX,
		CURATED_COVERS,
		STAGE_LABELS,
		bandForScore,
		formatPercent,
		searchSuggestionFor,
		slugify
	} from '$lib/trends';
	import type { CoverImage, ScoredTrend } from '$lib/types';
	import ColorSwatch from '$lib/components/ColorSwatch.svelte';
	import { proxyImageUrl } from '$lib/img';

	export let trend: ScoredTrend;
	export let rank: number;
	export let featured = false;

	$: band = bandForScore(trend.score.trendScore);
	$: curated = CURATED_COVERS[trend.canonicalAttribute] ?? [];
	let photos: CoverImage[] = [];
	$: photos =
		curated.length > 0
			? curated.map((c) => ({
					imageUrl: proxyImageUrl(c.imageUrl) ?? c.imageUrl,
					source: c.source,
					articleUrl: null,
					articleTitle: null
				}))
			: trend.coverImage
				? [{ ...trend.coverImage, imageUrl: proxyImageUrl(trend.coverImage.imageUrl) ?? trend.coverImage.imageUrl }]
				: [];
	$: isColor = trend.attributeType === 'color';
	$: hex = COLOR_HEX[trend.canonicalAttribute];
	$: seenIn = trend.sourceCategories.slice(0, 3).map((c) => CATEGORY_LABELS[c] ?? c);
	$: staying = trend.stayingPower;
	$: streakLine =
		staying && staying.weeksInTop5 > 0
			? `${staying.weeksInTop5} ${staying.weeksInTop5 === 1 ? 'week' : 'weeks'} in the Top 5`
			: staying && staying.currentStreakWeeks > 1
				? `${staying.currentStreakWeeks} week Top 10 streak`
				: staying && staying.weeksInTop10 > 0
					? `${staying.weeksInTop10} ${staying.weeksInTop10 === 1 ? 'week' : 'weeks'} in the Top 10`
					: null;
	$: suggestion = searchSuggestionFor(trend.canonicalAttribute);
</script>

<a href="/trends/{slugify(trend.canonicalAttribute)}" class="trend-card group block">
	<div class="cluster" class:featured>
		{#if photos.length > 0}
			<img
				src={photos[0].imageUrl}
				alt={photos[0].articleTitle ?? trend.canonicalAttribute}
				loading="lazy"
				class="photo photo-main"
			/>
			{#if photos[1]}
				<img
					src={photos[1].imageUrl}
					alt=""
					loading="lazy"
					class="photo photo-second"
				/>
			{/if}
			{#if photos[2]}
				<img src={photos[2].imageUrl} alt="" loading="lazy" class="photo photo-third" />
			{/if}
			<span class="photo-credit">Photo: {photos[0].source}</span>
			{#if isColor && hex}
				<ColorSwatch {hex} label={trend.canonicalAttribute} />
			{/if}
		{:else if isColor && hex}
			<div class="photo photo-main" style="background-color: {hex}"></div>
		{:else}
			<div class="photo photo-main typographic">
				<p>{trend.attributeType}</p>
				<strong>{trend.canonicalAttribute}</strong>
			</div>
		{/if}

		<span class="rank">No. {String(rank).padStart(2, '0')}</span>
		<span class="score-stamp">
			<strong>{trend.score.trendScore}</strong>
			<small>{band.label}</small>
		</span>
	</div>

	<div class="card-copy">
		<div class="title-row">
			<h3>{trend.canonicalAttribute}</h3>
			<span>{STAGE_LABELS[trend.stage]}</span>
		</div>
		{#if streakLine}
			<p class="streak">{streakLine}</p>
		{/if}
		<p class="evidence">
			{#if seenIn.length}
				Seen in {seenIn.join(', ')}
			{/if}
			{#if trend.velocityRate !== 0}
				{' · '}
				<strong class:up={trend.velocityRate >= 0} class:down={trend.velocityRate < 0}>
					{formatPercent(trend.velocityRate)}
				</strong>
				week over week
			{/if}
		</p>
		<div class="sourcing">
			<strong>{suggestion.prompt}</strong>
			<span>Try searching <em>{suggestion.keyword}</em></span>
		</div>
	</div>
</a>

<style>
	.trend-card {
		--serif: 'Fraunces', Georgia, serif;
		--sans: 'Archivo', Arial, sans-serif;
		color: #1c1917;
	}

	.cluster {
		position: relative;
		aspect-ratio: 4 / 5;
		overflow: visible;
	}

	.cluster.featured {
		aspect-ratio: 16 / 10;
	}

	.photo {
		position: absolute;
		object-fit: cover;
		border: 5px solid #fff;
		background: #e7e5e4;
		box-shadow: 0 12px 28px rgba(28, 25, 23, 0.16);
		transition: transform 220ms ease;
	}

	.photo-main {
		left: 0;
		top: 0;
		width: 78%;
		height: 92%;
		transform: rotate(-1deg);
	}

	.photo-second {
		right: 0;
		bottom: 0;
		width: 48%;
		height: 58%;
		transform: rotate(3deg);
		z-index: 2;
	}

	.photo-third {
		right: 4%;
		top: 4%;
		width: 34%;
		height: 42%;
		transform: rotate(-3deg);
		z-index: 1;
	}

	.trend-card:hover .photo-main {
		transform: rotate(0deg) translateY(-3px);
	}

	.trend-card:hover .photo-second {
		transform: rotate(1deg) translateY(-3px);
	}

	.photo-credit {
		position: absolute;
		z-index: 4;
		left: 0.5rem;
		bottom: 0.75rem;
		background: rgba(255, 255, 255, 0.94);
		padding: 0.2rem 0.45rem;
		font-family: var(--sans);
		font-size: 0.7rem;
		font-weight: 700;
		letter-spacing: 0.04em;
		text-transform: uppercase;
		color: #57534e;
	}

	.rank {
		position: absolute;
		z-index: 5;
		left: -0.25rem;
		top: -0.75rem;
		background: #fff;
		border: 1px solid #1c1917;
		box-shadow: 4px 4px 0 #4a0e0e;
		padding: 0.35rem 0.55rem;
		font-family: var(--sans);
		font-size: 0.78rem;
		font-weight: 700;
		letter-spacing: 0.1em;
		text-transform: uppercase;
	}

	.score-stamp {
		position: absolute;
		z-index: 5;
		right: 0.25rem;
		top: 42%;
		width: 4.6rem;
		height: 4.6rem;
		border: 3px solid #b51f24;
		border-radius: 999px;
		background: rgba(255, 255, 255, 0.94);
		color: #b51f24;
		display: grid;
		place-content: center;
		text-align: center;
		transform: rotate(8deg);
	}

	.score-stamp strong {
		font-family: var(--serif);
		font-size: 1.65rem;
		line-height: 0.85;
	}

	.score-stamp small {
		font-family: var(--sans);
		font-size: 0.62rem;
		font-weight: 700;
		letter-spacing: 0.08em;
		text-transform: uppercase;
	}

	.typographic {
		display: flex;
		flex-direction: column;
		justify-content: flex-end;
		padding: 1rem;
		background: #e7e5e4;
	}

	.typographic p {
		font-family: var(--sans);
		font-size: 0.78rem;
		letter-spacing: 0.14em;
		text-transform: uppercase;
		color: #57534e;
	}

	.typographic strong {
		font-family: var(--serif);
		font-size: 2.4rem;
		line-height: 0.9;
		text-transform: capitalize;
	}

	.card-copy {
		padding: 1rem 0.25rem 0;
	}

	.title-row {
		display: flex;
		align-items: baseline;
		justify-content: space-between;
		gap: 1rem;
		border-top: 2px solid #1c1917;
		padding-top: 0.75rem;
	}

	.title-row h3 {
		margin: 0;
		font-family: var(--serif);
		font-size: 2rem;
		line-height: 0.95;
		font-weight: 800;
		text-transform: capitalize;
	}

	.trend-card:hover h3 {
		color: #b51f24;
		text-decoration: underline;
		text-underline-offset: 0.2rem;
	}

	.title-row span,
	.streak {
		font-family: var(--sans);
		font-size: 0.78rem;
		font-weight: 700;
		letter-spacing: 0.12em;
		text-transform: uppercase;
	}

	.title-row span {
		color: #b51f24;
	}

	.streak {
		margin: 0.55rem 0 0;
		color: #57534e;
	}

	.evidence {
		margin: 0.55rem 0 0;
		font-size: 0.92rem;
		font-weight: 550;
		line-height: 1.5;
		color: #57534e;
	}

	.evidence .up {
		color: #047857;
	}

	.evidence .down {
		color: #b51f24;
	}

	.sourcing {
		margin-top: 0.85rem;
		border-left: 3px solid #b51f24;
		background: #fff;
		padding: 0.7rem 0.8rem;
	}

	.sourcing strong {
		display: block;
		font-family: var(--serif);
		font-size: 1.22rem;
		font-weight: 800;
		line-height: 1.05;
	}

	.sourcing span {
		display: block;
		margin-top: 0.3rem;
		font-family: var(--sans);
		font-size: 0.78rem;
		line-height: 1.45;
		letter-spacing: 0.04em;
		text-transform: uppercase;
		color: #57534e;
	}

	.sourcing em {
		color: #b51f24;
		font-style: normal;
		font-weight: 700;
	}

	@media (prefers-reduced-motion: reduce) {
		.photo {
			transition: none;
		}
	}
</style>
