// @vitest-environment jsdom
import React from 'react';
import {cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react';
import {MemoryRouter,Route,Routes,useLocation} from 'react-router-dom';
import {afterEach,beforeEach,expect,it,vi} from 'vitest';
import TvApp from './TvApp';
import {catalogueFixture} from './test/catalogueFixtures';

const reply=result=>({ok:result.status<400,status:result.status,json:async()=>result.body});
beforeEach(()=>{
  vi.stubEnv('VITE_ENABLE_TV','true');vi.stubEnv('VITE_ENABLE_TV_ACCOUNT','false');
  vi.stubGlobal('fetch',vi.fn(async raw=>reply(catalogueFixture(raw))));
});
afterEach(()=>{cleanup();vi.unstubAllGlobals();vi.unstubAllEnvs();});
function Location(){const l=useLocation();return <output aria-label="QA URL">{l.pathname+l.search}</output>;}
const mount=path=>render(<MemoryRouter initialEntries={[path]}><Location/><Routes><Route path="/series/*" element={<TvApp/>}/></Routes></MemoryRouter>);
const countryLink=(path)=>path+'?country=SG';

it.each(['/series','/series/discover'])('%s keeps selected availability country when opening a result',async path=>{
  mount(countryLink(path));
  const link=await screen.findByRole('link',{name:/Catalogue 0001/});
  expect(link.getAttribute('href')).toBe('/series/1?country=SG');
  fireEvent.click(link);
  await screen.findByRole('heading',{level:1,name:'Catalogue 0001'});
  expect(screen.getByLabelText('Availability country')).toHaveValue('SG');
});
it('calendar links retain the selected release country',async()=>{
  mount('/series/calendar?from=2026-12-28&to=2027-01-03&country=SG');
  const links=await screen.findAllByRole('link',{name:'Catalogue 0001',exact:true});
  expect(links[0].getAttribute('href')).toBe('/series/1?country=SG');
});
it('series season links and season selector keep availability country',async()=>{
  mount('/series/1?country=SG');await screen.findByRole('heading',{level:1,name:'Catalogue 0001'});
  expect(screen.getByRole('link',{name:'Browse all seasons and episodes'}).getAttribute('href')).toBe('/series/1/seasons?country=SG');
  fireEvent.change(await screen.findByLabelText('Choose a season'),{target:{value:'2'}});
  await waitFor(()=>expect(screen.getByLabelText('QA URL').textContent).toBe('/series/1/seasons/2?country=SG'));
});
it('season list links and back link keep availability country',async()=>{
  mount('/series/1/seasons?country=SG');
  const link=await screen.findByRole('link',{name:/Season 1: Series 1 season 1/});
  expect(link.getAttribute('href')).toBe('/series/1/seasons/1?country=SG');
  expect(screen.getByRole('link',{name:'Back to series'}).getAttribute('href')).toBe('/series/1?country=SG');
});
it('episode links retain country without transferring spoilers or cursor',async()=>{
  mount('/series/1/seasons/1?country=SG&spoilers=true');
  const link=await screen.findByRole('link',{name:'Series 1 season 1 episode 1'});
  expect(link.getAttribute('href')).toBe('/series/1/seasons/1/episodes/1?country=SG');
  fireEvent.click(link);await screen.findByRole('heading',{level:1,name:'Series 1 season 1 episode 1'});
  expect(screen.getByLabelText('Show description (spoilers)')).not.toBeChecked();
  expect(screen.getByRole('link',{name:'Back to season 1'}).getAttribute('href')).toBe('/series/1/seasons/1?country=SG');
});
it('season choices announce loading instead of claiming missing data',async()=>{
  const original=globalThis.fetch;let release;
  vi.stubGlobal('fetch',vi.fn(raw=>new URL(raw,'http://localhost').pathname==='/api/v1/series/1/seasons'
    ?new Promise(resolve=>{release=()=>resolve(reply(catalogueFixture(raw)));}):original(raw)));
  mount('/series/1/seasons/1');
  await screen.findByRole('heading',{level:1,name:'Season 1: Series 1 season 1'});
  expect(screen.queryByText('Season information is not yet available.')).not.toBeInTheDocument();
  expect(screen.getByText('Loading season choices...')).toBeInTheDocument();
  release();await screen.findByLabelText('Choose a season');
});
it.each([['Asia/Singapore','2026-10-28'],['America/New_York','2026-10-27']])('default calendar day follows %s rather than browser timezone',async(zone,expected)=>{
  const RealDate=globalThis.Date;
  vi.stubGlobal('Date',class extends RealDate{constructor(...args){super(...(args.length?args:['2026-10-27T23:30:00Z']));}static now(){return new RealDate('2026-10-27T23:30:00Z').getTime();}});
  mount(`/series/calendar?timezone=${encodeURIComponent(zone)}`);
  expect(screen.getByLabelText('From date')).toHaveValue(expected);
  await waitFor(()=>expect(fetch.mock.calls.some(([url])=>url.startsWith('/api/v1/series/calendar?'))).toBe(true));
  const request=fetch.mock.calls.find(([url])=>url.startsWith('/api/v1/series/calendar?'))[0];
  expect(new URL(request,'http://localhost').searchParams.get('from')).toBe(expected);
});
