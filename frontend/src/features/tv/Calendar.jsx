import React, {useEffect,useLayoutEffect,useRef,useState} from 'react';
import {Link,useParams,useSearchParams} from 'react-router-dom';
import {queryString,tvRequest} from './api';
import {useTvResource} from './hooks';
import {airDate,validDate,todayInZone,withCountry,formatLanguageName} from './presentation';
import {CountrySelect,DetailPager,ErrorPanel,Loading,PartialResponseNotice,TvFrame} from './components';
import {ResultFeedback} from './accessibility';
import ReleaseCalendarView, { CALENDAR_PERIODS, calendarMonthLabel } from '../../components/ReleaseCalendarView';

const after=(value,days)=>{if(!validDate(value))return '';const d=new Date(`${value}T12:00:00Z`);d.setUTCDate(d.getUTCDate()+days);const result=d.toISOString().slice(0,10);return validDate(result)?result:'';};
const afterMonth=(value,months)=>{
  if(!validDate(value))return '';
  const [year,month,day]=value.split('-').map(Number),index=year*12+month-1+months;
  const y=Math.floor(index/12),m=index%12+1;if(y<1||y>9999)return '';
  const leap=y%4===0&&(y%100!==0||y%400===0),days=[31,leap?29:28,31,30,31,30,31,31,30,31,30,31];
  return `${String(y).padStart(4,'0')}-${String(m).padStart(2,'0')}-${String(Math.min(day,days[m-1])).padStart(2,'0')}`;
};
function useCalendarNames(items) {
  const key=[...new Set((items||[]).map(item=>item.series_id))].slice(0,24).sort((a,b)=>a-b).join(',');
  const [state,setState]=useState({key:null,names:{}}),[resume,setResume]=useState(0);
  useEffect(()=>{
    let active=true;const controller=new AbortController(),ids=key?key.split(','):[],names={};let next=0;
    // React unmount is not guaranteed on document reload. Stop before document
    // teardown too, and never dequeue work after a transport ignores abort.
    const stop=()=>{active=false;controller.abort();};
    const restore=event=>{if(event.persisted)setResume(n=>n+1);};
    window.addEventListener('beforeunload',stop);
    window.addEventListener('pagehide',stop);
    window.addEventListener('pageshow',restore);
    // Resolve at most one page with three in-flight reads. Genuine lookup
    // failures keep a usable generic link; they are not retried automatically.
    const worker=async()=>{
      while(active&&!controller.signal.aborted&&next<ids.length){
        const id=ids[next++];
        try{
          const data=await tvRequest(`/api/v1/series/${id}`,{signal:controller.signal});
          if(active){names[id]=data.name;setState({key,names:{...names}});}
        }catch{if(controller.signal.aborted)return;}
      }
    };
    setState({key,names:{}});
    void Promise.all([worker(),worker(),worker()]).then(()=>window.removeEventListener('beforeunload',stop));
    return()=>{stop();window.removeEventListener('beforeunload',stop);window.removeEventListener('pagehide',stop);window.removeEventListener('pageshow',restore);};
  },[key,resume]);
  return state.key===key?state.names:{};
}
function LegacyAgendaCalendar() {
  const [params,setParams]=useSearchParams();
  const serialized=params.toString(),pending=useRef(params),queued=useRef([]);
  // BrowserRouter may defer committing a navigation. Merge rapid edits against
  // pending selections; intermediate commits must not erase a newer edit.
  useLayoutEffect(()=>{
    const index=queued.current.indexOf(serialized);
    if(index<0){pending.current=params;queued.current=[];}
    else {queued.current=queued.current.slice(index+1);if(!queued.current.length)pending.current=params;}
  },[serialized]);
  const commit=next=>{
    if(next.toString()===pending.current.toString())return;
    pending.current=next;queued.current.push(next.toString());setParams(next);
  };
  const zone=params.get('timezone')||'Asia/Kolkata',from=params.get('from')||todayInZone(zone),to=params.get('to')||after(from,6),country=params.get('country')||'IN',kind=params.get('event_type')||'EPISODE_AIR',provider=params.get('provider')||'',language=params.get('language')||'';
  const valid=validDate(from)&&validDate(to)&&to>=from&&(Date.parse(`${to}T00:00:00Z`)-Date.parse(`${from}T00:00:00Z`))/86400000<=30;
  const providers=useTvResource(valid?'/api/v1/series/calendar/providers':null,{page:true});
  const languages=useTvResource(valid?'/api/v1/series/calendar/languages':null,{page:true});
  const path=valid?`/api/v1/series/calendar?${queryString({from,to,country,timezone:zone,event_type:kind,provider,language,cursor:params.get('cursor'),limit:24})}`:null;
  const resource=useTvResource(path,{page:true});
  const names=useCalendarNames(resource.data?.items);
  const change=(key,value)=>{const next=new URLSearchParams(pending.current);if(value)next.set(key,value);else next.delete(key);
    if(key==='country'||(key==='event_type'&&value!=='STREAMING_RELEASE'))next.delete('provider');
    if(key==='provider'&&value)next.set('event_type','STREAMING_RELEASE');
    next.delete('cursor');commit(next);};
  const shift=(days,months=0)=>{
    const current=pending.current,start=current.get('from')||todayInZone(current.get('timezone')||'Asia/Kolkata'),end=current.get('to')||after(start,6);
    const nextFrom=months?afterMonth(start,months):after(start,days),span=Math.round((Date.parse(`${end}T00:00:00Z`)-Date.parse(`${start}T00:00:00Z`))/86400000);
    const nextTo=months?after(nextFrom,span):after(end,days);if(!nextFrom||!nextTo)return;
    commit(new URLSearchParams({from:nextFrom,to:nextTo,country:current.get('country')||'IN',timezone:current.get('timezone')||'Asia/Kolkata',event_type:current.get('event_type')||'EPISODE_AIR',...(current.get('provider')?{provider:current.get('provider')}:{}),...(current.get('language')?{language:current.get('language')}:{})}));
  };
  return <TvFrame title="Upcoming series episodes" description="Confirmed release dates and streaming premieres for upcoming series and episodes." canonicalPath="/series/calendar"><header className="hero calendar-hero tv-intro"><p className="eyebrow tv-eyebrow">Plan your next episode</p><h1>Upcoming episodes &amp; releases</h1><p>Confirmed dated events only. Original broadcast dates and country-specific streaming releases are separate.</p></header>
    <div className="filters tv-filters"><label>From date<input type="date" value={from} onChange={e=>change('from',e.target.value)}/></label><label>To date<input type="date" value={to} onChange={e=>change('to',e.target.value)}/></label><CountrySelect allowAll value={country} onChange={value=>change('country',value)}/><label>Language<select value={language} onChange={e=>change('language',e.target.value)} aria-describedby="tv-language-help"><option value="">All Languages</option>{language&&language!=='indian'&&!languages.data?.items.some(l=>l.code===language)&&<option value={language}>Selected language: {formatLanguageName(language)}</option>}{languages.data?.items.map(l=><option key={l.code} value={l.code}>{l.name}</option>)}<option value="indian">Indian (All)</option></select></label><label>Streaming service<select value={provider} onChange={e=>change('provider',e.target.value)} aria-describedby="tv-provider-help"><option value="">All services</option>{provider&&!providers.data?.items.some(p=>p.slug===provider)&&<option value={provider}>{provider} (selection pending validation)</option>}{providers.data?.items.map(p=><option key={p.id} value={p.slug}>{p.name}</option>)}</select></label><label>Event type<select value={kind} onChange={e=>change('event_type',e.target.value)}>{[['EPISODE_AIR','Episode air dates'],['SEASON_PREMIERE','Season premieres'],['SERIES_PREMIERE','Series premieres'],['STREAMING_RELEASE','Streaming releases']].map(([value,label])=><option key={value} value={value}>{label}</option>)}</select></label><label>Display timezone<select value={zone} onChange={e=>change('timezone',e.target.value)}>{['Asia/Kolkata','Asia/Singapore','UTC','America/New_York','Europe/London','Asia/Tokyo'].map(value=><option key={value}>{value}</option>)}</select></label></div>
    <p id="tv-language-help" className="tv-muted">Filter by the series' original language, not available dubbing or audio tracks.</p>
    {languages.loading&&<p role="status">Loading catalogue languages…</p>}
    {languages.error&&<ErrorPanel error={languages.error} retry={languages.reload}/>}
    <PartialResponseNotice data={languages.data} retry={languages.reload} label="Reload catalogue languages" announce/>
    <p id="tv-provider-help" className="tv-muted">Selecting a service shows streaming releases only. Changing country clears the service. Services may have no confirmed releases for these dates.</p>
    {providers.loading&&<p role="status">Loading streaming services…</p>}
    {providers.error&&<ErrorPanel error={providers.error} retry={providers.reload}/>}
    <PartialResponseNotice data={providers.data} retry={providers.reload} label="Reload streaming services" announce/>
    <div className="tv-form-actions"><button type="button" disabled={!valid||!after(from,-7)||!after(to,-7)} onClick={()=>shift(-7)}>Previous week</button><button type="button" disabled={!valid||!after(from,7)||!after(to,7)} onClick={()=>shift(7)}>Next week</button><button type="button" disabled={!valid||!afterMonth(from,-1)||!afterMonth(to,-1)} onClick={()=>shift(0,-1)}>Previous month</button><button type="button" disabled={!valid||!afterMonth(from,1)||!afterMonth(to,1)} onClick={()=>shift(0,1)}>Next month</button></div>
    <ResultFeedback resource={valid?resource:{loading:false,error:true}} requestKey={path} params={params} unit="release events" context={`Country ${country}. Service ${provider||'all'}. Original language ${language||'all'}. ${from} to ${to}. ${kind.toLowerCase().replaceAll('_',' ')}. Timezone ${zone}.`}/>
    {!valid?<p role="alert">Choose valid start and end dates, in order and no more than 31 days inclusive.</p>:resource.loading?<Loading label="Loading release events…" announce={false}/>:resource.error?<ErrorPanel error={resource.error} retry={resource.reload}/>:<><PartialResponseNotice data={resource.data} retry={resource.reload}/><ol className="tv-agenda">{resource.data.items.map(event=><li key={event.id}><time dateTime={event.date}>{airDate(event.date)}</time><div><h2><Link to={withCountry(`/series/${event.series_id}`,params.get('country'))}>{names[event.series_id]||'View series details'}</Link></h2><p>{event.kind.toLowerCase().replaceAll('_',' ')} · {event.state.toLowerCase()} · {event.country==='ZZ'?'Original/global territory':event.country}</p><p>{event.scheduled_at?new Intl.DateTimeFormat('en-GB',{timeStyle:'short',timeZone:zone}).format(new Date(event.scheduled_at)):`Time unconfirmed (date-only event)`}</p></div></li>)}</ol>{!resource.data.items.length&&<p className="tv-message">{resource.data.response_issues?.omitted ? 'No usable release events on this page for the selected dates' : 'No confirmed release events on this page for the selected dates'}{provider?' and streaming service':''}{language?' and original language':''}.</p>}<DetailPager data={resource.data} {...{params,setParams}}/></>}
  </TvFrame>;
}

