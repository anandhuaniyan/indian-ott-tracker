// Synthetic catalogue/calendar only; filtering models existing UI capabilities.
import {detail} from './fixtures.js';
import {routeFixture} from './routeFixtures.js';
const name=id=>`Catalogue ${String(id).padStart(4,'0')}`;
const rows=Array.from({length:2500},(_,i)=>({...detail,id:i+1,name:name(i+1),canonical_path:`/series/${i+1}`,
  original_language:(i+1)%2?'ml':'en',year:(i+1)%2?2026:2025,
  genre:(i+1)%2?'drama':'mystery',provider:(i+1)%3===1?'netflix':'prime-video',
  territory:(i+1)%4?'IN':'US',anime:(i+1)%5===1,web:(i+1)%7===1}));
function hash(value){let n=0;for(const c of value)n=(Math.imul(n,31)+c.charCodeAt(0))>>>0;return n.toString(36);}
function page(items,u,scope){
  const prefix=`${scope}-`,cursor=u.searchParams.get('cursor'),limit=Number(u.searchParams.get('limit')||24);
  let offset=0;if(cursor){if(!cursor.startsWith(prefix)||!/^\d+$/.test(cursor.slice(prefix.length)))return {status:422,body:{}};offset=Number(cursor.slice(prefix.length));if(!Number.isSafeInteger(offset)||offset>=items.length)return {status:422,body:{}};}
  return {status:200,body:{items:items.slice(offset,offset+limit),next_cursor:offset+limit<items.length?prefix+(offset+limit):null}};
}
export function catalogueFixture(raw){
 const u=new URL(raw,'http://localhost'),p=u.pathname,q=u.searchParams;
 if(p==='/api/v1/series'||p==='/api/v1/anime'){
  const f=Object.fromEntries(['q','country','language','genre','year','provider','classification','distribution','status','sort'].map(k=>[k,q.get(k)||'']));
  f.country||='IN';f.sort||='relevance';if(p.endsWith('/anime'))f.classification='anime';
  const filtered=rows.filter(r=>(!f.q||r.name.toLowerCase().includes(f.q.toLowerCase()))&&(!f.language||r.original_language===f.language)&&(!f.genre||r.genre===f.genre)&&(!f.year||r.year===Number(f.year))&&(!f.provider||(r.provider===f.provider&&r.territory===f.country))&&(!f.classification||r.anime)&&(!f.distribution||r.web));
  return page(filtered,u,'c'+hash(JSON.stringify(f)));
 }
 if(p==='/api/v1/series/calendar'){
  const f=Object.fromEntries(['from','to','country','timezone','event_type'].map(k=>[k,q.get(k)||'']));
  f.country||='IN';f.event_type||='EPISODE_AIR';f.timezone||='Asia/Kolkata';
  const items=f.country==='JP'?[]:Array.from({length:65},(_,i)=>({id:i+1,kind:f.event_type,country:f.event_type==='STREAMING_RELEASE'?f.country:'ZZ',provider_id:null,date:f.from,scheduled_at:null,precision:'DAY',state:'CONFIRMED',series_id:Math.floor(i/2)+1,episode_id:i+1,season_id:1}));
  return page(items,u,'k'+hash(JSON.stringify(f)));
 }
 const match=p.match(/^\/api\/v1\/series\/(\d+)$/);if(match){const id=Number(match[1]);return {status:200,body:{...detail,id,name:name(id)}};}
 return routeFixture(raw);
}
