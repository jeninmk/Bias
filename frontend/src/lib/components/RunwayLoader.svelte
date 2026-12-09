<!-- Full-screen loader: the reference image with a real animated buffer
	over the pixelated clothing. The "back" variant is used when
	navigating from another page back to the home page. -->
<script lang="ts">
	export let variant: 'rolling' | 'back' = 'rolling';

	$: heading = variant === 'back' ? 'Back to' : 'Rolling out';
	$: label = `${heading} the rack.... Inspecting this week's trends.`;
</script>

<div class="loader" role="status" aria-live="polite" aria-label={label}>
	<section class="stage">
		<img src="/loader.webp" alt="" fetchpriority="high" />
		<div class="copy">
			<h1>{heading}<br /><span>the rack....</span></h1>
			<p>Inspecting this week's trends</p>
		</div>
		<div class="spinner" aria-hidden="true">
			{#each Array(8) as _, index}
				<span style="--index: {index}"></span>
			{/each}
		</div>
	</section>
</div>

<style>
	.loader {
		position: fixed;
		inset: 0;
		z-index: 50;
		display: grid;
		place-items: center;
		overflow: hidden;
		background: #e9e7e2;
	}

	.stage {
		position: relative;
		height: 100dvh;
		width: min(100vw, calc(100dvh * 900 / 1593));
		overflow: hidden;
		background: #e9e7e2;
	}

	.stage img {
		position: absolute;
		inset: 0;
		width: 100%;
		height: 100%;
		object-fit: cover;
		object-position: center;
	}

	.copy {
		position: absolute;
		z-index: 2;
		top: 6.5%;
		left: 50%;
		width: 92%;
		transform: translateX(-50%);
		text-align: center;
		color: #1c1917;
	}

	.copy h1 {
		margin: 0;
		font-family: 'Bodoni Moda', Didot, Georgia, serif;
		font-size: clamp(42px, 11vw, 76px);
		line-height: 0.9;
		font-weight: 600;
		letter-spacing: -0.035em;
	}

	.copy h1 span {
		font-family: 'Pinyon Script', 'Snell Roundhand', cursive;
		color: #b51f24;
		font-weight: 400;
		letter-spacing: 0;
	}

	.copy p {
		margin: 16px 0 0;
		font-family: 'Space Mono', ui-monospace, monospace;
		font-size: clamp(10px, 2.6vw, 13px);
		font-weight: 700;
		letter-spacing: 0.14em;
		text-transform: uppercase;
		color: #57534e;
	}

	.spinner {
		position: absolute;
		z-index: 3;
		left: 47%;
		top: 46.5%;
		width: 72px;
		height: 72px;
		transform: translate(-50%, -50%);
	}

	.spinner span {
		position: absolute;
		left: 50%;
		top: 50%;
		width: 9px;
		height: 24px;
		margin: -34px 0 0 -4.5px;
		border-radius: 999px;
		background: #fff;
		box-shadow: 0 1px 8px rgba(28, 25, 23, 0.18);
		transform-origin: 50% 34px;
		transform: rotate(calc(var(--index) * 45deg));
		animation: spinner-fade 1s linear infinite;
		animation-delay: calc(var(--index) * -0.125s);
	}

	@keyframes spinner-fade {
		0% {
			opacity: 1;
		}
		100% {
			opacity: 0.18;
		}
	}

	@media (prefers-reduced-motion: reduce) {
		.spinner span {
			animation: none;
			opacity: 0.75;
		}
	}
</style>
