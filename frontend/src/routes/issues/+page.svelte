<script lang="ts">
	import { STAGE_LABELS, slugify } from '$lib/trends';
	import BackendError from '$lib/components/BackendError.svelte';
	import type { PageData } from './$types';

	export let data: PageData;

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
	<title>The archive — past issues of The Trend File · Bias</title>
	<meta
		name="description"
		content="Every weekly edition of The Trend File: past fashion trend rankings, frozen at scoring time, browsable by date."
	/>
	<link rel="canonical" href="{data.origin}/issues" />
</svelte:head>

<div class="space-y-10">
	<section>
		<p class="text-xs font-semibold uppercase tracking-widest text-rose-900">The archive</p>
		<h1 class="mt-2 text-4xl font-black tracking-tight">Past issues</h1>
		<p class="mt-3 max-w-2xl text-base leading-relaxed text-stone-600">
			Every time scores are recomputed, the full ranking is frozen as an issue. Browse what the
			Trend File said, when it said it — and watch forecasts turn into history.
		</p>
	</section>

	{#if data.error}
		<BackendError message={data.error} apiBase={data.apiBase} />
	{/if}

	{#if data.issues.length === 0 && !data.error}
		<p class="text-sm text-stone-600">No issues yet. Issues accumulate as weekly ingestion runs.</p>
	{/if}

	{#if data.issues.length}
		<ol class="space-y-3">
			{#each data.issues as issue (issue.date)}
				<li>
					<a
						href="/issues/{issue.date}"
						class="block border border-stone-200 bg-white p-4 transition hover:border-rose-900"
					>
						<div class="flex flex-wrap items-baseline justify-between gap-2">
							<span class="font-display text-xl font-bold">{formatDate(issue.date)}</span>
							<span class="text-xs font-bold uppercase tracking-widest text-rose-900">
								Issue · {issue.trends.length} trends
							</span>
						</div>
						<p class="mt-2 text-sm font-medium text-stone-600">
							Top three:
							{#each issue.trends.slice(0, 3) as trend, i (trend.canonicalAttribute)}
								{#if i > 0}{' · '}{/if}
								<span class="capitalize">{trend.canonicalAttribute}</span>
								<span class="text-stone-400">({trend.trendScore})</span>
							{/each}
						</p>
					</a>
				</li>
			{/each}
		</ol>
	{/if}
</div>
