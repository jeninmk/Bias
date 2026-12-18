import { API_BASE, fetchTrends } from '$lib/api';
import type { PageLoad } from './$types';

export const load: PageLoad = async () => {
	const { data, error } = await fetchTrends();
	const trends = data ?? [];
	return {
		trends,
		observationCount: trends.reduce((total, trend) => total + trend.observationCount, 0),
		apiBase: API_BASE,
		error
	};
};
