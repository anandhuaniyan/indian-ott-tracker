// Preparation only: no provider can be enabled by an environment variable.
export const ADVERTISING_AVAILABLE = false;
export function routeAllowsAdvertising({ pathname = '', search = '' } = {}) {
  let path;
  try { path = decodeURIComponent(pathname); } catch { return false; }
  if (path.includes('\\') || path.includes('//')) return false;
  const denied = /^\/(games|multiplayer|rooms?|admin|auth|account|login|signup|verify-email|forgot-password|reset-password|deep-search|readers-corner|request-movie|support|donate|contributions|paynow)(\/|$)/i;
  if (denied.test(path)) return false;
  if (path === '/search' && new URLSearchParams(search).getAll('mode').some(mode => mode.toLowerCase() === 'deep')) return false;
  return path === '/' || path === '/search' || /^\/movies\/[0-9]+$/.test(path) || /^\/updates\/[a-z0-9-]+$/.test(path);
}
export const reviewedAdvertisingContent = decision =>
  decision?.reviewed === true && decision?.safe === true
  && decision?.rightsCleared === true && decision?.substantialOriginalValue === true;
export const preparedAdvertisingLayout = (route, decision) =>
  import.meta.env.VITE_JOURNEY_PREPARED_LAYOUT === 'true'
  && routeAllowsAdvertising(route) && reviewedAdvertisingContent(decision);
