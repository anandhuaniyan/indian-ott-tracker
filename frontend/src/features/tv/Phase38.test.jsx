// @vitest-environment jsdom
import React from 'react';
import {act,cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react';
import {MemoryRouter,Route,Routes} from 'react-router-dom';
import {beforeEach,afterEach,it,vi,expect} from 'vitest';
import TvApp from './TvApp';
import {catalogueFixture} from './test/catalogueFixtures';
const response=({status,body})=>({ok:status<400,status,json:async()=>body});
beforeEach(()=>{vi.stubEnv('VITE_ENABLE_TV','true');vi.stubEnv('VITE_ENABLE_TV_ACCOUNT','false');vi.stubGlobal('fetch',vi.fn(async url=>response(catalogueFixture(url))));});
afterEach(()=>{cleanup();vi.unstubAllGlobals();vi.unstubAllEnvs();});
const mount=path=>render(<MemoryRouter initialEntries={[path]}><Routes><Route path="/series/*" element={<TvApp/>}/></Routes></MemoryRouter>);
for(const path of ['/series/1/seasons','/series/1/seasons/1'])it(`detail pagination keeps stable focus: ${path}`,async()=>{
 let finish;const base=fetch.getMockImplementation();fetch.mockImplementation((url,opts)=>url.includes('cursor=')?new Promise(resolve=>{finish=()=>resolve(response(catalogueFixture(url)));}):base(url,opts));
 mount(path);const next=await screen.findByRole('button',{name:'Next page'});next.focus();fireEvent.click(next);await waitFor(()=>expect(finish).toBeTypeOf('function'));
 expect(document.activeElement).not.toBe(document.body);expect(document.activeElement.closest('.tv-feature')).not.toBeNull();
 await act(async()=>finish());await screen.findByRole('button',{name:'Previous page'});expect(document.activeElement).not.toBe(document.body);
});
for(const path of ['/series/1','/series/1/seasons','/series/1/seasons/1/episodes/1'])it(`detail retry keeps stable focus: ${path}`,async()=>{
 let fail=true,finish;fetch.mockImplementation(url=>fail?Promise.resolve(response({status:503,body:{}})):new Promise(resolve=>{finish=()=>resolve(response(catalogueFixture(url)));}));
 mount(path);const retry=await screen.findByRole('button',{name:'Retry'});retry.focus();fail=false;fireEvent.click(retry);await waitFor(()=>expect(finish).toBeTypeOf('function'));
 expect(document.activeElement).not.toBe(document.body);expect(document.activeElement.closest('.tv-feature')).not.toBeNull();await act(async()=>finish());
 expect(document.activeElement).not.toBe(document.body);
});
