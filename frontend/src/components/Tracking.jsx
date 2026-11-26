import { useLayoutEffect } from 'react';
import { useLocation } from 'react-router-dom';
import { readConsent } from '../services/consent';
import { analytics, analyticsRouteAllowed, sanitizedPagePath, setAnalyticsActive } from '../services/analytics';
import { currentReadyPage, navigationId } from '../services/pageReadiness';

// Per-document state survives StrictMode effect replay and component remounts.
const sessions = new WeakMap();
const entryReferrer = () => {
  try {
    const url = new URL(document.referrer);
    return /^https?:$/.test(url.protocol) && url.origin !== window.location.origin ? `${url.origin}/` : '';
  } catch { return ''; }
};
export default function Tracking() {
  const route = useLocation();
  const ga = import.meta.env.VITE_GA_MEASUREMENT_ID;
  useLayoutEffect(() => {
    if (!/^G-[A-Z0-9]+$/.test(ga || '')) return;
    let session = sessions.get(document);
    if (!session || session.gtag !== window.gtag || session.ga !== ga) {
      session = { ga, gtag: null, lastNavigation: null, lastUrl: null, previous: '' };
      sessions.set(document, session);
    }
    const navigation = navigationId(route);
    const disableKey = `ga-disable-${ga}`;
    setAnalyticsActive(false);
    window[disableKey] = true;
    const sync = () => {
      const ready = currentReadyPage();
      const permitted = readConsent()?.analytics === true && analyticsRouteAllowed(route)
        && ready?.navigation === navigation && ready.trackable;
      window[disableKey] = !permitted;
      setAnalyticsActive(permitted);
      if (!permitted) {
        if (!readConsent()?.analytics && session.gtag) {
          session.gtag('consent', 'update', { analytics_storage: 'denied', ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied' });
        }
        if (!readConsent()?.analytics || !analyticsRouteAllowed(route)
          || (ready?.navigation === navigation && !ready.trackable)) {
          session.previous = '';
          if (session.lastNavigation !== navigation) session.lastNavigation = null;
          if (!analyticsRouteAllowed(route) || (ready?.navigation === navigation && !ready.trackable)) session.lastUrl = null;
        }
        return;
      }
      const page = new URL(sanitizedPagePath(route), window.location.origin).href;
      if (!session.gtag) {
        // Preserve referral-domain attribution without referrer paths/tokens.
        session.previous = entryReferrer();
        window.dataLayer = window.dataLayer || [];
        window.gtag = function gtag() { window.dataLayer.push(arguments); };
        session.gtag = window.gtag;
        session.gtag('consent', 'default', { analytics_storage: 'granted', ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied' });
        session.gtag('js', new Date());
        session.gtag('config', ga, { send_page_view: false, page_location: page,
          page_referrer: session.previous, page_title: ready.title, allow_google_signals: false, allow_ad_personalization_signals: false });
        if (!document.getElementById('ga-gtag-script')) {
          const script = document.createElement('script');
          script.id = 'ga-gtag-script'; script.async = true;
          script.src = `https://www.googletagmanager.com/gtag/js?id=${encodeURIComponent(ga)}`;
          document.head.append(script);
        }
      }
      session.gtag('consent', 'update', { analytics_storage: 'granted', ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied' });
      const urlIdentity = route.pathname + route.search;
      if (session.lastNavigation === navigation || session.lastUrl === urlIdentity) return;
      session.gtag('set', { page_location: page, page_referrer: session.previous, page_title: ready.title });
      analytics.trackPageView(route, { title: ready.title, referrer: session.previous });
      session.lastNavigation = navigation;
      session.lastUrl = urlIdentity;
      session.previous = page;
    };
    window.addEventListener('ott-page-ready', sync);
    window.addEventListener('consent-updated', sync);
    sync();
    return () => {
      setAnalyticsActive(false);
      window[disableKey] = true;
      window.removeEventListener('ott-page-ready', sync);
      window.removeEventListener('consent-updated', sync);
    };
  }, [ga, route.key, route.pathname, route.search]);
  return null;
}
