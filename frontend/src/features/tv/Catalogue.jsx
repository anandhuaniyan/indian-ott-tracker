import React, { useEffect, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { queryString } from './api';
import { useTvResource } from './hooks';
import { DetailPager, ErrorPanel, Loading, PartialResponseNotice, SeriesGrid, TvFrame } from './components';
import { ResultFeedback } from './accessibility';
import LanguageTabs from '../../components/LanguageTabs';
import HubsBrowseSection from '../../components/HubsBrowseSection';

const GENRES = [
  ['action', 'Action'],
  ['adventure', 'Adventure'],
  ['animation', 'Animation'],
  ['comedy', 'Comedy'],
  ['crime', 'Crime'],
  ['documentary', 'Documentary'],
  ['drama', 'Drama'],
  ['family', 'Family'],
  ['fantasy', 'Fantasy'],
  ['history', 'History'],
  ['horror', 'Horror'],
  ['music', 'Music'],
  ['mystery', 'Mystery'],
  ['romance', 'Romance'],
  ['science-fiction', 'Science Fiction'],
  ['sci-fi-fantasy', 'Sci-Fi & Fantasy'],
  ['thriller', 'Thriller'],
  ['war', 'War'],
  ['western', 'Western'],
];

const COUNTRIES = [
  ['IN', 'India'],
  ['SG', 'Singapore'],
  ['US', 'United States'],
  ['GB', 'United Kingdom'],
  ['CA', 'Canada'],
  ['AU', 'Australia'],
  ['JP', 'Japan'],
  ['KR', 'South Korea'],
];

const DEFAULT_LANGUAGES = [
  { code: 'ml', name: 'Malayalam', region: 'indian', group: 'primary' },
  { code: 'ta', name: 'Tamil', region: 'indian', group: 'primary' },
  { code: 'te', name: 'Telugu', region: 'indian', group: 'primary' },
  { code: 'hi', name: 'Hindi', region: 'indian', group: 'primary' },
  { code: 'kn', name: 'Kannada', region: 'indian', group: 'primary' },
  { code: 'bn', name: 'Bengali', region: 'indian', group: 'primary' },
  { code: 'mr', name: 'Marathi', region: 'indian', group: 'primary' },
  { code: 'en', name: 'English', region: 'international', group: 'primary' },
  { code: 'ko', name: 'Korean', region: 'international', group: 'primary' },
  { code: 'ja', name: 'Japanese', region: 'international', group: 'primary' },
  { code: 'zh', name: 'Chinese', region: 'international', group: 'primary' },
  { code: 'es', name: 'Spanish', region: 'international', group: 'primary' },
  { code: 'fr', name: 'French', region: 'international', group: 'primary' },
];

const SORTS = [
  ['relevance', 'Latest / Relevance'],
  ['latest', 'Latest'],
  ['highest-rated', 'Highest Rated'],
  ['popularity', 'Popular'],
  ['name', 'A–Z'],
];

export default function Catalogue({ mode = 'series' }) {
  const [params, setParams] = useSearchParams(), [draft, setDraft] = useState({});
  const serialized = params.toString();
  useEffect(() => {
    const next = Object.fromEntries(params);
    if (next.country) next.country = next.country.trim().toUpperCase();
    if (next.availability_status) next.availability_status = next.availability_status.trim().toLowerCase().replaceAll('-', '_');
    setDraft(next);
  }, [serialized]);

  const filterKeys = [
    'q', 'language', 'genre', 'year', 'min_rating', 'certification',
    'status', 'country', 'availability_status', 'provider',
    'actor', 'creator', 'writer', 'network',
    'date_from', 'date_to', 'sort', 'type'
  ];
  const allowed = mode === 'anime'
    ? ['q', 'country', 'language', 'genre', 'year', 'cursor']
    : [...filterKeys, 'cursor'];
  const values = Object.fromEntries(allowed.map(key => [key, params.get(key) || '']));
  values.country ||= 'IN'; values.limit = 24;
  if (mode === 'web') values.distribution = 'web_original';
  if (mode === 'discover') {
    if (params.get('type') === 'anime') values.classification = 'anime';
    if (params.get('type') === 'web') values.distribution = 'web_original';
  }
  const path = `/api/v1/${mode === 'anime' ? 'anime' : 'series'}?${queryString(values)}`;
  const resource = useTvResource(path, { page: true });
  const title = mode === 'anime' ? 'Anime series' : mode === 'web' ? 'Web series' : mode === 'discover' ? 'Discover TV series' : mode === 'ott' ? 'Series OTT releases' : 'All Series';
  const eyebrow = mode === 'ott' ? 'Streaming Availability' : mode === 'discover' ? 'Explore TV Series' : 'OTTTracker · Beyond movies';
  const subtitle = mode === 'anime' ? 'Discover reviewed anime series. Animation alone does not determine this classification.' : mode === 'web' ? 'Explore series with a reviewed web-original distribution classification.' : mode === 'ott' ? 'Confirmed and currently available streaming series across major platforms.' : mode === 'discover' ? 'Discover TV series across genres, languages and streaming services.' : 'Find your next series, explore its seasons, and check region-specific streaming information.';

  const update = (name, value) => setDraft(old => ({ ...old, [name]: value }));

  const selectLanguage = (code) => {
    const val = code === 'all' ? '' : code;
    update('language', val);
  };

  const onTabSelect = (code) => {
    const val = code === 'all' ? '' : code;
    update('language', val);
    const next = new URLSearchParams(params);
    if (val) next.set('language', val);
    else next.delete('language');
    next.delete('cursor');
    setParams(next);
  };

  const selectedLanguage = draft.language || params.get('language') || 'all';

  const activeChips = [];
  if (params.get('language')) {
    const l = params.get('language');
    const label = l === 'indian' ? 'Indian (All)' : (DEFAULT_LANGUAGES.find(d => d.code === l)?.name || l);
    activeChips.push({ key: 'language', label: `Language: ${label}` });
  }
  if (params.get('provider')) {
    activeChips.push({ key: 'provider', label: `Service: ${params.get('provider')}` });
  }
  if (params.get('genre')) {
    const g = params.get('genre');
    const label = GENRES.find(([val]) => val === g)?.[1] || g;
    activeChips.push({ key: 'genre', label: `Genre: ${label}` });
  }
  if (params.get('year')) {
    activeChips.push({ key: 'year', label: `Year: ${params.get('year')}` });
  }
  if (params.get('status')) {
    activeChips.push({ key: 'status', label: `Status: ${params.get('status')}` });
  }
  if (params.get('q')) {
    activeChips.push({ key: 'q', label: `Search: “${params.get('q')}”` });
  }
  if (params.get('type')) {
    activeChips.push({ key: 'type', label: `Type: ${params.get('type')}` });
  }

  const removeChip = (key) => {
    update(key, '');
    const next = new URLSearchParams(params);
    next.delete(key);
    next.delete('cursor');
    setParams(next);
  };

  const submit = e => {
    e.preventDefault();
    const fields = mode === 'discover' ? [...allowed, 'type'] : allowed;
    setParams(Object.fromEntries(fields.filter(key => key !== 'cursor' && draft[key]).map(key => [key, draft[key]])));
  };

  const clearFilters = () => {
    setDraft({});
    setParams({});
  };

  return <TvFrame title={title} description={subtitle} canonicalPath={mode === 'anime' ? '/anime' : mode === 'web' ? '/series/web' : mode === 'discover' ? '/series/discover' : mode === 'ott' ? '/series/ott' : '/series'}>
    <header className="hero tv-intro"><p className="eyebrow tv-eyebrow">{eyebrow}</p><h1>{title}</h1><p>{subtitle}</p><div className="tv-hero-actions"><Link className="button-link tv-request-cta" to="/request-series">Request a Series</Link></div></header>
    {mode === 'ott' && (
      <div className="platforms" role="region" aria-label="Streaming services">
        {[
          ['netflix', 'Netflix'],
          ['prime-video', 'Prime Video'],
          ['jiohotstar', 'JioHotstar'],
          ['zee5', 'ZEE5'],
          ['sonyliv', 'Sony LIV'],
        ].map(([slug, name]) => {
          const isSelected = (params.get('provider') || draft.provider) === slug;
          return (
            <button
              key={slug}
              type="button"
              className={`platform-btn ${isSelected ? 'active' : ''}`}
              onClick={() => {
                const nextProvider = isSelected ? '' : slug;
                update('provider', nextProvider);
                const next = new URLSearchParams(params);
                if (nextProvider) next.set('provider', nextProvider);
                else next.delete('provider');
                next.delete('cursor');
                setParams(next);
              }}
            >
              <strong>{name}</strong>
              <small>{isSelected ? 'Active Filter' : 'Filter series'}</small>
            </button>
          );
        })}
      </div>
    )}
    <form className="filters tv-filters" onSubmit={submit} aria-label="Series discovery filters">
      {/* 1. Top Row (Full Width): Search */}
      <label className="wide tv-search-label">
        Search
        <span className="sr-only"> series</span>
        <input
          name="q"
          value={draft.q || ''}
          onChange={e => update('q', e.target.value)}
          maxLength={200}
          type="search"
          placeholder="Title, actor, creator, writer or keyword"
        />
      </label>

      {/* 2. Second Row (Horizontal Language Pills): LanguageTabs */}
      <LanguageTabs
        value={selectedLanguage}
        languages={DEFAULT_LANGUAGES}
        onChange={onTabSelect}
        className="wide"
      />
      {/* Hidden select for test and screen reader backwards compatibility */}
      <label className="sr-only">
        Language
        <select
          name="language"
          value={draft.language || ''}
          onChange={e => selectLanguage(e.target.value)}
        >
          <option value="">All languages</option>
          <option value="indian">Indian (All)</option>
          {DEFAULT_LANGUAGES.map(item => (
            <option key={item.code} value={item.code}>{item.name}</option>
          ))}
        </select>
      </label>

      {/* Row 1: Genre, Year, Minimum IMDb Rating, Certification */}
      <label>
        Genre
        <select name="genre" value={draft.genre || ''} onChange={e => update('genre', e.target.value)}>
          <option value="">All Genres</option>
          {GENRES.map(([val, label]) => (
            <option key={val} value={val}>{label}</option>
          ))}
        </select>
      </label>

      <label>
        Year
        <input
          name="year"
          aria-label="First-air year"
          type="number"
          min="1"
          max="9999"
          value={draft.year || ''}
          onChange={e => update('year', e.target.value)}
          placeholder="Any year"
        />
      </label>

      <label>
        Minimum IMDb rating
        <input
          name="min_rating"
          type="number"
          min="0"
          max="10"
          step="0.5"
          value={draft.min_rating || ''}
          onChange={e => update('min_rating', e.target.value)}
          placeholder="e.g. 7.5"
        />
      </label>

      <label>
        Certification
        <input
          name="certification"
          value={draft.certification || ''}
          onChange={e => update('certification', e.target.value)}
          placeholder="e.g. U/A 16+"
        />
      </label>

      {/* Row 2: Series Status, Availability Country, Availability Status, OTT Platform */}
      <label>
        Series status
        <select name="status" value={draft.status || ''} onChange={e => update('status', e.target.value)}>
          <option value="">All</option>
          <option value="Returning Series">Returning Series</option>
          <option value="Ended">Ended</option>
          <option value="In Production">Upcoming/In Production</option>
        </select>
      </label>

      <label>
        Availability country
        <select name="country" value={draft.country || 'IN'} onChange={e => update('country', e.target.value)}>
          {COUNTRIES.map(([code, name]) => (
            <option key={code} value={code}>{name}</option>
          ))}
        </select>
      </label>

      <label>
        Availability status
        <select
          name="availability_status"
          value={draft.availability_status || ''}
          onChange={e => update('availability_status', e.target.value)}
          aria-describedby="tv-availability-help"
        >
          <option value="">All statuses</option>
          <option value="available_now">Available Now</option>
          <option value="coming_soon">Coming Soon</option>
          <option value="expired">Expired</option>
          <option value="unknown">Unknown</option>
        </select>
      </label>

      <label>
        OTT Platform
        <select
          name="provider"
          aria-label="Streaming service"
          value={draft.provider || ''}
          onChange={e => update('provider', e.target.value)}
        >
          <option value="">All</option>
          {[
            ['netflix', 'Netflix'],
            ['prime-video', 'Prime Video'],
            ['jiohotstar', 'JioHotstar'],
            ['zee5', 'ZEE5'],
            ['sonyliv', 'Sony LIV'],
          ].map(([val, label]) => (
            <option key={val} value={val}>{label}</option>
          ))}
        </select>
      </label>

      {/* Row 3: Actor, Creator / Director, Writer, Network / Studio */}
      <label>
        Actor
        <input
          name="actor"
          value={draft.actor || ''}
          onChange={e => update('actor', e.target.value)}
          placeholder="e.g. Bryan Cranston"
        />
      </label>

      <label>
        Creator / Director
        <input
          name="creator"
          value={draft.creator || ''}
          onChange={e => update('creator', e.target.value)}
          placeholder="e.g. Vince Gilligan"
        />
      </label>

      <label>
        Writer
        <input
          name="writer"
          value={draft.writer || ''}
          onChange={e => update('writer', e.target.value)}
          placeholder="e.g. Peter Gould"
        />
      </label>

      <label>
        Network / Studio
        <input
          name="network"
          value={draft.network || ''}
          onChange={e => update('network', e.target.value)}
          placeholder="e.g. HBO, AMC, BBC"
        />
      </label>

      {/* Row 4: From, To, Sort (+ Series type when on discover mode) */}
      <label>
        From
        <input
          name="date_from"
          type="date"
          value={draft.date_from || ''}
          onChange={e => update('date_from', e.target.value)}
        />
      </label>

      <label>
        To
        <input
          name="date_to"
          type="date"
          value={draft.date_to || ''}
          onChange={e => update('date_to', e.target.value)}
        />
      </label>

      <label className={mode !== 'discover' ? 'span-two' : undefined}>
        Sort
        <select name="sort" value={draft.sort || 'relevance'} onChange={e => update('sort', e.target.value)}>
          {SORTS.map(([val, label]) => (
            <option key={val} value={val}>{label}</option>
          ))}
        </select>
      </label>

      {mode === 'discover' && (
        <label>
          Series type
          <select value={draft.type || ''} onChange={e => update('type', e.target.value)}>
            <option value="">All series</option>
            <option value="anime">Reviewed anime</option>
            <option value="web">Reviewed web series</option>
          </select>
        </label>
      )}

      {/* 4. Bottom Row (Full-Width Gold CTA): Apply */}
      <button type="submit" className="wide button-primary" aria-label="Find series">
        Apply
      </button>

      <div className="wide clear-action">
        <button
          type="button"
          className="link-button muted clear-filters-btn"
          onClick={clearFilters}
        >
          Clear filters
        </button>
      </div>

      <p id="tv-availability-help" className="sr-only tv-sr-only">
        Recorded series-wide evidence for the selected country and service. Missing or conflicting evidence stays Unknown.
      </p>
    </form>
    {activeChips.length > 0 && (
      <div className="active-filter-chips" aria-label="Active filters" role="region">
        <span className="chips-title">Active Filters:</span>
        {activeChips.map(({ key, label }) => (
          <button
            key={key}
            type="button"
            className="filter-chip"
            onClick={() => removeChip(key)}
            aria-label={`Remove filter: ${label}`}
          >
            <span>{label}</span>
            <span aria-hidden="true" className="chip-remove"> ×</span>
          </button>
        ))}
      </div>
    )}
    <ResultFeedback resource={resource} requestKey={path} params={params} context={`Active filters: ${Object.entries(values).filter(([key, value]) => !['cursor', 'limit'].includes(key) && value !== '').map(([key, value]) => `${key} ${value}`).join(', ')}.`} />
    <div aria-busy={resource.loading}>{resource.loading ? <Loading announce={false} /> : resource.error ? <ErrorPanel error={resource.error} retry={resource.reload} /> : <><PartialResponseNotice data={resource.data} retry={resource.reload} /><SeriesGrid items={resource.data.items} country={params.get('country')} incomplete={resource.data.response_issues?.omitted > 0} searchQuery={params.get('q') || ''} /><DetailPager data={resource.data} {...{ params, setParams }} /></>}</div>
    {mode === 'ott' && <HubsBrowseSection mediaType="series" />}
  </TvFrame>;
}
