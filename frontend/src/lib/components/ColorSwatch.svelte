<!-- Color swatch: a small sample of the pure color, shown in the corner
	of a color trend's cover photo so the color can be seen by itself. -->
<script lang="ts">
	export let hex: string;
	export let label: string;
	export let size: 'card' | 'detail' = 'card';
</script>

<span
	class="absolute right-2 top-2 rounded-md border-2 border-white shadow-md {size === 'detail'
		? 'h-10 w-10'
		: 'h-8 w-8'}"
	style="background-color: {hex}"
	title={label}
	role="img"
	aria-label="{label} swatch"
></span>
