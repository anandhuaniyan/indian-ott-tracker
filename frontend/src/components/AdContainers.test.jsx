// @vitest-environment jsdom
import React from 'react';
import { afterEach, expect, it, vi } from 'vitest';
import { cleanup, render } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { routeAllowsAdvertising, ADVERTISING_AVAILABLE } from '../services/advertising';
import { MonetizableContent, AdPlacementBoundary } from './AdContainers';
import AdSlot from './AdSlot';
const decision = { reviewed:true, safe:true, rightsCleared:true, substantialOriginalValue:true };
afterEach(() => { cleanup(); vi.unstubAllEnvs(); });
it.each(['/games','/games/chess','/games/join?room=abc','/multiplayer/a','/rooms/a','/room/a','/admin','/admin/requests','/auth','/account','/login','/signup','/verify-email?token=a','/forgot-password','/reset-password','/readers-corner/horror/read/1','/deep-search','/search?mode=deep','/search?mode=normal&mode=DEEP','/donate','/support','/unknown','/privacy','/movies/nope','/%67ames/chess','//movies/1','/%ZZ'])('denies %s centrally', href => {
  const url = new URL(href, 'https://example.test');
  expect(routeAllowsAdvertising({pathname:href.startsWith('//') ? href : url.pathname,search:url.search})).toBe(false);
});
it.each(['/','/search','/movies/1','/updates/a-reviewed-guide'])('allows candidate content route %s', pathname => {
  expect(routeAllowsAdvertising({pathname})).toBe(true);
});
it.each(['', 'false', 'true'])('never creates ad elements, gaps or requests, layout flag=%s', flag => {
  vi.stubEnv('VITE_JOURNEY_PREPARED_LAYOUT', flag);
  vi.stubEnv('VITE_ADSENSE_CLIENT_ID', 'ca-pub-1234567890123456');
  const push = vi.fn(); window.adsbygoogle = { push };
  const scripts = document.scripts.length;
  const { container } = render(<MemoryRouter><MonetizableContent className='prose-page' decision={decision}><p>Original content</p><AdPlacementBoundary placement='article-in-content'/><AdSlot slot='123'/></MonetizableContent></MemoryRouter>);
  expect(container.querySelector('ins,iframe,script,[style]')).toBeNull();
  expect(document.scripts).toHaveLength(scripts); expect(push).not.toHaveBeenCalled();
  expect(container.firstChild.tagName).toBe('ARTICLE');
  expect(container.querySelectorAll('*')).toHaveLength(2);
  expect(container.firstChild.classList.contains('journey-editorial-content')).toBe(flag === 'true');
  expect(ADVERTISING_AVAILABLE).toBe(false); delete window.adsbygoogle;
});
it('does not attach a selector to games or unreviewed catalogue data', () => {
  vi.stubEnv('VITE_JOURNEY_PREPARED_LAYOUT', 'true');
  const {container,unmount} = render(<MemoryRouter initialEntries={['/games/chess']}><MonetizableContent decision={decision}>Game</MonetizableContent></MemoryRouter>);
  expect(container.querySelector('.journey-editorial-content')).toBeNull(); unmount();
  const view = render(<MemoryRouter initialEntries={['/movies/1']}><MonetizableContent decision={{eligible:true}}>Metadata only</MonetizableContent></MemoryRouter>);
  expect(view.container.querySelector('.journey-editorial-content')).toBeNull();
});
