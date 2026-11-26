// @vitest-environment jsdom
import React from 'react';
import {act,cleanup,fireEvent,render,screen,waitFor,within} from '@testing-library/react';
import {MemoryRouter,Routes,Route,useNavigate,useLocation,NavLink} from 'react-router-dom';
import {beforeEach,afterEach,it,expect,vi} from 'vitest';
import TvApp from './TvApp';
import {tvSections} from './sections';
import {routeFixture,episodeTitle} from './test/routeFixtures';
const response=({status,body})=>({ok:status<400,status,json:async()=>body});
beforeEach(()=>{vi.stubEnv('VITE_ENABLE_TV','true');vi.stubEnv('VITE_ENABLE_TV_ACCOUNT','false');vi.stubGlobal('fetch',vi.fn(async url=>response(routeFixture(url))));});
afterEach(()=>{cleanup();vi.unstubAllGlobals();vi.unstubAllEnvs();});
function Driver(){const nav=useNavigate(),loc=useLocation();return <><label>Route target<input id="qa-route"/></label><button onClick={()=>nav(document.getElementById('qa-route').value)}>Go</button><button onClick={()=>nav(document.getElementById('qa-route').value,{replace:true})}>Replace</button><button onClick={()=>nav(-1)}>Back</button><button onClick={()=>nav(1)}>Forward</button><output aria-label="Current route">{loc.pathname+loc.search}</output></>;}
function mount(path){return render(<MemoryRouter initialEntries={[path]}><Driver/><nav aria-label="Series sections">{tvSections.map(section=><NavLink key={section.path} to={section.path} end={section.end}>{section.label}</NavLink>)}</nav><Routes><Route path="/series/*" element={<TvApp/>}/></Routes></MemoryRouter>);}
const go=(path,replace=false)=>{fireEvent.change(screen.getByLabelText('Route target'),{target:{value:path}});fireEvent.click(screen.getByRole('button',{name:replace?'Replace':'Go',exact:true}));};
const title=(id,s,n)=>screen.findByRole('heading',{name:episodeTitle(id,s,n),exact:true});
const spoiler=()=>screen.getByRole('checkbox',{name:'Show description (spoilers)'});
const next=()=>fireEvent.click(screen.getByRole('button',{name:'Next page',exact:true}));
const prev=()=>fireEvent.click(screen.getByRole('button',{name:'Previous page',exact:true}));

