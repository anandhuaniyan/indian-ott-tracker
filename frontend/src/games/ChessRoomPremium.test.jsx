// @vitest-environment jsdom
import React from 'react';
import {it,expect,vi,beforeEach,afterEach} from 'vitest';
import {render,screen,fireEvent,cleanup,waitFor} from '@testing-library/react';
import {MemoryRouter} from 'react-router-dom';
import RoomGame from './RoomGame';
import {CHESS_SOUND_KEY} from './chessAudio';
const mock=vi.hoisted(()=>({state:null,connected:true,sendAction:vi.fn()}));
vi.mock('./useMultiplayer',()=>({useMultiplayer:()=>({gameState:mock.state,status:mock.connected?'connected':'disconnected',connected:mock.connected,sendAction:mock.sendAction,subscribeMessage:()=>()=>{}})}));
vi.mock('../components/Seo',()=>({default:()=>null}));
vi.mock('./RoomVoice',()=>({default:()=>null}));
beforeEach(()=>{mock.connected=true;mock.state=null;});
afterEach(()=>{cleanup();vi.unstubAllGlobals();});
const show=()=>render(<MemoryRouter><RoomGame gameKey="chess">{()=> <button>Read-only viewer</button>}</RoomGame></MemoryRouter>);
it('persists Chess sound without creating an audio context on reload',async()=>{
 const Audio=vi.fn(function(){this.state='running';this.resume=vi.fn(async()=>{});this.close=vi.fn(async()=>{});});vi.stubGlobal('AudioContext',Audio);
 const first=show();fireEvent.click(screen.getByRole('button',{name:'Sound off'}));await waitFor(()=>expect(screen.getByRole('button',{name:'Sound on'})).toHaveAttribute('aria-pressed','true'));
 expect(localStorage.getItem(CHESS_SOUND_KEY)).toBe('on');first.unmount();Audio.mockClear();show();
 expect(screen.getByRole('button',{name:'Sound on'})).toBeVisible();expect(Audio).not.toHaveBeenCalled();
 fireEvent.pointerDown(document.body);expect(Audio).toHaveBeenCalledOnce();
});
it('keeps Chess read-only controls available during reconnect',()=>{
 mock.connected=false;mock.state={state:'PLAYING',room_code:'ABC234',players:[],you:'1',current_turn:'1',moves:[],history:[],action_sequence:1};
 show();expect(screen.getByRole('button',{name:'Read-only viewer'})).not.toBeDisabled();expect(mock.sendAction).not.toHaveBeenCalled();
});
