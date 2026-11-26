// @vitest-environment jsdom
import {describe,it,expect} from 'vitest';
import {FARM_CROPS,FARM_CONTRACTS,freshFarm,farmAction,loadFarmProgress,saveFarmProgress} from './farmstead';
describe('Farmstead contracts',()=>{
 for(const [index,task] of FARM_CONTRACTS.entries())it(`${task.title} is solvable with legal planting and harvesting`,()=>{
  let s=freshFarm(index);
  while(!s.over){
   for(let i=0;i<9;i++)if(s.plots[i]&&s.plots[i].age>=FARM_CROPS[s.plots[i].crop].days)s=farmAction(s,i);
   for(let i=0;i<9;i++)if(!s.plots[i]){
    const crop=task.goal.findIndex((n,c)=>n>s.harvest[c]+s.plots.filter(p=>p?.crop===c).length);
    if(crop>=0)s=farmAction(s,i,crop);
   }
   if(!s.over)s=farmAction(s,'day');
  }
  expect(s.won).toBe(true);expect(s.day).toBeLessThanOrEqual(task.deadline);
 });
 it('rotates crops and leaves input state immutable',()=>{let s=freshFarm();s=farmAction(s,0,0);s=farmAction(farmAction(s,'day'),'day');s=farmAction(s,0);const old=structuredClone(s);s=farmAction(s,0,1);expect(s.rotations).toBe(1);expect(s.plots[0].age).toBe(1);expect(old.plots[0]).toBe(null);});
 it('requires resources, rejects invalid commands and freezes finished games',()=>{const s=freshFarm();s.coins=0;expect(farmAction(s,0).plots[0]).toBe(null);expect(farmAction(s,-1)).toBe(s);s.over=true;expect(farmAction(s,'day')).toBe(s);});
 it('irrigation costs coins only once',()=>{let s=freshFarm();s=farmAction(s,'irrigation');expect(s.coins).toBe(5);expect(farmAction(s,'irrigation')).toBe(s);expect(farmAction(s,'day').water).toBe(12);});
 it('handles corrupt, missing, unknown and blocked storage',()=>{expect(loadFarmProgress({getItem:()=>'{'})).toEqual([]);expect(loadFarmProgress({getItem:()=>null})).toEqual([]);expect(loadFarmProgress({getItem:()=>JSON.stringify({version:1,completed:['farm-1','bad','farm-1']})})).toEqual(['farm-1']);expect(saveFarmProgress({setItem:()=>{throw Error();}},[])).toBe(false);});
 it('round trips versioned progress without competitive fields',()=>{let raw;const storage={setItem:(k,v)=>raw=v,getItem:()=>raw};expect(saveFarmProgress(storage,['farm-2'])).toBe(true);expect(loadFarmProgress(storage)).toEqual(['farm-2']);expect(JSON.parse(raw)).toEqual({version:1,completed:['farm-2']});});
});
