// @vitest-environment jsdom
import React from 'react';
import {act,cleanup,fireEvent,render,screen} from '@testing-library/react';
import {MemoryRouter} from 'react-router-dom';
import {afterEach,beforeEach,describe,expect,it,vi} from 'vitest';
import ArcadeGame from './ArcadeGame';
import {gameApi} from './gameApi';
import {PIXEL_COLLECTION,PIXEL_STORAGE_KEY} from './pixelCollection';
vi.mock('./gameApi',()=>({gameApi:{leaderboard:vi.fn(async()=>({leaders:[]})),personalBest:vi.fn(async()=>({personal_best:0})),session:vi.fn(async()=>({can_submit:false})),submit:vi.fn()}}));
let frames,id;
beforeEach(()=>{
 localStorage.clear();vi.clearAllMocks();frames=new Map();id=0;
 vi.stubGlobal('requestAnimationFrame',fn=>{frames.set(++id,fn);return id;});vi.stubGlobal('cancelAnimationFrame',n=>frames.delete(n));vi.stubGlobal('matchMedia',()=>({matches:true}));
 const gradient={addColorStop:vi.fn()};const c=new Proxy({createLinearGradient:()=>gradient,createRadialGradient:()=>gradient},{get:(o,k)=>k in o?o[k]:vi.fn()});vi.spyOn(HTMLCanvasElement.prototype,'getContext').mockReturnValue(c);
});
afterEach(()=>{cleanup();vi.restoreAllMocks();vi.unstubAllGlobals();});
const mount=()=>render(<MemoryRouter><ArcadeGame gameKey="pixel-art"/></MemoryRouter>);
const finishPainting=(art,time=200)=>{
 const canvas=document.querySelector('canvas');
 for(const v of art.cells){fireEvent.keyDown(canvas,{key:String(v+1)});fireEvent.keyUp(canvas,{key:String(v+1)});fireEvent.keyDown(canvas,{key:' '});fireEvent.keyUp(canvas,{key:' '});fireEvent.keyDown(canvas,{key:'ArrowRight'});fireEvent.keyUp(canvas,{key:'ArrowRight'});}
 act(()=>{const callbacks=[...frames.values()];frames.clear();callbacks.forEach(fn=>fn(time));});
};
describe('Pixel studio user flows and score isolation',()=>{
 it('shows original art, difficulty, accessible palette/reference and dismissible guidance',()=>{
  mount();expect(screen.getByRole('group',{name:'Gallery difficulty'})).toBeInTheDocument();expect(screen.getByRole('button',{name:/Sunrise Bloom, Easy, available/})).toBeEnabled();
  fireEvent.click(screen.getByRole('button',{name:'Got it'}));expect(screen.queryByRole('complementary',{name:'Painting guide'})).not.toBeInTheDocument();
  fireEvent.click(screen.getByRole('button',{name:'Painting guide'}));expect(screen.getByRole('complementary',{name:'Painting guide'})).toBeInTheDocument();
  expect(JSON.parse(localStorage.getItem(PIXEL_STORAGE_KEY)).guidanceDismissed).toBe(true);
 });
 it('completes, persists once, replays cleanly and advances without sessions/scores or arcade-profile inflation',()=>{
  mount();fireEvent.click(screen.getByRole('button',{name:/Sunrise Bloom, Easy, available/}));finishPainting(PIXEL_COLLECTION[0]);
  expect(screen.getByRole('region',{name:'Artwork results'})).toBeInTheDocument();expect(screen.getByRole('img',{name:'Completed artwork: Sunrise Bloom'})).toBeInTheDocument();
  expect(document.activeElement).toHaveTextContent('Artwork complete');
  const results=screen.getByRole('region',{name:'Artwork results'}),canvas=document.querySelector('canvas');
  expect(document.querySelector('.game-viewport').contains(results)).toBe(false);
  expect(canvas.compareDocumentPosition(results)&Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
  expect(JSON.parse(localStorage.getItem(PIXEL_STORAGE_KEY)).completed['sunrise-bloom'].plays).toBe(1);
  fireEvent.click(screen.getByRole('button',{name:'Replay this artwork',exact:true}));expect(screen.getByRole('progressbar',{name:'Artwork completion'})).toHaveAttribute('value','0');
  finishPainting(PIXEL_COLLECTION[0],400);expect(JSON.parse(localStorage.getItem(PIXEL_STORAGE_KEY)).completed['sunrise-bloom'].plays).toBe(2);
  fireEvent.click(screen.getByRole('button',{name:'Next artwork',exact:true}));expect(screen.getByRole('heading',{name:'Little Kite'})).toBeInTheDocument();
  expect(screen.getByRole('progressbar',{name:'Artwork completion'})).toHaveAttribute('value','0');
  expect(gameApi.session).not.toHaveBeenCalled();expect(gameApi.submit).not.toHaveBeenCalled();expect(localStorage.getItem('otttracker.arcade.progress.v1')).toBeNull();
 });
 it('cannot swap ranked patterns through the gallery during an active Classic run',()=>{
  mount();fireEvent.click(screen.getByRole('button',{name:'Play Pixel Art Puzzle'}));expect(gameApi.session).toHaveBeenCalledTimes(1);
  expect(screen.getByRole('button',{name:/Sunrise Bloom, Easy, available/})).toBeDisabled();
  expect(screen.queryByRole('button',{name:/Flood paint/})).not.toBeInTheDocument();
 });
 it('does not reset corrupt progress into a phantom completion',()=>{
  localStorage.setItem(PIXEL_STORAGE_KEY,'broken-json');mount();expect(screen.getByText('Art collection · 0 / 15 complete')).toBeInTheDocument();
  expect(screen.getByRole('button',{name:/Sunrise Bloom, Easy, available/})).toBeEnabled();
 });
});
