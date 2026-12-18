<!-- Full-screen loader. Mobile keeps the reference image Jojo chose.
	Desktop uses a simple clothes rail. The "back" variant is used when
	navigating from another page back to the home page. -->
<script lang="ts">
	export let variant: 'rolling' | 'back' = 'rolling';

	$: heading = variant === 'back' ? 'Back to' : 'Rolling out';
	$: label = `${heading} the rack.... Inspecting this week's trends.`;
</script>

<div class="loader" role="status" aria-live="polite" aria-label={label}>
	<section class="mobile-stage" aria-hidden="true">
		<img src="/loader.webp" alt="" fetchpriority="high" />
		<div class="mobile-copy">
			<h1>{heading}<br /><span>the rack....</span></h1>
			<p>Inspecting this week's trends</p>
		</div>
		<div class="spinner">
			{#each Array(8) as _, index}
				<span style="--index: {index}"></span>
			{/each}
		</div>
	</section>

	<section class="desktop-stage" aria-hidden="true">
		<p class="eyebrow">Bias / The Trend File</p>
		<h1>{heading} <span>the rack</span></h1>
		<div class="rail">
			<div class="hangers">
				{#each Array(4) as _, index}
					<svg class="hanger" class:accent={index === 1} viewBox="0 0 100 120">
						<path d="M50 8a10 10 0 1 1 10 10c-6 0-10 4-10 10v8" />
						<path d="M50 36 8 78h84L50 36Z" />
					</svg>
				{/each}
			</div>
		</div>
		<div class="progress"><span></span></div>
		<p class="status">Inspecting this week's trends</p>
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
		background: #fafaf9;
		color: #1c1917;
	}

	.mobile-stage {
		position: relative;
		height: 100dvh;
		width: min(100vw, calc(100dvh * 900 / 1593));
		overflow: hidden;
		background: #e9e7e2;
	}

	.mobile-stage img {
		position: absolute;
		inset: 0;
		width: 100%;
		height: 100%;
		object-fit: cover;
		object-position: center;
	}

	.mobile-copy {
		position: absolute;
		z-index: 2;
		top: 6.5%;
		left: 50%;
		width: 92%;
		transform: translateX(-50%);
		text-align: center;
	}

	.mobile-copy h1,
	.desktop-stage h1 {
		margin: 0;
		font-family: 'Fraunces', Georgia, serif;
		line-height: 0.9;
		font-weight: 850;
		letter-spacing: -0.035em;
	}

	.mobile-copy h1 {
		font-size: clamp(42px, 11vw, 76px);
	}

	.mobile-copy h1 span,
	.desktop-stage h1 span {
		color: #b51f24;
		font-style: italic;
		font-weight: 800;
	}

	.mobile-copy p,
	.desktop-stage .status {
		font-family: 'Archivo', Arial, sans-serif;
		font-weight: 800;
		letter-spacing: 0.12em;
		text-transform: uppercase;
		color: #44403c;
	}

	.mobile-copy p {
		margin: 16px 0 0;
		font-size: clamp(12px, 2.6vw, 14px);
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

	.desktop-stage {
		display: none;
		width: min(920px, calc(100vw - 64px));
		text-align: center;
	}

	.eyebrow {
		margin: 0 0 18px;
		font-family: 'Archivo', Arial, sans-serif;
		font-size: 13px;
		font-weight: 800;
		letter-spacing: 0.18em;
		text-transform: uppercase;
		color: #b51f24;
	}

	.desktop-stage h1 {
		font-size: clamp(56px, 6.5vw, 88px);
	}

	.rail {
		position: relative;
		height: 150px;
		margin: 42px auto 30px;
		border-top: 5px solid #1c1917;
	}

	.rail::before,
	.rail::after {
		content: '';
		position: absolute;
		top: -5px;
		width: 5px;
		height: 150px;
		background: #1c1917;
	}

	.rail::before {
		left: 0;
	}

	.rail::after {
		right: 0;
	}

	.hangers {
		display: flex;
		justify-content: space-evenly;
		align-items: flex-start;
		padding: 0 54px;
			margin-top: -9px;
	}

	.hanger {
		width: 92px;
		height: 112px;
		transform-origin: 50% 4px;
		animation: sway 1.8s ease-in-out infinite alternate;
	}

	.hanger:nth-child(2) {
		animation-delay: -0.45s;
	}

	.hanger:nth-child(3) {
		animation-delay: -0.9s;
	}

	.hanger:nth-child(4) {
		animation-delay: -1.35s;
	}

	.hanger path {
		fill: none;
		stroke: #1c1917;
		stroke-width: 5;
		stroke-linecap: round;
		stroke-linejoin: round;
	}

	.hanger.accent path {
		stroke: #b51f24;
	}

	.progress {
		width: 280px;
		height: 6px;
		margin: 0 auto 20px;
		overflow: hidden;
		background: #e7e5e4;
	}

	.progress span {
		display: block;
		width: 38%;
		height: 100%;
		background: #b51f24;
		animation: slide 1.15s ease-in-out infinite alternate;
	}

	.desktop-stage .status {
		margin: 0;
		font-size: 14px;
	}

	@keyframes spinner-fade {
		0% {
			opacity: 1;
		}
		100% {
			opacity: 0.18;
		}
	}

	@keyframes sway {
		from {
			transform: rotate(-2.5deg);
		}
		to {
			transform: rotate(2.5deg);
		}
	}

	@keyframes slide {
		from {
			transform: translateX(-10%);
		}
		to {
			transform: translateX(175%);
		}
	}

	@media (min-width: 768px) {
		.mobile-stage {
			display: none;
		}

		.desktop-stage {
			display: block;
		}
	}

	@media (prefers-reduced-motion: reduce) {
		.spinner span,
		.hanger,
		.progress span {
			animation: none;
		}

		.spinner span {
			opacity: 0.75;
		}
	}
</style>
