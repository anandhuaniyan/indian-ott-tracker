import React, { useState } from "react";
import { Link } from "react-router-dom";
import { imageUrl, post } from "../services/api";
import { SERIES_LANGUAGE_OPTIONS, SERIES_PLATFORM_OPTIONS } from "./SeriesRequestForm";

const OFFER_LABELS = {
  flatrate: "Stream",
  free: "Free",
  ads: "Free w/ Ads",
  rent: "Rent",
  buy: "Buy",
};

const CANONICAL_PLATFORMS = new Set(SERIES_PLATFORM_OPTIONS);

function normalizeFormLanguage(series) {
  if (series.is_anime) return "anime";
  const supported = new Set(SERIES_LANGUAGE_OPTIONS.map((item) => item.code));
  if (series.original_language && supported.has(series.original_language)) {
    return series.original_language;
  }
  return "other";
}

function SeriesDeepResultCard({ series, onPrefillForm }) {
  const tmdbId = series.tmdb_id || series.id;
  const maxSeasons = Math.max(1, Number(series.number_of_seasons) || 1);
  const [season, setSeason] = useState("1");
  const [submitting, setSubmitting] = useState(false);
  const [requestResult, setRequestResult] = useState(null);

  const providers = Array.isArray(series.watch_providers_in) ? series.watch_providers_in : [];
  const formLanguage = normalizeFormLanguage(series);
  const requestPlatform =
    series.suggested_platform && CANONICAL_PLATFORMS.has(series.suggested_platform)
      ? series.suggested_platform
      : "";

  const submitQuickRequest = async () => {
    setSubmitting(true);
    setRequestResult(null);
    const effectiveLang = formLanguage === "anime" ? "ja" : formLanguage;
    const body = {
      title: series.name || series.title,
      original_language: effectiveLang,
      is_anime: Boolean(series.is_anime || formLanguage === "anime"),
      season_number: season ? Number(season) : 1,
      tmdb_id: tmdbId,
      external_url: `https://www.themoviedb.org/tv/${tmdbId}`,
      ...(requestPlatform ? { platform: requestPlatform } : {}),
    };
    try {
      const value = await post("/api/v1/series/requests", body);
      setRequestResult(value);
    } catch (error) {
      setRequestResult({ error: error.message, ...(error.data || {}) });
    } finally {
      setSubmitting(false);
    }
  };

  const prefillForm = () => {
    onPrefillForm?.({
      key: `${tmdbId}-${Date.now()}`,
      title: series.name || series.title || "",
      language: formLanguage,
      isAnime: Boolean(series.is_anime || formLanguage === "anime"),
      seasonNumber: season || "1",
      platform: requestPlatform,
      tmdbId,
      externalUrl: `https://www.themoviedb.org/tv/${tmdbId}`,
    });
  };

  return (
    <article className="series-deep-card">
      <div className="series-deep-poster">
        <img
          loading="lazy"
          decoding="async"
          src={imageUrl(series.poster_path, "w342")}
          alt={`${series.name || series.title} poster`}
          onError={(event) => {
            event.currentTarget.onerror = null;
            event.currentTarget.src = "/placeholder.svg";
          }}
        />
      </div>

      <div className="series-deep-body">
        <div className="series-deep-head">
          <h3>{series.name || series.title}</h3>
          {series.original_name && series.original_name !== (series.name || series.title) && (
            <p className="muted">{series.original_name}</p>
          )}
        </div>

        <div className="series-deep-badges">
          {series.first_air_year && <span className="series-badge">{series.first_air_year}</span>}
          <span className="series-badge series-badge-lang">
            {series.original_language_name || series.original_language || "Unknown"}
          </span>
          {series.number_of_seasons != null && (
            <span className="series-badge">
              {series.number_of_seasons} Season{series.number_of_seasons === 1 ? "" : "s"}
            </span>
          )}
          {series.is_anime && <span className="series-badge series-badge-accent">Anime</span>}
          <span className={`series-badge ${series.in_library ? "series-badge-live" : "series-badge-missing"}`}>
            {series.in_library ? "On OTTTracker" : "Not in catalog"}
          </span>
        </div>

        {series.overview && <p className="series-deep-overview">{series.overview}</p>}

        <div className="series-deep-providers" aria-label="Indian OTT availability">
          <span className="series-deep-providers-label">India OTT:</span>
          {providers.length > 0 ? (
            providers.map((provider, idx) => (
              <span key={`${provider.name}-${provider.type}-${idx}`} className="series-provider-pill">
                {provider.name}
                <small>{OFFER_LABELS[provider.type] || provider.type}</small>
              </span>
            ))
          ) : (
            <span className="muted">No Indian streaming providers listed yet</span>
          )}
        </div>

        <div className="series-deep-actions">
          {series.in_library && series.local_series_id && (
            <Link className="button-link" to={series.url || `/series/${series.local_series_id}`}>
              View on OTTTracker
            </Link>
          )}

          <label className="series-deep-season-pick">
            <span>Season</span>
            <select
              aria-label={`Season for ${series.name || series.title}`}
              value={season}
              onChange={(event) => setSeason(event.target.value)}
            >
              {Array.from({ length: Math.min(maxSeasons, 30) }, (_, index) => String(index + 1)).map((num) => (
                <option key={num} value={num}>
                  Season {num}
                </option>
              ))}
            </select>
          </label>

          <button
            type="button"
            className="series-deep-request-btn"
            disabled={submitting}
            onClick={submitQuickRequest}
          >
            {submitting ? "Requesting…" : "Request This Series"}
          </button>

          {onPrefillForm && (
            <button type="button" className="secondary" onClick={prefillForm}>
              Customize in form
            </button>
          )}
        </div>

        {requestResult && (
          <div
            className={requestResult.error ? "series-deep-feedback error" : "series-deep-feedback"}
            role={requestResult.error ? "alert" : "status"}
          >
            {requestResult.already_exists && requestResult.series ? (
              <p>
                {requestResult.detail || "Already available on OTTTracker."}{" "}
                <Link to={requestResult.series.url || `/series/${requestResult.series.id}`}>
                  Open series page
                </Link>
              </p>
            ) : requestResult.request_id ? (
              <p>
                {requestResult.duplicate
                  ? requestResult.detail || `Vote added (total: ${requestResult.request_count}).`
                  : `Series request queued (${requestResult.request_id}).`}
                {requestResult.confirmation_email_status === "SENT" ? " Confirmation email sent." : ""}
              </p>
            ) : requestResult.error ? (
              <p>{requestResult.error}</p>
            ) : null}
          </div>
        )}
      </div>
    </article>
  );
}

