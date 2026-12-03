<!-- Color swatch as a Polaroid: a white frame with the pure color
	inside and the hex code printed on the bottom strip, so the color
	can be seen by itself. -->
<script lang="ts">
	export let hex: string;
	export let label: string;
	export let size: 'card' | 'detail' = 'card';
</script>

<div
	class="absolute right-2 top-2 rotate-2 bg-white shadow-lg {size === 'detail'
		? 'w-24 p-2 pb-1'
		: 'w-20 p-1.5 pb-1'}"
	title={label}
	role="img"
	aria-label="{label} swatch, {hex}"
>
	<div
		class="{size === 'detail' ? 'h-16' : 'h-12'} w-full"
		style="background-color: {hex}"
	></div>
	<p class="mt-1 text-center font-mono text-[10px] font-semibold uppercase tracking-wide text-stone-800">
		{hex}
	</p>
</div>
