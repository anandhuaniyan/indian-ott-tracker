// Synthetic UI fixtures; not a substitute for backend evidence predicates.
import {catalogueFixture} from './catalogueFixtures.js';
import {detail} from './fixtures.js';
export function discoveryFixture(raw){
 const u=new URL(raw,'http://localhost'),q=u.searchParams,series=u.pathname==='/api/v1/series';
 if(!series&&u.pathname!=='/api/v1/discover')return catalogueFixture(raw);
 if(series&&!q.get('availability_status'))return catalogueFixture(raw);
 const country=(q.get('country')||'IN').trim().toUpperCase(),status=(q.get('availability_status')||'unknown').trim().toLowerCase().replaceAll('-','_');
 if(!series&&status==='expired')return {status:422,body:{detail:'Movie expiration evidence is not available'}};
 if(!['available_now','coming_soon','expired','unknown'].includes(status))return {status:422,body:{}};
 const state=JSON.stringify(['country','availability_status','provider','platform','language','sort'].map(k=>q.get(k)||'')),prefix=encodeURIComponent(state)+':';
 let page=Number(q.get('page')||1),cursor=q.get('cursor');
 if(cursor){if(!cursor.startsWith(prefix))return {status:422,body:{}};page=Number(cursor.slice(prefix.length));}
 const count=(!series&&status==='expired')||country==='JP'?0:55,start=(page-1)*24;
 const items=Array.from({length:Math.min(24,Math.max(0,count-start))},(_,i)=>{
  const id=start+i+1,label=`${country} ${status} ${String(id).padStart(3,'0')}`;
  return series?{...detail,id,name:label,canonical_path:`/series/${id}`}:{id,title:label,language:q.get('language')||'ml',poster_path:null,genres:[],ott_platforms:[],availability_country:country};
 });
 return {status:200,body:{items,next_cursor:page*24<count?prefix+(page+1):null,previous_cursor:page>1?prefix+(page-1):null,total:count,page,page_size:24,pages:Math.ceil(count/24),filters:{languages:[{code:'ml',name:'Malayalam',group:'indian'},{code:'en',name:'English',group:'international'}],language_groups:[],platforms:['Fixture Provider'],genres:[],roles:[]}}};
}
