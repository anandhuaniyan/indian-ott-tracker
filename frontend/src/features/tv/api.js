import { API } from '../../services/api';
import { validDate } from './presentation';

export class TvError extends Error {
  constructor(status, message) { super(message); this.status = status; }
}
export function queryString(values) {
  const params = new URLSearchParams();
  Object.entries(values).forEach(([key, value]) => { if (value !== '' && value != null) params.set(key, String(value)); });
  return params.toString();
}
export async function tvRequest(path, { signal, method = 'GET', body, privateRequest = false } = {}) {
  if (!path.startsWith('/api/v1/')) throw new TvError(0, 'Invalid catalogue request');
  const response = await fetch(`${API}${path}`, {
    signal, method, credentials: privateRequest ? 'include' : 'omit', cache: 'no-store',
    ...(body ? { headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : {}),
  });
  const data = await response.json().catch(() => null);
  if (!response.ok) {
    const message = response.status === 503 ? 'This service is temporarily unavailable. Please retry later.'
      : response.status === 412 || response.status === 409 ? 'Your saved state changed. Refresh before trying again.'
      : response.status === 401 ? 'Sign in to manage your series.'
      : response.status === 404 ? 'This series or feature is not available.' : 'Unable to load or save this information. Please retry.';
    throw new TvError(response.status, message);
  }
  if (!data || typeof data !== 'object') throw new TvError(0, 'The catalogue returned an incomplete response.');
  // Reject malformed public detail payloads inside the request promise so the
  // resource hook can clear stale data and expose its existing Retry alert.
  return publicListData(path, publicDetailData(path, data));
}
const record = value => value != null && typeof value === 'object' && !Array.isArray(value);
const optionalText = value => value == null || typeof value === 'string';
function complete(condition) {
  if (!condition) throw new TvError(0, 'The catalogue returned an incomplete response.');
}
function availabilityData(data) {
  // Missing availability has always meant unknown, never an inferred offer.
  if (data == null) return;
  complete(record(data) && optionalText(data.country) && optionalText(data.coverage)
    && optionalText(data.availability_status) && Array.isArray(data.offers));
  for (const offer of data.offers) {
    complete(record(offer) && optionalText(offer.offer_type) && optionalText(offer.state)
      && optionalText(offer.availability_status) && optionalText(offer.checked_at)
      && optionalText(offer.watch_url) && (offer.provider == null ||
        record(offer.provider) && optionalText(offer.provider.name)));
  }
}
function publicDetailData(path, data) {
  const route = path.split('?')[0];
  const series = /^\/api\/v1\/series\/\d+$/;
  const season = /^\/api\/v1\/series\/\d+\/seasons\/\d+$/;
  const episode = /^\/api\/v1\/series\/\d+\/seasons\/\d+\/episodes\/\d+$/;
  if (/^\/api\/v1\/series\/\d+\/availability$/.test(route)) availabilityData(data);
  else if (series.test(route) || season.test(route) || episode.test(route)) {
    complete(record(data) && typeof data.name === 'string' && optionalText(data.overview));
    availabilityData(data.availability);
    if (season.test(route)) complete(typeof data.completeness === 'string');
    if (series.test(route)) {
      complete(optionalText(data.original_name) && optionalText(data.original_language)
        && optionalText(data.status));
      complete(Array.isArray(data.genres) && data.genres.every(g => record(g) && typeof g.name === 'string'));
      complete(Array.isArray(data.languages) && data.languages.every(l => typeof l === 'string'));
      complete(Array.isArray(data.credits) && data.credits.every(c => record(c) && typeof c.name === 'string'
        && optionalText(c.character) && optionalText(c.job) && optionalText(c.credit_type)));
      complete(Array.isArray(data.ratings) && data.ratings.every(r => record(r) && typeof r.source === 'string'
        && (r.vote_count == null || typeof r.vote_count === 'number')));
      const seasons = pageData(data.seasons);
      complete(seasons.items.every(s => record(s) && typeof s.name === 'string'
        && Number.isInteger(s.season_number) && s.season_number >= 0));
    }
  }
  return data;
}
const positiveId = value => Number.isSafeInteger(value) && value > 0;
const countryCode = value => typeof value === 'string' && /^[A-Z]{2}$/.test(value);
const languageCode = value => typeof value === 'string' && /^[a-z]{2,3}$/.test(value);
const title = value => typeof value === 'string' && value.trim().length > 0;
function validTimestamp(value) {
  if (typeof value !== 'string' || !validDate(value.slice(0,10))) return false;
  const parts = value.match(/^\d{4}-\d{2}-\d{2}T(\d{2}):(\d{2}):(\d{2})(?:\.\d+)?(Z|[+-](\d{2}):(\d{2}))$/);
  return Boolean(parts && Number(parts[1]) < 24 && Number(parts[2]) < 60 && Number(parts[3]) < 60
    && (parts[4] === 'Z' || Number(parts[5]) < 24 && Number(parts[6]) < 60) && Number.isFinite(Date.parse(value)));
}
function publicListData(path, data) {
  const url = new URL(path, 'http://local.invalid'), route = url.pathname;
  const discovery = route === '/api/v1/series' || route === '/api/v1/anime';
  const calendar = route === '/api/v1/series/calendar';
  const providers = route === '/api/v1/series/calendar/providers';
  const languages = route === '/api/v1/series/calendar/languages';
  if (!discovery && !calendar && !providers && !languages) return data;
  pageData(data); // An unusable envelope/cursor is a page error, not an empty page.
  const issues = {omitted:0, adjusted:0}, items = [], seen = new Set();
  const country = (url.searchParams.get('country') || 'IN').trim().toUpperCase();
  for (const input of data.items) {
    if (!record(input)) { issues.omitted++; continue; }
    const row = {...input}; let adjusted = false;
    const omit = () => { issues.omitted++; };
    if (languages) {
      if (!languageCode(row.code) || !title(row.name) || seen.has(row.code)) { omit(); continue; }
      seen.add(row.code);
    } else {
      if (!positiveId(row.id) || seen.has(row.id)) { omit(); continue; }
      // Do not let a malformed first row suppress a later valid record.
      if (discovery || providers) {
        if (!title(row.name)) { omit(); continue; }
      }
      if (providers && (typeof row.slug !== 'string' || !/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(row.slug))) { omit(); continue; }
      if (discovery) {
        if (row.availability_country != null && countryCode(row.availability_country)
          && row.availability_country !== country) { omit(); continue; }
        for (const field of ['country','availability_country']) {
          if (row[field] != null && !countryCode(row[field])) { delete row[field]; adjusted = true; }
        }
        if (row.original_language != null && !languageCode(row.original_language)) { row.original_language = null; adjusted = true; }
        const date = row.air_date;
        if (record(date) && validDate(date.value) && date.precision === 'DAY') row.air_date = {...date};
        else {
          if (date != null && !(record(date) && date.value == null && date.precision === 'UNKNOWN')) adjusted = true;
          row.air_date = {value:null, precision:'UNKNOWN'};
        }
      }
      if (calendar) {
        if (!positiveId(row.series_id) || !validDate(row.date) || !['DAY','TIME'].includes(row.precision)
          || row.precision === 'TIME' && !validTimestamp(row.scheduled_at)
          || !['EPISODE_AIR','SEASON_PREMIERE','SERIES_PREMIERE','STREAMING_RELEASE'].includes(row.kind)
          || row.state !== 'CONFIRMED' || !countryCode(row.country)
          || row.kind === 'STREAMING_RELEASE' && (row.country === 'ZZ' || country !== 'ALL' && row.country !== country)) { omit(); continue; }
        if (row.scheduled_at != null && !validTimestamp(row.scheduled_at)) { row.scheduled_at = null; adjusted = true; }
        if (row.provider_id != null && !positiveId(row.provider_id)) { row.provider_id = null; adjusted = true; }
      }
      seen.add(row.id);
    }
    if (adjusted) issues.adjusted++;
    items.push(row);
  }
  // Preserve cursor bytes, source order and valid rows; never auto-fetch another
  // page to fill omissions or turn an invalid envelope into a false empty state.
  return {...data, items, response_issues:issues};
}
export function pageData(data) {
  if (!Array.isArray(data?.items) || (data.next_cursor != null && typeof data.next_cursor !== 'string')) throw new TvError(0, 'The catalogue returned an incomplete page.');
  return data;
}
export async function findWatchlistEntry(seriesId, signal) {
  let cursor, seen = new Set();
  // No inference of absence from a partial first page. Refuse unbounded traversal.
  for (let i = 0; i < 100; i++) {
    const data = pageData(await tvRequest(`/api/v1/me/series/watchlist?${queryString({ limit: 50, cursor })}`, { privateRequest: true, signal }));
    const found = data.items.find(entry => entry.series?.id === Number(seriesId));
    if (found) return found;
    if (!data.next_cursor) return null;
    if (seen.has(data.next_cursor)) break;
    seen.add(data.next_cursor); cursor = data.next_cursor;
  }
  throw new TvError(0, 'Unable to verify your complete watchlist. Open your watchlist and retry.');
}
