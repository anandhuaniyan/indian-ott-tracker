import React, {useEffect,useState} from 'react';
import { Link, NavLink, useLocation } from 'react-router-dom';
import Seo from '../../components/Seo';
import { safeImage, safeWatchUrl, airDate, withCountry, formatLanguageName } from './presentation';
import { tvSections } from './sections';
import { focusTvResults } from './accessibility';
import { tvAccountEnabled } from './config';

export function SeriesNav() {
  return <>
    <NavLink to="/series" end>All Series</NavLink>
    <NavLink to="/series/discover">Discover</NavLink>
    <NavLink to="/series/ott">OTT</NavLink>
    <NavLink to="/series/calendar">OTT Calendar</NavLink>
    <NavLink to="/anime">Anime</NavLink>
    {tvAccountEnabled() && <NavLink to="/account/series">Watchlist</NavLink>}
  </>;
}

export function TvFrame({ children, title, description, canonicalPath, jsonLd, image, noindex = false, analyticsReady = true }) {
  return <main className="tv-feature"><Seo title={title} description={description || 'Explore series, seasons, episodes and region-specific streaming information.'}
    canonicalPath={canonicalPath} jsonLd={jsonLd} image={image} noindex={noindex} analyticsReady={analyticsReady}/>
    {children}
  </main>;
}
export function Loading({ label = 'Loading series…', announce = true }) {
  return <section className="tv-loading" role={announce?'status':undefined} aria-live={announce?'polite':undefined}><p>{label}</p><div className="tv-skeletons" aria-hidden="true">{[1,2,3,4].map(n => <div key={n}/>)}</div></section>;
}

