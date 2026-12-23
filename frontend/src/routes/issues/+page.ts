import { API_BASE, SITE_ORIGIN, fetchIssues } from '$lib/api';
import type { PageLoad } from './$types';

export const load: PageLoad = async () => {
	const { data, error } = await fetchIssues();
	return { issues: data ?? [], apiBase: API_BASE, origin: SITE_ORIGIN, error };
};
