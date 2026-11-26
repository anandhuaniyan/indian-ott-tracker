// @vitest-environment jsdom
import {describe,it,expect} from 'vitest';
import {SnakeChallengeEngine,reachableSnakeFood,paintSnakeArena} from './snakeChallengeEngine';
import {SNAKE_ARENAS,SNAKE_CHALLENGES,SNAKE_KEY_DIR,SNAKE_STORAGE,routeCells,readSnakeProgress,saveSnakeProgress,recordSnakeCompletion,snakeUnlocked} from './snakeChallengeData';
import {createGameEngine} from './ArcadeGame';
import {SnakeEngine} from './arcadeEngines';
import {seeded} from './engine';
import {enhanceSnakePresentation} from './snakePresentation';

export function solveSnake(c){const m=new SnakeChallengeEngine(c);for(const input of c.solution){m.action(SNAKE_KEY_DIR[input]);const moves=m.moves;for(let f=0;f<120&&m.moves===moves&&!m.over;f++)m.update(1/60);if(m.over)break;}return m;}
describe('authored Snake expedition',()=>{
 it('covers the inherited ranked caption before drawing the Classic Grid challenge footer',()=>{
  const calls=[],c={beginPath(){},roundRect(...args){calls.push(['rect',...args]);},fill(){},fillText(...args){calls.push(['text',...args]);}};
  paintSnakeArena(c,new SnakeChallengeEngine(SNAKE_CHALLENGES[0]));
  expect(calls[0]).toEqual(['rect',0,522,480,78,0]);
  expect(calls.filter(v=>v[0]==='text').map(v=>v[1])).toEqual(['CLASSIC GRID','UNRANKED · DEVICE COLLECTION']);
 });
 it('has six structurally different arenas and fifteen unique missions',()=>{expect(SNAKE_ARENAS).toHaveLength(6);expect(new Set(SNAKE_ARENAS.map(a=>JSON.stringify(a.walls))).size).toBe(6);expect(SNAKE_CHALLENGES).toHaveLength(15);expect(new Set(SNAKE_CHALLENGES.map(c=>c.id)).size).toBe(15);});
 for(const c of SNAKE_CHALLENGES)it(`completes ${c.title} using legal queued turns and fixed-step time`,()=>{const m=solveSnake(c);expect(m.reason).toBe('CHALLENGE COMPLETE');expect(m.complete).toBe(true);expect(m.time).toBeLessThanOrEqual(c.limit);expect(m.queue.length).toBeLessThanOrEqual(2);});
 for(const c of SNAKE_CHALLENGES)it(`validates ${c.id} starts, food route and barriers`,()=>{const m=new SnakeChallengeEngine(c),path=routeCells(c);expect(m.body.some(n=>m.walls.has(n))).toBe(false);for(const n of path){expect(n).toBeGreaterThanOrEqual(0);expect(n).toBeLessThan(288);expect(m.walls.has(n)).toBe(false);}for(const step of c.foodSteps){const n=path[step-1];expect(m.walls.has(n)).toBe(false);expect(m.arena.portals?.includes(n)||false).toBe(false);}expect(reachableSnakeFood(m)).toContain(m.food);});
 it('freezes all clocks and hazard state while paused',()=>{const m=new SnakeChallengeEngine(SNAKE_CHALLENGES[14]);m.paused=true;const before=JSON.stringify(m);for(let i=0;i<600;i++)m.update(1/60);expect(JSON.stringify(m)).toBe(before);});
 it('buffers turns, rejects reverse and cancelled swipe',()=>{const m=new SnakeChallengeEngine(SNAKE_CHALLENGES[0]);m.action('right');m.action('up');m.action('left');expect(m.queue).toEqual(['up','left']);m.update(.22);expect(m.dir).toBe('up');m.update(.22);expect(m.dir).toBe('left');m.action('right');expect(m.queue).toEqual([]);m.pointer('down',100,100);m.pointer('cancel',0,0);m.pointer('up',100,50);expect(m.queue).toEqual([]);});
 it('bounds spawn candidates and excludes body, barriers, portals and hazards',()=>{for(const c of SNAKE_CHALLENGES){const m=new SnakeChallengeEngine(c);for(let i=0;i<100;i++){m.spawn();expect(m.body).not.toContain(m.food);expect(m.walls.has(m.food)).toBe(false);expect(m.hazardCells()).not.toContain(m.food);expect(m.arena.portals||[]).not.toContain(m.food);}}});
 it('marks the full valid board complete without respawn loops',()=>{const m=new SnakeChallengeEngine(SNAKE_CHALLENGES[0]);m.body=Array.from({length:288},(_,i)=>i);m.spawn();expect(m.boardWon).toBe(true);expect(m.complete).toBe(true);expect(m.food).toBeNull();});
 it('counts an active patrol as an invalid food cell for full-board victory, but not a temporarily sealed region',()=>{const m=new SnakeChallengeEngine(SNAKE_CHALLENGES[14]),invalid=new Set([...m.walls,...m.arena.portals,...m.hazardCells()]);m.body=Array.from({length:288},(_,i)=>i).filter(n=>!invalid.has(n));m.spawn();expect(m.boardWon).toBe(true);const sealed=new SnakeChallengeEngine(SNAKE_CHALLENGES[0]);sealed.body=[137,136,138,121,153];sealed.spawn();expect(sealed.food).toBeNull();expect(sealed.boardWon).not.toBe(true);});
 it('shield absorbs only a patrol collision and cannot protect a wall',()=>{const m=new SnakeChallengeEngine(SNAKE_CHALLENGES[7]);m.body=[101,100,99];m.food=200;m.update(.22);expect(m.shieldUsed).toBe(1);expect(m.body[0]).toBe(101);expect(m.over).toBe(false);m.body=[15,14,13];m.dir='right';m.shield=10;m.update(.22);expect(m.over).toBe(true);expect(m.reason).toBe('Wall collision');});
 it('telegraphs and defers patrol cells occupied by snake or food',()=>{const m=new SnakeChallengeEngine(SNAKE_CHALLENGES[9]);m.food=m.hazardTarget();m.tick=-10;m.update(2.4);expect(m.hazardIndex).toBe(0);expect(m.hazardTarget()).toBe(103);});
 it('preserves portal heading, avoids immediate loops and refuses blocked exits',()=>{const m=new SnakeChallengeEngine(SNAKE_CHALLENGES[8]);m.body=[140,139,138];m.food=200;m.update(.22);expect(m.body[0]).toBe(45);expect(m.dir).toBe('right');expect(m.portalUses).toBe(1);m.update(.22);expect(m.body[0]).toBe(46);expect(m.portalUses).toBe(1);const blocked=new SnakeChallengeEngine(SNAKE_CHALLENGES[8]);blocked.body=[140,45,44];blocked.food=200;blocked.update(.22);expect(blocked.body[0]).toBe(140);expect(blocked.portalUses).toBe(0);});
 it('stores local medals, unlocks in order and handles invalid/unavailable storage',()=>{let p=readSnakeProgress();expect(snakeUnlocked(1,p)).toBe(false);p=recordSnakeCompletion(p,solveSnake(SNAKE_CHALLENGES[0]));expect(snakeUnlocked(1,p)).toBe(true);expect(saveSnakeProgress(p)).toBe(true);expect(readSnakeProgress()).toEqual(p);for(const value of ['{','null','{"version":2}','{"version":1,"completed":{"first-growth":{"seconds":-1}}}']){localStorage.setItem(SNAKE_STORAGE,value);expect(readSnakeProgress().completed).toEqual({});}const bad={getItem(){throw Error('denied');},setItem(){throw Error('quota');}};expect(readSnakeProgress(bad).completed).toEqual({});expect(saveSnakeProgress(p,bad)).toBe(false);});
 it('awards fixed-duration survival medals without floating-point boundary penalties',()=>{for(const i of [9,12]){const m=solveSnake(SNAKE_CHALLENGES[i]);expect(recordSnakeCompletion({version:1,completed:{}},m).completed[m.challenge.id].medal).toBe(3);}});
 it('preserves ranked full-board victory and exact final food scoring',()=>{const m=createGameEngine('snake');m.body=[...Array.from({length:287},(_,i)=>i+1)];m.dir='left';m.food=0;m.update(.22);expect(m.score).toBe(50);expect(m.boardWon).toBe(true);expect(m.over).toBe(true);expect(m.complete).toBe(false);});
 it('fills the entire Classic board through 285 legal turns/growth steps using an authored food RNG',()=>{
  const cycle=[];for(let y=0;y<18;y++)for(let k=0;k<15;k++)cycle.push(y*16+(y%2?15-k:1+k));for(let y=17;y>=0;y--)cycle.push(y*16);
  let m;const rng=()=>{const body=m?.body||[137,136,135],next=cycle[(cycle.indexOf(body[0])+1)%288],free=Array.from({length:288},(_,i)=>i).filter(n=>!body.includes(n));return (free.indexOf(next)+.5)/free.length;};m=enhanceSnakePresentation(new SnakeEngine(rng));
  for(let i=0;i<285;i++){const head=m.body[0],next=cycle[(cycle.indexOf(head)+1)%288],dir=next%16>head%16?'right':next%16<head%16?'left':next>head?'down':'up';m.action(dir);m.update(Math.max(.085,.22-m.score*.00009));expect(m.body[0]).toBe(next);expect(m.body.length).toBe(i+4);}
  expect(m.body).toHaveLength(288);expect(m.score).toBe(14250);expect(m.food).toBeNull();expect(m.boardWon).toBe(true);expect(m.over).toBe(true);
 });
 it('runs ten minutes of deterministic legal input at high speed with bounded particles and queue',()=>{
  const c={...SNAKE_CHALLENGES[0],goal:{survive:600},limit:610,speed:.085,foodSteps:[],foodTypes:['normal']},m=new SnakeChallengeEngine(c);m.food=null;m.body=[141,140,139];m.dir='right';const loop='UUUUULLLLLLLLLLDDDDDDDDDDRRRRRRRRRRUUUUU';let step=0;
  for(let f=0;f<36001&&!m.over;f++){const target=loop[step%loop.length];if(m.queue.length===0)m.action(SNAKE_KEY_DIR[target]);const moves=m.moves;m.update(1/60);if(m.moves>moves)step++;expect(m.queue.length).toBeLessThanOrEqual(2);expect(m.particles.length).toBeLessThanOrEqual(100);}
  expect(m.complete).toBe(true);expect(m.moves).toBeGreaterThan(7000);
 });
 it('sustains original ranked play to high length and speed without changing the score contract',()=>{
  const a=new SnakeEngine(seeded(711)),b=createGameEngine('snake');b.rng=seeded(711);b.rng();b.food=a.food;
  const cycle=[];for(let y=0;y<18;y++)for(let k=0;k<15;k++)cycle.push(y*16+(y%2?15-k:1+k));for(let y=17;y>=0;y--)cycle.push(y*16);
  for(let frame=0;frame<36000&&!a.over;frame++){
   const head=a.body[0],n=cycle[(cycle.indexOf(head)+1)%288],dir=n%16>head%16?'right':n%16<head%16?'left':n>head?'down':'up';a.action(dir);b.action(dir);a.update(1/60);b.update(1/60);
   for(const key of ['body','food','score','queue','dir','tick','over'])expect(b[key]).toEqual(a[key]);expect(b.particles.length).toBeLessThanOrEqual(100);
  }
  expect(a.score).toBeGreaterThanOrEqual(1000);expect(a.body.length).toBeGreaterThanOrEqual(23);expect(a.over).toBe(false);
 });
});
