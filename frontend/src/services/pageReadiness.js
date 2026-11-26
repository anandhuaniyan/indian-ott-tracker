let latest = null;
export const navigationId = route => `${route.key || 'default'}:${route.pathname}${route.search || ''}`;
export const currentReadyPage = () => latest;
export function publishReadyPage(route, title, trackable) {
  latest = { navigation: navigationId(route), route, title, trackable };
  window.dispatchEvent(new CustomEvent('ott-page-ready', { detail: latest }));
}
