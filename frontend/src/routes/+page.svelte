<script lang="ts">
	import BackendError from '$lib/components/BackendError.svelte';
	import TrendCover from '$lib/components/TrendCover.svelte';
	import { proxyImageUrl } from '$lib/img';
	import {
		CURATED_COVERS,
		SCORE_BANDS,
		SIGNAL_DESCRIPTIONS,
		SIGNAL_LABELS,
		STAGE_LABELS,
		bandForScore,
		searchSuggestionFor,
		slugify
	} from '$lib/trends';
	import type { PageData } from './$types';

	export let data: PageData;

	$: ranked = data.trends;
	$: featured = ranked[0];
	$: second = ranked[1];
	$: third = ranked[2];
	$: contents = ranked.slice(0, 5);
	$: deconstructed = ranked.slice(0, 3);
	$: rest = ranked.slice(1);
	$: categories = new Set(ranked.flatMap((t) => t.sourceCategories));
	$: featuredSuggestion = featured ? searchSuggestionFor(featured.canonicalAttribute) : null;

	function coverFor(canonicalAttribute: string | undefined) {
		if (!canonicalAttribute) return null;
		const cover = CURATED_COVERS[canonicalAttribute]?.[0] ?? null;
		return cover ? { ...cover, imageUrl: proxyImageUrl(cover.imageUrl) ?? cover.imageUrl } : null;
	}

	let copiedKeyword = '';

	// Search + filters for the trend wall below the fold.
	let query = '';
	let typeFilter = 'all';
	let stageFilter = 'all';

	const TYPE_FILTERS = [
		{ value: 'all', label: 'All types' },
		{ value: 'color', label: 'Colors' },
		{ value: 'pattern', label: 'Patterns' },
		{ value: 'silhouette', label: 'Silhouettes' },
		{ value: 'item', label: 'Items' },
		{ value: 'fabric', label: 'Fabrics' },
		{ value: 'aesthetic', label: 'Aesthetics' }
	];

	const STAGE_FILTERS = [
		{ value: 'all', label: 'All stages' },
		{ value: 'emerging', label: 'Emerging' },
		{ value: 'rising', label: 'Rising' },
		{ value: 'peak', label: 'Peak' },
		{ value: 'declining', label: 'Declining' },
		{ value: 'dead', label: 'Dead' }
	];

	$: filtered = rest.filter((trend) => {
		const q = query.trim().toLowerCase();
		return (
			(!q || trend.canonicalAttribute.toLowerCase().includes(q)) &&
			(typeFilter === 'all' || trend.attributeType === typeFilter) &&
			(stageFilter === 'all' || trend.stage === stageFilter)
		);
	});

	function rankOf(canonicalAttribute: string): number {
		return ranked.findIndex((t) => t.canonicalAttribute === canonicalAttribute) + 1;
	}

	async function copyKeyword(keyword: string) {
		try {
			await navigator.clipboard.writeText(keyword);
			copiedKeyword = keyword;
			setTimeout(() => {
				if (copiedKeyword === keyword) copiedKeyword = '';
			}, 1800);
		} catch {
			copiedKeyword = '';
		}
	}
</script>

<svelte:head>
	<title>{featured ? `${featured.canonicalAttribute} is No. 01 — ` : ''}Bias: The Trend File</title>
	<meta
		name="description"
		content="Bias scores fashion trends — colors, patterns, silhouettes, items, fabrics, aesthetics — from editorial, search, video, celebrity, and resale signals, and projects when each one will peak."
	/>
	<link rel="canonical" href="{data.origin}/" />
	<meta property="og:type" content="website" />
	<meta property="og:site_name" content="Bias" />
	<meta property="og:title" content="Bias: The Trend File" />
	<meta
		property="og:description"
		content="Fashion trend forecasting: every trend scored 0–100 from live signals, with a projected peak window."
	/>
	<meta property="og:url" content="{data.origin}/" />
	<meta property="og:image" content="{data.origin}/og-default.png" />
	<meta name="twitter:card" content="summary_large_image" />
</svelte:head>

