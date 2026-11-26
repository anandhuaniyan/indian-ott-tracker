import React from 'react';
import {afterEach,beforeEach,expect,it,vi} from 'vitest';
import {act,cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react';
import {MemoryRouter,Route,Routes} from 'react-router-dom';
import TvApp from './TvApp';
import {tvRequest,TvError} from './api';
import {PartialResponseNotice} from './components';
import {summary,fixtureFor} from './test/fixtures';
const calendarPath='/api/v1/series/calendar?from=2026-10-24&to=2026-10-30&country=IN';
const event={id:1,series_id:1,kind:'STREAMING_RELEASE',state:'CONFIRMED',date:'2026-10-24',precision:'DAY',country:'IN',provider_id:null,scheduled_at:null};
const response=data=>({ok:true,status:200,json:async()=>data});
beforeEach(()=>{vi.stubEnv('VITE_ENABLE_TV','true');vi.stubEnv('VITE_ENABLE_TV_ACCOUNT','false');});
afterEach(()=>{cleanup();vi.unstubAllGlobals();vi.unstubAllEnvs();});
async function request(path,items){vi.stubGlobal('fetch',vi.fn(async()=>response({items,next_cursor:'original-cursor'})));return tvRequest(path);}
function mount(path){return render(<MemoryRouter initialEntries={[path]}><Routes><Route path="/series/*" element={<TvApp/>}/></Routes></MemoryRouter>);}
const badDiscovery=[null,[],{}, {...summary,id:null},{...summary,id:0},{...summary,id:-1},{...summary,id:'1'},
 {...summary,id:Number.MAX_SAFE_INTEGER+1},{...summary,name:null},{...summary,name:undefined},{...summary,name:{}},{...summary,name:' '}];
it.each(badDiscovery.map((row,i)=>[i,row]))('discovery omits unsafe row %s without losing unrelated valid rows',async(_,bad)=>{
 const data=await request('/api/v1/series?country=IN',[bad,{...summary,id:9}]);
 expect(data.items).toHaveLength(1);expect(data.items[0].id).toBe(9);expect(data.next_cursor).toBe('original-cursor');
 expect(data.response_issues.omitted).toBe(1);
});
it.each(['2026-02-30','not-a-date',42,{},'2026-13-01'])('discovery makes invalid date %s unconfirmed without dropping the title',async value=>{
 const data=await request('/api/v1/series',[{...summary,air_date:{value,precision:'DAY'}}]);
 expect(data.items[0].air_date.value).toBeNull();expect(data.response_issues.adjusted).toBe(1);
});
it.each([{},[],7,'invalid-language'])('malformed original language %s cannot reach card rendering',async language=>{
 const data=await request('/api/v1/anime',[{...summary,original_language:language}]);
 expect(data.items[0].original_language).toBeNull();
});
it('missing optional provider data does not invent an offer or discard a discovery result',async()=>{
 const data=await request('/api/v1/series',[summary]);expect(data.items[0].id).toBe(1);
 expect(data.items[0].provider).toBeUndefined();expect(data.response_issues.omitted).toBe(0);
});
it('malformed optional territory is not rendered and explicit foreign availability is excluded',async()=>{
 const data=await request('/api/v1/series?country=IN',[{...summary,country:{}},{...summary,id:2,availability_country:'SG'}]);
 expect(data.items).toHaveLength(1);expect(data.items[0].country).toBeUndefined();expect(data.response_issues.omitted).toBe(1);
});
const badEvents=[null,{}, {...event,id:0},{...event,series_id:null},{...event,series_id:'1'},
 {...event,date:'2026-02-30'},{...event,date:{}},{...event,kind:null},{...event,kind:'INVENTED'},
 {...event,state:{}},{...event,state:'CANCELLED'},{...event,country:{}},{...event,country:'USA'},
 {...event,country:'SG'},{...event,precision:'MONTH'}];
it.each(badEvents.map((row,i)=>[i,row]))('calendar omits unsafe row %s while retaining a valid dated event',async(_,bad)=>{
 const data=await request(calendarPath,[bad,{...event,id:9}]);expect(data.items).toHaveLength(1);
 expect(data.items[0].id).toBe(9);expect(data.next_cursor).toBe('original-cursor');expect(data.response_issues.omitted).toBe(1);
});
it.each(['bad timestamp',42,{},'2026-02-30T10:00:00Z','2026-10-24T10:00:00'])('calendar retains date but clears malformed time %s',async timestamp=>{
 const data=await request(calendarPath,[{...event,scheduled_at:timestamp}]);
 expect(data.items[0].scheduled_at).toBeNull();expect(data.items[0].date).toBe(event.date);
});
it('calendar retains exact valid time and absent provider without fabricating either',async()=>{
 const data=await request(calendarPath,[{...event,scheduled_at:'2026-10-24T10:15:00+05:30'}]);
 expect(data.items[0].scheduled_at).toBe('2026-10-24T10:15:00+05:30');expect(data.items[0].provider_id).toBeNull();
});
it.each(['/api/v1/series','/api/v1/series/calendar'])('%s accepts a genuine empty page',async path=>{
 const data=await request(path,[]);expect(data.items).toEqual([]);expect(data.response_issues.omitted).toBe(0);
});
it.each([null,[],{}, {items:null},{items:{}},{items:[],next_cursor:{}}])('invalid envelope produces a generic recoverable error: %j',async data=>{
 vi.stubGlobal('fetch',vi.fn(async()=>response(data)));
 await expect(tvRequest(calendarPath)).rejects.toBeInstanceOf(TvError);
});
it.each([['providers',{id:1,name:'Synthetic provider',slug:'fixture'}],['languages',{code:'ml',name:'Malayalam'}]])('malformed %s choices cannot crash the calendar',async(kind,valid)=>{
 const data=await request(`/api/v1/series/calendar/${kind}`,[null,valid]);expect(data.items).toEqual([valid]);
});
it('mixed discovery results expose partial-data feedback, not a complete-page error',async()=>{
 vi.stubGlobal('fetch',vi.fn(async()=>response({items:[null,{...summary,original_language:{},air_date:{value:'2026-02-30'}}],next_cursor:'keep'})));
 mount('/series/discover');await screen.findByRole('heading',{name:summary.name});
 expect(screen.queryByRole('alert')).not.toBeInTheDocument();expect(screen.getByText('First air date unconfirmed')).toBeInTheDocument();
 await waitFor(()=>expect(document.getElementById('tv-results-status')).toHaveTextContent('Some catalogue information could not be displayed'));
 expect(screen.getByRole('button',{name:'Next page'})).toBeEnabled();expect(screen.getByRole('button',{name:'Reload results'})).toBeEnabled();
});
it('calendar invalid time and row remain recoverable and month navigation still works',async()=>{
 vi.stubGlobal('fetch',vi.fn(async url=>{const u=new URL(url,'http://localhost');return response(u.pathname==='/api/v1/series/calendar'
  ? {items:[null,{...event,date:u.searchParams.get('from'),scheduled_at:'bad time'}],next_cursor:null}:fixtureFor(url));}));
 mount('/series/calendar?from=2026-10-24&to=2026-10-30');await screen.findByText('Time unconfirmed (date-only event)');
 expect(screen.queryByRole('alert')).not.toBeInTheDocument();fireEvent.click(screen.getByRole('button',{name:'Next month'}));
 await waitFor(()=>expect(screen.getByLabelText('From date')).toHaveValue('2026-11-24'));await screen.findByText('Time unconfirmed (date-only event)');
});
it('unexpected envelope uses the existing alert and focusable Retry without exposing server internals',async()=>{
 let fail=true;vi.stubGlobal('fetch',vi.fn(async()=>response(fail?{items:{stack:'PRIVATE_STACK'}}:{items:[summary],next_cursor:null})));
 mount('/series/discover');expect(await screen.findByRole('alert')).not.toHaveTextContent('PRIVATE_STACK');
 const retry=screen.getByRole('button',{name:'Retry'});retry.focus();expect(retry).toHaveFocus();fail=false;fireEvent.click(retry);
 await screen.findByRole('heading',{name:summary.name});expect(screen.queryByRole('alert')).not.toBeInTheDocument();
});
it.each(['/series/discover','/series/calendar?from=2026-10-24&to=2026-10-30'])('all-invalid rows on %s are not misreported as a genuine empty search',async path=>{
 vi.stubGlobal('fetch',vi.fn(async url=>{const u=new URL(url,'http://localhost');return response(u.pathname==='/api/v1/series'||u.pathname==='/api/v1/series/calendar'
  ? {items:[null,{}],next_cursor:'keep'}:fixtureFor(url));}));
 mount(path);await screen.findByText(/No usable (series records|release events) on this page/);
 expect(screen.queryByRole('heading',{name:'No series found'})).not.toBeInTheDocument();
 expect(screen.getByRole('button',{name:'Next page'})).toBeEnabled();expect(screen.getByRole('button',{name:'Reload results'})).toBeEnabled();
});
it('reloading partial data clears its warning and keeps focus meaningful',async()=>{
 let partial=true;vi.stubGlobal('fetch',vi.fn(async()=>response({items:partial?[null,summary]:[summary],next_cursor:null})));
 mount('/series/discover');const reload=await screen.findByRole('button',{name:'Reload results'});reload.focus();partial=false;fireEvent.click(reload);
 await screen.findByRole('heading',{name:summary.name});await waitFor(()=>expect(screen.queryByRole('button',{name:'Reload results'})).not.toBeInTheDocument());
 expect(document.activeElement).not.toBe(document.body);
});
it('a stale malformed response cannot replace newer valid search results or raise an obsolete alert',async()=>{
 let finish;vi.stubGlobal('fetch',vi.fn(async url=>{const q=new URL(url,'http://localhost').searchParams.get('q');
  if(q==='old')return new Promise(resolve=>{finish=()=>resolve(response({items:{internal:'not exposed'}}));});
  return response({items:[{...summary,name:q==='new'?'Fresh title':summary.name}],next_cursor:null});}));
 mount('/series/discover');await screen.findByRole('heading',{name:summary.name});
 fireEvent.change(screen.getByRole('searchbox',{name:'Search series'}),{target:{value:'old'}});fireEvent.click(screen.getByRole('button',{name:'Find series'}));
 await waitFor(()=>expect(finish).toBeTypeOf('function'));
 fireEvent.change(screen.getByRole('searchbox',{name:'Search series'}),{target:{value:'new'}});fireEvent.click(screen.getByRole('button',{name:'Find series'}));
 await screen.findByRole('heading',{name:'Fresh title'});await act(async()=>finish());
 expect(screen.getByRole('heading',{name:'Fresh title'})).toBeInTheDocument();expect(screen.queryByRole('alert')).not.toBeInTheDocument();
});
it('global episode dates stay visible across country filters without manufacturing streaming offers',async()=>{
 const data=await request(calendarPath,[{...event,kind:'EPISODE_AIR',country:'ZZ'}]);
 expect(data.items).toHaveLength(1);expect(data.items[0].provider_id).toBeNull();
});
it('all-country streaming results retain explicit territories',async()=>{
 const data=await request(calendarPath.replace('country=IN','country=ALL'),[event,{...event,id:2,country:'SG'}]);
 expect(data.items.map(e=>e.country)).toEqual(['IN','SG']);
});
it('optional provider corruption does not discard a known dated event',async()=>{
 const data=await request(calendarPath,[{...event,provider_id:{}}]);expect(data.items).toHaveLength(1);expect(data.items[0].provider_id).toBeNull();
});
it.each([false,true])('partial Reload restores only lost focus; user moved=%s', moved=>{
 let frame;vi.stubGlobal('requestAnimationFrame',vi.fn(fn=>{frame=fn;}));
 render(<><h2 id="tv-results-heading" tabIndex={-1}>Results</h2><PartialResponseNotice data={{response_issues:{omitted:1,adjusted:0}}} retry={()=>{}}/><input aria-label="Another control"/></>);
 fireEvent.click(screen.getByRole('button',{name:'Reload results'}));
 if(moved)screen.getByLabelText('Another control').focus();else document.activeElement.blur();
 act(()=>frame());expect(moved?screen.getByLabelText('Another control'):screen.getByRole('heading',{name:'Results'})).toHaveFocus();
});
