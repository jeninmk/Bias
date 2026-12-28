<script lang="ts">
	import { SITE_ORIGIN } from '$lib/api';
</script>

<svelte:head>
	<title>About Bias</title>
	<link rel="canonical" href="{SITE_ORIGIN}/about" />
</svelte:head>

<div class="space-y-10">
	<section>
		<h1 class="text-4xl font-black tracking-tight">The bias cut meets bias in data</h1>
		<p class="mt-3 max-w-2xl text-base leading-relaxed text-stone-600">
			Bias watches one thing at a time, a color, a pattern, a silhouette, an item, a fabric, an
			aesthetic, and asks whether it is about to peak. Every trend gets a Trend Score from 0 to
			100, built from what people are watching, wearing, searching for, and paying for right now,
			plus a projected peak window in weeks.
		</p>
	</section>

	<section>
		<h2 class="text-lg font-bold">Who built it</h2>
		<p class="mt-2 max-w-2xl text-sm leading-relaxed text-stone-600">
			Bias is a portfolio project by Jenin Katbah.
		</p>
	</section>

	<section>
		<h2 class="text-lg font-bold">A note on certainty</h2>
		<p class="mt-2 max-w-2xl text-sm leading-relaxed text-stone-600">
			Trend forecasts are directional, not certain. Scores reflect the signals that exist, and the
			signals that exist are biased by what platforms choose to show. Bias is a demonstration of
			method. Treat it as an informed opinion, not buying advice.
		</p>
	</section>
</div>
