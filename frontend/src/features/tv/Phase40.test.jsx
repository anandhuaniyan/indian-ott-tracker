// @vitest-environment jsdom
import React from 'react';
import {act,cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react';
import {MemoryRouter,Route,Routes,useNavigate,useLocation} from 'react-router-dom';
import {beforeEach,afterEach,it,vi,expect} from 'vitest';
import TvApp from './TvApp';
import {providerFixture} from './test/providerFixtures';
const response=({status,body})=>({ok:status<400,status,json:async()=>body});
beforeEach(()=>{vi.stubEnv('VITE_ENABLE_TV','true');vi.stubEnv('VITE_ENABLE_TV_ACCOUNT','false');vi.stubGlobal('fetch',vi.fn(async url=>response(providerFixture(url))));});
afterEach(()=>{cleanup();vi.unstubAllGlobals();vi.unstubAllEnvs();});
function Driver(){const nav=useNavigate(),loc=useLocation();return <><button onClick={()=>nav(-1)}>QA Back</button><button onClick={()=>nav(1)}>QA Forward</button><output aria-label="QA URL">{loc.search}</output></>;}
const base='/series/calendar?from=2026-12-28&to=2027-01-03&country=IN';
const mount=(query='')=>render(<MemoryRouter initialEntries={[base+query]}><Driver/><Routes><Route path="/series/*" element={<TvApp/>}/></Routes></MemoryRouter>);
const select=()=>screen.getByRole('combobox',{name:'Streaming service'});
const choose=(v)=>fireEvent.change(select(),{target:{value:v}});
const ready=()=>screen.findByRole('option',{name:'Synthetic Netflix'});
const url=()=>new URLSearchParams(screen.getByLabelText('QA URL').textContent);
const calls=()=>fetch.mock.calls.map(([u])=>new URL(u,'http://localhost')).filter(u=>u.pathname==='/api/v1/series/calendar');
const settled=()=>waitFor(()=>expect(document.querySelectorAll('.tv-agenda li').length).toBe(24));
it('provider selection switches to streaming, retains country/dates, and can clear',async()=>{
 mount();await ready();choose('netflix');await settled();expect(url().get('provider')).toBe('netflix');expect(url().get('event_type')).toBe('STREAMING_RELEASE');
 expect(calls().at(-1).searchParams.get('country')).toBe('IN');expect(calls().at(-1).searchParams.get('from')).toBe('2026-12-28');
 choose('');await settled();expect(url().has('provider')).toBe(false);
});
it('changing country clears provider and cursor, never renders prior provider territory',async()=>{
 mount('&event_type=STREAMING_RELEASE&provider=netflix');await ready();await settled();
 fireEvent.click(screen.getByRole('button',{name:'Next page'}));await waitFor(()=>expect(url().has('cursor')).toBe(true));
 fireEvent.change(screen.getByLabelText('Availability country'),{target:{value:'SG'}});await settled();
 expect(url().get('country')).toBe('SG');expect(url().has('provider')).toBe(false);expect(url().has('cursor')).toBe(false);
 expect(document.querySelector('.tv-agenda')).not.toHaveTextContent(' · IN');
});
it('provider and date changes reset page and preserve remaining filters',async()=>{
 mount('&event_type=STREAMING_RELEASE&provider=netflix&timezone=UTC');await ready();await settled();
 fireEvent.click(screen.getByRole('button',{name:'Next page'}));await waitFor(()=>expect(url().has('cursor')).toBe(true));choose('prime-video');await settled();
 expect(url().has('cursor')).toBe(false);expect(url().get('timezone')).toBe('UTC');
 fireEvent.change(screen.getByLabelText('From date'),{target:{value:'2026-12-29'}});await settled();expect(url().get('provider')).toBe('prime-video');
 fireEvent.click(screen.getByRole('button',{name:'Next week'}));await settled();expect(url().get('provider')).toBe('prime-video');expect(url().get('from')).toBe('2027-01-05');
});
it('broadcast event type clears provider rather than claiming broadcast availability',async()=>{
 mount('&event_type=STREAMING_RELEASE&provider=netflix');await ready();await settled();fireEvent.change(screen.getByLabelText('Event type'),{target:{value:'EPISODE_AIR'}});await settled();expect(url().has('provider')).toBe(false);
});
it('empty provider is explicit and preserves usable controls',async()=>{mount('&event_type=STREAMING_RELEASE&provider=empty');await ready();await screen.findByText(/No confirmed release events.*streaming service/);expect(select()).toHaveValue('empty');});
it('invalid provider deep link reports an error without silently dropping the filter',async()=>{mount('&event_type=STREAMING_RELEASE&provider=missing');await ready();await screen.findByRole('alert');expect(select()).toHaveValue('missing');choose('');await settled();});
it('Back and Forward restore provider, country, and page state',async()=>{
 mount();await ready();choose('netflix');await settled();choose('prime-video');await settled();
 fireEvent.click(screen.getByRole('button',{name:'QA Back'}));await waitFor(()=>expect(select()).toHaveValue('netflix'));await settled();
 fireEvent.click(screen.getByRole('button',{name:'QA Forward'}));await waitFor(()=>expect(select()).toHaveValue('prime-video'));await settled();expect(url().get('country')).toBe('IN');
});
it('rapid provider and country changes merge without stale data',async()=>{
 let finish;const original=fetch.getMockImplementation();fetch.mockImplementation((u,o)=>u.includes('provider=netflix')?new Promise(r=>{finish=()=>r(response(providerFixture(u)));}):original(u,o));
 mount();await ready();choose('netflix');await waitFor(()=>expect(finish).toBeTypeOf('function'));expect(document.querySelector('.tv-agenda')).toBeNull();
 act(()=>{fireEvent.change(screen.getByLabelText('Availability country'),{target:{value:'SG'}});choose('prime-video');});await settled();await act(async()=>finish());
 expect(url().get('country')).toBe('SG');expect(url().get('provider')).toBe('prime-video');expect(calls().at(-1).searchParams.get('country')).toBe('SG');
 expect(document.querySelector('.tv-agenda')).not.toHaveTextContent(' · IN');
});
it('provider catalogue is fetched once across page/date/provider changes and control stays focusable',async()=>{
 mount();await ready();select().focus();expect(select()).toHaveFocus();expect(select()).toHaveAccessibleDescription(/streaming releases only/);choose('netflix');await settled();
 fireEvent.click(screen.getByRole('button',{name:'Next page'}));await waitFor(()=>expect(url().has('cursor')).toBe(true));
 expect(fetch.mock.calls.filter(([u])=>u==='/api/v1/series/calendar/providers')).toHaveLength(1);
});
it('provider loading and failed lookup have a retry without hiding the calendar',async()=>{
 let finish;const original=fetch.getMockImplementation();fetch.mockImplementation((u,o)=>u.endsWith('/calendar/providers')?new Promise(r=>{finish=()=>r(response({status:503,body:{}}));}):original(u,o));
 mount();await screen.findByText('Loading streaming services…');await settled();await act(async()=>finish());await screen.findByRole('alert');
 fetch.mockImplementation(original);fireEvent.click(screen.getByRole('button',{name:'Retry'}));await ready();expect(select()).toBeEnabled();
});
