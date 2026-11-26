// @vitest-environment jsdom
import { act, cleanup, renderHook, waitFor } from '@testing-library/react';
import { afterEach, expect, it, vi } from 'vitest';
import { useReaderAccount } from './useReaderAccount';
const userGet=vi.fn(),userPost=vi.fn();
vi.mock('../services/api',()=>({API:'',userGet:(...args)=>userGet(...args),userPost:(...args)=>userPost(...args)}));
afterEach(()=>{cleanup();userGet.mockReset();userPost.mockReset();vi.unstubAllGlobals();});
it('saves anonymous history and bookmarks locally, without account API writes',async()=>{
  userGet.mockRejectedValue(Object.assign(new Error('Unauthenticated'),{status:401}));
  const {result}=renderHook(useReaderAccount);await waitFor(()=>expect(result.current.identity).toBeNull());
  const location={novel_id:1,chapter_id:2,passage_id:'p2',percent:20};
  await act(()=>result.current.saveProgress(location));await act(()=>result.current.bookmark({novel_id:1,chapter_id:2,passage_id:'p2'}));
  const saved=JSON.parse(localStorage.getItem('ott-reader-anonymous-v1'));expect(saved.progress[0]).toMatchObject(location);expect(saved.bookmarks).toHaveLength(1);expect(userPost).not.toHaveBeenCalled();
  await act(()=>result.current.bookmark({novel_id:1,chapter_id:2,passage_id:'p2'}));expect(result.current.state.bookmarks).toHaveLength(0);
});
it('restores signed-in state through existing auth and never writes private history to anonymous storage',async()=>{
  userGet.mockImplementation(path=>Promise.resolve(path.endsWith('/auth/me')?{id:3,role:'USER'}:{progress:[{novel_id:1,chapter_id:2,passage_id:'saved',percent:50}],bookmarks:[],preferences:{theme:'light'}}));userPost.mockResolvedValue({saved:true});
  const {result}=renderHook(useReaderAccount);await waitFor(()=>expect(result.current.identity?.id).toBe(3));
  expect(result.current.state.progress[0].passage_id).toBe('saved');
  await act(()=>result.current.saveProgress({novel_id:1,chapter_id:2,passage_id:'next',percent:60}));
  expect(userPost).toHaveBeenCalledWith('/api/v1/readers-corner/me/progress',{novel_id:1,chapter_id:2,passage_id:'next'});
  expect(localStorage.getItem('ott-reader-anonymous-v1')).toBeNull();
  userGet.mockRejectedValue(Object.assign(new Error('Unauthenticated'),{status:401}));
  await act(async()=>window.dispatchEvent(new Event('user-auth-changed')));await waitFor(()=>expect(result.current.identity).toBeNull());expect(result.current.state.progress).toEqual([]);
});
it('handles corrupt browser storage and sync failures without losing the reading session',async()=>{
  localStorage.setItem('ott-reader-anonymous-v1','{broken');userGet.mockImplementation(path=>Promise.resolve(path.endsWith('/auth/me')?{id:1}:{progress:[],bookmarks:[],preferences:{}}));userPost.mockRejectedValue(new Error('Offline'));
  const {result}=renderHook(useReaderAccount);await waitFor(()=>expect(result.current.identity?.id).toBe(1));
  await act(()=>result.current.saveProgress({novel_id:1,chapter_id:2,passage_id:'current',percent:20}));expect(result.current.state.progress[0].passage_id).toBe('current');expect(result.current.notice).toContain('sync');
});
