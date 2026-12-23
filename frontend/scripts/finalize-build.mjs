/**
 * Post-build finalization for the SPA shell.
 *
 * Runs after `vite build` (npm `build` script). Two jobs:
 *
 * 1. Belt-and-braces cleanup for the SvelteKit head template token:
 *    adapter-static populates only the FIRST occurrence of the token
 *    in app.html when it renders the SPA fallback page, so any stray
 *    later copy would ship as literal junk. There is none today; this
 *    guard exists so a future edit cannot reintroduce it.
 * 2. Copy the fallback page to index.html so the Worker's assets
 *    binding serves the same shell at "/".
 */

import { copyFileSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const buildDir = join(dirname(fileURLToPath(import.meta.url)), '..', 'build');

const fallbackPath = join(buildDir, '200.html');
const html = readFileSync(fallbackPath, 'utf8').replaceAll('%sveltekit.head%', '');
writeFileSync(fallbackPath, html);

// The assets binding serves index.html at "/"; adapter-static only
// emits the 200.html fallback, so sync it (already stripped above).
copyFileSync(fallbackPath, join(buildDir, 'index.html'));
console.log('[finalize-build] Stripped %sveltekit.head% token, synced index.html');
