// @vitest-environment jsdom
import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import { analytics, setAnalyticsActive } from './analytics';
beforeEach(() => {
  vi.stubEnv('VITE_GA_MEASUREMENT_ID', 'G-TEST');
  window.gtag = vi.fn(); window['ga-disable-G-TEST'] = false;
  localStorage.setItem('ott-consent', JSON.stringify({necessary:true,analytics:true,advertising:false}));
  setAnalyticsActive(true);
});
afterEach(() => { setAnalyticsActive(false); delete window.gtag; vi.unstubAllEnvs(); });
it('sends sanitized URLs without queries, fragments or free text terms', () => {
  analytics.trackPageView({pathname:'/search',search:'?q=a@b.com&token=secret'});
  analytics.search('a@b.com');
  expect(JSON.stringify(window.gtag.mock.calls)).not.toMatch(/a@b|secret|search_term/);
  expect(window.gtag.mock.calls[0][2].page_path).toBe('/search');
});
it('suppresses private routes and caller-created duplicate pageviews', () => {
  analytics.trackPageView({pathname:'/reset-password',search:'?token=secret'});
  analytics.trackEvent('page_view', { page_location: '/bad' });
  expect(window.gtag).not.toHaveBeenCalled();
});
it('requires configured active consent for every event', () => {
  localStorage.clear(); analytics.movieView({id:1}); expect(window.gtag).not.toHaveBeenCalled();
});
it.each(['/ADMIN', '/%61dmin/requests', '/RESET-PASSWORD', '/%ZZ'])('blocks private aliases and malformed paths: %s', pathname => {
  analytics.trackPageView({pathname,search:'?token=secret'});
  expect(window.gtag).not.toHaveBeenCalled();
});
it('omits absent parameters', () => {
  analytics.movieView({id:1,title:'Film'});
  expect(window.gtag).toHaveBeenCalledWith('event','movie_view',{movie_id:1,movie_title:'Film'});
});
