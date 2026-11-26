// @vitest-environment jsdom
import React from 'react';
import {act,cleanup,fireEvent,render,screen,waitFor,within} from '@testing-library/react';
import {MemoryRouter,Route,Routes,useNavigate,useLocation,NavLink} from 'react-router-dom';
import {beforeEach,afterEach,it,vi,expect} from 'vitest';
import TvApp from './TvApp';
import {tvSections} from './sections';
import {catalogueFixture} from './test/catalogueFixtures';
const response=({status,body})=>({ok:status<400,status,json:async()=>body});
beforeEach(()=>{vi.stubEnv('VITE_ENABLE_TV','true');vi.stubEnv('VITE_ENABLE_TV_ACCOUNT','false');vi.stubGlobal('fetch',vi.fn(async url=>response(catalogueFixture(url))));});
afterEach(()=>{cleanup();vi.unstubAllGlobals();vi.unstubAllEnvs();});
function Driver(){const nav=useNavigate(),loc=useLocation();return <><button onClick={()=>nav(-1)}>QA Back</button><button onClick={()=>nav(1)}>QA Forward</button><output aria-label="QA URL">{loc.pathname+loc.search}</output></>;}
const mount=path=>render(<MemoryRouter initialEntries={[path]}><Driver/><nav aria-label="Series sections">{tvSections.map(section=><NavLink key={section.path} to={section.path} end={section.end}>{section.label}</NavLink>)}</nav><Routes><Route path="/series/*" element={<TvApp/>}/></Routes></MemoryRouter>);
const heading=n=>screen.findByRole('heading',{name:`Catalogue ${String(n).padStart(4,'0')}`,exact:true});
const next=()=>fireEvent.click(screen.getByRole('button',{name:'Next page',exact:true}));
const previous=()=>fireEvent.click(screen.getByRole('button',{name:'Previous page',exact:true}));
const back=()=>fireEvent.click(screen.getByRole('button',{name:'QA Back'}));
const forward=()=>fireEvent.click(screen.getByRole('button',{name:'QA Forward'}));
const submit=()=>fireEvent.click(screen.getByRole('button',{name:'Find series'}));
const calendar='/series/calendar?from=2026-12-28&to=2027-01-03';
const firstEvent=()=>screen.findAllByRole('link',{name:'Catalogue 0001',exact:true});
const eventPage=n=>screen.findAllByRole('link',{name:`Catalogue ${String(n).padStart(4,'0')}`,exact:true});

