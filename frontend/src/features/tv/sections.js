// Only completed public sections are exposed. Future account/recommendation
// sections can be added here after their independent feature/security gates.
export const tvSections = Object.freeze([
  { path: '/series/discover', label: 'Discover' },
  { path: '/series/calendar', label: 'Calendar' },
  { path: '/series', label: 'All Series', end: true },
]);
