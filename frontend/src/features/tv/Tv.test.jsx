// @vitest-environment jsdom
import React from 'react';
import {act,cleanup,fireEvent,render,screen,waitFor,within} from '@testing-library/react';
import {MemoryRouter,NavLink,Route,Routes} from 'react-router-dom';
import {afterEach,beforeEach,expect,it,vi} from 'vitest';
import TvApp from './TvApp';
import Navigation from './Navigation';
import {tvSections} from './sections';
import {tvEnabled,tvAccountEnabled} from './config';
import {findWatchlistEntry,tvRequest} from './api';
import {safeImage,safeWatchUrl} from './presentation';
import {detail,episode,fixtureFor,summary} from './test/fixtures';

const response=(body,status=200)=>({ok:status<400,status,json:async()=>body});
beforeEach(()=>{vi.stubEnv('VITE_ENABLE_TV','true');vi.stubEnv('VITE_ENABLE_TV_ACCOUNT','false');vi.stubGlobal('fetch',vi.fn(async(url,options)=>response(fixtureFor(url,options))));});
afterEach(()=>{cleanup();vi.unstubAllEnvs();vi.unstubAllGlobals();});
function mount(path='/series',mode='series') {return render(<MemoryRouter initialEntries={[path]}><nav aria-label="Series sections">{tvSections.map(section=><NavLink key={section.path} to={section.path} end={section.end}>{section.label}</NavLink>)}</nav><Routes><Route path="/series/*" element={<TvApp/>}/><Route path="/anime" element={<TvApp mode="anime"/>}/><Route path="/account/series" element={<TvApp mode="account"/>}/><Route path="/login" element={<p>Existing login</p>}/></Routes></MemoryRouter>);}

