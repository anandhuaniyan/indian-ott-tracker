// @vitest-environment jsdom
import {it,expect} from 'vitest';
import {NeonEngine} from './arcadeEngines';
import {enhanceNeonPresentation} from './neonPresentation';
import {seeded} from './engine';
import {createGameEngine} from './ArcadeGame';
import {dailySeed} from './progress';
import {enableRemix,useAbility} from './remix';
import {enableMastery} from './mastery';
it('keeps original ranked simulation, spawn RNG and scoring identical over ten minutes',()=>{
 const a=new NeonEngine(),b=enhanceNeonPresentation(new NeonEngine());a.rng=seeded(891);b.rng=seeded(891);
 for(let f=0;f<36000;f++){const gem=a.items.find(o=>o.gem&&!o.checked&&o.z>.75),lane=gem?.lane??a.lane;while(a.lane!==lane){const k=a.lane<lane?'right':'left';a.action(k);b.action(k);}a.update(1/60);b.update(1/60);for(const field of ['score','time','lane','visual','spawn','over','complete'])expect(b[field]).toEqual(a[field]);expect(b.items).toEqual(a.items);}
 expect(b.neonDistance).toBeGreaterThan(0);
});
it('preserves the existing seeded Daily wrappers and their original Pulse behavior',()=>{const day='2026-10-09',a=new NeonEngine(seeded(dailySeed('neon-lane',day))),b=createGameEngine('neon-lane','daily',day);enableRemix(a,'neon-lane');enableMastery(a,'neon-lane');for(let f=0;f<1800;f++){if(f%60===0){a.action('right');b.action('right');}if(f%90===0){a.action('left');b.action('left');}if(f===200||f===900){expect(useAbility(b)).toEqual(useAbility(a));}a.update(1/60);b.update(1/60);expect(b.score).toBe(a.score);expect(b.items).toEqual(a.items);expect(b.remix).toEqual(a.remix);}expect(b.dailySeed).toBe(dailySeed('neon-lane',day));});
