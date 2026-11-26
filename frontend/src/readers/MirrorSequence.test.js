// @vitest-environment jsdom
import {it,expect} from 'vitest';
import {mirrorFrame} from './MirrorSequence';
it('uses authored head/face/hand poses before a rapid three-frame attack',()=>{
 expect([0,.9,1.6,2.2,2.9,3.2,3.29,3.4].map(t=>mirrorFrame(t))).toEqual([0,0,2,3,4,5,6,7]);
 expect(mirrorFrame(2,3.2,true)).toBe(1);expect(mirrorFrame(4,3.2,true)).toBe(5);
});
