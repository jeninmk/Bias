import { error } from '@sveltejs/kit';
import { API_BASE, SITE_ORIGIN, fetchIssues } from '$lib/api';
import type { PageLoad } from './$types';

export const load: PageLoad = async ({ params }) => {
	const { data, error: apiError } = await fetchIssues();
	if (!data) {
		if (apiError?.includes('not reachable')) {
			return { issue: null, apiBase: API_BASE, origin: SITE_ORIGIN, error: apiError };
		}
		throw error(404, 'The archive is not reachable right now.');
	}
	const issue = data.find((entry) => entry.date === params.date);
	if (!issue) {
		throw error(404, `No issue for “${params.date}”.`);
	}
	return { issue, apiBase: API_BASE, origin: SITE_ORIGIN, error: null as string | null };
};
