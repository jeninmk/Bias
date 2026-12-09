<script lang="ts">
	import BackendError from '$lib/components/BackendError.svelte';
	import TrendCover from '$lib/components/TrendCover.svelte';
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
	$: asOfLabel = new Date('2026-11-23T12:00:00Z').toLocaleDateString('en-US', {
		month: 'long',
		day: 'numeric',
		year: 'numeric'
	});

	function coverFor(canonicalAttribute: string | undefined) {
		if (!canonicalAttribute) return null;
		return CURATED_COVERS[canonicalAttribute]?.[0] ?? null;
	}

	let copiedKeyword = '';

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

<div class="trend-file space-y-14">
	<!-- Folio and masthead -->
	<header>
		<div class="folio">
			<span>Bias / The Trend File</span>
			<span>Week of {asOfLabel}</span>
			<strong>{data.observationCount.toLocaleString()} observations</strong>
		</div>
		<div class="masthead">
			<h1>BIAS <span>annotated</span></h1>
			<div class="issue">
				<span>Issue No.</span>
				<strong>{ranked.length}</strong>
				<span>The chart, deconstructed</span>
			</div>
		</div>
		<p class="deck">
			The trends gaining ground right now, scored from the runway, the feed, resale, and the
			street. Not just what is trending. What to search for when you want the look.
		</p>
		<div class="stats">
			<span><strong>{ranked.length}</strong> trends tracked</span>
			<span><strong>{data.observationCount.toLocaleString()}</strong> observations</span>
			<span><strong>{categories.size}</strong> source categories live</span>
			<span><strong>{data.weeksOfData}</strong> weeks of data</span>
		</div>
	</header>

	{#if data.error}
		<BackendError message={data.error} apiBase={data.apiBase} />
	{/if}

	{#if ranked.length === 0 && !data.error}
		<p class="text-sm text-stone-500">No trends returned yet.</p>
	{/if}

	{#if featured}
		<!-- Contents index and clustered hero spread -->
		<section class="hero-spread">
			<aside class="contents">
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

			<div class="hero-cluster">
				{#if second && coverFor(second.canonicalAttribute)}
					<a
						class="hero-photo hero-photo-left"
						href="/trends/{slugify(second.canonicalAttribute)}"
						aria-label="Open {second.canonicalAttribute}"
					>
						<img src={coverFor(second.canonicalAttribute)?.imageUrl} alt={second.canonicalAttribute} />
						<span>Photo: {coverFor(second.canonicalAttribute)?.source}</span>
					</a>
				{/if}

				{#if coverFor(featured.canonicalAttribute)}
					<a
						class="hero-photo hero-photo-main"
						href="/trends/{slugify(featured.canonicalAttribute)}"
						aria-label="Open {featured.canonicalAttribute}"
					>
						<img
							src={coverFor(featured.canonicalAttribute)?.imageUrl}
							alt={featured.canonicalAttribute}
						/>
						<span>Photo: {coverFor(featured.canonicalAttribute)?.source}</span>
					</a>
				{/if}

				{#if third && coverFor(third.canonicalAttribute)}
					<a
						class="hero-photo hero-photo-right"
						href="/trends/{slugify(third.canonicalAttribute)}"
						aria-label="Open {third.canonicalAttribute}"
					>
						<img src={coverFor(third.canonicalAttribute)?.imageUrl} alt={third.canonicalAttribute} />
						<span>Photo: {coverFor(third.canonicalAttribute)?.source}</span>
					</a>
				{/if}

				<div class="headline-panel">
					<strong>{featured.canonicalAttribute}</strong>
					<span>is {STAGE_LABELS[featured.stage].toLowerCase()}</span>
				</div>

				<div class="hero-stamp">
					<small>No. 01</small>
					<strong>{featured.score.trendScore}</strong>
					<small>{bandForScore(featured.score.trendScore).label}</small>
				</div>

				{#each deconstructed as trend, i (trend.canonicalAttribute)}
					{@const suggestion = searchSuggestionFor(trend.canonicalAttribute)}
					<div class="annotation annotation-{i + 1}">
						<span class="pin">{i + 1}</span>
						<div>
							<strong>{suggestion.prompt}</strong>
							<p>Try searching <em>{suggestion.keyword}</em></p>
						</div>
					</div>
				{/each}
			</div>
		</section>

		<!-- Deconstruct the look -->
		<section class="deconstruct">
			<div class="section-head">
				<h2>Deconstruct the look</h2>
				<p>Three trends to know, and the words to use when you go looking for them.</p>
			</div>
			<div class="deconstruct-grid">
				{#each deconstructed as trend, i (trend.canonicalAttribute)}
					{@const suggestion = searchSuggestionFor(trend.canonicalAttribute)}
					<article>
						<div class="deconstruct-number">{i + 1}</div>
						<p class="deconstruct-type">{trend.attributeType}</p>
						<h3>{trend.canonicalAttribute}</h3>
						<p>{suggestion.note}</p>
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
					</article>
				{/each}
			</div>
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
			<div class="cluster-wall">
				{#each rest as trend, i (trend.canonicalAttribute)}
					<div class="wall-item wall-item-{(i % 3) + 1}">
						<TrendCover {trend} rank={i + 2} />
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
		--serif: 'Bodoni Moda', Didot, Georgia, serif;
		--script: 'Pinyon Script', 'Snell Roundhand', cursive;
		--mono: 'Space Mono', ui-monospace, monospace;
		--ink: #1c1917;
		--red: #b51f24;
		--oxblood: #4a0e0e;
		color: var(--ink);
	}

	.folio {
		display: flex;
		justify-content: space-between;
		gap: 1rem;
		border-bottom: 2px solid var(--ink);
		padding-bottom: 0.55rem;
		font-family: var(--mono);
		font-size: 0.68rem;
		font-weight: 700;
		letter-spacing: 0.12em;
		text-transform: uppercase;
	}

	.folio strong {
		color: var(--red);
	}

	.masthead {
		display: flex;
		align-items: flex-end;
		justify-content: space-between;
		gap: 1.5rem;
		padding: 1rem 0 0.5rem;
	}

	.masthead h1 {
		margin: 0;
		font-family: var(--serif);
		font-size: clamp(4.5rem, 13vw, 8.5rem);
		line-height: 0.78;
		font-weight: 800;
		letter-spacing: -0.06em;
	}

	.masthead h1 span {
		font-family: var(--script);
		font-size: 0.68em;
		font-weight: 400;
		letter-spacing: 0;
		color: var(--red);
	}

	.issue {
		text-align: right;
		font-family: var(--mono);
		font-size: 0.68rem;
		font-weight: 700;
		line-height: 1.6;
		letter-spacing: 0.12em;
		text-transform: uppercase;
	}

	.issue strong {
		display: block;
		font-family: var(--serif);
		font-size: 2.2rem;
		line-height: 1;
	}

	.deck {
		max-width: 42rem;
		margin: 0.75rem 0 0;
		font-family: var(--serif);
		font-size: clamp(1.25rem, 3vw, 1.7rem);
		line-height: 1.3;
		font-style: italic;
		color: #44403c;
	}

	.stats {
		display: flex;
		flex-wrap: wrap;
		gap: 0.75rem 1.5rem;
		margin-top: 1.25rem;
		border-top: 1px solid #d6d3d1;
		border-bottom: 1px solid #d6d3d1;
		padding: 0.75rem 0;
		font-family: var(--mono);
		font-size: 0.72rem;
		letter-spacing: 0.06em;
		text-transform: uppercase;
		color: #78716c;
	}

	.stats strong {
		color: var(--ink);
	}

	.hero-spread {
		display: grid;
		grid-template-columns: minmax(15rem, 0.72fr) minmax(0, 1.55fr);
		gap: 2rem;
		border-top: 1px solid var(--ink);
		padding-top: 1.5rem;
	}

	.contents h2,
	.section-head h2 {
		margin: 0;
		font-family: var(--mono);
		font-size: 0.72rem;
		font-weight: 700;
		letter-spacing: 0.18em;
		text-transform: uppercase;
	}

	.contents ol {
		list-style: none;
		margin: 0.75rem 0 0;
		padding: 0;
	}

	.contents li {
		border-bottom: 1px solid #d6d3d1;
	}

	.contents a {
		display: grid;
		grid-template-columns: 2rem 1fr auto;
		gap: 0.65rem;
		align-items: baseline;
		padding: 0.8rem 0;
	}

	.contents a:hover .contents-name {
		color: var(--red);
		text-decoration: underline;
		text-underline-offset: 0.2rem;
	}

	.contents-rank {
		font-family: var(--mono);
		font-size: 0.72rem;
		font-weight: 700;
		color: var(--red);
	}

	.contents-name {
		font-family: var(--serif);
		font-size: 1.65rem;
		line-height: 0.95;
		font-weight: 600;
		text-transform: capitalize;
	}

	.contents-name small {
		display: block;
		margin-top: 0.3rem;
		font-family: var(--mono);
		font-size: 0.62rem;
		font-weight: 700;
		letter-spacing: 0.1em;
		text-transform: uppercase;
		color: #78716c;
	}

	.contents-score {
		font-family: var(--mono);
		font-weight: 700;
	}

	.contents-note {
		margin-top: 1rem;
		font-family: var(--serif);
		font-size: 1.15rem;
		line-height: 1.35;
		font-style: italic;
		color: #44403c;
	}

	.hero-cluster {
		position: relative;
		min-height: 34rem;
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

	.hero-photo span {
		position: absolute;
		left: 0.45rem;
		bottom: 0.45rem;
		background: rgba(255, 255, 255, 0.94);
		padding: 0.18rem 0.4rem;
		font-family: var(--mono);
		font-size: 0.58rem;
		letter-spacing: 0.04em;
		text-transform: uppercase;
		color: #57534e;
	}

	.hero-photo-main {
		left: 20%;
		top: 1rem;
		width: 56%;
		height: 30rem;
		transform: rotate(-1deg);
		z-index: 2;
	}

	.hero-photo-left {
		left: 0;
		top: 8rem;
		width: 34%;
		height: 19rem;
		transform: rotate(-4deg);
		z-index: 3;
	}

	.hero-photo-right {
		right: 0;
		top: 4.5rem;
		width: 32%;
		height: 20rem;
		transform: rotate(3deg);
		z-index: 3;
	}

	.headline-panel {
		position: absolute;
		z-index: 6;
		left: 4%;
		top: 0;
		background: rgba(255, 255, 255, 0.97);
		border: 1px solid var(--ink);
		box-shadow: 7px 7px 0 var(--oxblood);
		padding: 0.85rem 1rem 0.7rem;
	}

	.headline-panel strong {
		display: block;
		font-family: var(--serif);
		font-size: clamp(2.6rem, 7vw, 4.8rem);
		line-height: 0.85;
		font-weight: 700;
		letter-spacing: -0.04em;
		text-transform: uppercase;
	}

	.headline-panel span {
		font-family: var(--script);
		font-size: clamp(1.8rem, 4vw, 2.6rem);
		line-height: 1;
		color: var(--red);
	}

	.hero-stamp {
		position: absolute;
		z-index: 7;
		right: 4%;
		bottom: 18%;
		width: 6rem;
		height: 6rem;
		border: 3px solid var(--red);
		border-radius: 999px;
		background: rgba(255, 255, 255, 0.95);
		color: var(--red);
		display: grid;
		place-content: center;
		text-align: center;
		transform: rotate(8deg);
	}

	.hero-stamp strong {
		font-family: var(--serif);
		font-size: 2.2rem;
		line-height: 0.85;
	}

	.hero-stamp small {
		font-family: var(--mono);
		font-size: 0.58rem;
		font-weight: 700;
		letter-spacing: 0.1em;
		text-transform: uppercase;
	}

	.annotation {
		position: absolute;
		z-index: 8;
		display: flex;
		gap: 0.55rem;
		align-items: flex-start;
		max-width: 13rem;
	}

	.annotation > div {
		background: #fff;
		border: 1px solid var(--ink);
		box-shadow: 4px 4px 0 rgba(28, 25, 23, 0.16);
		padding: 0.65rem 0.75rem;
	}

	.annotation strong {
		display: block;
		font-family: var(--serif);
		font-size: 1.08rem;
		line-height: 1.05;
	}

	.annotation p {
		margin: 0.35rem 0 0;
		font-family: var(--mono);
		font-size: 0.64rem;
		line-height: 1.45;
		letter-spacing: 0.04em;
		text-transform: uppercase;
		color: #57534e;
	}

	.annotation em {
		color: var(--red);
		font-style: normal;
		font-weight: 700;
	}

	.pin {
		flex: 0 0 auto;
		width: 1.55rem;
		height: 1.55rem;
		border: 2px solid #fff;
		border-radius: 999px;
		background: var(--red);
		color: #fff;
		display: grid;
		place-items: center;
		font-family: var(--mono);
		font-size: 0.72rem;
		font-weight: 700;
		box-shadow: 0 4px 12px rgba(28, 25, 23, 0.2);
	}

	.annotation-1 {
		left: 52%;
		top: 28%;
	}

	.annotation-2 {
		left: 1%;
		bottom: 3%;
	}

	.annotation-3 {
		right: 0;
		top: 24%;
	}

	.section-head {
		display: flex;
		align-items: baseline;
		justify-content: space-between;
		gap: 2rem;
		border-top: 2px solid var(--ink);
		padding-top: 1rem;
		margin-bottom: 1.25rem;
	}

	.section-head h2 {
		font-family: var(--serif);
		font-size: clamp(2rem, 5vw, 3.2rem);
		line-height: 0.95;
		font-weight: 600;
		letter-spacing: -0.025em;
		text-transform: none;
	}

	.section-head p {
		max-width: 28rem;
		margin: 0;
		font-size: 0.92rem;
		line-height: 1.55;
		color: #57534e;
	}

	.deconstruct-grid {
		display: grid;
		grid-template-columns: repeat(3, 1fr);
		gap: 1rem;
	}

	.deconstruct-grid article {
		border-top: 4px solid var(--ink);
		background: #fff;
		padding: 1rem;
	}

	.deconstruct-grid article:nth-child(2) {
		border-top-color: var(--red);
	}

	.deconstruct-number {
		font-family: var(--serif);
		font-size: 2.6rem;
		line-height: 0.9;
		color: var(--red);
	}

	.deconstruct-type {
		margin: 0.7rem 0 0;
		font-family: var(--mono);
		font-size: 0.64rem;
		font-weight: 700;
		letter-spacing: 0.14em;
		text-transform: uppercase;
		color: #78716c;
	}

	.deconstruct-grid h3 {
		margin: 0.25rem 0 0;
		font-family: var(--serif);
		font-size: 2rem;
		line-height: 0.95;
		font-weight: 600;
		text-transform: capitalize;
	}

	.deconstruct-grid article > p:not(.deconstruct-type) {
		margin: 0.7rem 0 0;
		font-size: 0.92rem;
		line-height: 1.55;
		color: #57534e;
	}

	.search-line {
		margin-top: 1rem;
		border-left: 3px solid var(--red);
		padding-left: 0.75rem;
	}

	.search-line strong {
		display: block;
		font-family: var(--serif);
		font-size: 1.15rem;
	}

	.search-line span {
		display: block;
		margin-top: 0.3rem;
		font-family: var(--mono);
		font-size: 0.66rem;
		line-height: 1.45;
		letter-spacing: 0.04em;
		text-transform: uppercase;
		color: #57534e;
	}

	.search-line em {
		color: var(--red);
		font-style: normal;
		font-weight: 700;
	}

	.deconstruct-actions {
		display: flex;
		flex-wrap: wrap;
		gap: 0.6rem 1rem;
		align-items: center;
		margin-top: 1rem;
	}

	.deconstruct-actions button {
		border: 1px solid var(--ink);
		background: var(--ink);
		color: #fff;
		padding: 0.45rem 0.7rem;
		font-family: var(--mono);
		font-size: 0.66rem;
		font-weight: 700;
		letter-spacing: 0.08em;
		text-transform: uppercase;
		cursor: pointer;
	}

	.deconstruct-actions button:hover {
		background: var(--red);
		border-color: var(--red);
	}

	.deconstruct-actions a {
		font-family: var(--mono);
		font-size: 0.66rem;
		font-weight: 700;
		letter-spacing: 0.08em;
		text-transform: uppercase;
		color: var(--red);
	}

	.cluster-wall {
		display: grid;
		grid-template-columns: repeat(3, 1fr);
		gap: 3rem 1.5rem;
	}

	.wall-item-2 {
		margin-top: 2.5rem;
	}

	.wall-item-3 {
		margin-top: 1rem;
	}

	.decoder {
		max-width: 36rem;
		margin-inline: auto;
		border: 1px solid #e7e5e4;
		background: #fffbeb;
		padding: 1.5rem;
		box-shadow: 0 12px 30px rgba(28, 25, 23, 0.08);
	}

	.decoder-label {
		margin: 0;
		font-family: var(--mono);
		font-size: 0.68rem;
		font-weight: 700;
		letter-spacing: 0.16em;
		text-transform: uppercase;
		color: var(--red);
	}

	.decoder h2 {
		margin: 0.4rem 0 0;
		font-family: var(--serif);
		font-size: 2.4rem;
		line-height: 0.95;
		font-weight: 600;
	}

	.decoder-intro {
		margin: 0.75rem 0 0;
		font-size: 0.92rem;
		line-height: 1.55;
		color: #57534e;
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
		padding: 0.55rem 0;
		border-bottom: 1px solid #fde68a;
		font-size: 0.88rem;
		line-height: 1.5;
		color: #57534e;
	}

	.band-pill {
		flex: 0 0 7rem;
		border-radius: 999px;
		padding: 0.18rem 0.55rem;
		text-align: center;
		font-size: 0.72rem;
		font-weight: 700;
	}

	.decoder h3 {
		margin: 1.5rem 0 0;
		font-family: var(--mono);
		font-size: 0.72rem;
		font-weight: 700;
		letter-spacing: 0.14em;
		text-transform: uppercase;
	}

	.signal-list li {
		padding: 0.35rem 0;
		font-size: 0.88rem;
		line-height: 1.5;
		color: #57534e;
	}

	.decoder-link {
		margin-top: 1rem;
		font-size: 0.88rem;
		color: #57534e;
	}

	.decoder-link a {
		font-weight: 700;
		color: var(--red);
	}

	@media (max-width: 900px) {
		.hero-spread {
			grid-template-columns: 1fr;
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
		.folio span:nth-child(2),
		.issue {
			display: none;
		}

		.hero-cluster {
			min-height: 31rem;
		}

		.hero-photo-main {
			left: 18%;
			width: 62%;
			height: 26rem;
		}

		.hero-photo-left {
			top: 7rem;
			width: 38%;
			height: 16rem;
		}

		.hero-photo-right {
			top: 4rem;
			width: 36%;
			height: 17rem;
		}

		.annotation {
			max-width: 10.5rem;
		}

		.annotation-1 {
			left: 48%;
			top: 25%;
		}

		.annotation-3 {
			top: 18%;
		}

		.section-head {
			display: block;
		}

		.section-head p {
			margin-top: 0.6rem;
		}

		.deconstruct-grid,
		.cluster-wall {
			grid-template-columns: 1fr;
		}
	}
</style>
