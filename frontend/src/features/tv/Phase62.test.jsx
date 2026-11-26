import React from 'react';
import {afterEach,expect,it,vi} from 'vitest';
import {cleanup,render,screen} from '@testing-library/react';
import {MemoryRouter,Routes,Route} from 'react-router-dom';
import TvApp from './TvApp';
import {tvRequest} from './api';
import {fixtureFor} from './test/fixtures';
const path='/api/v1/series/calendar?from=2026-10-24&to=2026-10-30&country=IN&timezone=Asia%2FKolkata';
const event={id:62001,series_id:1,kind:'EPISODE_AIR',state:'CONFIRMED',date:'2026-10-24',precision:'TIME',country:'ZZ',provider_id:null,scheduled_at:'2026-10-24T12:00:00Z'};
const response=body=>({ok:true,status:200,json:async()=>body});
afterEach(()=>{cleanup();vi.unstubAllGlobals();vi.unstubAllEnvs();});
async function request(items){vi.stubGlobal('fetch',vi.fn(async()=>response({items,next_cursor:'original-cursor'})));return tvRequest(path);}
it.each(['EPISODE_AIR','SEASON_PREMIERE','SERIES_PREMIERE','STREAMING_RELEASE'])('retains backend-supported TIME %s with country scope',async kind=>{
 const row={...event,kind,country:kind==='STREAMING_RELEASE'?'IN':'ZZ'};const data=await request([row]);
 expect(data.items).toEqual([row]);expect(data.response_issues).toEqual({omitted:0,adjusted:0});expect(data.next_cursor).toBe('original-cursor');
});
it.each([null,undefined,'bad','2026-02-30T12:00:00Z','2026-10-24T12:00:00','2026-10-24T25:00:00Z',42,{}])('omits TIME without a valid zoned instant: %j',async scheduled_at=>{
 const data=await request([{...event,scheduled_at},{...event,id:62002}]);expect(data.items).toEqual([{...event,id:62002}]);expect(data.response_issues.omitted).toBe(1);
});
it('retains first valid TIME once and does not let invalid duplicate suppress it',async()=>{
 const data=await request([{...event,scheduled_at:null},event,event]);expect(data.items).toEqual([event]);expect(data.response_issues.omitted).toBe(2);
});
it('preserves DAY fallback and rejects foreign streaming evidence with TIME',async()=>{
 const day={...event,id:62002,precision:'DAY',scheduled_at:null};const data=await request([day,{...event,kind:'STREAMING_RELEASE',country:'SG'}]);expect(data.items).toEqual([day]);expect(data.response_issues.omitted).toBe(1);
});
it('renders a valid TIME event once in the selected timezone without a partial response warning',async()=>{
 vi.stubEnv('VITE_ENABLE_TV','true');vi.stubEnv('VITE_ENABLE_TV_ACCOUNT','false');
 vi.stubGlobal('fetch',vi.fn(async url=>new URL(url,'http://local.invalid').pathname==='/api/v1/series/calendar'?response({items:[event],next_cursor:null}):response(fixtureFor(String(url)))));
 render(<MemoryRouter initialEntries={['/series/calendar?from=2026-10-24&to=2026-10-30&country=IN&timezone=Asia%2FKolkata']}><Routes><Route path="/series/*" element={<TvApp/>}/></Routes></MemoryRouter>);
 expect(await screen.findByText('17:30',{exact:true})).toBeTruthy();expect(screen.getAllByText('17:30',{exact:true})).toHaveLength(1);
 expect(screen.queryByText('Time unconfirmed (date-only event)',{exact:true})).toBeNull();
});

