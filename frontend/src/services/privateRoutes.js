const PRIVATE_ROUTE_PATTERN = /^\/(admin|deep-search|login|signup|verify-email|forgot-password|reset-password|request-movie|request-series|support|donate|contributions|paynow)(\/|$)/i;

export const isPrivateRoute = (pathname = "") => {
  try { return PRIVATE_ROUTE_PATTERN.test(decodeURIComponent(pathname)); }
  catch { return true; }
};