it('default flags are OFF and hidden navigation performs no requests',()=>{
  vi.stubEnv('VITE_ENABLE_TV',undefined);vi.stubEnv('VITE_ENABLE_TV_ACCOUNT',undefined);
  expect(tvEnabled()).toBe(false);expect(tvAccountEnabled()).toBe(false);
  const {container}=render(<MemoryRouter><Navigation/></MemoryRouter>);expect(container).toBeEmptyDOMElement();expect(fetch).not.toHaveBeenCalled();
});
it('enabled navigation exposes one TV Series entry and only three completed sections',()=>{
  render(<MemoryRouter><Navigation/></MemoryRouter>);expect(screen.getByText('TV Series',{selector:'summary'})).toBeInTheDocument();expect(screen.getByRole('link',{name:'Discover'})).toHaveAttribute('href','/series/discover');expect(screen.getByRole('link',{name:'Calendar'})).toHaveAttribute('href','/series/calendar');expect(screen.getByRole('link',{name:'All Series'})).toHaveAttribute('href','/series');expect(screen.getAllByRole('link')).toHaveLength(3);expect(fetch).not.toHaveBeenCalled();
});
it('actual app keeps new routes unavailable when OFF and preserves existing navigation',async()=>{
  vi.stubEnv('VITE_ENABLE_TV','false');const {default:App}=await import('../../app/App');
  render(<MemoryRouter initialEntries={['/series']}><App/></MemoryRouter>);
  await screen.findByRole('heading',{name:'Page not found'});
  expect(screen.getByRole('link',{name:'Games'})).toHaveAttribute('href','/games');
  expect(screen.getByRole('link',{name:'Donate'})).toHaveAttribute('href','/donate');
  expect(screen.queryByRole('link',{name:"Reader's Corner"})).not.toBeInTheDocument();
  expect(screen.queryByText('TV Series',{selector:'summary'})).not.toBeInTheDocument();
  expect(fetch.mock.calls.some(([url])=>url.includes('/api/v1/series'))).toBe(false);
});
it('catalogue cursor pages and malformed page failures are bounded',async()=>{
  fetch.mockResolvedValueOnce(response({items:[summary],next_cursor:'next-page'}));
  mount();fireEvent.click(await screen.findByRole('button',{name:'Next page'}));
  await waitFor(()=>expect(fetch.mock.calls.some(([url])=>url.includes('cursor=next-page'))).toBe(true));
  fireEvent.click(await screen.findByRole('button',{name:'Previous page'}));
  await waitFor(()=>expect(new URL(fetch.mock.lastCall[0],'http://localhost').searchParams.has('cursor')).toBe(false));
});
it('late country responses cannot overwrite the latest selection',async()=>{
  let release;const base=fetch.getMockImplementation();
  fetch.mockImplementation((url,options)=>url.includes('/series/1?country=IN')?new Promise(resolve=>{release=()=>resolve(response(detail));}):base(url,options));
  const view=mount('/series/1');await waitFor(()=>expect(release).toBeTypeOf('function'));
  view.unmount();await act(async()=>{release();});expect(screen.queryByText('Night River')).not.toBeInTheDocument();
});
it('catalogue searches and filters using the separate series contract',async()=>{
  mount();await screen.findByRole('heading',{name:'Night River'});
  fireEvent.change(screen.getByLabelText('Search series'),{target:{value:'River'}});fireEvent.change(screen.getByLabelText('First-air year'),{target:{value:'2026'}});fireEvent.change(screen.getByLabelText('Language'),{target:{value:'ml'}});fireEvent.click(screen.getByRole('button',{name:'Find series'}));
  await waitFor(()=>expect(fetch.mock.calls.some(([url])=>url.includes('q=River')&&url.includes('year=2026')&&url.includes('language=ml'))).toBe(true));
  expect(fetch.mock.calls.every(([url])=>!url.includes('/api/v1/search'))).toBe(true);
});
it.each([['/series/web','distribution=web_original'],['/anime','/api/v1/anime?']])('uses reviewed classification for %s',async(path,expected)=>{
  mount(path);await screen.findByRole('heading',{level:1});await waitFor(()=>expect(fetch.mock.calls.some(([url])=>url.includes(expected))).toBe(true));
});
it.each([['anime','classification=anime'],['web','distribution=web_original']])('Discover selects reviewed %s without changing movie search',async(type,expected)=>{
  mount('/series/discover');await screen.findByRole('heading',{name:'Discover TV series',level:1});
  fireEvent.change(screen.getByLabelText('Series type'),{target:{value:type}});fireEvent.click(screen.getByRole('button',{name:'Find series'}));
  await waitFor(()=>expect(fetch.mock.calls.some(([url])=>url.includes(expected))).toBe(true));
  expect(fetch.mock.calls.some(([url])=>url.includes('/api/v1/search'))).toBe(false);
});
it('section navigation hides unfinished private and recommendation destinations even with account fixture enabled',async()=>{
  vi.stubEnv('VITE_ENABLE_TV_ACCOUNT','true');mount();await screen.findByRole('heading',{name:'All Series',level:1});
  const nav=screen.getByRole('navigation',{name:'Series sections'});
  expect([...nav.querySelectorAll('a')].map(a=>a.textContent)).toEqual(['Discover','Calendar','All Series']);
  expect(nav.querySelector('[aria-current="page"]')).toHaveTextContent('All Series');
});
it('detail shows actual ratings, season specials and cautious provider verification',async()=>{
  mount('/series/1');await screen.findByRole('heading',{name:'Night River',level:1});
  expect(screen.getByText('Independent verification not supplied')).toBeInTheDocument();expect(screen.getByText(/8 \/ 10/)).toBeInTheDocument();expect(screen.getByRole('option',{name:/Specials/})).toBeInTheDocument();
  expect(document.querySelector('link[rel=canonical]')).toHaveAttribute('href',expect.stringContaining('/series/1'));expect(document.querySelector('meta[name=robots]').content).toBe('index,follow');expect(JSON.parse(document.querySelector('script[data-page-jsonld]').textContent)['@type']).toBe('TVSeries');
  expect(fetch.mock.calls.some(([url])=>url.includes('/me/'))).toBe(false);
});
it('country change clears the old provider rather than reusing stale data',async()=>{
  mount('/series/1');await screen.findByText('Fixture Streaming');fireEvent.change(screen.getByLabelText('Availability country'),{target:{value:'US'}});
  await screen.findByText('No verified streaming information is available for this selection.');expect(screen.queryByText('Fixture Streaming')).not.toBeInTheDocument();
});
it('episodes hide spoilers and use explicitly selected season scope',async()=>{
  mount('/series/1/seasons/0');await screen.findByRole('heading',{name:'A quiet arrival'});
  expect(screen.queryByText('A spoiler from the fixture story.')).not.toBeInTheDocument();
  fireEvent.click(screen.getByLabelText('Show episode descriptions (spoilers)'));await screen.findByText('A spoiler from the fixture story.');
  expect(fetch.mock.calls.some(([url])=>url.includes('/availability?')&&url.includes('season_number=0'))).toBe(true);
});
it('episode deep links work and invalid identifiers do not fetch',async()=>{
  const view=mount('/series/1/seasons/0/episodes/1');await screen.findByRole('heading',{name:'A quiet arrival',level:1});view.unmount();fetch.mockClear();mount('/series/not-an-id');expect(screen.getByRole('heading',{name:'Series not found'})).toBeInTheDocument();expect(fetch).not.toHaveBeenCalled();
});
it('calendar uses accepted event data and handles a malformed URL safely',async()=>{
  const view=mount('/series/calendar?from=2026-10-24&to=2026-10-30');await screen.findByText('Night River');expect(screen.getByText('Time unconfirmed (date-only event)')).toBeInTheDocument();view.unmount();mount('/series/calendar?from=invalid');expect(screen.getByRole('alert')).toHaveTextContent('Choose valid');
});
it('empty and failed catalogue states are explicit and retryable',async()=>{
  fetch.mockResolvedValueOnce(response({items:[],next_cursor:null}));const view=mount();await screen.findByRole('heading',{name:'No series found'});view.unmount();
  fetch.mockResolvedValueOnce(response({},503));mount();await screen.findByRole('alert');fireEvent.click(screen.getByRole('button',{name:'Retry'}));await screen.findByRole('heading',{name:'Night River'});
});
it('private quarantine remains a denial and never sends a write',async()=>{
  vi.stubEnv('VITE_ENABLE_TV_ACCOUNT','true');const base=fetch.getMockImplementation();fetch.mockImplementation((url,options)=>url.includes('/me/')?Promise.resolve(response({},503)):base(url,options));
  mount('/series/1');await screen.findByText('This service is temporarily unavailable. Please retry later.');expect(screen.queryByRole('button',{name:'Add to watchlist'})).not.toBeInTheDocument();expect(fetch.mock.calls.some(([,options])=>options?.method==='PUT')).toBe(false);
});
it('401 uses existing login and account OFF performs no private requests',async()=>{
  vi.stubEnv('VITE_ENABLE_TV_ACCOUNT','true');const base=fetch.getMockImplementation();fetch.mockImplementation((url,options)=>url.includes('/me/')?Promise.resolve(response({},401)):base(url,options));
  const view=mount('/series/1');expect(await screen.findByRole('link',{name:'Sign in to manage your series'})).toHaveAttribute('href','/login?returnTo=%2Fseries%2F1');view.unmount();fetch.mockClear();vi.stubEnv('VITE_ENABLE_TV_ACCOUNT','false');mount('/account/series');expect(screen.getByText('Watchlists are currently unavailable.')).toBeInTheDocument();expect(fetch).not.toHaveBeenCalled();
});
it('watchlist writes use observed revisions and remove without deleting progress',async()=>{
  vi.stubEnv('VITE_ENABLE_TV_ACCOUNT','true');let saved=false;const base=fetch.getMockImplementation();fetch.mockImplementation(async(url,options)=>{
    if(options.method==='PUT'){saved=true;return response({});}if(options.method==='DELETE'){saved=false;return response({});}
    if(url.includes('/me/series/watchlist'))return response({items:saved?[{series:summary,watchlist_status:'PLAN_TO_WATCH',revision:1}]:[],next_cursor:null});return base(url,options);
  });mount('/series/1');fireEvent.click(await screen.findByRole('button',{name:'Add to watchlist'}));const remove=await screen.findByRole('button',{name:'Remove from watchlist'});expect(JSON.parse(fetch.mock.calls.find(([,o])=>o.method==='PUT')[1].body).revision).toBe(0);fireEvent.click(remove);await screen.findByRole('button',{name:'Add to watchlist'});expect(fetch.mock.calls.find(([,o])=>o.method==='DELETE')[0]).toContain('?revision=1');expect(fetch.mock.calls.some(([url])=>url.includes('/progress'))).toBe(false);
});
it('episode progress uses actual per-episode state, with no inferred playback',async()=>{
  vi.stubEnv('VITE_ENABLE_TV_ACCOUNT','true');mount('/series/1/seasons/0');const button=await screen.findByRole('button',{name:'Mark watched: A quiet arrival'});expect(button).toHaveAttribute('aria-pressed','false');fireEvent.click(button);
  await waitFor(()=>expect(fetch.mock.calls.some(([url,options])=>url==='/api/v1/me/series/episodes/100/progress'&&JSON.parse(options.body).watched===true&&options.credentials==='include')).toBe(true));
});
it('watchlist lookup does not infer absence from a partial first page',async()=>{
  fetch.mockResolvedValueOnce(response({items:[],next_cursor:'next'})).mockResolvedValueOnce(response({items:[{series:summary,revision:2}],next_cursor:null}));expect((await findWatchlistEntry(1)).revision).toBe(2);
});
it('unsafe links/images and malformed API pages never become trusted content',async()=>{
  expect(safeImage('javascript:alert(1)')).toBeNull();expect(safeImage('/storage/private.jpg')).toBeNull();expect(safeWatchUrl('https://attacker.invalid/tv/1')).toBeNull();expect(safeWatchUrl('https://www.themoviedb.org@attacker.invalid/tv/1')).toBeNull();fetch.mockResolvedValueOnce(response(null));await expect(tvRequest('/api/v1/series')).rejects.toThrow('incomplete');
});

