import { isPrivateRoute } from "./privateRoutes";
import { readConsent } from './consent';

let active = false;
export const setAnalyticsActive = value => { active = value; };
export const sanitizedPagePath = route => route.pathname || '/';
export const analyticsRouteAllowed = route => !isPrivateRoute(route.pathname)
  && !(route.pathname === '/search' && new URLSearchParams(route.search).getAll('mode').some(value => value.toLowerCase() === 'deep'));

const measurementId = () => import.meta.env.VITE_GA_MEASUREMENT_ID;

const isEnabled = () =>
  Boolean(measurementId()) &&
  active && readConsent()?.analytics === true &&
  typeof window !== "undefined" &&
  !window[`ga-disable-${measurementId()}`] &&
  typeof window.gtag === "function";

const clean = (params) =>
  Object.fromEntries(
    Object.entries(params).filter(([, value]) => value != null),
  );

const track = (name, params = {}) => {
  if (!isEnabled()) return;
  try {
    window.gtag("event", name, clean(params));
  } catch {
    // Analytics must never break the app.
  }
};

export const analytics = {
  isEnabled,
  trackEvent(name, params) { if (name !== 'page_view') track(name, params); },
  trackPageView(route = window.location, { title = document.title, referrer = '' } = {}) {
    const pathname = route.pathname || "/";
    if (!analyticsRouteAllowed(route)) return;
    track("page_view", {
      page_path: pathname,
      page_location: new URL(pathname, window.location.origin || window.location.href).href,
      page_title: title,
      page_referrer: referrer,
    });
  },
  search() {
    // Free-text terms can contain identifiers; count usage without the text.
    track("search");
  },
  filterUsed(name) {
    const known = ['language', 'genre', 'platform', 'year', 'rating', 'certification', 'release_status', 'actor', 'director', 'writer', 'cinematographer', 'producer', 'editor', 'composer', 'date_from', 'date_to', 'sort'];
    if (known.includes(name)) track("filter_used", { filter_name: name });
  },
  movieView(movie) {
    track("movie_view", {
      movie_id: movie?.id,
      movie_title: movie?.title,
      m_language: movie?.original_language,
    });
  },
  personView(person) {
    track("person_view", {
      person_id: person?.id,
      person_name: person?.name,
    });
  },
  ottPlatformClick(movie, platform) {
    track("ott_platform_click", {
      movie_id: movie?.id,
      movie_title: movie?.title,
      ott_platform: platform,
    });
  },
  movieRequest(eventName, movieId) {
    track(eventName, { movie_id: movieId });
  },
};

export default analytics;
