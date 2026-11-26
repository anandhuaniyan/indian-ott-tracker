import React from 'react';
import {afterEach, expect, it, vi} from 'vitest';
import {cleanup, fireEvent, render, screen} from '@testing-library/react';
import {MemoryRouter, Route, Routes} from 'react-router-dom';
import {tvRequest, TvError} from './api';
import {SeriesDetail} from './Details';
import {detail, availability, fixtureFor} from './test/fixtures';

afterEach(() => { cleanup(); vi.unstubAllGlobals(); });
function response(data) { return {ok:true, status:200, json:async()=>data}; }
const malformed = [
  ['offers object', {...detail, availability:{...availability, offers:{length:1}}}],
  ['null offer', {...detail, availability:{...availability, offers:[null]}}],
  ['numeric check timestamp', {...detail, availability:{...availability, offers:[{...availability.offers[0], checked_at:42}]}}],
  ['object provider name', {...detail, availability:{...availability, offers:[{...availability.offers[0], provider:{name:{private:'never display'}}}]}}],
  ['missing genres', {...detail, genres:undefined}],
  ['null genre', {...detail, genres:[null]}],
  ['object languages', {...detail, languages:{}}],
  ['null credit', {...detail, credits:[null]}],
  ['object credit label', {...detail, credits:[{...detail.credits[0], character:{private:'never display'}}]}],
  ['null rating', {...detail, ratings:[null]}],
  ['malformed nested seasons', {...detail, seasons:{items:[null], next_cursor:null}}],
  ['object overview', {...detail, overview:{private:'never display'}}],
];
it.each(malformed)('rejects %s before rendering a detail response', async (_, data) => {
  vi.stubGlobal('fetch', vi.fn(async()=>response(data)));
  await expect(tvRequest('/api/v1/series/1?country=IN')).rejects.toBeInstanceOf(TvError);
});
it('rejects malformed standalone season availability', async()=>{
  vi.stubGlobal('fetch', vi.fn(async()=>response({...availability, offers:[null]})));
  await expect(tvRequest('/api/v1/series/1/availability?country=IN&season_number=0')).rejects.toBeInstanceOf(TvError);
});
it('rejects malformed episode availability', async()=>{
  vi.stubGlobal('fetch', vi.fn(async()=>response({name:'Fixture episode', availability:{offers:{length:1}}})));
  await expect(tvRequest('/api/v1/series/1/seasons/0/episodes/1')).rejects.toBeInstanceOf(TvError);
});
it('rejects a season completeness value that cannot be rendered', async()=>{
  vi.stubGlobal('fetch', vi.fn(async()=>response({name:'Fixture season', completeness:null})));
  await expect(tvRequest('/api/v1/series/1/seasons/0')).rejects.toBeInstanceOf(TvError);
});
it('retains optional legacy availability and empty-list responses without inventing evidence', async()=>{
  const data={...detail, genres:[], credits:[], ratings:[], languages:[], availability:null};
  vi.stubGlobal('fetch', vi.fn(async()=>response(data)));
  expect(await tvRequest('/api/v1/series/1')).toEqual(data);
});
it('announces malformed detail error and allows keyboard-focusable Retry recovery', async()=>{
  let failed=true;
  vi.stubGlobal('fetch', vi.fn(async(url)=>response(new URL(url,'http://localhost').pathname==='/api/v1/series/1'
    ? failed ? {...detail,availability:{offers:[null]}} : detail : fixtureFor(url))));
  render(<MemoryRouter initialEntries={['/series/1?country=IN']}><Routes><Route path="/series/:id" element={<SeriesDetail/>}/></Routes></MemoryRouter>);
  expect(await screen.findByRole('alert')).toHaveTextContent('incomplete response');
  expect(screen.queryByRole('link',{name:/View supplied listing/})).not.toBeInTheDocument();
  const retry=screen.getByRole('button',{name:'Retry'}); retry.focus(); expect(retry).toHaveFocus();
  failed=false; fireEvent.click(retry);
  expect(await screen.findByRole('heading',{level:1,name:detail.name})).toBeInTheDocument();
  expect(screen.queryByRole('alert')).not.toBeInTheDocument();
});
