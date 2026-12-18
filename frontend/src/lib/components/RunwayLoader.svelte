<!-- Minimal navigation progress line. It does not cover the page. -->
<div class="loader" role="status" aria-live="polite" aria-label="Loading Bias">
	<span aria-hidden="true"></span>
</div>

<style>
	.loader {
		position: fixed;
		inset: 0 0 auto;
		z-index: 50;
		height: 3px;
		overflow: hidden;
		background: #e7e5e4;
	}

	.loader span {
		display: block;
		width: 38%;
		height: 100%;
		background: #b51f24;
		animation: loader-slide 1.1s ease-in-out infinite alternate;
	}

	@keyframes loader-slide {
		from {
			transform: translateX(-10%);
		}
		to {
			transform: translateX(175%);
		}
	}

	@media (prefers-reduced-motion: reduce) {
		.loader span {
			animation: none;
			width: 100%;
		}
	}
</style>