export default function SeriesDeepSearch({ onPrefillForm }) {
  const [query, setQuery] = useState("");
  const [language, setLanguage] = useState("all");
  const [year, setYear] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [data, setData] = useState(null);

  const runSearch = async (event, nextPage = 1) => {
    event?.preventDefault();
    const trimmed = query.trim();
    if (!trimmed) {
      setError("Enter a TV series or anime name to search.");
      return;
    }

    setLoading(true);
    setError("");
    const body = {
      q: trimmed,
      page: nextPage,
      ...(language !== "all" ? { language } : {}),
      ...(year ? { year: Number(year) } : {}),
    };

    try {
      const payload = await post("/api/v1/series/deep-search", body);
      setData(payload);
    } catch (reason) {
      setData(null);
      setError(reason.message || "Live series search is temporarily unavailable.");
    } finally {
      setLoading(false);
    }
  };

  const results = data?.results || [];

  return (
    <section className="series-deep-search" aria-labelledby="series-deep-search-heading">
      <div className="series-deep-header">
        <div>
          <h2 id="series-deep-search-heading">Series Deep Search</h2>
          <p className="muted">
            Search TMDB TV series directly for season counts and Indian OTT availability, then add or open in one click.
          </p>
        </div>
      </div>

      <form className="series-deep-form" onSubmit={(event) => runSearch(event, 1)}>
        <label className="series-deep-query">
          TV Series / Anime Name *
          <input
            type="search"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="e.g. Panchayat, Kerala Crime Files, Suzhal, Solo Leveling"
            maxLength={200}
            required
          />
        </label>

        <label>
          Language
          <select value={language} onChange={(event) => setLanguage(event.target.value)}>
            <option value="all">All languages</option>
            {SERIES_LANGUAGE_OPTIONS.filter((item) => item.code !== "other").map((item) => (
              <option key={item.code} value={item.code}>
                {item.name}
              </option>
            ))}
          </select>
        </label>

        <label>
          First Air Year
          <input
            type="number"
            min={1870}
            max={2200}
            value={year}
            onChange={(event) => setYear(event.target.value)}
            placeholder="Optional"
          />
        </label>

        <button type="submit" disabled={loading}>
          {loading ? "Searching TV…" : "Search Series Live"}
        </button>
      </form>

      {error && (
        <div className="deep-error" role="alert">
          <strong>Series Deep Search unavailable</strong>
          <p>{error}</p>
        </div>
      )}

      {data && (
        <div className="series-deep-results" aria-live="polite">
          <p className="deep-count">
            {data.total_results ?? results.length} live TV series result
            {(data.total_results ?? results.length) === 1 ? "" : "s"}
          </p>
          {results.length > 0 ? (
            <div className="series-deep-grid">
              {results.map((series) => (
                <SeriesDeepResultCard
                  key={series.tmdb_id || series.id}
                  series={series}
                  onPrefillForm={onPrefillForm}
                />
              ))}
            </div>
          ) : (
            <p className="empty">No TMDB TV series matched that query. Use the form below to submit manually.</p>
          )}
        </div>
      )}
    </section>
  );
}
