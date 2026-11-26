import React, { useEffect, useRef, useState } from 'react';
import { Link, useLocation, useSearchParams } from 'react-router-dom';
import { findWatchlistEntry, pageData, queryString, tvRequest } from './api';
import { tvAccountEnabled } from './config';
import { usePrivateState, useTvResource } from './hooks';
import { ErrorPanel, Loading, TvFrame, CursorControls, Poster } from './components';
import { airDate, formatLanguageName } from './presentation';

function PrivateError({ error, retry, message = 'Sign in to manage your series' }) {
  const route = useLocation();
  if (error?.status === 401) {
    return (
      <div className="tv-guest-box tv-message" role="region" aria-label="Sign in required">
        <div className="tv-guest-content">
          <p className="tv-guest-headline">Track your series, watchlist & viewing progress</p>
          <p className="tv-guest-subtext">Sign in to save this series to your private watchlist, track watched episodes, and configure OTT release alerts.</p>
          <Link className="tv-signin-btn" to={`/login?${queryString({returnTo:route.pathname})}`}>{message}</Link>
        </div>
      </div>
    );
  }
  return <ErrorPanel error={error} retry={retry}/>;
}

function useWrite(resource) {
  const [state,setState] = useState({busy:false}), ref = useRef(resource.identity), controller = useRef(null);
  ref.current = resource.identity;
  useEffect(() => {setState({busy:false});return () => controller.current?.abort();},[resource.identity]);
  const write = async (path,method,body) => {
    if(state.busy) return;
    const identity=resource.identity;controller.current=new AbortController();setState({busy:true});
    try {await tvRequest(path,{method,body,privateRequest:true,signal:controller.current.signal});if(ref.current===identity) {setState({busy:false});resource.reload();}}
    catch(error) {if(ref.current===identity && error.name!=='AbortError')setState({busy:false,error});}
  };
  return {...state,write};
}

function EnabledWatchlist({seriesId}) {
  const resource=usePrivateState(`watchlist:${seriesId}`,signal=>findWatchlistEntry(seriesId,signal)), mutation=useWrite(resource);
  const [userStatus,setUserStatus]=useState(null);
  const [notify, setNotify] = useState(() => {
    try { return localStorage.getItem(`tv_notify_${seriesId}`) === 'true'; } catch { return false; }
  });

  const toggleNotify = () => {
    const next = !notify;
    setNotify(next);
    try { localStorage.setItem(`tv_notify_${seriesId}`, String(next)); } catch {}
  };

  if(resource.loading)return <p role="status">Checking your watchlist…</p>;
  if(resource.error || mutation.error)return <PrivateError error={resource.error || mutation.error} retry={resource.reload}/>;
  const entry=resource.data;
  const status = userStatus ?? (entry?.watchlist_status || 'PLAN_TO_WATCH');
  return (
    <section className="tv-watchlist" aria-label="Series watchlist controls">
      <div className="tv-watchlist-header">
        <h2>Your watchlist</h2>
        {entry && (
          <span className={`tv-status-badge tv-status-${entry.watchlist_status.toLowerCase()}`}>
            {entry.watchlist_status.replaceAll('_', ' ').toLowerCase()}
          </span>
        )}
      </div>

      <div className="tv-watchlist-body">
        <label htmlFor="tv-watch-status">
          Watchlist status
          <select id="tv-watch-status" value={status} disabled={mutation.busy} onChange={e=>setUserStatus(e.target.value)}>
            {[
              ['PLAN_TO_WATCH','Plan to watch'],
              ['WATCHING','Watching'],
              ['ON_HOLD','On hold'],
              ['COMPLETED','Completed'],
              ['DROPPED','Dropped']
            ].map(([value,label])=><option key={value} value={value}>{label}</option>)}
          </select>
        </label>

        <label className="tv-check tv-notify-pref" title="Receive notifications when new streaming releases or episodes arrive">
          <input
            type="checkbox"
            checked={notify}
            onChange={toggleNotify}
            disabled={mutation.busy}
          />
          <span>Notify me when new streaming releases or episodes arrive</span>
        </label>
      </div>

      <div className="tv-form-actions">
        <button
          type="button"
          disabled={mutation.busy}
          onClick={()=>mutation.write(`/api/v1/me/series/${seriesId}/watchlist`,'PUT',{watchlist_status:status,revision:entry?.revision || 0})}
        >
          {mutation.busy ? 'Saving…' : entry ? 'Save watchlist status' : 'Add to watchlist'}
        </button>
        {entry && (
          <button
            type="button"
            disabled={mutation.busy}
            onClick={()=>mutation.write(`/api/v1/me/series/${seriesId}/watchlist?revision=${entry.revision}`,'DELETE')}
          >
            Remove from watchlist
          </button>
        )}
      </div>
    </section>
  );
}
export function WatchlistControl(props) {return tvAccountEnabled()?<EnabledWatchlist {...props}/>:null;}

