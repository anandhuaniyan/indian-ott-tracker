// @vitest-environment jsdom
import {describe,it,expect} from 'vitest';
import {SnakeEngine,spawnFood} from './arcadeEngines';
import {seeded} from './engine';
import {enhanceSnakePresentation,snakeVisualSegments} from './snakePresentation';

describe('Snake rendering preserves ranked simulation',()=>{
  it('keeps identical food, score, direction, body and timing over seeded runs',()=>{
    for(let seed=1;seed<=30;seed++){
      const old=new SnakeEngine(seeded(seed)), decorated=enhanceSnakePresentation(new SnakeEngine(seeded(seed)));
      for(let frame=0;frame<1800&&!old.over;frame++){
        if(frame%24===0) for(const m of [old,decorated])m.action(['up','left','down','right'][Math.floor(frame/24)%4]);
        old.update(1/60);decorated.update(1/60);
        for(const key of ['body','queue','dir','food','score','tick','over'])expect(decorated[key]).toEqual(old[key]);
      }
    }
  });
  it('buffers RIGHT → UP → LEFT and refuses reversal',()=>{
    const m=enhanceSnakePresentation(new SnakeEngine(seeded(3)));
    m.action('ArrowRight');m.action('ArrowUp');m.action('ArrowLeft');
    expect(m.queue).toEqual(['up','left']);m.update(.22);expect(m.dir).toBe('up');
    m.update(.22);expect(m.dir).toBe('left');m.action('right');expect(m.queue).toEqual([]);
  });
  it('buffers two swipes and discards cancelled gestures',()=>{
    const m=enhanceSnakePresentation(new SnakeEngine(seeded(3)));
    m.pointer('down',100,100);m.pointer('up',100,50);
    m.pointer('down',100,100);m.pointer('up',50,100);
    expect(m.queue).toEqual(['up','left']);
    m.queue=[];m.pointer('down',100,100);m.pointer('cancel',100,50);m.pointer('up',100,50);expect(m.queue).toEqual([]);
  });
  it('interpolates visuals without moving collision coordinates; reduced motion snaps',()=>{
    const m=enhanceSnakePresentation(new SnakeEngine(seeded(3)));
    m.update(.22);expect(m.body[0]).toBe(138);expect(snakeVisualSegments(m)[0].x).toBe(9);
    m.update(.11);expect(snakeVisualSegments(m)[0].x).toBeCloseTo(9.5);
    m.reducedMotion=true;expect(snakeVisualSegments(m)[0].x).toBe(10);
  });
  it('terminates food search on a full board',()=>{
    expect(spawnFood(Array.from({length:288},(_,i)=>i),seeded(1))).toBeNull();
  });
});