const VALID_PERIODS = new Set([...CALENDAR_PERIODS, 'previous-month', 'next-month', 'upcoming', 'recent']);

function SeriesPeriodCalendar() {
  const { period: rawPeriod } = useParams();
  const [calendarParams, setCalendarParams] = useSearchParams();
  const period = VALID_PERIODS.has(rawPeriod) ? rawPeriod : 'this-week';
  const tab = calendarParams.get('tab') === 'premieres' ? 'premieres' : 'ott';
  const selectedLanguage = calendarParams.get('language') || 'all';
  const selectedProvider = calendarParams.get('provider') || '';
  const selectedType = calendarParams.get('type') || 'all';
  const requestedMonth = calendarParams.get('month') || '';
  const focusToday = calendarParams.get('focus') === 'today';
  const [todayRequest, setTodayRequest] = useState(0);

  const apiParams = new URLSearchParams();
  if (requestedMonth) apiParams.set('month', requestedMonth);
  if (selectedLanguage !== 'all') apiParams.set('language', selectedLanguage);
  if (selectedProvider) apiParams.set('provider', selectedProvider);
  if (selectedType !== 'all') apiParams.set('type', selectedType);
  const endpoint = `/api/v1/series/calendar/${requestedMonth ? 'this-month' : period}${
    apiParams.size ? `?${apiParams}` : ''
  }`;
  const resource = useTvResource(endpoint);

  const updateParam = (key, value) => {
    const next = new URLSearchParams(calendarParams);
    if (value && value !== 'all') next.set(key, value);
    else next.delete(key);
    setCalendarParams(next, { replace: true });
  };

  const calendarHref = (targetPeriod, changes = {}) => {
    const next = new URLSearchParams(calendarParams);
    Object.entries(changes).forEach(([key, value]) => {
      if (value) next.set(key, value);
      else next.delete(key);
    });
    const query = next.toString();
    return `/series/calendar/${targetPeriod}${query ? `?${query}` : ''}`;
  };

  const periodLabel = requestedMonth && resource.data?.start_date
    ? calendarMonthLabel(resource.data.start_date)
    : period.replaceAll('-', ' ');
  const seoTitle = tab === 'ott'
    ? `TV Series & Anime OTT Releases ${periodLabel}`
    : `TV Series & Anime Premieres ${periodLabel}`;
  const providersList = resource.data?.providers || [];

  const extraFilters = (
    <div className="calendar-extra-filters">
      <label className="calendar-extra-select">
        <span>Platform</span>
        <select
          aria-label="Filter by OTT platform"
          value={selectedProvider}
          onChange={(event) => updateParam('provider', event.target.value)}
        >
          <option value="">All Platforms</option>
          {providersList.map((prov) => (
            <option key={prov.slug} value={prov.slug}>
              {prov.name}
            </option>
          ))}
        </select>
      </label>
      <div className="calendar-type-pills" role="group" aria-label="Series or Anime filter">
        {[
          ['all', 'All Shows'],
          ['series', 'TV Series'],
          ['anime', 'Anime'],
        ].map(([value, label]) => (
          <button
            key={value}
            type="button"
            className={selectedType === value ? 'active' : ''}
            aria-pressed={selectedType === value}
            onClick={() => updateParam('type', value)}
          >
            {label}
          </button>
        ))}
      </div>
    </div>
  );

  return (
    <ReleaseCalendarView
      data={resource.data}
      error={resource.error ? resource.error.message || 'Could not load calendar' : null}
      retry={resource.reload}
      period={period}
      requestedMonth={requestedMonth}
      focusToday={focusToday}
      todayRequest={todayRequest}
      onTodayClick={() => setTodayRequest((value) => value + 1)}
      tab={tab}
      tabs={[
        {
          id: 'ott',
          label: 'OTT Releases',
          href: calendarHref(requestedMonth ? 'this-month' : period, { tab: 'ott' }),
          emptyWord: 'confirmed OTT series',
        },
        {
          id: 'premieres',
          label: 'Premieres & Airings',
          href: calendarHref(requestedMonth ? 'this-month' : period, { tab: 'premieres' }),
          emptyWord: 'scheduled series premiere or episode',
        },
      ]}
      selectedLanguage={selectedLanguage}
      onLanguageChange={(value) => updateParam('language', value)}
      languageFilterLabel={`Filter ${tab === 'ott' ? 'OTT' : 'series & anime'} releases by language`}
      extraFilters={extraFilters}
      calendarHref={calendarHref}
      heroEyebrow="TV Series & Anime release calendar"
      heroDescription="Browse streaming drops, season premieres, and new episodes by date, language, and OTT platform."
      seoTitle={seoTitle}
      seoDescription={`Browse ${periodLabel} Indian and international TV series, web originals, and anime OTT releases by date and language.`}
      canonicalPath={rawPeriod ? `/series/calendar/${period}` : '/series/calendar'}
      mediaType="series"
      loadingLabel="Loading series release calendar…"
    />
  );
}

export default function Calendar() {
  const { period } = useParams();
  const [params] = useSearchParams();
  const isLegacyAgenda = !period && (
    params.has('from') ||
    params.has('to') ||
    params.has('timezone') ||
    params.has('event_type') ||
    params.has('cursor')
  );
  return isLegacyAgenda ? <LegacyAgendaCalendar /> : <SeriesPeriodCalendar />;
}
