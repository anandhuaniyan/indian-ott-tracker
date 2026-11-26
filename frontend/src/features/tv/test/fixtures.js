// Synthetic test-only fixtures. No production catalogue or publisher data.
export const summary={id:1,kind:'series',name:'Night River',original_name:'Nadi',canonical_path:'/series/1',original_language:'ml',status:'Returning Series',poster_path:'/media/tv-qa-poster.svg',backdrop_path:'/media/tv-qa-backdrop.svg',air_date:{value:'2026-01-01',precision:'DAY'},classification:{anime:'UNKNOWN',distribution:['web_original']}};
export const anime={...summary,id:2,name:'Sky Lantern',canonical_path:'/series/2',classification:{anime:'anime',distribution:[]}};
export const season={id:10,season_number:0,name:'Stories before dawn',air_date:'2026-01-01',episode_count_reported:2,episode_count_stored:2,completeness:'PARTIAL',overview:'Two stories introduce the world of Night River.'};
export const episode={id:100,episode_number:1,name:'A quiet arrival',air_date:'2026-10-24',runtime_minutes:30,overview:null};
export const availability={country:'IN',coverage:'SERIES_ONLY',state:'PRESENT',checked_at:'2026-10-24T00:00:00Z',offers:[{id:1,provider:{id:1,name:'Fixture Streaming',slug:'fixture'},offer_type:'SUBSCRIPTION',state:'PRESENT',checked_at:'2026-10-24T00:00:00Z',link_kind:'TMDB_AVAILABILITY',watch_url:'https://www.themoviedb.org/tv/1/watch',confidence:{identity:0,platform:0,date:0}}]};
export const detail={...summary,overview:'Along a river that connects two towns, a new friendship changes a familiar world. A synthetic story for isolated interface testing.',genres:[{id:1,name:'Drama',slug:'drama'}],languages:['ml'],credits:[{person_id:1,name:'Fixture Actor',credit_type:'cast',character:'Maya',job:null}],ratings:[{source:'TMDB',score:8,scale_max:10,vote_count:12,checked_at:'2026-10-24T00:00:00Z'}],images:[],seasons:{items:[season],next_cursor:null},availability};
export function fixtureFor(url,options={}) {
  const u=new URL(url,'http://localhost'),p=u.pathname;
  if(p==='/api/v1/series' || p==='/api/v1/anime')return {items:[p.endsWith('anime')?anime:summary],next_cursor:null};
  if(p==='/api/v1/series/calendar/languages')return {items:[{code:'ml',name:'Malayalam'},{code:'en',name:'English'}],next_cursor:null};
  if(p==='/api/v1/series/calendar/providers')return {items:[{id:1,name:'Fixture Streaming',slug:'fixture'}],next_cursor:null};
  if(p==='/api/v1/series/calendar')return {items:[{id:1,kind:'EPISODE_AIR',country:'ZZ',provider_id:null,date:'2026-10-24',scheduled_at:null,precision:'DAY',state:'CONFIRMED',series_id:1,episode_id:100,season_id:10}],next_cursor:null};
  if(p==='/api/v1/series/1')return {...detail,availability:u.searchParams.get('country')==='US'?{country:'US',coverage:'SERIES_ONLY',state:'UNKNOWN',offers:[],checked_at:null}:availability};
  if(p==='/api/v1/series/1/seasons')return {items:[season],next_cursor:null};
  if(p==='/api/v1/series/1/seasons/0')return {...season,episodes:{items:[episode],next_cursor:null}};
  if(p==='/api/v1/series/1/seasons/0/episodes')return {items:[{...episode,overview:u.searchParams.get('spoilers')==='true'?'A spoiler from the fixture story.':null}],next_cursor:null};
  if(p==='/api/v1/series/1/seasons/0/episodes/1')return {...episode,overview:u.searchParams.get('spoilers')==='true'?'A spoiler from the fixture story.':null,credits:[],release_events:[],availability:{...availability,coverage:'EPISODE_ONLY',offers:[]}};
  if(p==='/api/v1/series/1/availability')return {...availability,coverage:'SEASON_ONLY',offers:[]};
  if(p==='/api/v1/me/series/watchlist')return {items:[],next_cursor:null};
  if(p==='/api/v1/me/series/1/progress')return {items:[{episode_id:100,watched:false,completed_at:null,revision:0}],next_cursor:null};
  if(options.method && options.method!=='GET')return {};
  throw new Error(`Unhandled fixture: ${p}`);
}