<div class="trend-file space-y-12">
	{#if data.error && !featured}
		<BackendError message={data.error} apiBase={data.apiBase} />
	{/if}

	{#if ranked.length === 0 && !data.error}
		<p class="text-base font-semibold text-stone-600">No trends returned yet.</p>
	{/if}

	{#if featured}
		<!-- Lead story: the top ranked trend is the headline. -->
		<section class="lead-story">
			<div class="lead-copy">
				<p class="lead-kicker">Bias annotated <span>The Trend File</span></p>
				<p class="lead-rank">No. 01 this week</p>
				<h1>
					<span>{featured.canonicalAttribute}</span>
					<em>is {STAGE_LABELS[featured.stage].toLowerCase()}</em>
				</h1>
				<p class="lead-deck">
					The top ranked trend right now, scored from the runway, the feed, resale, and the
					street. Not just what is trending. What to search for when you want the look.
				</p>

				<div class="lead-meta" aria-label="Top trend score">
					<strong>{featured.score.trendScore}</strong>
					<span>Trend Score</span>
					<span>{bandForScore(featured.score.trendScore).label}</span>
					<span class="capitalize">{featured.attributeType}</span>
				</div>

				{#if featuredSuggestion}
					<p class="lead-search">
						<strong>{featuredSuggestion.prompt}</strong>
						Try searching <em>{featuredSuggestion.keyword}</em>
					</p>
				{/if}

				<div class="lead-actions">
					<a href="/trends/{slugify(featured.canonicalAttribute)}">Read the trend report</a>
					{#if featuredSuggestion}
						<button type="button" on:click={() => copyKeyword(featuredSuggestion.keyword)}>
							{copiedKeyword === featuredSuggestion.keyword ? 'Copied' : 'Copy search'}
						</button>
					{/if}
				</div>

				<div class="stats">
					<span><strong>{ranked.length}</strong> trends tracked</span>
					<span><strong>{data.observationCount.toLocaleString()}</strong> observations</span>
					<span><strong>{categories.size}</strong> source categories live</span>
				</div>
			</div>

			<div class="hero-cluster" aria-label="Top three trend photographs">
				{#if second && coverFor(second.canonicalAttribute)}
					{@const cover = coverFor(second.canonicalAttribute)}
					<a
						class="hero-photo hero-photo-left"
						href="/trends/{slugify(second.canonicalAttribute)}"
						aria-label="No. 02 trend: {second.canonicalAttribute} — open trend report"
					>
						<img src={cover?.imageUrl} alt={second.canonicalAttribute} />
						<span class="rank-chip"><b>No. 02</b> {second.canonicalAttribute}</span>
						<span class="photo-credit">Photo: {cover?.source}</span>
					</a>
				{/if}

				{#if coverFor(featured.canonicalAttribute)}
					{@const cover = coverFor(featured.canonicalAttribute)}
					<a
						class="hero-photo hero-photo-main"
						href="/trends/{slugify(featured.canonicalAttribute)}"
						aria-label="No. 01 trend: {featured.canonicalAttribute} — open trend report"
					>
						<img src={cover?.imageUrl} alt={featured.canonicalAttribute} />
						<span class="rank-chip"><b>No. 01</b> {featured.canonicalAttribute}</span>
						<span class="photo-credit">Photo: {cover?.source}</span>
					</a>
				{/if}

				{#if third && coverFor(third.canonicalAttribute)}
					{@const cover = coverFor(third.canonicalAttribute)}
					<a
						class="hero-photo hero-photo-right"
						href="/trends/{slugify(third.canonicalAttribute)}"
						aria-label="No. 03 trend: {third.canonicalAttribute} — open trend report"
					>
						<img src={cover?.imageUrl} alt={third.canonicalAttribute} />
						<span class="rank-chip"><b>No. 03</b> {third.canonicalAttribute}</span>
						<span class="photo-credit">Photo: {cover?.source}</span>
					</a>
				{/if}

				<div class="hero-stamp" aria-hidden="true">
					<small>No. 01</small>
					<strong>{featured.score.trendScore}</strong>
					<small>{bandForScore(featured.score.trendScore).label}</small>
				</div>
			</div>
		</section>

		<!-- Contents and Deconstruct the look sit side by side on desktop. -->
		<section class="contents-deconstruct">
			<aside class="contents-panel">
				<h2>Contents / This week</h2>
				<ol>
					{#each contents as trend, i (trend.canonicalAttribute)}
						<li>
							<a href="/trends/{slugify(trend.canonicalAttribute)}">
								<span class="contents-rank">{String(i + 1).padStart(2, '0')}</span>
								<span class="contents-name">
									{trend.canonicalAttribute}
									<small>
										{STAGE_LABELS[trend.stage]} / {bandForScore(trend.score.trendScore).label}
									</small>
								</span>
								<span class="contents-score">{trend.score.trendScore}</span>
							</a>
						</li>
					{/each}
				</ol>
				<p class="contents-note">
					Up and coming first. Tap a trend for the forecast, the evidence, and the full score
					breakdown.
				</p>
			</aside>

			<section class="deconstruct">
				<div class="deconstruct-head">
					<h2>Deconstruct the look</h2>
					<p>Three trends to know, and the words to use when you go looking for them.</p>
				</div>
				<div class="deconstruct-list">
					{#each deconstructed as trend, i (trend.canonicalAttribute)}
						{@const suggestion = searchSuggestionFor(trend.canonicalAttribute)}
						<article>
							<div class="deconstruct-number">{i + 1}</div>
							<div>
								<p class="deconstruct-type">{trend.attributeType}</p>
								<h3>{trend.canonicalAttribute}</h3>
								<p class="deconstruct-note">{suggestion.note}</p>
								<div class="search-line">
									<strong>{suggestion.prompt}</strong>
									<span>Try searching <em>{suggestion.keyword}</em></span>
								</div>
								<div class="deconstruct-actions">
									<button type="button" on:click={() => copyKeyword(suggestion.keyword)}>
										{copiedKeyword === suggestion.keyword ? 'Copied' : 'Copy search'}
									</button>
									<a href="/trends/{slugify(trend.canonicalAttribute)}">Read the trend report</a>
								</div>
							</div>
						</article>
					{/each}
				</div>
			</section>
		</section>

		<!-- Cluster wall -->
		<section>
			<div class="section-head">
				<h2>Up and coming</h2>
				<p>
					Ranked by Trend Score. The cover cluster, the score, the staying power, and where to
					source the look.
				</p>
			</div>
			<div class="filter-bar" role="search">
				<label class="filter-field filter-query">
					<span>Search</span>
					<input
						type="search"
						bind:value={query}
						placeholder="leopard, sheer, blazer…"
						aria-label="Search trends"
					/>
				</label>
				<label class="filter-field">
					<span>Type</span>
					<select bind:value={typeFilter} aria-label="Filter by trend type">
						{#each TYPE_FILTERS as option (option.value)}
							<option value={option.value}>{option.label}</option>
						{/each}
					</select>
				</label>
				<label class="filter-field">
					<span>Stage</span>
					<select bind:value={stageFilter} aria-label="Filter by lifecycle stage">
						{#each STAGE_FILTERS as option (option.value)}
							<option value={option.value}>{option.label}</option>
						{/each}
					</select>
				</label>
				<span class="filter-count" aria-live="polite">
					{filtered.length} of {rest.length}
				</span>
			</div>
			{#if filtered.length === 0}
				<p class="text-sm font-semibold text-stone-600">
					No trends match that search. <button
						type="button"
						class="text-rose-900 underline underline-offset-2"
						on:click={() => {
							query = '';
							typeFilter = 'all';
							stageFilter = 'all';
						}}>Clear filters</button
					>
				</p>
			{/if}
			<div class="cluster-wall">
				{#each filtered as trend (trend.canonicalAttribute)}
					<div class="wall-item wall-item-{(filtered.indexOf(trend) % 3) + 1}">
						<TrendCover {trend} rank={rankOf(trend.canonicalAttribute)} />
					</div>
				{/each}
			</div>
		</section>

		<!-- Score decoder: below the trends, half width, soft cream -->
		<section class="decoder">
			<p class="decoder-label">How to read the chart</p>
			<h2>What the score means</h2>
			<p class="decoder-intro">
				Every trend scores 0 to 100. Here is what the number reads like, in plain words.
			</p>
			<ul class="band-list">
				{#each SCORE_BANDS as band (band.label)}
					<li>
						<span class="band-pill {band.style}">{band.label}</span>
						<span>
							<strong>{band.min} to {band.max}</strong>
							{' · '}{band.description}
						</span>
					</li>
				{/each}
			</ul>
			<h3>What goes into it</h3>
			<ul class="signal-list">
				{#each Object.entries(SIGNAL_LABELS) as [key, label] (key)}
					<li>
						<strong>{label}</strong>
						{' · '}{SIGNAL_DESCRIPTIONS[key]}
					</li>
				{/each}
			</ul>
			<p class="decoder-link">
				<a href="/methodology">How the score comes together</a>, with every source we watch.
			</p>
		</section>
	{/if}
</div>

<style>
	.trend-file {
		--serif: 'Fraunces', Georgia, serif;
		--sans: 'Archivo', Arial, sans-serif;
		--ink: #1c1917;
		--red: #b51f24;
		--oxblood: #4a0e0e;
		color: var(--ink);
		font-family: var(--sans);
	}

	.lead-story {
		display: grid;
		grid-template-columns: minmax(19rem, 0.88fr) minmax(0, 1.12fr);
		gap: 2.5rem;
		align-items: center;
		border-top: 3px solid var(--ink);
		padding-top: 1.75rem;
	}

	.lead-kicker,
	.lead-rank {
		margin: 0;
		font-size: 0.8rem;
		font-weight: 800;
		letter-spacing: 0.14em;
		text-transform: uppercase;
	}

	.lead-kicker span {
		color: var(--red);
	}

	.lead-rank {
		margin-top: 2rem;
		color: var(--red);
	}

	.lead-copy h1 {
		margin: 0.45rem 0 0;
		font-family: var(--serif);
		font-size: clamp(4rem, 8vw, 7rem);
		line-height: 0.88;
		font-weight: 850;
		letter-spacing: -0.04em;
		text-transform: capitalize;
	}

	.lead-copy h1 span,
	.lead-copy h1 em {
		display: block;
	}

	.lead-copy h1 em {
		margin-top: 0.12em;
		font-size: 0.58em;
		font-style: italic;
		font-weight: 800;
		color: var(--red);
		text-transform: none;
		letter-spacing: -0.01em;
		word-spacing: 0.08em;
	}

	.lead-deck {
		max-width: 36rem;
		margin: 1.35rem 0 0;
		font-size: 1.08rem;
		line-height: 1.65;
		font-weight: 550;
		color: #44403c;
	}

	.lead-meta {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 0.55rem 0.9rem;
		margin-top: 1.4rem;
		font-size: 0.82rem;
		font-weight: 800;
		letter-spacing: 0.08em;
		text-transform: uppercase;
	}

	.lead-meta strong {
		font-family: var(--serif);
		font-size: 3rem;
		line-height: 0.9;
		color: var(--red);
	}

	.lead-meta span + span {
		border-left: 2px solid #d6d3d1;
		padding-left: 0.9rem;
	}

	.lead-search {
		margin: 1.25rem 0 0;
		border-left: 4px solid var(--red);
		background: #fff;
		padding: 0.85rem 1rem;
		font-size: 1rem;
		line-height: 1.55;
		color: #44403c;
	}

	.lead-search strong {
		display: block;
		font-family: var(--serif);
		font-size: 1.3rem;
		line-height: 1.1;
		color: var(--ink);
	}

	.lead-search em {
		color: var(--red);
		font-style: normal;
		font-weight: 800;
	}

	.lead-actions {
		display: flex;
		flex-wrap: wrap;
		gap: 0.75rem;
		margin-top: 1.25rem;
	}

	.lead-actions a,
	.lead-actions button {
		border: 2px solid var(--ink);
		padding: 0.7rem 0.95rem;
		font-size: 0.82rem;
		font-weight: 800;
		letter-spacing: 0.06em;
		text-transform: uppercase;
	}

	.lead-actions a {
		background: var(--ink);
		color: #fff;
	}

	.lead-actions button {
		background: #fff;
		color: var(--ink);
		cursor: pointer;
	}

	.lead-actions a:hover,
	.lead-actions button:hover {
		border-color: var(--red);
		background: var(--red);
		color: #fff;
	}

	.stats {
		display: flex;
		flex-wrap: wrap;
		gap: 0.65rem 1.35rem;
		margin-top: 1.5rem;
		border-top: 1px solid #d6d3d1;
		border-bottom: 1px solid #d6d3d1;
		padding: 0.8rem 0;
		font-size: 0.8rem;
		font-weight: 700;
		letter-spacing: 0.05em;
		text-transform: uppercase;
		color: #57534e;
	}

	.stats strong {
		color: var(--ink);
	}

	.hero-cluster {
		position: relative;
		min-height: 36rem;
	}

	.hero-photo {
		position: absolute;
		display: block;
		border: 5px solid #fff;
		background: #e7e5e4;
		box-shadow: 0 14px 32px rgba(28, 25, 23, 0.18);
		overflow: hidden;
	}

	.hero-photo img {
		width: 100%;
		height: 100%;
		object-fit: cover;
		display: block;
	}

	.hero-photo .photo-credit {
		position: absolute;
		left: 0.45rem;
		bottom: 0.45rem;
		background: rgba(255, 255, 255, 0.96);
		padding: 0.25rem 0.45rem;
		font-size: 0.68rem;
		font-weight: 700;
		letter-spacing: 0.03em;
		text-transform: uppercase;
		color: #44403c;
	}

	/* Rank chip: makes the bulletin-board hierarchy unambiguous —
	   every photo says which rank it holds and what trend it shows. */
	.rank-chip {
		position: absolute;
		left: 0.45rem;
		top: 0.45rem;
		z-index: 5;
		display: flex;
		align-items: baseline;
		gap: 0.4rem;
		background: rgba(255, 255, 255, 0.96);
		border: 2px solid var(--ink);
		padding: 0.3rem 0.5rem;
		font-size: 0.72rem;
		font-weight: 800;
		letter-spacing: 0.04em;
		text-transform: capitalize;
		color: var(--ink);
	}

	.rank-chip b {
		background: var(--red);
		color: #fff;
		padding: 0.12rem 0.32rem;
		font-size: 0.66rem;
		letter-spacing: 0.08em;
	}

	.hero-photo-main {
		left: 22%;
		top: 0;
		width: 54%;
		height: 32rem;
		transform: rotate(-1deg);
		z-index: 2;
	}

	.hero-photo-left {
		left: 0;
		top: 10rem;
		width: 32%;
		height: 18rem;
		transform: rotate(-4deg);
		z-index: 3;
	}

	.hero-photo-right {
		right: 0;
		top: 7rem;
		width: 30%;
		height: 19rem;
		transform: rotate(3deg);
		z-index: 3;
	}

	/* The score stamp belongs to the No. 01 photo: it sits on the
	   featured trend's top-right corner, not floating over the board. */
	.hero-stamp {
		position: absolute;
		z-index: 7;
		right: 19%;
		top: 1.5rem;
		width: 6.25rem;
		height: 6.25rem;
		border: 3px solid var(--red);
		border-radius: 999px;
		background: rgba(255, 255, 255, 0.96);
		color: var(--red);
		display: grid;
		place-content: center;
		text-align: center;
		transform: rotate(-8deg);
	}

	.hero-stamp strong {
		font-family: var(--serif);
		font-size: 2.35rem;
		line-height: 0.85;
		font-weight: 850;
	}

	.hero-stamp small {
		font-size: 0.65rem;
		font-weight: 800;
		letter-spacing: 0.08em;
		text-transform: uppercase;
	}

	.contents-deconstruct {
		display: grid;
		grid-template-columns: minmax(18rem, 0.82fr) minmax(0, 1.18fr);
		gap: 2.75rem;
		align-items: start;
		border-top: 2px solid var(--ink);
		padding-top: 1.5rem;
	}

	.contents-panel h2,
	.deconstruct-head h2,
	.section-head h2 {
		margin: 0;
		font-family: var(--serif);
		font-size: clamp(2.1rem, 3.6vw, 2.85rem);
		line-height: 0.98;
		font-weight: 800;
		letter-spacing: -0.025em;
	}

	.contents-panel ol {
		list-style: none;
		margin: 1rem 0 0;
		padding: 0;
	}

	.contents-panel li {
		border-bottom: 1px solid #d6d3d1;
	}

	.contents-panel a {
		display: grid;
		grid-template-columns: 2.2rem 1fr auto;
		gap: 0.7rem;
		align-items: baseline;
		padding: 0.9rem 0;
	}

	.contents-panel a:hover .contents-name {
		color: var(--red);
		text-decoration: underline;
		text-underline-offset: 0.2rem;
	}

	.contents-rank {
		font-size: 0.82rem;
		font-weight: 800;
		color: var(--red);
	}

	.contents-name {
		font-family: var(--serif);
		font-size: 1.8rem;
		line-height: 0.98;
		font-weight: 750;
		text-transform: capitalize;
	}

	.contents-name small {
		display: block;
		margin-top: 0.35rem;
		font-family: var(--sans);
		font-size: 0.74rem;
		font-weight: 800;
		letter-spacing: 0.08em;
		text-transform: uppercase;
		color: #57534e;
	}

	.contents-score {
		font-size: 1.05rem;
		font-weight: 800;
	}

	.contents-note {
		margin-top: 1.1rem;
		font-size: 1rem;
		line-height: 1.6;
		font-weight: 550;
		color: #44403c;
	}

	.deconstruct-head p,
	.section-head p {
		max-width: 32rem;
		margin: 0.65rem 0 0;
		font-size: 1rem;
		line-height: 1.6;
		font-weight: 550;
		color: #44403c;
	}

	.deconstruct-list {
		margin-top: 1rem;
	}

	.deconstruct-list article {
		display: grid;
		grid-template-columns: 3.25rem 1fr;
		gap: 1rem;
		border-top: 1px solid #d6d3d1;
		background: #fff;
		padding: 1.1rem 1rem;
	}

	.deconstruct-list article:first-child {
		border-top: 4px solid var(--ink);
	}

	.deconstruct-list article:nth-child(2) {
		border-left: 4px solid var(--red);
	}

	.deconstruct-number {
		font-family: var(--serif);
		font-size: 2.7rem;
		line-height: 0.9;
		font-weight: 850;
		color: var(--red);
	}

	.deconstruct-type {
		margin: 0;
		font-size: 0.74rem;
		font-weight: 800;
		letter-spacing: 0.12em;
		text-transform: uppercase;
		color: #57534e;
	}

	.deconstruct-list h3 {
		margin: 0.25rem 0 0;
		font-family: var(--serif);
		font-size: 2.15rem;
		line-height: 0.98;
		font-weight: 800;
		text-transform: capitalize;
	}

	.deconstruct-note {
		margin: 0.65rem 0 0;
		font-size: 1rem;
		line-height: 1.6;
		font-weight: 550;
		color: #44403c;
	}

	.search-line {
		margin-top: 0.9rem;
		border-left: 4px solid var(--red);
		padding-left: 0.8rem;
	}

	.search-line strong {
		display: block;
		font-family: var(--serif);
		font-size: 1.25rem;
		font-weight: 800;
	}

	.search-line span {
		display: block;
		margin-top: 0.25rem;
		font-size: 0.9rem;
		font-weight: 650;
		line-height: 1.5;
		color: #44403c;
	}

	.search-line em {
		color: var(--red);
		font-style: normal;
		font-weight: 800;
	}

	.deconstruct-actions {
		display: flex;
		flex-wrap: wrap;
		gap: 0.65rem 1rem;
		align-items: center;
		margin-top: 0.95rem;
	}

	.deconstruct-actions button {
		border: 2px solid var(--ink);
		background: var(--ink);
		color: #fff;
		padding: 0.5rem 0.75rem;
		font-size: 0.78rem;
		font-weight: 800;
		letter-spacing: 0.06em;
		text-transform: uppercase;
		cursor: pointer;
	}

	.deconstruct-actions button:hover {
		background: var(--red);
		border-color: var(--red);
	}

	.deconstruct-actions a {
		font-size: 0.82rem;
		font-weight: 800;
		letter-spacing: 0.05em;
		text-transform: uppercase;
		color: var(--red);
	}

	.section-head {
		display: flex;
		align-items: baseline;
		justify-content: space-between;
		gap: 2rem;
		border-top: 2px solid var(--ink);
		padding-top: 1.25rem;
		margin-bottom: 1.5rem;
	}

	.section-head p {
		margin-top: 0;
	}

	.cluster-wall {
		display: grid;
		grid-template-columns: repeat(3, 1fr);
		gap: 3rem 1.5rem;
	}

	.filter-bar {
		display: flex;
		flex-wrap: wrap;
		align-items: flex-end;
		gap: 0.75rem 1rem;
		margin-bottom: 1.5rem;
		border: 1px solid #e7e5e4;
		background: #fff;
		padding: 0.85rem 1rem;
	}

	.filter-field {
		display: flex;
		flex-direction: column;
		gap: 0.3rem;
	}

	.filter-field > span {
		font-size: 0.68rem;
		font-weight: 800;
		letter-spacing: 0.1em;
		text-transform: uppercase;
		color: #57534e;
	}

	.filter-field input,
	.filter-field select {
		border: 2px solid #d6d3d1;
		background: #fafaf9;
		padding: 0.45rem 0.6rem;
		font: inherit;
		font-size: 0.9rem;
		font-weight: 600;
		color: var(--ink);
	}

	.filter-field input:focus,
	.filter-field select:focus {
		outline: 2px solid var(--red);
		outline-offset: 1px;
		border-color: var(--red);
	}

	.filter-query {
		flex: 1 1 14rem;
	}

	.filter-query input {
		width: 100%;
	}

	.filter-count {
		margin-left: auto;
		font-size: 0.78rem;
		font-weight: 800;
		letter-spacing: 0.06em;
		text-transform: uppercase;
		color: #57534e;
	}

	.wall-item-2 {
		margin-top: 2.5rem;
	}

	.wall-item-3 {
		margin-top: 1rem;
	}

	.decoder {
		max-width: 38rem;
		margin-inline: auto;
		border: 1px solid #e7e5e4;
		background: #fffbeb;
		padding: 1.6rem;
		box-shadow: 0 12px 30px rgba(28, 25, 23, 0.08);
	}

	.decoder-label {
		margin: 0;
		font-size: 0.78rem;
		font-weight: 800;
		letter-spacing: 0.14em;
		text-transform: uppercase;
		color: var(--red);
	}

	.decoder h2 {
		margin: 0.4rem 0 0;
		font-family: var(--serif);
		font-size: 2.55rem;
		line-height: 0.98;
		font-weight: 800;
	}

	.decoder-intro {
		margin: 0.75rem 0 0;
		font-size: 1rem;
		line-height: 1.6;
		font-weight: 550;
		color: #44403c;
	}

	.band-list,
	.signal-list {
		list-style: none;
		margin: 1rem 0 0;
		padding: 0;
	}

	.band-list li {
		display: flex;
		align-items: baseline;
		gap: 0.75rem;
		padding: 0.6rem 0;
		border-bottom: 1px solid #fde68a;
		font-size: 0.96rem;
		line-height: 1.55;
		font-weight: 550;
		color: #44403c;
	}

	.band-pill {
		flex: 0 0 7.5rem;
		border-radius: 999px;
		padding: 0.22rem 0.55rem;
		text-align: center;
		font-size: 0.78rem;
		font-weight: 800;
	}

	.decoder h3 {
		margin: 1.5rem 0 0;
		font-size: 0.82rem;
		font-weight: 800;
		letter-spacing: 0.12em;
		text-transform: uppercase;
	}

	.signal-list li {
		padding: 0.4rem 0;
		font-size: 0.96rem;
		line-height: 1.55;
		font-weight: 550;
		color: #44403c;
	}

	.decoder-link {
		margin-top: 1rem;
		font-size: 0.96rem;
		font-weight: 550;
		color: #44403c;
	}

	.decoder-link a {
		font-weight: 800;
		color: var(--red);
	}

	@media (max-width: 980px) {
		.lead-story,
		.contents-deconstruct {
			grid-template-columns: 1fr;
		}

		.lead-rank {
			margin-top: 1.4rem;
		}

		.cluster-wall {
			grid-template-columns: repeat(2, 1fr);
		}

		.wall-item-2,
		.wall-item-3 {
			margin-top: 0;
		}
	}

	@media (max-width: 640px) {
		.lead-story {
			gap: 1.5rem;
			padding-top: 1.25rem;
		}

		.lead-copy h1 {
			font-size: clamp(3.4rem, 16vw, 4.8rem);
		}

		.hero-cluster {
			display: grid;
			grid-template-columns: 1fr 1fr;
			gap: 0.9rem;
			min-height: 0;
		}

		.hero-photo {
			position: relative;
			width: 100%;
			height: auto;
			aspect-ratio: 4 / 3;
			transform: none;
		}

		.hero-photo-main {
			grid-column: 1 / -1;
			aspect-ratio: 16 / 10;
			order: -1;
		}

		.hero-stamp {
			right: 1.25rem;
			top: 1.25rem;
			width: 5.25rem;
			height: 5.25rem;
		}

		.contents-deconstruct {
			gap: 2.25rem;
		}

		.deconstruct-list article {
			grid-template-columns: 2.6rem 1fr;
			padding-inline: 0.8rem;
		}

		.section-head {
			display: block;
		}

		.section-head p {
			margin-top: 0.65rem;
		}

		.cluster-wall {
			grid-template-columns: 1fr;
		}
	}
</style>
