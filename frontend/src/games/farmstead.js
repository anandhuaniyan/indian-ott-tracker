// Unranked, turn-based contracts. Never participates in arcade score submission.
export const FARM_CROPS = [
  {name:'Wheat',days:2,cost:2,value:5},
  {name:'Carrot',days:3,cost:3,value:8},
  {name:'Corn',days:4,cost:4,value:12},
  {name:'Strawberry',days:5,cost:5,value:17},
];
export const FARM_CONTRACTS = [
  ['First harvest',[3,0,0,0],8],['Kitchen garden',[2,3,0,0],10],
  ['Village market',[3,3,2,0],13],['Summer baskets',[0,3,3,2],15],
  ['Orchard picnic',[2,2,2,3],16],['Harvest festival',[4,4,3,3],18],
  ['Community pantry',[6,4,4,3],20],['Grand market',[5,5,5,5],22],
].map(([title,goal,deadline],i)=>({id:`farm-${i+1}`,title,goal,deadline,tier:i<2?'Seedling':i<5?'Grower':'Steward'}));
export const FARM_STORAGE='otttracker.farmstead.v1';
export function freshFarm(index=0){return {index,day:1,coins:20,water:9,irrigation:false,plots:Array(9).fill(null),last:Array(9).fill(null),harvest:[0,0,0,0],rotations:0,notice:'Choose a seed, then plant an empty plot.',over:false,won:false};}
export function farmAction(state,action,crop=0){
  if(state.over)return state;
  const s=structuredClone(state),task=FARM_CONTRACTS[s.index];
  if(action==='day'){
    s.day++;s.water=9+(s.irrigation?3:0);
    s.plots.forEach(p=>{if(p)p.age=Math.min(FARM_CROPS[p.crop].days,p.age+1);});
    s.notice='A fresh morning. Ripe crops stay ready until harvested.';
    if(s.day>task.deadline){s.over=true;s.notice='Market closed. Replay and try a different planting plan.';}
  }else if(action==='irrigation'){
    if(s.irrigation||s.coins<15)return state;
    s.coins-=15;s.irrigation=true;s.water+=3;s.notice='Irrigation installed: three extra planting water each morning.';
  }else if(Number.isInteger(action)&&action>=0&&action<9){
    const p=s.plots[action];
    if(p){
      if(p.age<FARM_CROPS[p.crop].days){s.notice=`${FARM_CROPS[p.crop].name} needs ${FARM_CROPS[p.crop].days-p.age} more mornings.`;return s;}
      s.harvest[p.crop]++;s.coins+=FARM_CROPS[p.crop].value;s.last[action]=p.crop;s.plots[action]=null;s.notice=`Harvested ${FARM_CROPS[p.crop].name}. +${FARM_CROPS[p.crop].value} coins.`;
    }else{
      if(!Number.isInteger(crop)||!FARM_CROPS[crop])return state;
      const seed=FARM_CROPS[crop];
      if(s.coins<seed.cost||s.water<2){s.notice='Need more coins or water. Harvest ripe crops or advance the day.';return s;}
      const rotated=s.last[action]!==null&&s.last[action]!==crop;
      s.coins-=seed.cost;s.water-=2;s.plots[action]={crop,age:rotated?1:0};if(rotated)s.rotations++;
      s.notice=rotated?'Crop rotation gives one morning of growth.':'Seed planted. Advance the day to grow it.';
    }
    if(task.goal.every((n,i)=>s.harvest[i]>=n)){s.over=true;s.won=true;s.notice='Contract delivered! Your community market is stocked.';}
  }else return state;
  return s;
}
export function loadFarmProgress(storage){
  try{const p=JSON.parse(storage.getItem(FARM_STORAGE));if(p?.version!==1||!Array.isArray(p.completed))return [];
    return [...new Set(p.completed.filter(id=>FARM_CONTRACTS.some(t=>t.id===id)))];
  }catch{return [];}
}
export function saveFarmProgress(storage,completed){try{storage.setItem(FARM_STORAGE,JSON.stringify({version:1,completed}));return true;}catch{return false;}}
