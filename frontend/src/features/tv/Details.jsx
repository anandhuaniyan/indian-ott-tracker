import React from 'react';
import { Link, useNavigate, useParams, useSearchParams } from 'react-router-dom';
import { queryString } from './api';
import { useTvResource } from './hooks';
import { airDate, safeImage, seasonName, validId, validNumber, withCountry, formatLanguageName } from './presentation';
import { AvailabilityPanel, CountrySelect, DetailPager, ErrorPanel, Loading, Poster, TvFrame } from './components';
import { ProgressControls, WatchlistControl } from './Account';

function Hero({data}) {
  const backdrop=safeImage(data.backdrop_path,'w1280');
  return <div className="movie-page-container tv-hero">{backdrop && <img className="hero-backdrop tv-backdrop" src={backdrop} alt="" width="1280" height="720" decoding="async" onError={e=>{e.currentTarget.hidden=true;}}/>}<div className="detail movie-detail tv-hero-content"><Poster path={data.poster_path} name={data.name} large/><div><p className="eyebrow tv-eyebrow">{data.classification?.anime==='anime'?'Anime series':'Series'} · {data.status || 'Status unknown'}</p><h1>{data.name}</h1>{data.original_name && data.original_name!==data.name && <p className="tv-original">{data.original_name}</p>}<div className="status-grid"><span><small>First Aired</small><strong>{airDate(data.air_date?.value)}</strong></span><span><small>Status</small><strong>{data.status || 'Unknown'}</strong></span>{data.original_language && <span><small>Language</small><strong>{formatLanguageName(data.original_language)}</strong></span>}</div></div></div></div>;
}
function SeasonSelector({id,selected,firstPage}) {
  const resource=useTvResource(`/api/v1/series/${id}/seasons?limit=50`,{page:true}),navigate=useNavigate();
  const [params]=useSearchParams(),country=params.get('country');
  const data=resource.data || firstPage;
  return <section className="tv-section"><h2>Seasons</h2>{resource.error && <ErrorPanel error={resource.error} retry={resource.reload}/>}
    {data?.items.length ? <><label htmlFor="tv-season-select">Choose a season<select id="tv-season-select" value={selected??''} onChange={e=>{if(e.target.value!=='')navigate(withCountry(`/series/${id}/seasons/${e.target.value}`,country));}}><option value="">Choose a season</option>{selected!=null && !data.items.some(s=>s.season_number===Number(selected)) && <option value={selected}>{seasonName(selected)}</option>}{data.items.map(s=><option value={s.season_number} key={s.id} title={s.name}>{seasonName(s.season_number)}</option>)}</select></label><Link to={withCountry(`/series/${id}/seasons`,params.get('country'))}>Browse every season</Link></> : resource.loading ? <Loading label="Loading season choices..."/> : !resource.error ? <p>Season information is not yet available.</p> : null}
  </section>;
}
export function SeriesDetail() {
  const {id}=useParams(),[params,setParams]=useSearchParams(),country=params.get('country')||'IN';
  const resource=useTvResource(validId(id)?`/api/v1/series/${id}?${queryString({country})}`:null);
  const data=resource.data;
  const structured=data?{'@context':'https://schema.org','@type':'TVSeries',name:data.name,description:data.overview || undefined,datePublished:data.air_date?.value || undefined}:null;
  return <TvFrame title={data?.name||'Series details'} canonicalPath={`/series/${id}`} description={data?.overview?.slice(0,160)} image={safeImage(data?.poster_path)} jsonLd={structured}>
    {!validId(id)?<><h1>Series not found</h1><p>Choose a series from the catalogue.</p></>:resource.loading?<Loading/>:resource.error?<><h1>Series details</h1><ErrorPanel error={resource.error} retry={resource.reload}/></>:<>
      <Hero data={data}/><section className="tv-section"><h2>About the series</h2><p>{data.overview||'A description is not yet available.'}</p><ul className="tv-tags">{data.genres.map(g=><li key={g.id}>{g.name}</li>)}</ul>{data.languages.length>0 && <p>Languages: {data.languages.map(l=>formatLanguageName(l)).join(', ')}</p>}</section>
      <CountrySelect value={country} onChange={value=>setParams({country:value})}/><AvailabilityPanel data={data.availability}/>
      <WatchlistControl key={id} seriesId={Number(id)}/><SeasonSelector id={id} firstPage={data.seasons}/><Link className="tv-text-link" to={withCountry(`/series/${id}/seasons`,params.get('country'))}>Browse all seasons and episodes</Link>
      <section className="tv-section"><h2>Ratings</h2>{data.ratings.length?<ul className="tv-ratings">{data.ratings.map(r=><li key={r.source}><strong>{r.source}</strong> {Number(r.score)} / {Number(r.scale_max)}{r.vote_count!=null?` · ${r.vote_count} votes`:''}</li>)}</ul>:<p>No sourced rating is available.</p>}</section>
      <section className="tv-section"><h2>Cast and crew</h2>{data.credits.length?<ul className="tv-credits">{data.credits.map((c,i)=><li key={`${c.person_id}-${i}`}><Link to={`/people/${c.person_id}`}>{c.name}</Link><span>{c.character||c.job||c.credit_type}</span></li>)}</ul>:<p>Credits are not yet available.</p>}</section>
    </>}
  </TvFrame>;
}
export function SeasonList() {
  const {id}=useParams(),[params,setParams]=useSearchParams();
  const resource=useTvResource(validId(id)?`/api/v1/series/${id}/seasons?${queryString({limit:24,cursor:params.get('cursor')})}`:null,{page:true});
  return <TvFrame title="Series seasons" canonicalPath={`/series/${id}/seasons`}><header className="tv-intro"><Link to={withCountry(`/series/${id}`,params.get('country'))}>Back to series</Link><h1>Seasons</h1></header>{!validId(id)?<p>Series not found.</p>:resource.loading?<Loading label="Loading seasons…"/>:resource.error?<ErrorPanel error={resource.error} retry={resource.reload}/>:<><ul className="tv-season-list">{resource.data.items.map(s=><li key={s.id}><Link to={withCountry(`/series/${id}/seasons/${s.season_number}`,params.get('country'))}><h2>{seasonName(s.season_number)}: {s.name}</h2><p>{airDate(s.air_date)} · {s.episode_count_stored} published episode records</p></Link></li>)}</ul>{!resource.data.items.length && <p>No published seasons yet.</p>}<DetailPager data={resource.data} {...{params,setParams}}/></>}</TvFrame>;
}
export function SeasonDetail() {
  const {id,seasonNumber}=useParams(),[params,setParams]=useSearchParams(),spoilers=params.get('spoilers')==='true';
  const valid=validId(id)&&validNumber(seasonNumber),base=`/api/v1/series/${id}/seasons/${seasonNumber}`;
  const resource=useTvResource(valid?base:null),episodes=useTvResource(valid?`${base}/episodes?${queryString({limit:24,cursor:params.get('cursor'),spoilers})}`:null,{page:true});
  const country=params.get('country')||'IN',availability=useTvResource(valid?`/api/v1/series/${id}/availability?${queryString({country,season_number:seasonNumber})}`:null);
  const data=resource.data;
  return <TvFrame title={data?.name||seasonName(seasonNumber)} canonicalPath={`/series/${id}/seasons/${seasonNumber}`} jsonLd={data?{'@context':'https://schema.org','@type':'TVSeason',name:data.name,seasonNumber:Number(seasonNumber),partOfSeries:{'@type':'TVSeries',url:`https://otttracker.in/series/${id}`}}:null}>
    <header className="tv-intro"><Link to={withCountry(`/series/${id}`,params.get('country'))}>Back to series</Link><h1>{seasonName(seasonNumber)}{data?`: ${data.name}`:''}</h1></header>
    {!valid?<p>Season not found.</p>:resource.loading?<Loading label="Loading season…"/>:resource.error?<ErrorPanel error={resource.error} retry={resource.reload}/>:<><p>{data.overview||'A season description is not yet available.'}</p><p>First air date: {airDate(data.air_date)} · {data.episode_count_stored} published records{data.episode_count_reported!=null?` / ${data.episode_count_reported} reported episodes`:''} · {data.completeness.toLowerCase()}</p><SeasonSelector id={id} selected={seasonNumber}/>
      <section className="tv-section"><div className="tv-section-title"><h2>Episodes</h2><label className="tv-check"><input type="checkbox" checked={spoilers} onChange={e=>{const next=new URLSearchParams(params);next.delete('cursor');if(e.target.checked)next.set('spoilers','true');else next.delete('spoilers');setParams(next);}}/>Show episode descriptions (spoilers)</label></div>
        {episodes.loading?<Loading label="Loading episodes…"/>:episodes.error?<ErrorPanel error={episodes.error} retry={episodes.reload}/>:<><ol className="tv-episodes">{episodes.data.items.map(e=><li key={e.id}><span className="tv-episode-number">{e.episode_number}</span><div><h3><Link to={withCountry(`/series/${id}/seasons/${seasonNumber}/episodes/${e.episode_number}`,params.get('country'))}>{e.name}</Link></h3><p>{airDate(e.air_date)}{e.runtime_minutes?` · ${e.runtime_minutes} min`:''}</p>{spoilers&&e.overview&&<p>{e.overview}</p>}</div></li>)}</ol>{!episodes.data.items.length&&<p>No published episodes yet.</p>}<DetailPager data={episodes.data} {...{params,setParams}}/><ProgressControls key={`${id}:${seasonNumber}`} seriesId={Number(id)} episodes={episodes.data.items}/></>}
      </section><CountrySelect value={country} onChange={value=>{const next=new URLSearchParams(params);next.set('country',value);setParams(next);}}/>{availability.error?<ErrorPanel error={availability.error} retry={availability.reload}/>:availability.loading?<p role="status">Checking season availability…</p>:<AvailabilityPanel data={availability.data}/>}</>}
  </TvFrame>;
}
export function EpisodeDetail() {
  const {id,seasonNumber,episodeNumber}=useParams(),[params,setParams]=useSearchParams(),spoilers=params.get('spoilers')==='true',country=params.get('country')||'IN';
  const valid=validId(id)&&validNumber(seasonNumber)&&validNumber(episodeNumber),path=`/api/v1/series/${id}/seasons/${seasonNumber}/episodes/${episodeNumber}`;
  const resource=useTvResource(valid?`${path}?${queryString({country,spoilers})}`:null),data=resource.data;
  return <TvFrame title={data?.name||'Episode details'} canonicalPath={`/series/${id}/seasons/${seasonNumber}/episodes/${episodeNumber}`} jsonLd={data?{'@context':'https://schema.org','@type':'TVEpisode',name:data.name,episodeNumber:Number(episodeNumber),partOfSeries:{'@type':'TVSeries',url:`https://otttracker.in/series/${id}`}}:null}>
    <header className="tv-intro"><Link to={withCountry(`/series/${id}/seasons/${seasonNumber}`,params.get('country'))}>Back to {seasonName(seasonNumber).toLowerCase()}</Link><h1>{data?.name||'Episode details'}</h1></header>{!valid?<p>Episode not found.</p>:resource.loading?<Loading label="Loading episode…"/>:resource.error?<ErrorPanel error={resource.error} retry={resource.reload}/>:<><p>Episode {data.episode_number} · {airDate(data.air_date)}{data.runtime_minutes?` · ${data.runtime_minutes} min`:''}</p><label className="tv-check"><input type="checkbox" checked={spoilers} onChange={e=>{const next=new URLSearchParams(params);if(e.target.checked)next.set('spoilers','true');else next.delete('spoilers');setParams(next);}}/>Show description (spoilers)</label>{spoilers&&<p>{data.overview||'A description is not yet available.'}</p>}<ProgressControls key={data.id} seriesId={Number(id)} episodes={[data]}/><CountrySelect value={country} onChange={value=>setParams({country:value})}/><AvailabilityPanel data={data.availability}/></>}
  </TvFrame>;
}
