// Generated synthetic catalogue for route isolation; never external/provider data.
import {detail,season,episode,availability,fixtureFor} from './fixtures.js';
export const episodeTitle=(id,s,n)=>`Series ${id} season ${s} episode ${n}`;
const count=s=>s===3?0:s===4?1:s===5?300:72;
const seasonRow=(id,s)=>({...season,id:id*1000+s,season_number:s,name:`Series ${id} season ${s}`,episode_count_reported:count(s),episode_count_stored:count(s)});
const episodeRow=(id,s,n,spoilers)=>({...episode,id:id*100000+s*1000+n,episode_number:n,name:episodeTitle(id,s,n),overview:spoilers?`SECRET ${id}/${s}/${n}`:null});
function page(rows,limit,cursor,prefix){
  let offset=0;
  if(cursor){if(!cursor.startsWith(prefix))return {status:422,body:{detail:'Invalid or mismatched cursor'}};const v=cursor.slice(prefix.length);if(!/^\d+$/.test(v))return {status:422,body:{}};offset=Number(v);if(!Number.isSafeInteger(offset)||offset<0||offset>=rows.length)return {status:422,body:{}};}
  return {status:200,body:{items:rows.slice(offset,offset+limit),next_cursor:offset+limit<rows.length?prefix+(offset+limit):null}};
}
export function routeFixture(raw){
  const u=new URL(raw,'http://localhost'),p=u.pathname,limit=Number(u.searchParams.get('limit')||24),cursor=u.searchParams.get('cursor'),spoilers=u.searchParams.get('spoilers')==='true';
  let m;
  if((m=p.match(/^\/api\/v1\/series\/(\d+)\/seasons\/(\d+)\/episodes\/(\d+)$/))){const [,id,s,n]=m.map(Number);return {status:200,body:{...episodeRow(id,s,n,spoilers),availability:{...availability,offers:[]},credits:[],release_events:[]}};}
  if((m=p.match(/^\/api\/v1\/series\/(\d+)\/seasons\/(\d+)\/episodes$/))){const id=Number(m[1]),s=Number(m[2]);return page(Array.from({length:count(s)},(_,i)=>episodeRow(id,s,i+1,spoilers)),limit,cursor,`e-${id}-${s}-${spoilers?1:0}-`);}
  if((m=p.match(/^\/api\/v1\/series\/(\d+)\/seasons\/(\d+)$/)))return {status:200,body:seasonRow(Number(m[1]),Number(m[2]))};
  if((m=p.match(/^\/api\/v1\/series\/(\d+)\/seasons$/))){const id=Number(m[1]);return page(Array.from({length:60},(_,i)=>seasonRow(id,i)),limit,cursor,`s-${id}-`);}
  if((m=p.match(/^\/api\/v1\/series\/(\d+)$/))){const id=Number(m[1]);return {status:200,body:{...detail,id,name:`Series ${id}`,seasons:{items:[seasonRow(id,1),seasonRow(id,2)],next_cursor:null}}};}
  if(/\/availability$/.test(p))return {status:200,body:{...availability,offers:[]}};
  try{return {status:200,body:fixtureFor(raw)};}catch{return {status:404,body:{detail:'Synthetic route not found'}};}
}