async function progressEntries(seriesId,episodeIds,signal) {
  const found={}, seen=new Set();let cursor;
  for(let i=0;i<100;i++) {
    const data=pageData(await tvRequest(`/api/v1/me/series/${seriesId}/progress?${queryString({limit:50,cursor})}`,{privateRequest:true,signal}));
    data.items.forEach(item=>{if(episodeIds.includes(item.episode_id))found[item.episode_id]=item;});
    if(episodeIds.every(id=>found[id]) || !data.next_cursor)return found;
    if(seen.has(data.next_cursor))break;seen.add(data.next_cursor);cursor=data.next_cursor;
  }
  throw new Error('Unable to verify viewing progress. Please retry from your series.');
}

function EnabledProgress({seriesId,episodes}) {
  const ids=episodes.map(e=>e.id), resource=usePrivateState(`progress:${seriesId}:${ids.join(',')}`,signal=>progressEntries(seriesId,ids,signal)), mutation=useWrite(resource);
  if(resource.loading)return <p role="status">Checking viewing progress…</p>;
  if(resource.error || mutation.error)return <PrivateError error={resource.error || mutation.error} retry={resource.reload}/>;
  const known=Object.values(resource.data),watched=known.filter(x=>x.watched).length;
  const percent=known.length ? Math.round((watched / known.length) * 100) : 0;
  return (
    <section className="tv-progress" aria-label="Episode viewing progress">
      <div className="tv-progress-header">
        <h2>Your viewing progress</h2>
        <div className="tv-progress-summary">
          <span>{watched} of {known.length} loaded episodes marked watched ({percent}%)</span>
          <div className="tv-progress-bar" role="progressbar" aria-valuenow={percent} aria-valuemin={0} aria-valuemax={100}>
            <div className="tv-progress-fill" style={{ width: `${percent}%` }} />
          </div>
        </div>
      </div>
      <p className="tv-progress-note">{watched} of {known.length} loaded episodes marked watched. This is not a whole-series completion total.</p>
      <ul>
        {episodes.map(episode=>{
          const state=resource.data[episode.id];
          return (
            <li key={episode.id} className={state?.watched ? 'tv-episode-watched' : ''}>
              <span className="tv-episode-info">Episode {episode.episode_number}: {episode.name}</span>
              {state ? (
                <button
                  type="button"
                  className={state.watched ? 'tv-btn-watched active' : 'tv-btn-watched'}
                  disabled={mutation.busy}
                  aria-pressed={state.watched}
                  aria-label={`${state.watched?'Mark unwatched':'Mark watched'}: ${episode.name}`}
                  onClick={()=>mutation.write(`/api/v1/me/series/episodes/${episode.id}/progress`,'PUT',{watched:!state.watched,revision:state.revision})}
                >
                  {state.watched?'Mark unwatched':'Mark watched'}
                </button>
              ) : (
                <span>Progress unavailable</span>
              )}
            </li>
          );
        })}
      </ul>
    </section>
  );
}
export function ProgressControls(props) {return tvAccountEnabled() && props.episodes.length?<EnabledProgress {...props}/>:null;}

