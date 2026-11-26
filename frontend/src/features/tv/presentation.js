export const validId = value => /^\d+$/.test(String(value)) && Number.isSafeInteger(Number(value)) && Number(value) > 0;
export const validNumber = value => /^\d+$/.test(String(value)) && Number.isSafeInteger(Number(value));
export const validDate = value => typeof value === 'string' && /^[0-9]{4}-[0-9]{2}-[0-9]{2}$/.test(value)
  && value >= '0001-01-01' && value <= '9999-12-31'
  && Number.isFinite(Date.parse(`${value}T00:00:00Z`))
  && new Date(`${value}T00:00:00Z`).toISOString().slice(0,10) === value;
export const airDate = value => validDate(value)
  ? new Intl.DateTimeFormat('en-GB', { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' }).format(new Date(`${value}T00:00:00Z`)) : 'Date unconfirmed';
export function safeImage(path, size = 'w500') {
  if (!path || typeof path !== 'string' || path.includes('..') || path.includes('\\') || path.startsWith('/storage/')) return null;
  if (/^\/media\/[a-zA-Z0-9_./-]+$/.test(path)) return path;
  if (/^\/[a-zA-Z0-9_/-]+\.(jpg|jpeg|png|webp)$/i.test(path)) return `https://image.tmdb.org/t/p/${size}${path}`;
  try { const url = new URL(path); if (url.protocol === 'https:' && url.hostname === 'image.tmdb.org' && !url.username && !url.password && !url.search && !url.hash) return url.href; } catch { /* no unsafe fallback */ }
  return null;
}
export function safeWatchUrl(value) {
  try { const url = new URL(value); return url.protocol === 'https:' && url.hostname === 'www.themoviedb.org' && /^\/tv\/\d+/.test(url.pathname) && !url.username && !url.password && !url.search && !url.hash ? url.href : null; } catch { return null; }
}
export const seasonName = number => Number(number) === 0 ? 'Specials' : `Season ${number}`;
// Carry territory only: cursors and spoiler opt-ins belong to their own route.
export const withCountry = (path, country) => country ? `${path}?${new URLSearchParams({country})}` : path;
export function todayInZone(zone) {
  try {
    const parts = Object.fromEntries(new Intl.DateTimeFormat('en-US', {
      timeZone: zone, year: 'numeric', month: '2-digit', day: '2-digit',
    }).formatToParts(new Date()).map(part => [part.type, part.value]));
    return `${parts.year}-${parts.month}-${parts.day}`;
  } catch { return ''; }
}
export { formatLanguageName, languageName } from '../../services/languages';
