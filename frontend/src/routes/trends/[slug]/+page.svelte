<script lang="ts">
	import BackendError from '$lib/components/BackendError.svelte';
	import VolumeChart from '$lib/components/VolumeChart.svelte';
	import {
		CATEGORY_LABELS,
		COLOR_HEX,
		CURATED_COVERS,
		SIGNAL_LABELS,
		STAGE_LABELS,
		STAGE_STYLES,
		bandForScore,
		formatPercent
	} from '$lib/trends';
	import type { CoverImage } from '$lib/types';
	import ColorSwatch from '$lib/components/ColorSwatch.svelte';
	import { proxyImageUrl } from '$lib/img';
	import { page } from '$app/stores';
	import type { PageData } from './$types';

	export let data: PageData;

	$: detail = data.detail;
	$: trend = detail?.trend;
	$: metaDescription = !trend
		? 'Bias fashion trend report.'
		: `${trend.canonicalAttribute}: ${trend.attributeType} trend scored ${trend.score.trendScore}/100 ` +
			`(${STAGE_LABELS[trend.stage]?.toLowerCase() ?? trend.stage}). ` +
			(trend.forecast.weeksToPeak === 0
				? 'Projected to have peaked. '
				: `Projected to peak in ${trend.forecast.peakWindowStartWeeks}–${trend.forecast.peakWindowEndWeeks} weeks. `) +
			`Tracked from ${trend.sourceCategories.length} signal source${
				trend.sourceCategories.length === 1 ? '' : 's'
			}.`;
	$: metaImage = !trend
		? `${data.origin}/og-default.png`
		: (proxyImageUrl(trend.coverImage?.imageUrl) ?? `${data.origin}/og-default.png`);
	$: band = trend ? bandForScore(trend.score.trendScore) : null;
	$: curated = trend ? (CURATED_COVERS[trend.canonicalAttribute] ?? []) : [];
	// Curated photos first (2 to 3 per trend, each from a different
	// source), then the single automatic article photo, then nothing.
	let photos: CoverImage[] = [];
	$: photos =
		!trend
			? []
			: curated.length > 0
				? curated.map((c) => ({
						imageUrl: proxyImageUrl(c.imageUrl) ?? c.imageUrl,
						source: c.source,
						articleUrl: null,
						articleTitle: null
					}))
				: trend.coverImage
					? [{ ...trend.coverImage, imageUrl: proxyImageUrl(trend.coverImage.imageUrl) ?? trend.coverImage.imageUrl }]
					: [];
	$: peakLabel = !trend
		? ''
		: trend.forecast.weeksToPeak === 0
			? 'Already peaked'
			: `Peak in about ${trend.forecast.peakWindowStartWeeks} to ${trend.forecast.peakWindowEndWeeks} weeks`;
	$: asOfLabel = new Date('2026-11-23T12:00:00Z').toLocaleDateString('en-US', {
		month: 'long',
		day: 'numeric',
		year: 'numeric'
	});
	$: staying = trend?.stayingPower ?? null;
	$: stayingLine =
		staying && staying.weeksInTop5 > 0
			? `${staying.weeksInTop5} ${staying.weeksInTop5 === 1 ? 'week' : 'weeks'} in the Top 5`
			: staying && staying.weeksInTop10 > 0
				? `${staying.weeksInTop10} ${staying.weeksInTop10 === 1 ? 'week' : 'weeks'} in the Top 10`
				: null;
</script>

