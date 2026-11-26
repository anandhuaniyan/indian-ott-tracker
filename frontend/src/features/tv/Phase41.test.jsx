// @vitest-environment jsdom
import React from 'react';
import {act,cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react';
import {MemoryRouter,Route,Routes,useNavigate,useLocation} from 'react-router-dom';
import {beforeEach,afterEach,it,vi,expect} from 'vitest';
import TvApp from './TvApp';
import {languageFixture} from './test/languageFixtures';
const response=({status,body})=>({ok:status<400,status,json:async()=>body});
beforeEach(()=>{vi.stubEnv('VITE_ENABLE_TV','true');vi.stubEnv('VITE_ENABLE_TV_ACCOUNT','false');vi.stubGlobal('fetch',vi.fn(async url=>response(languageFixture(url))));});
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

const language=()=>screen.getByRole('combobox',{name:'Language',exact:true});
const chooseLanguage=v=>fireEvent.change(language(),{target:{value:v}});
const languageReady=()=>screen.findByRole('option',{name:'Cantonese'});
it('dynamic language choices include priorities and international codes without duplicates',async()=>{
 mount();await languageReady();const options=[...language().options];expect(options[0].text).toBe('All Languages');expect(options.slice(1,7).map(o=>o.value)).toEqual(['ml','ta','te','hi','kn','en']);expect(options.map(o=>o.value)).toContain('de');expect(new Set(options.map(o=>o.value)).size).toBe(options.length);
});
it('combined selection preserves country/provider/dates and announces original language',async()=>{
 mount('&event_type=STREAMING_RELEASE&provider=netflix');await languageReady();chooseLanguage('ml');await settled();
 expect(url().get('language')).toBe('ml');expect(url().get('provider')).toBe('netflix');expect(url().get('country')).toBe('IN');
 await waitFor(()=>expect(screen.getByText(/24 release events on this page/)).toHaveTextContent('Original language ml'));
 expect(calls().at(-1).searchParams.get('language')).toBe('ml');
});
it('language edits clear pagination but retain combined filters; All Languages clears only language',async()=>{
 mount('&event_type=STREAMING_RELEASE&provider=netflix&language=ml');await languageReady();await settled();
 fireEvent.click(screen.getByRole('button',{name:'Next page'}));await waitFor(()=>expect(url().has('cursor')).toBe(true));chooseLanguage('ta');await settled();
 expect(url().has('cursor')).toBe(false);expect(url().get('provider')).toBe('netflix');chooseLanguage('');await settled();expect(url().has('language')).toBe(false);expect(url().get('provider')).toBe('netflix');
});
it('week and month navigation preserve language and provider through year boundaries',async()=>{
 mount('&event_type=STREAMING_RELEASE&provider=netflix&language=ta');await languageReady();await settled();
 fireEvent.click(screen.getByRole('button',{name:'Next month'}));await settled();expect(url().get('from')).toBe('2027-01-28');expect(url().get('to')).toBe('2027-02-03');
 fireEvent.click(screen.getByRole('button',{name:'Previous month'}));await settled();expect(url().get('from')).toBe('2026-12-28');
 fireEvent.click(screen.getByRole('button',{name:'Next week'}));await settled();expect(url().get('language')).toBe('ta');expect(url().get('provider')).toBe('netflix');
});
it('month shifting clamps month-end and retains a bounded date-window duration',async()=>{
 mount('&event_type=STREAMING_RELEASE&language=ml');await languageReady();
 fireEvent.change(screen.getByLabelText('From date'),{target:{value:'2027-01-31'}});fireEvent.change(screen.getByLabelText('To date'),{target:{value:'2027-02-06'}});await settled();
 fireEvent.click(screen.getByRole('button',{name:'Next month'}));await settled();expect(url().get('from')).toBe('2027-02-28');expect(url().get('to')).toBe('2027-03-06');
});
it('Back/Forward and a fresh shared URL restore language without a separate state store',async()=>{
 const view=mount('&event_type=STREAMING_RELEASE&provider=netflix&language=ml');await languageReady();chooseLanguage('ta');await settled();
 fireEvent.click(screen.getByRole('button',{name:'QA Back'}));await waitFor(()=>expect(language()).toHaveValue('ml'));
 fireEvent.click(screen.getByRole('button',{name:'QA Forward'}));await waitFor(()=>expect(language()).toHaveValue('ta'));
 const share=screen.getByLabelText('QA URL').textContent;view.unmount();mount(share.replace('?','&'));await languageReady();expect(language()).toHaveValue('ta');
});
it('country change retains language and follows the explicit Phase 40 provider reset',async()=>{
 mount('&event_type=STREAMING_RELEASE&provider=netflix&language=en');await languageReady();await settled();
 fireEvent.change(screen.getByLabelText('Availability country'),{target:{value:'SG'}});await settled();expect(url().get('language')).toBe('en');expect(url().has('provider')).toBe(false);expect(document.querySelector('.tv-agenda')).not.toHaveTextContent(' · IN');
});
it('rapid language/provider edits retain each other and suppress late old-language data',async()=>{
 let finish;const original=fetch.getMockImplementation();fetch.mockImplementation((u,o)=>u.includes('language=ml')?new Promise(r=>{finish=()=>r(response(languageFixture(u)));}):original(u,o));
 mount();await languageReady();chooseLanguage('ml');await waitFor(()=>expect(finish).toBeTypeOf('function'));expect(document.querySelector('.tv-agenda')).toBeNull();
 act(()=>{chooseLanguage('ta');choose('prime-video');});await settled();await act(async()=>finish());expect(url().get('language')).toBe('ta');expect(url().get('provider')).toBe('prime-video');expect(calls().at(-1).searchParams.get('language')).toBe('ta');
});
it('empty language result names the language constraint and keeps a clearable control',async()=>{mount('&language=yue');await languageReady();await screen.findByText(/No confirmed release events.*original language/);chooseLanguage('');await settled();});
it('unsupported language URL fails visibly rather than broadening results',async()=>{mount('&language=zz');await languageReady();await screen.findByRole('alert');expect(language()).toHaveValue('zz');chooseLanguage('ml');await settled();});
it('language loading/error retry is bounded and does not disable calendar filters',async()=>{
 let finish;const original=fetch.getMockImplementation();fetch.mockImplementation((u,o)=>u.endsWith('/calendar/languages')?new Promise(r=>{finish=()=>r(response({status:503,body:{}}));}):original(u,o));
 mount();await screen.findByText('Loading catalogue languages…');await settled();await act(async()=>finish());await screen.findByRole('alert');fetch.mockImplementation(original);fireEvent.click(screen.getByRole('button',{name:'Retry'}));await languageReady();
 language().focus();expect(language()).toHaveFocus();expect(language()).toHaveAccessibleDescription(/original language, not available dubbing/);
 chooseLanguage('ml');await settled();expect(fetch.mock.calls.filter(([u])=>u.endsWith('/calendar/languages'))).toHaveLength(2);
});

it('All Countries is explicit and retains language without reusing a territory cursor',async()=>{
 mount('&event_type=STREAMING_RELEASE&language=hi');await languageReady();await settled();
 fireEvent.change(screen.getByLabelText('Availability country'),{target:{value:'ALL'}});await settled();expect(url().get('country')).toBe('ALL');expect(url().get('language')).toBe('hi');
 expect(document.querySelector('.tv-agenda')).toHaveTextContent(' · SG');expect(document.querySelector('.tv-agenda')).toHaveTextContent(' · IN');
});
