// @vitest-environment jsdom
import React from 'react';
import {cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react';
import {Link,MemoryRouter,Route,Routes} from 'react-router-dom';
import {afterEach,beforeEach,expect,it,vi} from 'vitest';
import TvApp from './TvApp';
import {catalogueFixture} from './test/catalogueFixtures';
beforeEach(()=>{vi.stubEnv('VITE_ENABLE_TV','true');vi.stubEnv('VITE_ENABLE_TV_ACCOUNT','false');vi.stubGlobal('fetch',vi.fn(async url=>{const r=catalogueFixture(url);return {ok:r.status<400,status:r.status,json:async()=>r.body};}));});
afterEach(()=>{cleanup();vi.unstubAllGlobals();vi.unstubAllEnvs();});
it('client-side entry from global TV navigation focuses the destination heading',async()=>{
 render(<MemoryRouter initialEntries={['/discover']}><nav><Link to="/series/discover">TV discovery</Link></nav><Routes><Route path="/discover" element={<h1>Movies</h1>}/><Route path="/series/*" element={<TvApp/>}/></Routes></MemoryRouter>);
 const link=screen.getByRole('link',{name:'TV discovery'});link.focus();fireEvent.click(link);
 const heading=await screen.findByRole('heading',{name:'Discover TV series',exact:true});await waitFor(()=>expect(heading).toHaveFocus());
});
it('direct TV entry does not move focus from the initial browser position',async()=>{
 render(<MemoryRouter initialEntries={['/series/discover']}><Routes><Route path="/series/*" element={<TvApp/>}/></Routes></MemoryRouter>);
 await screen.findByRole('heading',{name:'Discover TV series',exact:true});expect(document.activeElement).toBe(document.body);
});
