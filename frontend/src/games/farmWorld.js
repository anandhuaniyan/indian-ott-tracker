// World navigation only: movement never changes days, currency or scoring.
export const WORLD={cols:36,rows:26,tile:32};
export const FARM_DESTINATIONS=[
 {name:'Growing beds',position:{x:9,y:8}},
 {name:'Village market',position:{x:27,y:11}},
 {name:'Orchard walk',position:{x:23,y:21}},
 {name:'Riverside',position:{x:31,y:19}},
];
export const FARM_BEDS=Array.from({length:9},(_,i)=>({x:3+(i%3)*5,y:6+Math.floor(i/3)*4,w:3,h:2,stand:{x:4+(i%3)*5,y:8+Math.floor(i/3)*4}}));
export const FARM_START={x:9,y:4};
export function walkable({x,y}){
 if(!Number.isInteger(x)||!Number.isInteger(y)||x<1||x>=WORLD.cols-1||y<1||y>=WORLD.rows-1)return false;
 if(x>=2&&x<=6&&y<=3)return false; // Barn.
 if(x>=15&&x<=18&&y>=2&&y<=4)return false; // Pond.
 if(FARM_BEDS.some(b=>x>=b.x&&x<b.x+b.w&&y>=b.y&&y<b.y+b.h))return false;
 if(x>=32&&y<=17)return false; // River bank; southern footpath stays accessible.
 if(x>=22&&x<=32&&y>=4&&y<=7)return false; // Market stalls.
 if(x>=21&&x<=28&&y>=16&&y<=18)return false; // Orchard tree rows.
 if(x>=2&&x<=7&&y>=19&&y<=22)return false; // Sheep enclosure.
 if(x>=25&&x<=26&&y>=10&&y<=11)return false; // Market fountain.
 if(x>=11&&x<=12&&y>=2&&y<=3)return false; // Farm well.
 return true;
}
export function farmPath(start,end){
 if(!walkable(start)||!walkable(end))return null;
 const key=p=>p.x+','+p.y,queue=[start],parent=new Map([[key(start),null]]);
 for(let head=0;head<queue.length;head++){
  const p=queue[head];if(key(p)===key(end)){const route=[];let q=p;while(parent.get(key(q))!==null){route.unshift(q);q=parent.get(key(q));}return route;}
  for(const [dx,dy]of [[0,1],[1,0],[0,-1],[-1,0]]){const n={x:p.x+dx,y:p.y+dy};if(walkable(n)&&!parent.has(key(n))){parent.set(key(n),p);queue.push(n);}}
 }
 return null;
}
export function nearbyBed(position){return FARM_BEDS.findIndex(b=>Math.abs(b.stand.x-position.x)+Math.abs(b.stand.y-position.y)<=1);}
