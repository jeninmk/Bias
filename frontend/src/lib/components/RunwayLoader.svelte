<!-- Runway loader: a hanger gliding along a rail while the page waits
	for the backend. Pure CSS and inline SVG, no external assets. The
	rail doubles as a progress line: the hanger slides end to end and
	sways as it goes, like a look being rolled out on the rack. -->
<div class="flex flex-col items-center gap-2 py-3" role="status" aria-live="polite">
	<div class="relative h-10 w-64">
		<!-- the rail -->
		<div class="absolute inset-x-0 top-[6px] h-0.5 rounded-full bg-stone-300"></div>
		<span class="absolute left-0 top-[3px] h-1.5 w-1.5 rounded-full bg-stone-400"></span>
		<span class="absolute right-0 top-[3px] h-1.5 w-1.5 rounded-full bg-stone-400"></span>
		<!-- the hanger, gliding along the rail -->
		<div class="hanger-glide absolute left-0 top-0 h-9 w-12 text-rose-900">
			<svg
				viewBox="0 0 48 36"
				fill="none"
				stroke="currentColor"
				stroke-width="2.5"
				stroke-linecap="round"
				stroke-linejoin="round"
				class="hanger-swing block h-9 w-12"
				aria-hidden="true"
			>
				<path d="M24 14 C24 7 25 3 29 3 C33 3 33 8 29 9 M24 14 L6 30 L42 30 Z" />
			</svg>
		</div>
	</div>
	<p class="text-center text-sm text-rose-900">
		Rolling out the rack… hang tight while the backend wakes up.
	</p>
</div>

<style>
	.hanger-glide {
		animation: hanger-glide 2.6s ease-in-out infinite alternate;
	}

	.hanger-swing {
		transform-origin: 50% 6px;
		animation: hanger-swing 2.6s ease-in-out infinite alternate;
	}

	@keyframes hanger-glide {
		from {
			transform: translateX(0);
		}
		to {
			transform: translateX(200px);
		}
	}

	@keyframes hanger-swing {
		from {
			transform: rotate(-4deg);
		}
		to {
			transform: rotate(4deg);
		}
	}

	@media (prefers-reduced-motion: reduce) {
		.hanger-glide,
		.hanger-swing {
			animation: none;
		}
	}
</style>
