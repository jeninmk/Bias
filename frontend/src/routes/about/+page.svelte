<script lang="ts">
	import { SITE_ORIGIN } from '$lib/api';
</script>

<svelte:head>
	<title>About — Bias, a fashion trend forecasting experiment</title>
	<meta
		name="description"
		content="Bias is a portfolio project by Jenin Katbah: a fashion trend forecaster that scores colors, patterns, silhouettes, items, fabrics, and aesthetics from live signals and projects when each will peak."
	/>
	<link rel="canonical" href="{SITE_ORIGIN}/about" />
</svelte:head>

<div class="space-y-10">
	<section>
		<p class="text-xs font-semibold uppercase tracking-widest text-rose-900">About</p>
		<h1 class="mt-2 text-4xl font-black tracking-tight">The bias cut meets bias in data</h1>
		<p class="mt-3 max-w-2xl text-base leading-relaxed text-stone-600">
			Bias watches one thing at a time — a color, a pattern, a silhouette, an item, a fabric, an
			aesthetic — and asks whether it is about to peak. Every trend gets a Trend Score from 0 to
			100, built from what people are watching, wearing, searching for, and paying for right now,
			plus a projected peak window in weeks.
		</p>
	</section>

	<section>
		<h2 class="text-lg font-bold">Who built it</h2>
		<p class="mt-2 max-w-2xl text-sm leading-relaxed text-stone-600">
			Bias is a portfolio project by <strong>Jenin Katbah</strong>, a full-stack engineer
			(Angular, TypeScript, Java, Spring Boot) moving into fashion technology. It is built end to
			end: the ingestion collectors, the scoring engine, the forecast model, the API, and the
			editorial front end. The source is public on
			<a
				href="https://github.com/jeninmk/Bias"
				target="_blank"
				rel="noreferrer"
				class="font-semibold text-rose-900 hover:underline">GitHub</a
			>.
		</p>
	</section>

	<section>
		<h2 class="text-lg font-bold">How it is built</h2>
		<ul class="mt-2 max-w-2xl list-disc space-y-1 pl-5 text-sm leading-relaxed text-stone-600">
			<li>
				<strong>Frontend</strong> — SvelteKit (static build) on a Cloudflare Worker, with
				edge-cached API snapshots, per-route meta injection, and a cover-image proxy.
			</li>
			<li>
				<strong>Backend</strong> — FastAPI (Python) on Render, PostgreSQL on Neon.
			</li>
			<li>
				<strong>Ingestion</strong> — scheduled collectors (editorial RSS, celebrity, YouTube,
				Google Trends, Pinterest) run via GitHub Actions, re-score everything, and freeze a
				weekly issue of the ranking.
			</li>
			<li>
				<strong>Scoring</strong> — velocity, volume, breadth, sentiment, resale, and authority
				combine into the Trend Score; forecasts and lifecycle stages come from the score's
				trajectory. <a href="/methodology" class="font-semibold text-rose-900 hover:underline"
					>Full methodology</a
				>.
			</li>
		</ul>
	</section>

	<section>
		<h2 class="text-lg font-bold">A note on certainty</h2>
		<p class="mt-2 max-w-2xl text-sm leading-relaxed text-stone-600">
			Trend forecasts are directional, not certain. Scores reflect the signals that exist, and the
			signals that exist are biased by what platforms choose to show. Bias is a demonstration of
			method — treat it as an informed opinion, not buying advice.
		</p>
	</section>
</div>