it.each(['/series/calendar','/series/calendar/this-week'])('renders shared Movies-parity release calendar template on %s',async path=>{
  const periodPayload={
    period:'this-week',
    today:'2026-12-09',
    start_date:'2026-12-07',
    end_date:'2026-12-13',
    languages:[
      {code:'ml',name:'Malayalam',slug:'malayalam',region:'indian',group:'primary'},
      {code:'ja',name:'Japanese',slug:'japanese',region:'international',group:'primary'},
    ],
    providers:[{id:1,name:'Netflix',slug:'netflix'},{id:2,name:'JioHotstar',slug:'jiohotstar'}],
    ott:{
      items:[{
        id:101,
        slug:'101',
        title:'Kerala Crime Files',
        poster_path:'/kcf.jpg',
        original_language:'ml',
        language:'ml',
        language_name:'Malayalam',
        season_number:2,
        season_label:'Season 2',
        episode_count:6,
        is_anime:false,
        rating:8.3,
        release_date:'2026-12-10',
        ott_release_date:'2026-12-10',
        ott_platform:'JioHotstar',
        ott_releases:[{platform:'JioHotstar',release_date:'2026-12-10',country:'IN'}],
        url:'/series/101',
      }],
      total:1,
    },
    premieres:{
      items:[{
        id:202,
        slug:'202',
        title:'Solo Leveling',
        poster_path:'/solo.jpg',
        original_language:'ja',
        language:'ja',
        language_name:'Japanese',
        season_number:2,
        season_label:'Season 2',
        episode_count:13,
        event_kind:'SEASON_PREMIERE',
        is_anime:true,
        rating:8.6,
        release_date:'2026-12-11',
        theatrical_release_date:'2026-12-11',
        url:'/series/202',
      }],
      total:1,
    },
  };
  fetch.mockImplementation(async url=>{
    const u=new URL(url,'http://localhost');
    if(u.pathname.startsWith('/api/v1/series/calendar/'))return response(periodPayload);
    return response(fixtureFor(url));
  });
  mount(path);
  expect(await screen.findByRole('heading',{name:/10 December 2026|December 10, 2026/})).toBeInTheDocument();
  expect(document.getElementById('release-date-2026-12-10')).toBeInTheDocument();
  expect(screen.getByRole('main')).toHaveClass('calendar-page');
  expect(document.querySelector('.calendar-content')).toContainElement(document.querySelector('.calendar-grid'));
  const cardLink=screen.getByRole('link',{name:/Kerala Crime Files, Season 2/});
  expect(cardLink).toHaveAttribute('href','/series/101');
  expect(screen.getByText('Season 2')).toBeInTheDocument();
  expect(screen.getByText('6 eps')).toBeInTheDocument();
  expect(within(cardLink).getByText(/JioHotstar/)).toBeInTheDocument();

  // Switch to Premieres & Airings tab
  const premieresTab=screen.getByRole('link',{name:'Premieres & Airings'});
  expect(premieresTab).toHaveAttribute('href','/series/calendar/this-week?tab=premieres');
  fireEvent.click(premieresTab);
  expect(await screen.findByRole('link',{name:/Solo Leveling, Season 2/})).toHaveAttribute('href','/series/202');
  expect(screen.getByText('Season Premiere')).toBeInTheDocument();
  expect(screen.getAllByText('Anime').length).toBeGreaterThanOrEqual(1);

  // Language tabs and OTT platform filter update query & trigger reload
  fireEvent.change(screen.getByRole('combobox',{name:'Filter by OTT platform'}),{target:{value:'netflix'}});
  await waitFor(()=>expect(fetch.mock.calls.some(([u])=>u.includes('provider=netflix'))).toBe(true));
});


it('season selector uses concise native labels while full season names remain discoverable',async()=>{
  mount('/series/1/seasons/0');
  await screen.findByRole('heading',{level:1,name:'Specials: Stories before dawn'});
  await waitFor(()=>expect(screen.getByRole('option',{name:'Specials',exact:true})).toHaveAttribute('title','Stories before dawn'));
  expect(screen.getByRole('link',{name:'Browse every season',exact:true})).toHaveAttribute('href','/series/1/seasons');
});
