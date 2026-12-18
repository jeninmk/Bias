<script lang="ts">
	import '../app.css';
	import { onMount } from 'svelte';
	import { afterNavigate } from '$app/navigation';
	import { navigating } from '$app/stores';
	import RunwayLoader from '$lib/components/RunwayLoader.svelte';

	// The static first-paint loader in app.html kept the page from
	// sitting blank while the first load waited on the backend. The
	// app has now rendered, so remove it.
	onMount(() => {
		document.getElementById('app-loading')?.remove();
	});

	// The pages load their data in the browser, and the free backend can
	// take up to a minute to wake up. The RunwayLoader below covers
	// client-side navigations: `$navigating` only covers those, not
	// the first load, so track that separately. afterNavigate fires for
	// the initial load too.
	let firstLoadDone = false;
	afterNavigate(() => {
		firstLoadDone = true;
	});

	// Returning home from another page gets the "Back to the rack"
	// loader. First loads and other navigations roll the rack out.
	let loaderVariant: 'rolling' | 'back' = 'rolling';
	$: loaderVariant =
		$navigating?.to?.url.pathname === '/' && $navigating?.from?.url.pathname !== '/'
			? 'back'
			: 'rolling';
</script>

<div class="min-h-screen bg-stone-50 text-stone-900 antialiased">
	<header class="border-b border-stone-200 bg-white">
		<div class="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
			<a href="/" class="flex items-baseline gap-2">
				<span class="font-display text-2xl font-black tracking-tight">Bias</span>
				<span class="hidden text-xs font-bold uppercase tracking-widest text-stone-600 sm:inline">
					The bias cut in fashion meets bias in data
				</span>
			</a>
			<nav class="flex items-center gap-5 text-base font-bold">
				<a href="/" class="hover:text-rose-900">Dashboard</a>
				<a href="/colors" class="hover:text-rose-900">Colors</a>
				<a href="/methodology" class="hover:text-rose-900">Methodology</a>
			</nav>
		</div>
	</header>

	{#if $navigating || !firstLoadDone}
		<RunwayLoader variant={loaderVariant} />
	{/if}

	<main class="mx-auto min-h-screen max-w-6xl px-6 py-6">
		<slot />
	</main>

	<footer class="border-t border-stone-200 bg-white">
		<div
			class="mx-auto flex max-w-6xl flex-col gap-1 px-6 py-6 text-sm font-semibold leading-relaxed text-stone-600 sm:flex-row sm:items-center sm:justify-between"
		>
			<span>
				Bias scores combine editorial, search, video, celebrity, and other live fashion signals.
			</span>
			<span>Not buying advice. Trends are directional, not certain.</span>
		</div>
	</footer>
</div>
