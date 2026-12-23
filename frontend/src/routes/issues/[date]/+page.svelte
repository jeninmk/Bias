<script lang="ts">
	import { STAGE_LABELS, slugify } from '$lib/trends';
	import BackendError from '$lib/components/BackendError.svelte';
	import type { PageData } from './$types';

	export let data: PageData;

	$: issue = data.issue;

	function formatDate(iso: string): string {
		return new Date(`${iso}T12:00:00Z`).toLocaleDateString('en-US', {
			weekday: 'long',
			month: 'long',
			day: 'numeric',
			year: 'numeric'
		});
	}
</script>

<svelte:head>
	{#if issue}
		<title>{formatDate(issue.date)} — The Trend File archive · Bias</title>
	{:else}
		<title>Issue · Bias</title>
	{/if}
	<meta
		name="description"
		content="A frozen weekly ranking of fashion trends from Bias: every trend scored 0-100 with its lifecycle stage, as of this issue's scoring date."
	/>
	{#if issue}
		<link rel="canonical" href="{data.origin}/issues/{issue.date}" />
	{/if}
</svelte:head>

<div class="space-y-10">
	<a href="/issues" class="text-sm font-bold uppercase tracking-widest text-rose-900 hover:underline">
		← All issues
	</a>

	{#if data.error}
		<BackendError message={data.error} apiBase={data.apiBase} />
	{/if}

	{#if issue}
		<section>
			<p class="text-xs font-semibold uppercase tracking-widest text-rose-900">
				The Trend File · Issue
			</p>
			<h1 class="mt-2 text-4xl font-black tracking-tight">{formatDate(issue.date)}</h1>
			<p class="mt-3 max-w-2xl text-base leading-relaxed text-stone-600">
				The ranking as it stood on this scoring date, frozen. Scores move as new observations
				arrive — the current live ranking is on the
				<a href="/" class="font-semibold text-rose-900 hover:underline">dashboard</a>.
			</p>
		</section>

		<ol class="divide-y divide-stone-200 border-y-2 border-stone-900">
			{#each issue.trends as trend (trend.canonicalAttribute)}
				<li>
					<a
						href="/trends/{slugify(trend.canonicalAttribute)}"
						class="grid grid-cols-[2.5rem_1fr_auto] items-baseline gap-3 py-3 transition hover:bg-white sm:grid-cols-[3rem_1fr_auto_auto]"
					>
						<span class="text-sm font-black text-rose-900">
							{String(trend.rank).padStart(2, '0')}
						</span>
						<span class="font-display text-xl font-bold capitalize leading-tight">
							{trend.canonicalAttribute}
							<span class="ml-2 align-middle text-xs font-semibold uppercase tracking-widest text-stone-500">
								{trend.attributeType}
							</span>
						</span>
						<span class="text-xs font-bold uppercase tracking-widest text-stone-500">
							{STAGE_LABELS[trend.stage] ?? trend.stage}
						</span>
						<span class="text-lg font-black tabular-nums">{trend.trendScore}</span>
					</a>
				</li>
			{/each}
		</ol>
	{/if}
</div>
