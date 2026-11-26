// Synthetic original-language catalogue; codes/labels are data, not UI constants.
import {providerFixture} from './providerFixtures.js';
export const languages=[{code:'ml',name:'Malayalam'},{code:'ta',name:'Tamil'},{code:'te',name:'Telugu'},{code:'hi',name:'Hindi'},{code:'kn',name:'Kannada'},{code:'en',name:'English'},{code:'de',name:'German'},{code:'ja',name:'Japanese'},{code:'yue',name:'Cantonese'}];
export function languageFixture(raw){
 const u=new URL(raw,'http://localhost'),q=u.searchParams;
 if(u.pathname==='/api/v1/series/calendar/languages')return {status:200,body:{items:languages,next_cursor:null}};
 if(u.pathname!=='/api/v1/series/calendar'||!q.get('language'))return providerFixture(raw);
 const language=q.get('language').trim().toLowerCase();if(!languages.some(l=>l.code===language))return {status:422,body:{}};
 if(q.get('provider')&&q.get('event_type')!=='STREAMING_RELEASE')return {status:422,body:{}};
 const scope=JSON.stringify(['from','to','country','timezone','event_type','provider','language'].map(k=>q.get(k))),prefix=encodeURIComponent(scope)+':';
 const cursor=q.get('cursor');if(cursor&&(!cursor.startsWith(prefix)||!/^\d+$/.test(cursor.slice(prefix.length))))return {status:422,body:{}};
 const offset=cursor?Number(cursor.slice(prefix.length)):0,limit=Number(q.get('limit')||24),pid=q.get('provider')==='prime-video'?2:1;
 const rows=language==='yue'||q.get('country')==='JP'||q.get('provider')==='empty'?[]:Array.from({length:53},(_,i)=>({id:10000+languages.findIndex(l=>l.code===language)*100+i,kind:q.get('event_type')||'EPISODE_AIR',country:q.get('event_type')==='STREAMING_RELEASE'?(q.get('country')==='ALL'?(i%2?'SG':'IN'):(q.get('country')||'IN')):'ZZ',provider_id:q.get('provider')?pid:null,date:q.get('from'),scheduled_at:null,precision:'DAY',state:'CONFIRMED',series_id:i+1,season_id:null,episode_id:null}));
 return {status:200,body:{items:rows.slice(offset,offset+limit),next_cursor:offset+limit<rows.length?prefix+(offset+limit):null}};
}
