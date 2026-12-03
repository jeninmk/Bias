<!-- Runway loader: a large hanger hanging from a buffer bar while the
	page waits. Pure CSS and inline SVG, no external assets. The hanger
	swings gently in place; the bar's moving fill shows loading. All
	gray, no red. -->
<div class="flex flex-col items-center gap-3 py-4" role="status" aria-live="polite">
	<div class="w-64">
		<!-- buffer bar -->
		<div class="relative h-1 overflow-hidden rounded-full bg-stone-200">
			<div class="buffer-fill absolute inset-y-0 w-2/5 rounded-full bg-stone-500"></div>
		</div>
		<!-- hanger, hanging from the bar and swinging in place -->
		<div class="flex justify-center">
			<div class="-mt-1.5 text-stone-600">
				<svg
					viewBox="0 0 48 36"
					fill="none"
					stroke="currentColor"
					stroke-width="2.5"
					stroke-linecap="round"
					stroke-linejoin="round"
					class="hanger-swing block h-[72px] w-[96px]"
					aria-hidden="true"
				>
					<path d="M24 14 C24 7 25 3 29 3 C33 3 33 8 29 9 M24 14 L6 30 L42 30 Z" />
				</svg>
			</div>
		</div>
	</div>
	<p class="text-center text-sm text-stone-600">Rolling out the rack…</p>
</div>

<style>
	.buffer-fill {
		animation: buffer-slide 1.6s linear infinite;
	}

	.hanger-swing {
		transform-origin: 50% 0;
		animation: hanger-swing 2.4s ease-in-out infinite alternate;
	}

	@keyframes buffer-slide {
		from {
			left: -40%;
		}
		to {
			left: 100%;
		}
	}

	@keyframes hanger-swing {
		from {
			transform: rotate(-3deg);
		}
		to {
			transform: rotate(3deg);
		}
	}

	@media (prefers-reduced-motion: reduce) {
		.buffer-fill,
		.hanger-swing {
			animation: none;
		}
	}
</style>