it.each(['/series','/series/discover'])('%s Back then Previous does not strand the current page',async path=>{
 mount(path);await heading(1);next();await heading(25);next();await heading(49);back();await heading(25);previous();await heading(1);expect(screen.getByRole('button',{name:'Previous page'})).toBeDisabled();
});
it.each(['/series','/series/discover'])('%s preserves Previous after returning from series details',async path=>{
 mount(path);await heading(1);next();await heading(25);fireEvent.click(screen.getByRole('link',{name:/Catalogue 0025/}));await screen.findByRole('heading',{name:'Catalogue 0025',level:1});back();await heading(25);expect(screen.getByRole('button',{name:'Previous page'})).not.toBeDisabled();previous();await heading(1);
});
it('calendar Back then Previous follows the restored cursor entry',async()=>{
 mount(calendar);await firstEvent();next();await eventPage(13);next();await eventPage(25);back();await eventPage(13);previous();await firstEvent();
});
it('calendar retains its page trail when returning from series details',async()=>{
 mount(calendar);await firstEvent();next();await eventPage(13);fireEvent.click((await screen.findAllByRole('link',{name:'Catalogue 0013',exact:true}))[0]);await screen.findByRole('heading',{name:'Catalogue 0013',level:1});back();await eventPage(13);expect(screen.getByRole('button',{name:'Previous page'})).not.toBeDisabled();
});
it('catalogue last page is bounded and direct refresh has no invented previous page',async()=>{
 let cursor;for(let i=0;i<104;i++){const body=catalogueFixture('/api/v1/series?limit=24'+(cursor?'&cursor='+encodeURIComponent(cursor):'')).body;cursor=body.next_cursor;}
 const url='/series?cursor='+encodeURIComponent(cursor);const view=mount(url);await heading(2497);expect(document.querySelectorAll('.tv-card')).toHaveLength(4);expect(screen.getByRole('button',{name:'Next page'})).toBeDisabled();expect(screen.getByRole('button',{name:'Previous page'})).toBeDisabled();view.unmount();mount(url);await heading(2497);
});
it.each(['bad','-1','999999999'])('invalid catalogue cursor %s gives an explicit recoverable filter UI',async cursor=>{
 mount('/series?cursor='+cursor);await screen.findByRole('alert');fireEvent.change(screen.getByLabelText('Search series'),{target:{value:'0001'}});submit();await heading(1);expect(screen.queryByRole('alert')).not.toBeInTheDocument();expect(screen.getByLabelText('QA URL')).not.toHaveTextContent('cursor=');
});
it('combined discovery filters are sent and changing them resets page state',async()=>{
 mount('/series/discover');await heading(1);next();await heading(25);
 for(const [label,value] of [['Language','ml'],['Genre','drama'],['Availability country','IN'],['Streaming service','netflix'],['First-air year','2026'],['Sort','name'],['Series type','anime']])fireEvent.change(screen.getByLabelText(label),{target:{value}});
 submit();await heading(1);expect(screen.getByRole('button',{name:'Previous page'})).toBeDisabled();
 const req=new URL(fetch.mock.calls.filter(([u])=>new URL(u,'http://localhost').pathname==='/api/v1/series').at(-1)[0],'http://localhost');
 expect(Object.fromEntries(req.searchParams)).toMatchObject({language:'ml',genre:'drama',country:'IN',provider:'netflix',year:'2026',sort:'name',classification:'anime'});expect(req.searchParams.has('cursor')).toBe(false);
 for(const card of document.querySelectorAll('.tv-card')){const id=Number(new URL(card.getAttribute('href'),'http://localhost').pathname.split('/').at(-1));expect(id%2).toBe(1);expect(id%3).toBe(1);expect(id%5).toBe(1);}
});
it('empty catalogue and filter clear remain usable',async()=>{
 mount('/series?q=NOTHING');await screen.findByRole('heading',{name:'No series found'});fireEvent.click(screen.getByRole('button',{name:'Clear filters'}));await heading(1);
});
it('browser history restores filters and controlled form values',async()=>{
 mount('/series/discover?language=ml&provider=netflix');await heading(1);next();await waitFor(()=>expect(screen.getByLabelText('QA URL')).toHaveTextContent('cursor='));
 fireEvent.change(screen.getByLabelText('Language'),{target:{value:'en'}});fireEvent.change(screen.getByLabelText('Streaming service'),{target:{value:'prime-video'}});submit();await heading(2);back();await waitFor(()=>expect(screen.getByLabelText('Language')).toHaveValue('ml'));expect(screen.getByLabelText('Streaming service')).toHaveValue('netflix');forward();await heading(2);expect(screen.getByLabelText('Language')).toHaveValue('en');
});
it('calendar territory and event changes reset pagination and preserve date precision',async()=>{
 mount(calendar);await firstEvent();expect(screen.getAllByText(/Original\/global territory/).length).toBe(24);expect(screen.getAllByText('Time unconfirmed (date-only event)')).toHaveLength(24);next();await eventPage(13);
 fireEvent.change(screen.getByLabelText('Availability country'),{target:{value:'SG'}});fireEvent.change(screen.getByLabelText('Event type'),{target:{value:'STREAMING_RELEASE'}});await firstEvent();
 expect(screen.getAllByText(/streaming release · confirmed · SG/)).toHaveLength(24);expect(screen.getByRole('button',{name:'Previous page'})).toBeDisabled();expect(document.querySelector('time')).toHaveAttribute('datetime','2026-12-28');
 expect(screen.getByLabelText('Streaming service')).toBeInTheDocument();expect(screen.getByLabelText('Language')).toBeInTheDocument();
});
it('week navigation crosses year and month boundaries, and empty country is explicit',async()=>{
 mount(calendar);await firstEvent();fireEvent.click(screen.getByRole('button',{name:'Next week'}));await waitFor(()=>expect(screen.getByLabelText('From date')).toHaveValue('2027-01-04'));expect(screen.getByLabelText('To date')).toHaveValue('2027-01-10');
 fireEvent.click(screen.getByRole('button',{name:'Previous week'}));await waitFor(()=>expect(screen.getByLabelText('From date')).toHaveValue('2026-12-28'));
 fireEvent.change(screen.getByLabelText('From date'),{target:{value:'2027-01-29'}});fireEvent.change(screen.getByLabelText('To date'),{target:{value:'2027-02-04'}});await firstEvent();fireEvent.change(screen.getByLabelText('Availability country'),{target:{value:'JP'}});await screen.findByText('No confirmed release events on this page for the selected dates.');
});
it.each(['catalogue','calendar'])('%s reordered response never replaces newer territory/filter data',async type=>{
 let finish;const base=fetch.getMockImplementation();fetch.mockImplementation((url,opts)=>{
  const u=new URL(url,'http://localhost');const blocked=type==='catalogue'?u.pathname==='/api/v1/series'&&u.searchParams.get('language')==='ml':u.pathname.endsWith('/calendar')&&u.searchParams.get('country')==='IN';
  return blocked?new Promise(resolve=>{finish=()=>resolve(response(catalogueFixture(url)));}):base(url,opts);
 });
 mount(type==='catalogue'?'/series/discover?language=ml':calendar);await waitFor(()=>expect(finish).toBeTypeOf('function'));
 if(type==='catalogue'){fireEvent.change(screen.getByLabelText('Language'),{target:{value:'en'}});submit();await heading(2);}else{fireEvent.change(screen.getByLabelText('Availability country'),{target:{value:'SG'}});await firstEvent();}
 await act(async()=>finish());if(type==='catalogue')expect(screen.queryByRole('heading',{name:'Catalogue 0001'})).not.toBeInTheDocument();else expect(screen.getByLabelText('Availability country')).toHaveValue('SG');
});
it('a failed calendar request can retry and late response after leaving cannot replace detail',async()=>{
 let fail=true,finish;const base=fetch.getMockImplementation();fetch.mockImplementation((url,opts)=>url.includes('/calendar?')?(fail?Promise.resolve(response({status:503,body:{}})):new Promise(resolve=>{finish=()=>resolve(response(catalogueFixture(url)));})):base(url,opts));
 mount(calendar);await screen.findByRole('alert');fail=false;fireEvent.click(screen.getByRole('button',{name:'Retry'}));await waitFor(()=>expect(finish).toBeTypeOf('function'));
 fireEvent.click(within(screen.getByRole('navigation',{name:'Series sections'})).getByRole('link',{name:'All Series'}));await heading(1);fireEvent.click(screen.getByRole('link',{name:/Catalogue 0001/}));await screen.findByRole('heading',{name:'Catalogue 0001',level:1});await act(async()=>finish());expect(screen.queryByText('Upcoming episodes & releases')).not.toBeInTheDocument();
});
it('a delayed platform response cannot overwrite a newer country/platform combination',async()=>{
 let finish;const base=fetch.getMockImplementation();fetch.mockImplementation((url,opts)=>{
  const u=new URL(url,'http://localhost');return u.pathname==='/api/v1/series'&&u.searchParams.get('provider')==='netflix'?new Promise(resolve=>{finish=()=>resolve(response(catalogueFixture(url)));}):base(url,opts);
 });
 mount('/series/discover?provider=netflix');await waitFor(()=>expect(finish).toBeTypeOf('function'));
 fireEvent.change(screen.getByLabelText('Availability country'),{target:{value:'US'}});fireEvent.change(screen.getByLabelText('Streaming service'),{target:{value:'prime-video'}});submit();await heading(8);await act(async()=>finish());expect(screen.queryByRole('heading',{name:'Catalogue 0001'})).not.toBeInTheDocument();
});
it('reordered month responses cannot replace the selected date range',async()=>{
 let finish;const base=fetch.getMockImplementation();fetch.mockImplementation((url,opts)=>url.includes('/calendar?')&&url.includes('from=2026-12-28')?new Promise(resolve=>{finish=()=>resolve(response(catalogueFixture(url)));}):base(url,opts));
 mount(calendar);await waitFor(()=>expect(finish).toBeTypeOf('function'));fireEvent.change(screen.getByLabelText('From date'),{target:{value:'2027-01-29'}});fireEvent.change(screen.getByLabelText('To date'),{target:{value:'2027-02-04'}});await firstEvent();await act(async()=>finish());expect(document.querySelector('time')).toHaveAttribute('datetime','2027-01-29');
});
it('calendar last-page direct URL and refresh stay bounded without inventing a prior trail',async()=>{
 const query='from=2026-12-28&to=2027-01-03&country=IN&timezone=Asia%2FKolkata&event_type=EPISODE_AIR';
 let cursor=catalogueFixture('/api/v1/series/calendar?'+query).body.next_cursor;cursor=catalogueFixture('/api/v1/series/calendar?'+query+'&cursor='+encodeURIComponent(cursor)).body.next_cursor;
 const url='/series/calendar?'+query+'&cursor='+encodeURIComponent(cursor),view=mount(url);await eventPage(25);expect(document.querySelectorAll('.tv-agenda>li')).toHaveLength(17);expect(screen.getByRole('button',{name:'Next page'})).toBeDisabled();expect(screen.getByRole('button',{name:'Previous page'})).toBeDisabled();view.unmount();mount(url);await eventPage(25);
});
it('rapid page/filter changes ignore a late older page',async()=>{
 let finish;const base=fetch.getMockImplementation();fetch.mockImplementation((url,opts)=>url.includes('/api/v1/series?')&&new URL(url,'http://localhost').searchParams.has('cursor')?new Promise(resolve=>{finish=()=>resolve(response(catalogueFixture(url)));}):base(url,opts));
 mount('/series');await heading(1);next();await waitFor(()=>expect(finish).toBeTypeOf('function'));back();await heading(1);fireEvent.change(screen.getByLabelText('Search series'),{target:{value:'0007'}});submit();await heading(7);await act(async()=>finish());expect(document.querySelectorAll('.tv-card')).toHaveLength(1);expect(screen.queryByRole('heading',{name:'Catalogue 0025'})).not.toBeInTheDocument();
});
it('batched calendar changes retain both territory and event type',async()=>{
 mount(calendar);await firstEvent();
 act(()=>{fireEvent.change(screen.getByLabelText('Availability country'),{target:{value:'SG'}});fireEvent.change(screen.getByLabelText('Event type'),{target:{value:'STREAMING_RELEASE'}});});
 await waitFor(()=>expect(screen.getByLabelText('QA URL')).toHaveTextContent('country=SG'));
 await screen.findAllByText('streaming release · confirmed · SG');
});
it('rapid week changes accumulate instead of losing the second navigation',async()=>{
 mount(calendar);await firstEvent();act(()=>{fireEvent.click(screen.getByRole('button',{name:'Next week'}));fireEvent.click(screen.getByRole('button',{name:'Next week'}));});
 await waitFor(()=>expect(screen.getByLabelText('From date')).toHaveValue('2027-01-11'));expect(screen.getByLabelText('To date')).toHaveValue('2027-01-17');
});
