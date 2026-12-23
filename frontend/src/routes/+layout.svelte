<script lang="ts">
	import '../app.css';
	import { onMount } from 'svelte';
	import { afterNavigate } from '$app/navigation';
	import { navigating } from '$app/stores';
	import RunwayLoader from '$lib/components/RunwayLoader.svelte';

	// Remove the static first-paint progress line once the app renders.
	onMount(() => {
		document.getElementById('app-loading')?.remove();
	});

	// Cached snapshots should load quickly. Keep only a thin progress
	// line for the first load and client-side navigations.
	let firstLoadDone = false;
	afterNavigate(() => {
		firstLoadDone = true;
	});

	// Cloudflare Web Analytics (cookieless, free). The beacon token is a
	// build-time env var set in the Cloudflare dashboard — when it is not
	// set (local dev), the snippet is omitted entirely.
	const beaconToken = import.meta.env.VITE_CF_BEACON_TOKEN as string | undefined;
</script>

<svelte:head>
	{#if beaconToken}
		<script
			defer
			src="https://static.cloudflareinsights.com/beacon.min.js"
			data-cf-beacon={JSON.stringify({ token: beaconToken })}
		></script>
	{/if}
</svelte:head>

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
				<a href="/issues" class="hover:text-rose-900">Archive</a>
				<a href="/methodology" class="hover:text-rose-900">Methodology</a>
				<a href="/about" class="hover:text-rose-900">About</a>
			</nav>
		</div>
	</header>

	{#if $navigating || !firstLoadDone}
		<RunwayLoader />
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
			<span class="flex gap-4">
				<a href="/feed.xml" class="hover:text-rose-900">RSS</a>
				<a
					href="https://github.com/jeninmk/Bias"
					target="_blank"
					rel="noreferrer"
					class="hover:text-rose-900">GitHub</a
				>
				<span>Not buying advice.</span>
			</span>
		</div>
	</footer>
</div>
