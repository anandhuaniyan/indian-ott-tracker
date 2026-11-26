// @vitest-environment jsdom
import React from 'react';
import {act,cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react';
import {MemoryRouter,Route,Routes,useLocation,useNavigate} from 'react-router-dom';
import {beforeEach,afterEach,it,expect,vi} from 'vitest';
import TvApp from './TvApp';
import {Discover} from '../../pages/Public';
import {discoveryFixture} from './test/discoveryFixtures';
const {get}=vi.hoisted(()=>({get:vi.fn()}));
vi.mock('../../services/api',async original=>({...await original(),get:(...args)=>get(...args)}));
const response=({status,body})=>({ok:status<400,status,json:async()=>body});
beforeEach(()=>{vi.stubEnv('VITE_ENABLE_TV','true');vi.stubEnv('VITE_ENABLE_TV_ACCOUNT','false');get.mockReset();get.mockImplementation(async url=>{const r=discoveryFixture(url);if(r.status>=400)throw Error(r.body.detail||'Invalid filter');return r.body;});vi.stubGlobal('fetch',vi.fn(async url=>response(discoveryFixture(url))));});
afterEach(()=>{cleanup();vi.unstubAllGlobals();vi.unstubAllEnvs();});
function Driver(){const n=useNavigate(),l=useLocation();return <><button onClick={()=>n(-1)}>QA Back</button><button onClick={()=>n(1)}>QA Forward</button><output aria-label="QA URL">{l.search}</output></>;}
const mount=(kind,query='?availability_status=unknown&country=IN')=>render(<MemoryRouter initialEntries={[(kind==='movie'?'/discover':'/series/discover')+query]}><Driver/><Routes><Route path="/discover" element={<Discover/>}/><Route path="/series/*" element={<TvApp/>}/></Routes></MemoryRouter>);
const apply=kind=>fireEvent.submit(screen.getByRole('form',{name:kind==='movie'?'Movie filters':'Series discovery filters'}));
for(const kind of ['movie','series']){
 it(`${kind} status control preserves country and provider/language URL state`,async()=>{
  mount(kind);await screen.findAllByText('IN unknown 001');
  const select=screen.getByRole('combobox',{name:'Availability status',exact:true});select.focus();expect(select).toHaveFocus();expect(select.options).toHaveLength(5);
  fireEvent.change(select,{target:{value:'available_now'}});fireEvent.change(screen.getByRole('combobox',{name:'Availability country',exact:true}),{target:{value:'SG'}});apply(kind);
  await screen.findAllByText('SG available_now 001');expect(screen.getByLabelText('QA URL')).toHaveTextContent('availability_status=available_now');expect(screen.getByLabelText('QA URL')).toHaveTextContent('country=SG');
 });
 it(`${kind} Back/Forward restore status and country`,async()=>{
  mount(kind);await screen.findAllByText('IN unknown 001');fireEvent.change(screen.getByRole('combobox',{name:'Availability status',exact:true}),{target:{value:'coming_soon'}});apply(kind);await screen.findAllByText('IN coming_soon 001');
  fireEvent.click(screen.getByRole('button',{name:'QA Back'}));await screen.findAllByText('IN unknown 001');expect(screen.getByRole('combobox',{name:'Availability status',exact:true})).toHaveValue('unknown');
  fireEvent.click(screen.getByRole('button',{name:'QA Forward'}));await screen.findAllByText('IN coming_soon 001');
 });
 it(`${kind} filters clear old cursor`,async()=>{
  mount(kind);await screen.findAllByText('IN unknown 001');
  const next=kind==='series'?screen.getByRole('button',{name:'Next page',exact:true}):screen.getByRole('button',{name:'Next',exact:true});fireEvent.click(next);await screen.findAllByText('IN unknown 025');
  fireEvent.change(screen.getByRole('combobox',{name:'Availability status',exact:true}),{target:{value:'available_now'}});apply(kind);await screen.findAllByText('IN available_now 001');expect(screen.getByLabelText('QA URL')).not.toHaveTextContent('cursor=');
 });
 it(`${kind} late response cannot restore another country's status results`,async()=>{
  let finish;const hold=url=>new URL(url,'http://localhost').searchParams.get('country')==='SG';
  if(kind==='movie')get.mockImplementation(url=>hold(url)?new Promise(resolve=>{finish=()=>resolve(discoveryFixture(url).body);}):Promise.resolve(discoveryFixture(url).body));
  else fetch.mockImplementation(url=>hold(url)?new Promise(resolve=>{finish=()=>resolve(response(discoveryFixture(url)));}):Promise.resolve(response(discoveryFixture(url))));
  mount(kind);await screen.findAllByText('IN unknown 001');fireEvent.change(screen.getByRole('combobox',{name:'Availability country',exact:true}),{target:{value:'SG'}});apply(kind);await waitFor(()=>expect(finish).toBeTypeOf('function'));expect(screen.queryByText('IN unknown 001')).not.toBeInTheDocument();
  fireEvent.change(screen.getByRole('combobox',{name:'Availability country',exact:true}),{target:{value:'US'}});apply(kind);await screen.findAllByText('US unknown 001');await act(async()=>finish());expect(screen.queryByText('SG unknown 001')).not.toBeInTheDocument();
 });
}

it('unsupported movie expiration is explicit rather than an empty success or endless loading state',async()=>{
 mount('movie','?availability_status=expired&country=IN');await screen.findByRole('alert');expect(screen.getByRole('alert')).toHaveTextContent('Movie expiration evidence is not available');expect(screen.getByRole('option',{name:'Expired (evidence unavailable)'})).toBeDisabled();expect(document.querySelector('.loading')).not.toBeInTheDocument();
});

for(const kind of ['movie','series'])it(`${kind} combined provider and language survive availability edits and pagination`,async()=>{
 const provider=kind==='movie'?'platform=Fixture%20Provider':'provider=fixture';mount(kind,'?availability_status=unknown&country=IN&language=ml&'+provider);await screen.findAllByText('IN unknown 001');
 fireEvent.change(screen.getByRole('combobox',{name:'Availability status',exact:true}),{target:{value:'available_now'}});apply(kind);await screen.findAllByText('IN available_now 001');
 const params=new URLSearchParams(screen.getByLabelText('QA URL').textContent);expect(params.get('language')).toBe('ml');expect(params.get(kind==='movie'?'platform':'provider')).toBe(kind==='movie'?'Fixture Provider':'fixture');
 fireEvent.click(screen.getByRole('button',{name:kind==='movie'?'Next':'Next page',exact:true}));await screen.findAllByText('IN available_now 025');expect(screen.getByLabelText('QA URL')).toHaveTextContent('language=ml');
});

for(const kind of ['movie','series'])it(`${kind} shared URL aliases display the normalized country and status`,async()=>{
 mount(kind,'?availability_status=Available-Now&country=in');await screen.findAllByText('IN available_now 001');expect(screen.getByRole('combobox',{name:'Availability status',exact:true})).toHaveValue('available_now');expect(screen.getByRole('combobox',{name:'Availability country',exact:true})).toHaveValue('IN');
});
