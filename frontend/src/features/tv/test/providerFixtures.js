// Synthetic provider/calendar responses, never live platform lookups.
import {catalogueFixture} from './catalogueFixtures.js';
export const providers=[{id:1,name:'Synthetic Netflix',slug:'netflix'},{id:2,name:'Synthetic Prime',slug:'prime-video'},{id:3,name:'Synthetic Empty',slug:'empty'}];
export function providerFixture(raw){
 const u=new URL(raw,'http://localhost'),q=u.searchParams;
 if(u.pathname==='/api/v1/series/calendar/providers')return {status:200,body:{items:providers,next_cursor:null}};
 if(u.pathname!=='/api/v1/series/calendar'||!q.get('provider'))return catalogueFixture(raw);
 const provider=providers.find(p=>p.slug===q.get('provider'));
 if(!provider||q.get('event_type')!=='STREAMING_RELEASE')return {status:422,body:{}};
 const scope=JSON.stringify(['from','to','country','timezone','event_type','provider'].map(k=>q.get(k))),prefix=encodeURIComponent(scope)+':';
 const cursor=q.get('cursor');if(cursor&&(!cursor.startsWith(prefix)||!/^\d+$/.test(cursor.slice(prefix.length))))return {status:422,body:{}};
 const offset=cursor?Number(cursor.slice(prefix.length)):0,limit=Number(q.get('limit')||24);
 const rows=provider.slug==='empty'||q.get('country')==='JP'?[]:Array.from({length:53},(_,i)=>({id:provider.id*1000+i,kind:'STREAMING_RELEASE',country:q.get('country')||'IN',provider_id:provider.id,date:q.get('from'),scheduled_at:null,precision:'DAY',state:'CONFIRMED',series_id:i+1,season_id:null,episode_id:null}));
 return {status:200,body:{items:rows.slice(offset,offset+limit),next_cursor:offset+limit<rows.length?prefix+(offset+limit):null}};
}
