// @vitest-environment jsdom
import React from 'react';
import {act,cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react';
import {MemoryRouter,Routes,Route,useNavigate} from 'react-router-dom';
import {beforeEach,afterEach,it,expect,vi} from 'vitest';
import TvApp from './TvApp';
import {languageFixture} from './test/languageFixtures';
const response=({status,body})=>({ok:status<400,status,json:async()=>body});
let pending=[];
beforeEach(()=>{pending=[];vi.stubEnv('VITE_ENABLE_TV','true');vi.stubEnv('VITE_ENABLE_TV_ACCOUNT','false');vi.stubGlobal('fetch',vi.fn((url,options)=>{
 if(/^\/api\/v1\/series\/\d+$/.test(url))return new Promise(resolve=>pending.push({url,signal:options.signal,finish:()=>resolve(response(languageFixture(url)))}));
 return Promise.resolve(response(languageFixture(url)));
}));});
afterEach(()=>{cleanup();vi.unstubAllGlobals();vi.unstubAllEnvs();});
function Driver(){const nav=useNavigate();return <button onClick={()=>nav('/series')}>Leave calendar</button>;}
const mount=()=>render(<MemoryRouter initialEntries={['/series/calendar?from=2026-12-28&to=2027-01-03&country=IN&provider=netflix&event_type=STREAMING_RELEASE&language=ml']}><Driver/><Routes><Route path="/series/*" element={<TvApp/>}/></Routes></MemoryRouter>);
it('pagehide immediately aborts active title reads and never starts the queued batch',async()=>{
 mount();await waitFor(()=>expect(pending).toHaveLength(3));const original=[...pending];
 act(()=>window.dispatchEvent(new Event('pagehide')));expect(original.every(p=>p.signal.aborted)).toBe(true);
 await act(async()=>original.forEach(p=>p.finish()));expect(pending).toHaveLength(3);expect(screen.queryByRole('link',{name:'Catalogue 0001',exact:true})).not.toBeInTheDocument();
});
it('unmount forbids queued work even if a transport resolves after AbortController cancellation',async()=>{
 const view=mount();await waitFor(()=>expect(pending).toHaveLength(3));const original=[...pending];view.unmount();expect(original.every(p=>p.signal.aborted)).toBe(true);
 await act(async()=>original.forEach(p=>p.finish()));expect(pending).toHaveLength(3);
});
it('out-of-order title completion remains bounded and associated with its series',async()=>{
 mount();await waitFor(()=>expect(pending).toHaveLength(3));await act(async()=>pending[2].finish());
 await screen.findByRole('link',{name:'Catalogue 0003',exact:true});expect(screen.queryByRole('link',{name:'Catalogue 0001',exact:true})).not.toBeInTheDocument();expect(pending).toHaveLength(4);
});
it('pagehide cleanup is idempotent and does not change combined URL filter controls',async()=>{
 mount();await waitFor(()=>expect(pending).toHaveLength(3));act(()=>{window.dispatchEvent(new Event('pagehide'));window.dispatchEvent(new Event('pagehide'));});
 expect(screen.getByLabelText('Language')).toHaveValue('ml');expect(screen.getByLabelText('Streaming service')).toHaveValue('netflix');expect(screen.getByLabelText('Availability country')).toHaveValue('IN');expect(pending.every(p=>p.signal.aborted)).toBe(true);
});

it('back-forward cache restoration starts a fresh bounded generation',async()=>{
 mount();await waitFor(()=>expect(pending).toHaveLength(3));const old=[...pending];
 act(()=>window.dispatchEvent(new Event('pagehide')));
 const show=new Event('pageshow');Object.defineProperty(show,'persisted',{value:true});act(()=>window.dispatchEvent(show));
 await waitFor(()=>expect(pending).toHaveLength(6));await act(async()=>old.forEach(p=>p.finish()));expect(pending).toHaveLength(6);
 await act(async()=>pending[3].finish());await screen.findByRole('link',{name:'Catalogue 0001',exact:true});expect(pending).toHaveLength(7);
});

it('beforeunload cancels before WebKit teardown rejection can enqueue another batch',async()=>{
 mount();await waitFor(()=>expect(pending).toHaveLength(3));const old=[...pending];act(()=>window.dispatchEvent(new Event('beforeunload')));
 expect(old.every(p=>p.signal.aborted)).toBe(true);await act(async()=>old.forEach(p=>p.finish()));expect(pending).toHaveLength(3);
});
