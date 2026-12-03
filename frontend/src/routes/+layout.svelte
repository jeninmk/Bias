<script lang="ts">
	import '../app.css';
	import { afterNavigate } from '$app/navigation';
	import { navigating } from '$app/stores';
	import RunwayLoader from '$lib/components/RunwayLoader.svelte';

	// The pages load their data in the browser, and the free backend can
	// take up to a minute to wake up, so the first load would otherwise
	// sit blank. `$navigating` only covers client-side navigations, not
	// the first load, so track that separately: the loader shows until
	// the first navigation completes. afterNavigate fires for the
	// initial load too.
	let firstLoadDone = false;
	afterNavigate(() => {
		firstLoadDone = true;
	});
</script>

<div class="min-h-screen bg-stone-50 text-stone-900 antialiased">
	<header class="border-b border-stone-200 bg-white">
		<div class="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
			<a href="/" class="flex items-baseline gap-2">
				<span class="text-xl font-black tracking-tight">Bias</span>
				<span class="hidden text-xs font-medium uppercase tracking-widest text-stone-500 sm:inline">
					The bias cut in fashion meets bias in data
				</span>
			</a>
			<nav class="flex items-center gap-5 text-sm font-medium">
				<a href="/" class="hover:text-rose-900">Dashboard</a>
				<a href="/colors" class="hover:text-rose-900">Colors</a>
				<a href="/methodology" class="hover:text-rose-900">Methodology</a>
			</nav>
		</div>
	</header>

	{#if $navigating || !firstLoadDone}
		<div class="border-b border-rose-900/20 bg-rose-50">
			<div class="mx-auto max-w-6xl px-6">
				<RunwayLoader />
			</div>
		</div>
	{/if}

	<main class="mx-auto min-h-screen max-w-6xl px-6 py-8">
		<slot />
	</main>

	<footer class="border-t border-stone-200 bg-white">
		<div
			class="mx-auto flex max-w-6xl flex-col gap-1 px-6 py-6 text-xs text-stone-500 sm:flex-row sm:items-center sm:justify-between"
		>
			<span>
				Bias scores are computed from a curated seed dataset of 433 observations across 12
				trends and 8 weeks.
			</span>
			<span>Not buying advice. Trends are directional, not certain.</span>
		</div>
	</footer>
</div>
