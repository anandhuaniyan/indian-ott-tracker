// @vitest-environment jsdom
import {describe,it,expect} from 'vitest';
import {createGameEngine} from './ArcadeGame';
import {useAbility} from './remix';
describe('Farm & Build original scoring contracts',()=>{
 it('Classic retains six plots, crop timers, exact harvest and order reward',()=>{const m=createGameEngine('farm-build');expect(m.unlocked).toBe(6);expect(m.remix).toBeUndefined();for(let i=0;i<3;i++)m.work(i);m.update(7);expect(m.plots[0].growth).toBeLessThan(1);m.update(1);for(let i=0;i<3;i++)m.work(i);expect(m.score).toBe(540);expect(m.coins).toBe(59);expect(m.order).toBe(1);expect(m.harvests).toBe(3);});
 it('Remix retains nine plots, Rain shower and rotation rewards',()=>{const m=createGameEngine('farm-build','remix');expect(m.unlocked).toBe(9);expect(m.remix.uses).toBe(3);m.work(0);useAbility(m);m.update(4);expect(m.plots[0].growth).toBe(1);m.work(0);expect(m.score).toBe(80);m.action('crop:1');m.work(0);m.update(14);m.work(0);expect(m.score).toBe(290);});
 it('Daily seed and actions are deterministic for a UTC date',()=>{const play=()=>{const m=createGameEngine('farm-build','daily','2026-10-15');m.work(0);m.update(8);m.work(0);m.action('crop:1');m.work(0);m.update(14);m.work(0);return {seed:m.dailySeed,score:m.score,coins:m.coins,plots:m.plots,uses:m.remix.uses};};expect(play()).toEqual(play());expect(createGameEngine('farm-build','daily','2026-10-16').dailySeed).not.toBe(play().seed);expect(play().score).toBe(290);});
});
