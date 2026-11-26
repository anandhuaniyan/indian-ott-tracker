// @vitest-environment jsdom
import {expect,it} from 'vitest';
import {readingLine,passageScrollTop} from './readerPosition';

it('restores near-ending bookmarks to the same line used for event detection',()=>{
 for(const height of [390,900])for(const absoluteTop of [1000,2500,2900]){
  const scrollHeight=3300,top=passageScrollTop(absoluteTop,height,scrollHeight);
  if(top>0&&top<scrollHeight-height)expect(absoluteTop-top).toBeCloseTo(readingLine(height,scrollHeight-height-top),6);
 }
});
it('clamps short chapters and unreachable end positions without extra whitespace',()=>{
 expect(passageScrollTop(100,900,600)).toBe(0);
 expect(passageScrollTop(9999,900,3300)).toBe(2400);
 expect(readingLine(900,900)).toBe(220);
});
