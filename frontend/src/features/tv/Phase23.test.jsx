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
const heading=n=>screen.findByRole('heading',{name:`Catalogue ${String(n).padStart(4,'0')}`,exact:true});
it('pagination retains a meaningful focus destination while a new page is pending',async()=>{
 let finish;const base=fetch.getMockImplementation();fetch.mockImplementation((url,opts)=>url.includes('cursor=')?new Promise(resolve=>{finish=()=>resolve(response(catalogueFixture(url)));}):base(url,opts));
 mount('/series');await heading(1);const button=screen.getByRole('button',{name:'Next page'});button.focus();fireEvent.click(button);await waitFor(()=>expect(finish).toBeTypeOf('function'));
 expect(document.activeElement).not.toBe(document.body);expect(document.activeElement).toHaveTextContent('Series results');await act(async()=>finish());await heading(25);expect(document.activeElement).toHaveTextContent('Series results');
});
it('retry focus survives removal of the failed-request controls',async()=>{
 let fail=true,finish;fetch.mockImplementation(url=>fail?Promise.resolve(response({status:503,body:{}})):new Promise(resolve=>{finish=()=>resolve(response(catalogueFixture(url)));}));
 mount('/series');await screen.findByRole('alert');const retry=screen.getByRole('button',{name:'Retry'});retry.focus();fail=false;fireEvent.click(retry);await waitFor(()=>expect(finish).toBeTypeOf('function'));expect(document.activeElement).not.toBe(document.body);await act(async()=>finish());await heading(1);
});
it('loaded catalogue exposes one atomic live summary with page and active filters',async()=>{
 mount('/series/discover?language=ml');await heading(1);const status=await screen.findByRole('status');await waitFor(()=>expect(status).toHaveTextContent('24 series on this page'));expect(status).toHaveAttribute('aria-atomic','true');expect(status).toHaveTextContent('Page 1');expect(status).toHaveTextContent('language ml');expect(status).not.toHaveTextContent('2500');
});
it('empty results and calendar results have explicit accessible completion summaries',async()=>{
 const view=mount('/series?q=NOTHING');await screen.findByRole('heading',{name:'No series found'});await waitFor(()=>expect(screen.getByRole('status')).toHaveTextContent('0 series on this page'));view.unmount();
 mount('/series/calendar?from=2026-12-28&to=2027-01-03');await screen.findAllByRole('link',{name:'Catalogue 0001'});await waitFor(()=>expect(screen.getByRole('status')).toHaveTextContent('24 release events on this page'));
});
it('series link navigation focuses its destination heading',async()=>{
 mount('/series');await heading(1);const link=screen.getByRole('link',{name:/Catalogue 0001/});link.focus();fireEvent.click(link);const target=await screen.findByRole('heading',{name:'Catalogue 0001',level:1});await waitFor(()=>expect(target).toHaveFocus());expect(target).toHaveAttribute('tabindex','-1');
});
it('changing filters retains user focus rather than moving it to results',async()=>{
 mount('/series/discover');await heading(1);const input=screen.getByLabelText('Search series');input.focus();fireEvent.change(input,{target:{value:'0007'}});fireEvent.submit(screen.getByRole('form',{name:'Series discovery filters'}));await heading(7);expect(input).toHaveFocus();
});
it('an old completion cannot announce stale results or steal focused filter input',async()=>{
 let finish;const base=fetch.getMockImplementation();fetch.mockImplementation((url,opts)=>url.includes('q=0001')?new Promise(resolve=>{finish=()=>resolve(response(catalogueFixture(url)));}):base(url,opts));
 mount('/series');await heading(1);const input=screen.getByLabelText('Search series');input.focus();fireEvent.change(input,{target:{value:'0001'}});fireEvent.submit(screen.getByRole('form',{name:'Series discovery filters'}));await waitFor(()=>expect(finish).toBeTypeOf('function'));
 fireEvent.change(input,{target:{value:'0007'}});fireEvent.submit(screen.getByRole('form',{name:'Series discovery filters'}));await heading(7);await act(async()=>finish());expect(input).toHaveFocus();await waitFor(()=>expect(screen.getByRole('status')).toHaveTextContent('q 0007'));expect(screen.getByRole('status')).not.toHaveTextContent('q 0001');
});