// Keep previous cursors on the entry they belong to. POP restores that entry;
// a fresh deep link has no invented predecessor, and a changed scope cannot use it.
export function DetailPager({data,params,setParams}) {
  const location=useLocation(),scopeParams=new URLSearchParams(params);
  scopeParams.delete('cursor');scopeParams.sort();
  const scope=`${location.pathname}?${scopeParams}`,trail=location.state?.tvCursorTrail;
  const history=trail?.scope===scope && Array.isArray(trail.previous) && trail.previous.every(v=>typeof v==='string') ? trail.previous : [];
  const page=(cursor,previous)=>{
    focusTvResults();
    const next=new URLSearchParams(params);if(cursor)next.set('cursor',cursor);else next.delete('cursor');
    setParams(next,{state:{...location.state,tvCursorTrail:{scope,previous}}});
  };
  return <CursorControls next={data.next_cursor} previous={history.length>0}
    onNext={()=>page(data.next_cursor,[...history,params.get('cursor')||''])}
    onPrevious={()=>page(history.at(-1),history.slice(0,-1))}/>;
}
export function ErrorPanel({ error, retry }) {
  return <section className="tv-message" role="alert"><h2>{error?.status === 404 ? 'Not available' : 'Unable to continue'}</h2><p>{error?.message || 'Please retry.'}</p>{retry && <button type="button" onClick={()=>{focusTvResults();retry();}}>Retry</button>}</section>;
}
export function Poster({ path, name, large = false }) {
  const src = safeImage(path),[failed,setFailed]=useState(false);
  useEffect(()=>setFailed(false),[src]);
  return src && !failed ? <img className="tv-poster" src={src} alt={`${name} poster`} width="300" height="450" loading={large ? 'eager' : 'lazy'} decoding="async" onError={()=>setFailed(true)}/>
    : <div className="tv-poster tv-no-poster" role="img" aria-label={`Poster unavailable for ${name}`}>No poster available</div>;
}
export function SeriesGrid({ items, country, incomplete = false, searchQuery = '' }) {
  const requestHref = searchQuery
    ? `/request-series?${new URLSearchParams({ title: searchQuery })}`
    : '/request-series';
  return items.length ? <ul className="grid tv-grid">{items.map(item => <li key={item.id}><Link className="card tv-card" to={withCountry(`/series/${item.id}`,country)}>
    <Poster path={item.poster_path} name={item.name}/><div className="tv-card-copy"><span className="eyebrow tv-eyebrow">{item.classification?.anime === 'anime' ? 'Anime series' : 'Series'}</span><h2>{item.name}</h2><p>{item.air_date?.value ? airDate(item.air_date.value) : 'First air date unconfirmed'}</p>{item.original_language && <p>Original language: {formatLanguageName(item.original_language)}</p>}</div>
  </Link></li>)}</ul> : <div className="empty tv-message"><h2>{incomplete ? 'No usable series records on this page' : 'No series found'}</h2><p>{incomplete ? 'Reload the results or try another page.' : "Try a different title or fewer filters. Can't find the series? Request it."}</p>{!incomplete && <Link className="button-link tv-request-cta" to={requestHref}>Request a Series</Link>}</div>;
}
export function PartialResponseNotice({data,retry,label='Reload results',announce=false}) {
  const issues=data?.response_issues;
  if (!issues || !issues.omitted && !issues.adjusted) return null;
  const reload=()=>{
    const target=document.getElementById('tv-results-heading')||document.querySelector('.tv-feature');
    focusTvResults();retry();
    // WebKit can reset focus after removing a keyboard-activated native button.
    // Restore only a still-connected target, and never override a user's move.
    requestAnimationFrame(()=>{if(target?.isConnected&&document.activeElement===document.body)target.focus({preventScroll:true});});
  };
  return <section className="tv-message" aria-label="Incomplete catalogue information">
    <p role={announce?'status':undefined}>Some catalogue information could not be displayed. {issues.omitted} records omitted; {issues.adjusted} records have unconfirmed fields.</p>
    <button type="button" onClick={reload}>{label}</button>
  </section>;
}
export function CursorControls({ next, previous, onNext, onPrevious }) {
  return <nav className="tv-pagination" aria-label="Result pages"><button type="button" disabled={!previous} onClick={onPrevious}>Previous page</button><button type="button" disabled={!next} onClick={onNext}>Next page</button></nav>;
}
export function CountrySelect({ value, onChange, id = 'tv-country', allowAll = false }) {
  return <label htmlFor={id}>Availability country<select id={id} value={value} onChange={e => onChange(e.target.value)}>
    {allowAll&&<option value="ALL">All Countries</option>}
    {[['IN','India'],['SG','Singapore'],['US','United States'],['GB','United Kingdom'],['CA','Canada'],['AU','Australia'],['JP','Japan'],['KR','South Korea']].map(([code,name]) => <option key={code} value={code}>{name}</option>)}
  </select></label>;
}
export function AvailabilityPanel({ data }) {
  const offers = data?.offers || [];
  const labels = {available_now:'Available Now',coming_soon:'Upcoming',expired:'Expired',unknown:'Unknown availability'};
  return <section className="tv-section availability-section" aria-labelledby="tv-availability"><div className="tv-section-title"><h2 id="tv-availability">Where to watch</h2><span className={`ott-confidence verified tv-badge`}>{data?.country || 'Country unknown'}</span></div>
    <p>{({ SERIES_ONLY:'Series-level listing; individual seasons and episodes are not confirmed.', SEASON_ONLY:'Availability is scoped to this season only.', EPISODE_ONLY:'Availability is scoped to this episode only.' })[data?.coverage] || 'Coverage is unknown.'}</p>
    {data?.availability_status && <p>Current availability: {labels[data.availability_status] || labels.unknown}</p>}
    {!offers.length ? <p className="empty">No verified streaming information is available for this selection.</p> : <ul className="tv-offers">{offers.map((offer,index) => {
      const status = offer.availability_status || (data?.availability_status ? 'unknown' : offer.state === 'PRESENT' ? 'available_now' : 'unknown');
      const link = status === 'available_now' && (!data?.availability_status || data.availability_status === 'available_now') && safeWatchUrl(offer.watch_url);
      const confidence = offer.confidence?.platform;
      return <li key={offer.id || index}><div><h3>{offer.provider?.name || 'Provider not identified'}</h3><p>{offer.offer_type?.toLowerCase().replaceAll('_',' ')} · {offer.state === 'ABSENT' ? 'Recorded absent' : offer.availability_status ? labels[status] || labels.unknown : offer.state === 'PRESENT' && !data?.availability_status ? 'Recorded present' : labels.unknown}</p>
        <p>{Number(confidence) > 0 ? `Platform confidence: ${confidence}/100` : 'Independent verification not supplied'}</p><p>Last checked: {offer.checked_at ? airDate(offer.checked_at.slice(0,10)) : 'Unknown'}</p></div>
        {link && <a className="button-link" href={link} target="_blank" rel="noopener noreferrer">View supplied listing<span className="tv-sr-only"> (opens in a new tab)</span></a>}</li>;
    })}</ul>}
    {offers.length > 0 && <p className="tv-muted">Source attribution: JustWatch via TMDB where supplied. Confirm the current offer on the linked listing; a check date is not a streaming premiere date.</p>}
  </section>;
}
