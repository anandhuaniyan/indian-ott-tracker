// @vitest-environment jsdom
import {beforeEach,describe,expect,it,vi} from 'vitest';
import {PIXEL_COLLECTION,PIXEL_STORAGE_KEY,availablePixelArt,cleanPixelProgress,completePixelProgress,nextPixelArt,readPixelProgress,savePixelProgress} from './pixelCollection';
import {PixelCollectionEngine,enhancePixelEngine,pixelStudioSnapshot} from './pixelStudioEngine';
import {PixelEngine,pixelPattern} from './puzzleEngines';
import {createGameEngine} from './ArcadeGame';
import {useAbility} from './remix';

const paintAll=m=>m.pattern.cells.forEach((v,i)=>{m.action('paint:'+v);m.lastCell=-1;m.paintCell(i);});
beforeEach(()=>{localStorage.clear();vi.restoreAllMocks();});
describe('original collection integrity and solvability',()=>{
 it('contains 15 unique authored designs and five per tier',()=>{
  expect(PIXEL_COLLECTION).toHaveLength(15);expect(new Set(PIXEL_COLLECTION.map(p=>p.id)).size).toBe(15);
  expect(new Set(PIXEL_COLLECTION.map(p=>p.cells.join(','))).size).toBe(15);
  for(const tier of ['Easy','Medium','Advanced'])expect(PIXEL_COLLECTION.filter(p=>p.tier===tier)).toHaveLength(5);
 });
 it.each(PIXEL_COLLECTION.map(p=>[p.name,p]))('%s has valid dimensions/palette and can be completed with ordinary painting',(_,p)=>{
  expect(p.cells).toHaveLength(p.width**2);expect(p.palette).toHaveLength(5);
  expect(p.cells.every(v=>Number.isInteger(v)&&v>=0&&v<5)).toBe(true);
  const m=new PixelCollectionEngine(p.id);paintAll(m);
  expect(m.complete).toBe(true);expect(m.filled.size).toBe(p.cells.length);expect(m.mistakes).toBe(0);expect(m.score).toBe(0);
 });
 it('flood fill uses existing connected-region rules and only three charges',()=>{
  const m=new PixelCollectionEngine('cozy-cup');m.action('paint:0');expect(useAbility(m)).toBe(true);expect(m.filled.size).toBeGreaterThan(0);expect(m.remix.uses).toBe(2);
  const before=m.filled.size;m.pointer('cancel');m.pointer('move',50,110);expect(m.filled.size).toBe(before);
  paintAll(m);expect(m.complete).toBe(true);expect(m.score).toBe(0);expect(useAbility(m)).toBe(false);
 });
 it('replay starts clean without retained filled cells, score or completion',()=>{
  const first=new PixelCollectionEngine('sunrise-bloom');paintAll(first);const second=new PixelCollectionEngine(first.collectionId);
  expect(second.filled.size).toBe(0);expect(second.complete).toBe(false);expect(second.score).toBe(0);expect(second.pixelRevision).not.toBe(first.pixelRevision);
 });
 it('retains keyboard/on-screen painting and cancellation',()=>{
  const m=new PixelCollectionEngine('little-kite');m.action('ArrowRight');expect(m.focus).toBe(1);m.action('paint:'+m.pattern.cells[1]);m.action(' ');expect(m.filled.has(1)).toBe(true);
  m.pointer('down',65,125);m.pointer('cancel');const n=m.filled.size;m.pointer('move',100,125);expect(m.filled.size).toBe(n);expect(m.drag).toBe(false);
 });
});
describe('collection progression is bounded and separate from competitive profiles',()=>{
 it('offers variety at every tier from the first visit and eventually unlocks all artwork',()=>{
  let progress=cleanPixelProgress(null);
  expect(PIXEL_COLLECTION.filter(p=>availablePixelArt(p,progress))).toHaveLength(8);
  for(const tier of ['Easy','Medium','Advanced'])expect(PIXEL_COLLECTION.some(p=>p.tier===tier&&availablePixelArt(p,progress))).toBe(true);
  for(let n=0;n<15;n++){const next=nextPixelArt(null,progress);expect(next).toBeTruthy();expect(progress.completed[next.id]).toBeUndefined();progress=completePixelProgress(progress,next.id,2);}
  expect(Object.keys(progress.completed)).toHaveLength(15);expect(PIXEL_COLLECTION.every(p=>availablePixelArt(p,progress))).toBe(true);
 });
 it('saves completion/replay best correction count but does not unlock twice for replays',()=>{
  let value=completePixelProgress(cleanPixelProgress(null),'sunrise-bloom',3);value=completePixelProgress(value,'sunrise-bloom',1);
  expect(value.completed['sunrise-bloom']).toEqual({plays:2,bestCorrections:1});expect(Object.keys(value.completed)).toHaveLength(1);
  expect(savePixelProgress(value)).toBe(true);expect(readPixelProgress()).toEqual(value);expect(localStorage.getItem('otttracker.arcade.progress.v1')).toBeNull();
 });
 it.each([null,'broken','[]','{"version":99,"completed":{"sunrise-bloom":{"plays":9}}}'])('handles missing/corrupt/unknown-version storage %s',raw=>{
  if(raw!==null)localStorage.setItem(PIXEL_STORAGE_KEY,raw);expect(readPixelProgress()).toEqual(cleanPixelProgress(null));
 });
 it('sanitizes unknown IDs, invalid counts and excess fields',()=>{
  const p=cleanPixelProgress({version:1,completed:{unknown:{plays:9},'sunrise-bloom':{plays:Infinity},'cozy-cup':{plays:999999,bestCorrections:-3}},guidanceDismissed:'yes',score:99999});
  expect(p).toEqual({version:1,completed:{'cozy-cup':{plays:10000,bestCorrections:0}},guidanceDismissed:false});
 });
 it('fails safely when browser storage throws',()=>{
  vi.spyOn(Storage.prototype,'getItem').mockImplementation(()=>{throw Error('blocked');});vi.spyOn(Storage.prototype,'setItem').mockImplementation(()=>{throw Error('quota');});
  expect(readPixelProgress()).toEqual(cleanPixelProgress(null));expect(savePixelProgress(cleanPixelProgress(null))).toBe(false);
 });
});
describe('existing scoring and edition identity',()=>{
 it('preserves every existing Classic pattern, corrections penalty and cumulative score',()=>{
  for(const level of [1,2,3,4,5,6,7,8,9,10,20]){
   const original=new PixelEngine(),m=enhancePixelEngine(new PixelEngine());original.level=m.level=level;original.load();m.load();
   expect(m.pattern).toEqual(pixelPattern(level));const wrong=(m.pattern.cells[0]+1)%5;
   for(const e of [original,m]){e.action('paint:'+wrong);e.paintCell(0);e.lastCell=-1;paintAll(e);}
   expect(m.score).toBe(original.score);expect(m.score).toBe(1485);expect(m.mistakes).toBe(1);m.nextLevel();expect(m.score).toBe(1485);expect(m.pattern).toEqual(pixelPattern(level+1));
  }
 });
 it.each(['classic','remix','daily'])('keeps %s factory identities and repeatable Daily seed rules',edition=>{
  const a=createGameEngine('pixel-art',edition,'2026-10-09'),b=createGameEngine('pixel-art',edition,'2026-10-09');
  expect(a.edition).toBe(edition);expect(a.practice).toBeUndefined();expect(a.pattern).toEqual(b.pattern);expect(a.pattern).toEqual(pixelPattern(edition==='classic'?1:7));
  expect(a.dailySeed).toBe(b.dailySeed);if(edition==='daily')expect(a.dailySeed).not.toBe(createGameEngine('pixel-art','daily','2026-10-10').dailySeed);
  paintAll(a);paintAll(b);expect(a.score).toBe(b.score);expect(a.score).toBe(edition==='classic'?1500:2750);
 });
 it('presentation feedback never duplicates a paint, bonus or mistake',()=>{
  const m=createGameEngine('pixel-art');m.action('paint:'+m.pattern.cells[0]);m.paintCell(0);m.paintCell(0);
  expect(pixelStudioSnapshot(m).filled).toBe(1);expect(m.paintFlashes).toHaveLength(1);expect(m.score).toBe(0);
 });
});
