// @vitest-environment jsdom
import React, { StrictMode, useState } from 'react';
import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import { act, cleanup, fireEvent, render, screen } from '@testing-library/react';
import { Link, MemoryRouter, useLocation, useNavigate } from 'react-router-dom';
import Tracking from './Tracking';
import Seo from './Seo';
import { analytics } from '../services/analytics';
const commands = () => Array.from(window.dataLayer || [], item => Array.from(item));
const views = () => commands().filter(item => item[0] === 'event' && item[1] === 'page_view');
const consent = (analytics = true) => {
  localStorage.setItem('ott-consent', JSON.stringify({ necessary: true, analytics, advertising: true }));
  act(() => window.dispatchEvent(new Event('consent-updated')));
};
function Page() {
  const route = useLocation(); const navigate = useNavigate();
  const [ready, setReady] = useState(false);
  return <>{(route.pathname !== '/movies/1' || ready) && <Seo title={route.pathname === '/movies/1' ? 'Film ready' : route.pathname} />}
    <Link to='/movies/1'>Movie</Link><Link to='/search?q=person%40example.com&token=secret'>Search</Link>
    <Link to='/reset-password?token=secret'>Private</Link><Link to='/'>Home</Link>
    <Link to='/#section'>Anchor</Link>
    <button onClick={() => setReady(true)}>Content ready</button>
    <button onClick={() => navigate(-1)}>Back</button><button onClick={() => navigate(1)}>Forward</button></>;
}
const mount = (path = '/') => render(<StrictMode><MemoryRouter initialEntries={[path]}><Tracking/><Page/></MemoryRouter></StrictMode>);
beforeEach(() => {
  vi.stubEnv('VITE_GA_MEASUREMENT_ID', 'G-TEST123456');
  delete window.gtag; delete window.dataLayer;
  document.getElementById('ga-gtag-script')?.remove();
});
afterEach(() => { cleanup(); vi.unstubAllEnvs(); vi.restoreAllMocks(); });
it('loads no analytics before consent, then emits once without grant reload', () => {
  mount(); expect(window.gtag).toBeUndefined(); expect(document.querySelector('#ga-gtag-script')).toBeNull();
  consent(); consent();
  expect(views()).toHaveLength(1);
  expect(commands().filter(c => c[0] === 'config')).toHaveLength(1);
  expect(commands()[0]).toEqual(['consent', 'default', expect.objectContaining({ analytics_storage: 'granted', ad_storage: 'denied' })]);
  expect(commands().find(c => c[0] === 'config')[2].send_page_view).toBe(false);
  expect(Object.prototype.toString.call(window.dataLayer[0])).toBe('[object Arguments]');
});
it('waits for asynchronous page title; counts back/forward visits once each', () => {
  consent(); mount();
  fireEvent.click(screen.getByText('Movie')); expect(views()).toHaveLength(1);
  fireEvent.click(screen.getByText('Content ready'));
  expect(views()).toHaveLength(2);
  expect(views()[1][2]).toMatchObject({ page_title: 'Film ready | OTT Tracker', page_referrer: 'http://localhost:3000/' });
  fireEvent.click(screen.getByText('Search')); expect(views()).toHaveLength(3);
  expect(views()[2][2].page_location).toMatch(/\/search$/);
  expect(JSON.stringify(commands())).not.toMatch(/secret|person%40|person@example/);
  fireEvent.click(screen.getByText('Back')); expect(views()).toHaveLength(4);
  fireEvent.click(screen.getByText('Forward')); expect(views()).toHaveLength(5);
  consent(); expect(views()).toHaveLength(5);
});
it('never initializes on a private entry and disables collection across private navigation', () => {
  consent(); mount('/reset-password?token=secret'); expect(window.gtag).toBeUndefined();
  fireEvent.click(screen.getByText('Home')); expect(views()).toHaveLength(1);
  fireEvent.click(screen.getByText('Private')); expect(views()).toHaveLength(1);
  expect(window['ga-disable-G-TEST123456']).toBe(true);
  analytics.search('secret'); expect(views()).toHaveLength(1);
  fireEvent.click(screen.getByText('Home')); expect(views()).toHaveLength(2);
  expect(views()[1][2].page_referrer).toBe('');
  expect(JSON.stringify(commands())).not.toContain('secret');
});
it('stops all site events on withdrawal and regrant does not recount the same view', () => {
  consent(); mount(); consent(false);
  const count = commands().length; analytics.movieView({ id: 1 });
  expect(commands()).toHaveLength(count); expect(window['ga-disable-G-TEST123456']).toBe(true);
  consent(); expect(views()).toHaveLength(1);
  consent(); expect(views()).toHaveLength(1);
});
it('keeps legacy advertising configuration and grants inert', () => {
  vi.stubEnv('VITE_ADSENSE_CLIENT_ID', 'ca-pub-1234567890123456');
  vi.stubEnv('VITE_JOURNEY_ADS_ENABLED', 'true');
  consent(); mount(); fireEvent.click(screen.getByText('Search'));
  expect([...document.scripts].filter(s => /adsbygoogle|scriptwrapper|grow\.me/.test(s.src))).toHaveLength(0);
  expect(window.adsbygoogle).toBeUndefined();
});
it('does not recount a same-URL push or hash-only navigation', () => {
  consent(); mount();
  fireEvent.click(screen.getByText('Home'));
  fireEvent.click(screen.getByText('Anchor'));
  fireEvent.click(screen.getByText('Home'));
  expect(views()).toHaveLength(1);
});
it('retains only an external referrer origin for entry attribution', () => {
  vi.spyOn(document, 'referrer', 'get').mockReturnValue('https://news.example/path?email=secret#fragment');
  consent(); mount();
  expect(views()[0][2].page_referrer).toBe('https://news.example/');
  expect(JSON.stringify(commands())).not.toContain('secret');
});
it('is a no-op without an ID', () => {
  vi.stubEnv('VITE_GA_MEASUREMENT_ID', ''); consent(); mount(); expect(window.gtag).toBeUndefined();
});