it.each([[1,1,2],[1,2,1],[2,1,1]])('episode spoilers reset when navigating to %s/%s/%s',async(id,s,n)=>{
 mount('/series/1/seasons/1/episodes/1');await title(1,1,1);fireEvent.click(spoiler());await screen.findByText('SECRET 1/1/1');
 go(`/series/${id}/seasons/${s}/episodes/${n}`);await title(id,s,n);
 expect(spoiler()).not.toBeChecked();expect(screen.queryByText(`SECRET ${id}/${s}/${n}`)).not.toBeInTheDocument();
 expect(fetch.mock.calls.filter(([u])=>new URL(u,'http://localhost').pathname===`/api/v1/series/${id}/seasons/${s}/episodes/${n}`).every(([u])=>new URL(u,'http://localhost').searchParams.get('spoilers')!=='true')).toBe(true);
});
it('season switching never requests the destination with the previous spoiler setting',async()=>{
 mount('/series/1/seasons/1');await title(1,1,1);fireEvent.click(screen.getByLabelText('Show episode descriptions (spoilers)'));await screen.findByText('SECRET 1/1/1');
 fireEvent.change(screen.getByLabelText('Choose a season'),{target:{value:'2'}});await title(1,2,1);
 expect(screen.getByLabelText('Show episode descriptions (spoilers)')).not.toBeChecked();
 expect(fetch.mock.calls.filter(([u])=>u.includes('/seasons/2/episodes?')).every(([u])=>!u.includes('spoilers=true'))).toBe(true);
});
it('browser Back/Forward restores each episode entry explicit spoiler choice',async()=>{
 mount('/series/1/seasons/1/episodes/1');await title(1,1,1);fireEvent.click(spoiler());await screen.findByText('SECRET 1/1/1');
 go('/series/1/seasons/1/episodes/2');await title(1,1,2);expect(spoiler()).not.toBeChecked();
 fireEvent.click(screen.getByRole('button',{name:'Back',exact:true}));await title(1,1,1);expect(spoiler()).toBeChecked();
 fireEvent.click(screen.getByRole('button',{name:'Forward',exact:true}));await title(1,1,2);expect(spoiler()).not.toBeChecked();
});
it('route replacement starts the new episode hidden',async()=>{
 mount('/series/1/seasons/1/episodes/1');await title(1,1,1);fireEvent.click(spoiler());await screen.findByText('SECRET 1/1/1');
 go('/series/2/seasons/2/episodes/2',true);await title(2,2,2);expect(spoiler()).not.toBeChecked();
});
it('a fresh deep link is hidden, while refresh preserves explicit URL opt-in',async()=>{
 const view=mount('/series/1/seasons/1/episodes/1');await title(1,1,1);expect(spoiler()).not.toBeChecked();
 fireEvent.click(spoiler());await screen.findByText('SECRET 1/1/1');const url=screen.getByLabelText('Current route').textContent;
 expect(url).toContain('spoilers=true');view.unmount();mount(url);await screen.findByText('SECRET 1/1/1');expect(spoiler()).toBeChecked();
});
it('episode errors clear on replacement and loading never shows a previous title',async()=>{
 let finish;const base=fetch.getMockImplementation();fetch.mockImplementation((url,opts)=>url.includes('/episodes/2?')?Promise.resolve(response({status:503,body:{}})):url.includes('/episodes/3?')?new Promise(resolve=>{finish=()=>resolve(response(routeFixture(url)));}):base(url,opts));
 mount('/series/1/seasons/1/episodes/1');await title(1,1,1);go('/series/1/seasons/1/episodes/2');await screen.findByRole('alert');
 go('/series/1/seasons/1/episodes/3',true);await waitFor(()=>expect(finish).toBeTypeOf('function'));expect(document.querySelector('.tv-loading[role="status"]')).toHaveTextContent('Loading episode');expect(screen.queryByRole('alert')).not.toBeInTheDocument();expect(screen.queryByRole('heading',{name:episodeTitle(1,1,1)})).not.toBeInTheDocument();await act(async()=>finish());await title(1,1,3);
});
it('episode pagination Back then Previous reaches page one rather than the current page',async()=>{
 mount('/series/1/seasons/1');await title(1,1,1);next();await title(1,1,25);next();await title(1,1,49);
 fireEvent.click(screen.getByRole('button',{name:'Back',exact:true}));await title(1,1,25);prev();await title(1,1,1);
 expect(screen.getByRole('button',{name:'Previous page'})).toBeDisabled();
});
it('season-list pagination history does not leak between series',async()=>{
 mount('/series/1/seasons');await screen.findByRole('heading',{name:'Specials: Series 1 season 0'});next();await screen.findByRole('heading',{name:'Season 24: Series 1 season 24'});
 go('/series/2/seasons');await screen.findByRole('heading',{name:'Specials: Series 2 season 0'});expect(screen.getByRole('button',{name:'Previous page'})).toBeDisabled();
});
it('season page three survives browser history; selecting a season starts page one',async()=>{
 mount('/series/1/seasons/1');await title(1,1,1);next();await title(1,1,25);next();await title(1,1,49);
 fireEvent.change(screen.getByLabelText('Choose a season'),{target:{value:'2'}});await title(1,2,1);expect(screen.getByRole('button',{name:'Previous page'})).toBeDisabled();
 fireEvent.click(screen.getByRole('button',{name:'Back',exact:true}));await title(1,1,49);prev();await title(1,1,25);
});
it('spoiler-enabled cursors remain valid through pagination and browser history',async()=>{
 mount('/series/1/seasons/1');await title(1,1,1);next();await title(1,1,25);
 fireEvent.click(screen.getByLabelText('Show episode descriptions (spoilers)'));await screen.findByText('SECRET 1/1/1');next();await screen.findByText('SECRET 1/1/25');
 fireEvent.click(screen.getByRole('button',{name:'Back',exact:true}));await screen.findByText('SECRET 1/1/1');
 fireEvent.click(screen.getByRole('button',{name:'Back',exact:true}));await title(1,1,25);
 expect(screen.getByLabelText('Show episode descriptions (spoilers)')).not.toBeChecked();
});
it.each([['',1],['?cursor=e-1-5-0-240',241]])('large season direct page is bounded: %s',async(query,n)=>{
 mount('/series/1/seasons/5'+query);await title(1,5,n);expect(document.querySelectorAll('.tv-episodes>li')).toHaveLength(24);expect(screen.getByRole('button',{name:'Previous page'})).toBeDisabled();
});
it.each([['bad'],['e-2-1-0-24'],['e-1-1-0--1'],['e-1-1-0-999999']])('invalid direct cursor %s remains an explicit retryable error',async cursor=>{
 mount('/series/1/seasons/1?cursor='+cursor);await screen.findByRole('alert');expect(screen.getByRole('button',{name:'Retry'})).toBeInTheDocument();expect(document.querySelectorAll('.tv-episodes>li')).toHaveLength(0);
});
it.each([[3,0],[4,1]])('empty/one-episode season %s has no next page',async(s,n)=>{
 mount(`/series/1/seasons/${s}`);await screen.findByRole('heading',{name:`Season ${s}: Series 1 season ${s}`,level:1});
 await waitFor(()=>expect(document.querySelectorAll('.tv-episodes>li')).toHaveLength(n));expect(screen.getByRole('button',{name:'Next page'})).toBeDisabled();
});
it('late season responses cannot overwrite a newer series and season',async()=>{
 let finish;const base=fetch.getMockImplementation();fetch.mockImplementation((url,opts)=>url.includes('/series/1/seasons/1/episodes?')?new Promise(resolve=>{finish=()=>resolve(response(routeFixture(url)));}):base(url,opts));
 mount('/series/1/seasons/1');await waitFor(()=>expect(finish).toBeTypeOf('function'));go('/series/2/seasons/2');await title(2,2,1);
 await act(async()=>finish());expect(screen.queryByRole('heading',{name:episodeTitle(1,1,1)})).not.toBeInTheDocument();expect(screen.getByRole('heading',{name:episodeTitle(2,2,1)})).toBeInTheDocument();
});
it('rapid episode navigation ignores the old spoiler-bearing response',async()=>{
 let finish;const base=fetch.getMockImplementation();fetch.mockImplementation((url,opts)=>url.includes('/episodes/1?')&&url.includes('spoilers=true')?new Promise(resolve=>{finish=()=>resolve(response(routeFixture(url)));}):base(url,opts));
 mount('/series/1/seasons/1/episodes/1');await title(1,1,1);fireEvent.click(spoiler());await waitFor(()=>expect(finish).toBeTypeOf('function'));
 go('/series/1/seasons/1/episodes/2');go('/series/2/seasons/2/episodes/3');await title(2,2,3);await act(async()=>finish());
 expect(screen.queryByText('SECRET 1/1/1')).not.toBeInTheDocument();expect(spoiler()).not.toBeChecked();
});
it('series sections and detail links retain the correct identities',async()=>{
 mount('/series');await screen.findByRole('heading',{name:'All Series'});const nav=screen.getByRole('navigation',{name:'Series sections'});
 fireEvent.click(within(nav).getByRole('link',{name:'Discover'}));await screen.findByRole('heading',{name:'Discover TV series'});
 fireEvent.click(within(screen.getByRole('navigation',{name:'Series sections'})).getByRole('link',{name:'Calendar'}));await screen.findByText('Time unconfirmed (date-only event)');
 fireEvent.click(await screen.findByRole('link',{name:'Series 1',exact:true}));await screen.findByRole('heading',{name:'Series 1',level:1});
 fireEvent.change(screen.getByLabelText('Choose a season'),{target:{value:'2'}});await title(1,2,1);fireEvent.click(screen.getByRole('link',{name:episodeTitle(1,2,1)}));await title(1,2,1);
 expect(screen.getByLabelText('Current route')).toHaveTextContent('/series/1/seasons/2/episodes/1');
});
