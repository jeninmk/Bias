import { SITE_ORIGIN, fetchAccuracy, fetchMethodology } from '$lib/api';
import type { PageLoad } from './$types';

// The methodology content is static (ported verbatim from v1). The load
// still pings GET /api/methodology so the page reflects the backend when
// it is up, but a failure is non-fatal. The built-in copy renders anyway.
// Accuracy is a bonus panel: also non-fatal when the backend is down.
export const load: PageLoad = async () => {
	const [{ error }, accuracy] = await Promise.all([fetchMethodology(), fetchAccuracy()]);
	return { backendError: error, origin: SITE_ORIGIN, accuracy: accuracy.data };
};
