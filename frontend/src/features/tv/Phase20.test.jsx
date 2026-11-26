// @vitest-environment jsdom
import React from 'react';
import {cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react';
import {MemoryRouter,Routes,Route} from 'react-router-dom';
import {afterEach,beforeEach,expect,it,vi} from 'vitest';
import TvApp from './TvApp';
import {airDate} from './presentation';
import {fixtureFor} from './test/fixtures';

beforeEach(()=>{
  vi.stubEnv('VITE_ENABLE_TV','true');vi.stubEnv('VITE_ENABLE_TV_ACCOUNT','false');
  vi.stubGlobal('fetch',vi.fn(async(url,options)=>({ok:true,status:200,json:async()=>fixtureFor(url,options)})));
});
afterEach(()=>{cleanup();vi.unstubAllGlobals();vi.unstubAllEnvs();});
const mount=path=>render(<MemoryRouter initialEntries={[path]}><Routes><Route path="/series/*" element={<TvApp/>}/></Routes></MemoryRouter>);

it.each(['2026-02-30','2026-13-01','0000-01-01','invalid'])('does not normalize or throw for invalid metadata date %s',value=>{
  expect(airDate(value)).toBe('Date unconfirmed');
});
it('preserves valid leap-day dates',()=>{expect(airDate('2024-02-29')).toBe('29 Feb 2024');});
it.each([
  'from=2026-02-30&to=2026-03-02',
  'from=2026-10-30&to=2026-10-24',
  'from=2026-10-01&to=2026-11-01',
  'from=0000-01-01&to=0000-01-02',
])('rejects invalid calendar range locally: %s',query=>{
  mount('/series/calendar?'+query);
  expect(screen.getByRole('alert')).toHaveTextContent('Choose valid');
  expect(screen.getByRole('button',{name:'Next week'})).toBeDisabled();
  expect(fetch).not.toHaveBeenCalled();
});
it('prevents shifting past the supported date boundary',async()=>{
  mount('/series/calendar?from=9999-12-25&to=9999-12-31');
  await screen.findByText('Night River');
  expect(screen.getByRole('button',{name:'Next week'})).toBeDisabled();
});
it('clears filter-bound episode cursors when the spoiler setting changes',async()=>{
  mount('/series/1/seasons/0?cursor=old-spoiler-bound-cursor');
  await screen.findByRole('heading',{name:'A quiet arrival'});
  expect(fetch.mock.calls.some(([u])=>u.includes('/episodes?')&&u.includes('cursor=old-spoiler-bound-cursor'))).toBe(true);
  fireEvent.click(screen.getByLabelText('Show episode descriptions (spoilers)'));
  await waitFor(()=>expect(fetch.mock.calls.some(([u])=>{
    const url=new URL(u,'http://localhost');
    return url.pathname.endsWith('/episodes')&&url.searchParams.get('spoilers')==='true'&&!url.searchParams.has('cursor');
  })).toBe(true));
  expect(screen.getByRole('button',{name:'Previous page'})).toBeDisabled();
});