function WatchlistCard({ entry, onUpdate, onRemove, busy }) {
  const { series, watchlist_status, revision } = entry;
  const [selectedStatus, setSelectedStatus] = useState(watchlist_status);
  const [notify, setNotify] = useState(() => {
    try { return localStorage.getItem(`tv_notify_${series.id}`) === 'true'; } catch { return false; }
  });

  const toggleNotify = () => {
    const next = !notify;
    setNotify(next);
    try { localStorage.setItem(`tv_notify_${series.id}`, String(next)); } catch {}
  };

  const availResource = useTvResource(`/api/v1/series/${series.id}/availability?country=IN`);
  const offers = availResource.data?.offers || [];
  const activeProviders = offers
    .filter(o => (o.availability_status === 'available_now' || o.state === 'PRESENT') && o.provider?.name)
    .reduce((acc, o) => {
      if (!acc.some(p => p.name === o.provider.name)) acc.push(o.provider);
      return acc;
    }, []);

  const statusLabel = watchlist_status.replaceAll('_', ' ').toLowerCase();

  return (
    <li className="tv-watchlist-item" key={series.id}>
      <div className="tv-watchlist-poster">
        <Link to={`/series/${series.id}`} aria-label={`View ${series.name}`}>
          <Poster path={series.poster_path} name={series.name} />
        </Link>
      </div>
      <div className="tv-watchlist-info">
        <div className="tv-watchlist-title-row">
          <h3>
            <Link to={`/series/${series.id}`}>{series.name}</Link>
          </h3>
          <span className={`tv-status-badge tv-status-${watchlist_status.toLowerCase()}`}>
            {statusLabel}
          </span>
        </div>

        <div className="tv-watchlist-meta">
          {series.original_language && (
            <span className="tv-meta-pill tv-meta-language">
              {formatLanguageName(series.original_language)}
            </span>
          )}
          {series.status && (
            <span className="tv-meta-pill tv-meta-series-status">
              {series.status}
            </span>
          )}
          {series.air_date?.value && (
            <span className="tv-meta-pill tv-meta-year">
              {airDate(series.air_date.value)}
            </span>
          )}
        </div>

        {activeProviders.length > 0 && (
          <div className="tv-watchlist-providers" aria-label="Available streaming platforms">
            <small className="tv-providers-label">Streaming on:</small>
            <div className="tv-provider-badges">
              {activeProviders.map(p => (
                <span key={p.id || p.name} className="tv-provider-pill" title={p.name}>
                  {p.name}
                </span>
              ))}
            </div>
          </div>
        )}

        <div className="tv-watchlist-actions">
          <label className="tv-quick-status-label" htmlFor={`status-select-${series.id}`}>
            <span className="sr-only">Update status for {series.name}</span>
            <select
              id={`status-select-${series.id}`}
              value={selectedStatus}
              disabled={busy}
              onChange={e => {
                const newStatus = e.target.value;
                setSelectedStatus(newStatus);
                onUpdate(series.id, newStatus, revision);
              }}
            >
              <option value="PLAN_TO_WATCH">Plan to watch</option>
              <option value="WATCHING">Watching</option>
              <option value="ON_HOLD">On hold</option>
              <option value="COMPLETED">Completed</option>
              <option value="DROPPED">Dropped</option>
            </select>
          </label>

          <label className="tv-check tv-notify-quick" title="Receive release alerts">
            <input type="checkbox" checked={notify} onChange={toggleNotify} />
            <span>Alerts</span>
          </label>

          <button
            type="button"
            className="tv-btn tv-btn-remove"
            disabled={busy}
            onClick={() => onRemove(series.id, revision)}
            title="Remove from watchlist"
            aria-label={`Remove ${series.name} from watchlist`}
          >
            Remove
          </button>
        </div>
      </div>
    </li>
  );
}

export default function WatchlistPage() {
  const [params,setParams]=useSearchParams(), [history,setHistory]=useState([]),cursor=params.get('cursor')||'';
  if(!tvAccountEnabled())return <TvFrame title="Series watchlist" canonicalPath="/account/series" noindex analyticsReady={false}><h1>Series watchlist</h1><p>Watchlists are currently unavailable.</p></TvFrame>;
  return <EnabledWatchlistPage cursor={cursor} history={history} page={value=>setParams(value?{cursor:value}:{})} setHistory={setHistory}/>;
}

function EnabledWatchlistPage({cursor,history,page,setHistory}) {
  const resource=usePrivateState(`watchlist-page:${cursor}`,async signal=>pageData(await tvRequest(`/api/v1/me/series/watchlist?${queryString({limit:24,cursor})}`,{privateRequest:true,signal})));
  const mutation=useWrite(resource);

  const handleUpdateStatus = (seriesId, newStatus, currentRevision) => {
    mutation.write(`/api/v1/me/series/${seriesId}/watchlist`, 'PUT', {
      watchlist_status: newStatus,
      revision: currentRevision,
    });
  };

  const handleRemove = (seriesId, currentRevision) => {
    mutation.write(`/api/v1/me/series/${seriesId}/watchlist?revision=${currentRevision}`, 'DELETE');
  };

  return (
    <TvFrame title="Series watchlist" canonicalPath="/account/series" noindex analyticsReady={false}>
      <header className="tv-intro">
        <p className="tv-eyebrow">Your collection</p>
        <h1>Series watchlist</h1>
        <p>Your watchlist is private. Track what you're watching, plan upcoming shows, and configure streaming release alerts.</p>
      </header>
      {resource.loading ? (
        <Loading label="Loading your watchlist…"/>
      ) : resource.error || mutation.error ? (
        <PrivateError error={resource.error || mutation.error} retry={resource.reload}/>
      ) : (
        <>
          <ul className="tv-account-list">
            {resource.data.items.map(entry => (
              <WatchlistCard
                key={entry.series.id}
                entry={entry}
                onUpdate={handleUpdateStatus}
                onRemove={handleRemove}
                busy={mutation.busy}
              />
            ))}
          </ul>
          {!resource.data.items.length && (
            <div className="tv-message tv-empty-watchlist">
              <p>No series saved to your watchlist yet.</p>
              <p>
                <Link className="tv-signin-btn" to="/series/discover">
                  Explore popular and trending series
                </Link>
              </p>
            </div>
          )}
          <CursorControls
            next={resource.data.next_cursor}
            previous={history.length > 0}
            onNext={() => {
              setHistory(old => [...old, cursor]);
              page(resource.data.next_cursor);
            }}
            onPrevious={() => {
              page(history.at(-1));
              setHistory(old => old.slice(0, -1));
            }}
          />
        </>
      )}
    </TvFrame>
  );
}