<svelte:head>
	{#if trend}
		<title>{trend.canonicalAttribute}: Trend Score {trend.score.trendScore}/100 · Bias</title>
	{:else}
		<title>Trend report · Bias</title>
	{/if}
	<meta name="description" content={metaDescription} />
	<link rel="canonical" href="{data.origin}/trends/{$page.params.slug}" />
	<meta property="og:type" content="article" />
	<meta property="og:title" content={trend ? `${trend.canonicalAttribute}: Bias trend report` : 'Bias trend report'} />
	<meta property="og:description" content={metaDescription} />
	<meta property="og:url" content="{data.origin}/trends/{$page.params.slug}" />
	<meta property="og:image" content={metaImage} />
	<meta name="twitter:card" content="summary_large_image" />
</svelte:head>

<div class="trend-report space-y-10">
	<a href="/" class="back-link">Back to the rack</a>

	{#if data.error}
		<BackendError message={data.error} apiBase={data.apiBase} />
	{/if}

	{#if trend && detail}
		<!-- Cover: curated photos first (2 to 3 per trend), then the
		     article photo, then the color block, then a typographic
		     block, so a cover always shows. The photos display in
		     portrait 3:4 slots instead of one wide banner that would
		     crop them. -->
		{#if photos.length > 0}
			<div
				class="grid gap-4 {photos.length === 1
					? 'grid-cols-1 justify-items-center'
					: photos.length === 2
						? 'grid-cols-2'
						: 'grid-cols-3'}"
			>
				{#each photos as photo, i (photo.imageUrl)}
					<figure class="relative {photos.length === 1 ? 'w-full max-w-md' : ''}">
						<img
							src={photo.imageUrl}
							alt={photo.articleTitle ?? trend.canonicalAttribute}
							class="aspect-[3/4] cover-photo w-full {photos.length === 1
								? 'bg-stone-100 object-contain'
								: 'object-cover'}"
						/>
						{#if i === 0 && trend.attributeType === 'color' && COLOR_HEX[trend.canonicalAttribute]}
							<ColorSwatch
								hex={COLOR_HEX[trend.canonicalAttribute]}
								label={trend.canonicalAttribute}
								size="detail"
							/>
						{/if}
						<figcaption class="photo-credit mt-2">
							Photo: {photo.source}
							{#if photo.articleTitle && photo.articleUrl}
								{' · '}
								<a
									href={photo.articleUrl}
									target="_blank"
									rel="noreferrer"
									class="font-semibold text-rose-900 hover:underline"
								>
									{photo.articleTitle}
								</a>
							{/if}
						</figcaption>
					</figure>
				{/each}
			</div>
		{:else if trend.attributeType === 'color' && COLOR_HEX[trend.canonicalAttribute]}
			<div
				class="cover-photo aspect-[16/9] w-full"
				style="background-color: {COLOR_HEX[trend.canonicalAttribute]}"
			></div>
		{:else}
			<div class="cover-photo flex aspect-[16/9] w-full flex-col justify-end bg-stone-200 p-6">
				<p class="eyebrow">
					{trend.attributeType} / Trend report
				</p>
				<p class="text-5xl font-black capitalize leading-none tracking-tight text-stone-800">
					{trend.canonicalAttribute}
				</p>
			</div>
		{/if}

		<!-- Header -->
		<section class="report-header flex flex-wrap items-start justify-between gap-4">
			<div>
				<p class="eyebrow">
					{trend.attributeType} / Trend report
				</p>
				<h1 class="trend-title mt-1 capitalize">
					{trend.canonicalAttribute}
				</h1>
				<p class="mt-2 max-w-xl text-sm leading-relaxed text-stone-600">
					{#if detail.rawTerms.length}
						Seen as {detail.rawTerms.map((t) => `“${t}”`).join(', ')} across
					{:else}
						Seen across
					{/if}
					{trend.sourceCategories.length} source categories, from {trend.observationCount} observations
					over 8 weeks.
				</p>
			</div>
			<div class="flex items-center gap-3">
				<span class="rounded-full px-3 py-1 text-sm font-semibold ring-1 {STAGE_STYLES[trend.stage]}">
					{STAGE_LABELS[trend.stage]}
				</span>
				{#if band && band.label !== STAGE_LABELS[trend.stage]}
					<span class="rounded-full px-3 py-1 text-sm font-semibold ring-1 {band.style}">
						{band.label}
					</span>
				{/if}
				<div class="score-panel px-5 py-3 text-center">
					<p class="score-number">{trend.score.trendScore}</p>
					<p class="mt-1 text-[11px] uppercase tracking-wide text-stone-600">Trend Score</p>
				</div>
			</div>
		</section>

		<!-- Forecast -->
		<section class="data-panel data-panel-red p-5">
			<h2 class="panel-label panel-label-red">Forecast</h2>
			<p class="mt-2 text-lg font-semibold">{peakLabel}</p>
			<p class="mt-1 text-sm text-stone-600">
				Projected peak score {trend.forecast.estimatedPeakScore} · momentum
				{formatPercent(trend.velocityRate)} week over week
				{#if trend.accelerationRate !== 0}
					({trend.accelerationRate > 0 ? 'accelerating' : 'decelerating'} by {Math.abs(
						Math.round(trend.accelerationRate * 100)
					)} pts)
				{/if}
				· confidence {trend.score.confidence}/100.
			</p>
		</section>

		<!-- Staying power -->
		{#if stayingLine}
			<section class="data-panel p-5">
				<h2 class="panel-label">Staying power</h2>
				<p class="mt-2 text-lg font-semibold">{stayingLine}</p>
				<p class="mt-1 text-sm text-stone-600">
					{#if staying}
						{staying.weeksInTop10}
						{staying.weeksInTop10 === 1 ? 'week' : 'weeks'} in the Top 10 in total
						{#if staying.currentStreakWeeks > 1}
							, including a {staying.currentStreakWeeks} week streak right now
						{/if}
						. A trend that keeps returning to the top ranks is steadier than one that
						flashes once and fades.
					{/if}
				</p>
			</section>
		{/if}

		<!-- Score breakdown -->
		<section>
			<h2 class="section-title">Score breakdown</h2>
			<p class="mt-1 text-sm text-stone-600">
				Each component is scored 0 to 100, then combined into the Trend Score.
			</p>
			<div class="data-panel mt-4 grid gap-x-8 gap-y-6 p-5 sm:grid-cols-2">
				{#each [
					{ label: SIGNAL_LABELS.velocity, value: trend.score.velocity, hint: `Week-over-week growth ${formatPercent(trend.velocityRate)}.` },
					{ label: SIGNAL_LABELS.volume, value: trend.score.volume, hint: `Decayed total volume ${trend.totalVolume.toLocaleString()}.` },
					{ label: SIGNAL_LABELS.breadth, value: trend.score.breadth, hint: `${trend.sourceCategories.length} of 17 source categories are observing this trend.` },
					{ label: SIGNAL_LABELS.sentiment, value: trend.score.sentiment, hint: 'How people feel about it, from recent mentions.' },
					{ label: SIGNAL_LABELS.resale, value: trend.score.resale, hint: 'Resale price premium vs retail plus sell-through. 50 when no resale data exists.' },
					{ label: SIGNAL_LABELS.authority, value: trend.score.authority, hint: 'Share of recent volume from runway, editorial, and color-authority sources.' }
				] as bar (bar.label)}
					<div>
						<div class="flex items-baseline justify-between text-sm">
							<span class="signal-label">{bar.label}</span>
							<span class="signal-value">{bar.value}</span>
						</div>
						<div class="mt-2 h-2 overflow-hidden bg-stone-200">
							<span class="signal-fill block h-full" style="width: {bar.value}%"></span>
						</div>
						<p class="mt-2 text-sm leading-relaxed text-stone-600">{bar.hint}</p>
					</div>
				{/each}
			</div>
		</section>

		<!-- Weekly curve -->
		<section>
			<h2 class="section-title">Weekly volume</h2>
			<p class="mt-1 text-sm text-stone-600">
				Raw weekly mentions and searches. Latest week {trend.latestWeekVolume.toLocaleString()} vs
				{trend.previousWeekVolume.toLocaleString()} the week before.
			</p>
			<div class="data-panel mt-4 p-4 sm:p-5">
				<VolumeChart weekly={detail.weekly} />
			</div>
		</section>

		<!-- Source breakdown -->
		<section>
			<h2 class="section-title">Which sources are driving it</h2>
			<p class="mt-1 text-sm text-stone-600">
				Cross-source confirmation is the strongest signal: the more categories independently
				observing a trend, the more real it is.
			</p>
			{#if detail.breakdown.length}
				<div class="data-panel mt-4 overflow-x-auto">
					<table class="w-full min-w-[640px] text-left text-sm">
						<thead>
							<tr class="border-b border-stone-200 text-xs uppercase tracking-wide text-stone-600">
								<th class="px-4 py-3 font-semibold">Source category</th>
								<th class="px-4 py-3 font-semibold">Sources</th>
								<th class="px-4 py-3 font-semibold">Volume</th>
								<th class="px-4 py-3 font-semibold">Share</th>
								<th class="px-4 py-3 font-semibold">Sentiment</th>
							</tr>
						</thead>
						<tbody>
							{#each detail.breakdown as b (b.category)}
								<tr class="border-b border-stone-100 last:border-0">
									<td class="px-4 py-3 font-semibold">{CATEGORY_LABELS[b.category] ?? b.category}</td>
									<td class="px-4 py-3 text-stone-600">{b.sources.join(', ')}</td>
									<td class="px-4 py-3">{b.volume.toLocaleString()}</td>
									<td class="px-4 py-3">{Math.round(b.volumeShare * 100)}%</td>
									<td class="px-4 py-3">
										{b.avgSentiment >= 0 ? '+' : ''}{b.avgSentiment.toFixed(2)}
									</td>
								</tr>
							{/each}
						</tbody>
					</table>
				</div>
			{:else}
				<p class="data-panel mt-4 p-5 text-sm text-stone-600">
					Per-source breakdown is not available from the backend for this trend yet.
				</p>
			{/if}
			<p class="mt-3 text-xs text-stone-600">
				Data as of {asOfLabel} · v1 seed data, curated. See the methodology page for limitations.
			</p>
		</section>
	{/if}
</div>

<style>
	.trend-report {
		--editorial-serif: 'Fraunces', Georgia, serif;
		--editorial-sans: 'Archivo', Arial, sans-serif;
	}

	.back-link {
		font-family: var(--editorial-sans);
		font-size: 0.82rem;
		font-weight: 700;
		letter-spacing: 0.14em;
		text-transform: uppercase;
		color: #b51f24;
	}

	.back-link:hover {
		text-decoration: underline;
		text-underline-offset: 0.25rem;
	}

	.cover-photo {
		border: 5px solid #fff;
		box-shadow: 0 12px 30px rgba(28, 25, 23, 0.14);
	}

	.photo-credit {
		font-family: var(--editorial-sans);
		font-size: 0.78rem;
		font-weight: 700;
		letter-spacing: 0.04em;
		text-transform: uppercase;
		color: #57534e;
	}

	.report-header {
		border-top: 2px solid #1c1917;
		padding-top: 1.25rem;
	}

	.eyebrow,
	.panel-label {
		font-family: var(--editorial-sans);
		font-size: 0.82rem;
		font-weight: 700;
		letter-spacing: 0.16em;
		text-transform: uppercase;
		color: #57534e;
	}

	.panel-label-red {
		color: #b51f24;
	}

	.trend-title {
		font-family: var(--editorial-serif);
		font-size: clamp(3rem, 8vw, 5.5rem);
		line-height: 0.9;
		font-weight: 800;
		letter-spacing: -0.035em;
	}

	.score-panel {
		border: 1px solid #e7e5e4;
		border-top: 4px solid #b51f24;
		background: #fff;
	}

	.score-number {
		font-family: var(--editorial-serif);
		font-size: 3rem;
		line-height: 0.9;
		font-weight: 800;
	}

	.data-panel {
		border: 1px solid #e7e5e4;
		border-top: 4px solid #1c1917;
		background: #fff;
	}

	.data-panel-red {
		border-top-color: #b51f24;
	}

	.section-title {
		font-family: var(--editorial-serif);
		font-size: 2rem;
		line-height: 1;
		font-weight: 800;
		letter-spacing: -0.02em;
	}

	.signal-label {
		font-family: var(--editorial-serif);
		font-size: 1.35rem;
		line-height: 1;
		font-weight: 800;
	}

	.signal-value {
		font-family: var(--editorial-sans);
		font-weight: 700;
	}

	.signal-fill {
		background: #4a0e0e;
	}
</style>
