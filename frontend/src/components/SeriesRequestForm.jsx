import React, { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { imageUrl, post } from "../services/api";

export const SERIES_LANGUAGE_OPTIONS = [
  { code: "ml", name: "Malayalam" },
  { code: "ta", name: "Tamil" },
  { code: "te", name: "Telugu" },
  { code: "hi", name: "Hindi" },
  { code: "kn", name: "Kannada" },
  { code: "bn", name: "Bengali" },
  { code: "mr", name: "Marathi" },
  { code: "pa", name: "Punjabi" },
  { code: "gu", name: "Gujarati" },
  { code: "or", name: "Odia" },
  { code: "as", name: "Assamese" },
  { code: "anime", name: "Anime / Japanese" },
  { code: "en", name: "English" },
  { code: "ko", name: "Korean" },
  { code: "other", name: "Other" },
];

export const SERIES_PLATFORM_OPTIONS = [
  "Netflix",
  "Prime Video",
  "JioHotstar",
  "SonyLIV",
  "ZEE5",
  "Sun NXT",
  "ManoramaMAX",
  "Aha",
  "Hoichoi",
  "Apple TV+",
  "Other",
];

export default function SeriesRequestForm({ prefill = null } = {}) {
  const [params] = useSearchParams();
  const [title, setTitle] = useState(() => params.get("title") || params.get("q") || "");
  const [language, setLanguage] = useState(() => params.get("language") || "ml");
  const [isAnime, setIsAnime] = useState(() => params.get("anime") === "true" || params.get("language") === "anime");
  const [seasonNumber, setSeasonNumber] = useState(() => params.get("season") || "1");
  const [platform, setPlatform] = useState(() => params.get("platform") || "");
  const [externalUrl, setExternalUrl] = useState(() => params.get("external_url") || "");
  const [tmdbId, setTmdbId] = useState(() => (params.get("tmdb_id") ? Number(params.get("tmdb_id")) : null));
  const [requesterEmail, setRequesterEmail] = useState("");
  const [whatsappPhone, setWhatsappPhone] = useState("");
  const [notes, setNotes] = useState("");
  const [website, setWebsite] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [result, setResult] = useState();

  useEffect(() => {
    if (!prefill) return;
    if (prefill.title !== undefined) setTitle(prefill.title);
    if (prefill.language !== undefined) setLanguage(prefill.language);
    if (prefill.isAnime !== undefined) setIsAnime(Boolean(prefill.isAnime));
    if (prefill.seasonNumber !== undefined) setSeasonNumber(String(prefill.seasonNumber));
    if (prefill.platform !== undefined) setPlatform(prefill.platform);
    if (prefill.externalUrl !== undefined) setExternalUrl(prefill.externalUrl);
    if (prefill.tmdbId !== undefined) setTmdbId(prefill.tmdbId || null);
    setResult(undefined);
  }, [prefill]);

  const submit = (event) => {
    event.preventDefault();
    setSubmitting(true);
    setResult(undefined);

    const effectiveLang = language === "anime" ? "ja" : language;
    const body = {
      title: title.trim(),
      original_language: effectiveLang,
      is_anime: Boolean(isAnime || language === "anime"),
      season_number: seasonNumber ? Number(seasonNumber) : null,
      ...(tmdbId ? { tmdb_id: Number(tmdbId) } : {}),
      ...(platform ? { platform } : {}),
      ...(externalUrl.trim() ? { external_url: externalUrl.trim() } : {}),
      ...(requesterEmail.trim() ? { requester_email: requesterEmail.trim() } : {}),
      ...(whatsappPhone.trim() ? { whatsapp_phone: whatsappPhone.trim() } : {}),
      ...(notes.trim() ? { notes: notes.trim() } : {}),
      ...(website ? { website } : {}),
    };

    post("/api/v1/series/requests", body)
      .then((value) => setResult(value))
      .catch((error) => setResult({ error: error.message, ...(error.data || {}) }))
      .finally(() => setSubmitting(false));
  };

  const resetForm = () => {
    setResult(undefined);
    setTitle("");
    setNotes("");
    setExternalUrl("");
    setWhatsappPhone("");
    setTmdbId(null);
  };

  if (result?.already_exists && result?.series) {
    const s = result.series;
    return (
      <section className="request-success series-request-exists-card" role="status">
        {s.poster_path && (
          <img
            className="request-poster"
            src={imageUrl(s.poster_path)}
            alt={`${s.name} poster`}
            loading="lazy"
          />
        )}
        <div>
          <h2>Already on OTTTracker</h2>
          <h3>{s.name}</h3>
          <p>{result.detail || `${s.name} is already available in our TV Series catalog.`}</p>
          <div className="series-request-result-actions">
            <Link className="button-link" to={s.url || `/series/${s.id}`}>
              Already on OTTTracker — View Series
            </Link>
            <button type="button" className="link-button" onClick={resetForm}>
              Request another series
            </button>
          </div>
        </div>
      </section>
    );
  }

  if (result?.request_id) {
    return (
      <section className="request-success" role="status">
        {result.poster_path && (
          <img
            className="request-poster"
            src={imageUrl(result.poster_path)}
            alt={`${result.verified_title || result.title} poster`}
            loading="lazy"
          />
        )}
        <div>
          <h2>{result.duplicate ? "Vote added to existing request" : "Series request received"}</h2>
          <h3>
            {result.verified_title || result.title}
            {result.season_number ? ` · Season ${result.season_number}` : ""}
          </h3>
          {result.original_title && result.original_title !== (result.verified_title || result.title) && (
            <p className="muted">{result.original_title}</p>
          )}
          <p>
            {result.duplicate
              ? result.detail || `This series request is already open and now has ${result.request_count} requests.`
              : "We’ve added your series request to our moderation queue. An administrator will verify its streaming availability."}
          </p>
          <p className="series-request-meta-summary">
            Language: <strong>{result.language_name || result.original_language}</strong>
            {result.platform ? <> · Platform: <strong>{result.platform}</strong></> : null}
            {" · "}Requests: <strong>{result.request_count || 1}</strong>
          </p>
          {result.confirmation_email_status === "SENT" && <p>Confirmation email sent.</p>}
          {result.confirmation_email_status === "FAILED" && (
            <p>Request saved; confirmation email delivery will be retried.</p>
          )}
          <small>Request reference: {result.request_id}</small>
          <div className="series-request-result-actions">
            <button type="button" className="link-button" onClick={resetForm}>
              Submit another series request
            </button>
            <Link className="button-link" to="/series">Browse series catalog</Link>
          </div>
        </div>
      </section>
    );
  }

  return (
    <>
      <form className="request" onSubmit={submit} aria-label="Request a TV series">
        <div className="hp-field" aria-hidden="true">
          <label>
            Website
            <input
              name="website"
              type="text"
              tabIndex={-1}
              autoComplete="off"
              value={website}
              onChange={(event) => setWebsite(event.target.value)}
            />
          </label>
        </div>

        <label>
          Series Title *
          <input
            name="title"
            required
            minLength={2}
            maxLength={500}
            value={title}
            onChange={(event) => setTitle(event.target.value)}
            placeholder="e.g. Panchayat, Kerala Crime Files"
          />
        </label>

        <label>
          Original Language *
          <select
            name="original_language"
            required
            value={language}
            onChange={(event) => {
              const val = event.target.value;
              setLanguage(val);
              if (val === "anime") setIsAnime(true);
            }}
          >
            {SERIES_LANGUAGE_OPTIONS.map((item) => (
              <option key={item.code} value={item.code}>
                {item.name}
              </option>
            ))}
          </select>
        </label>

        <label>
          Season (optional)
          <input
            name="season_number"
            type="number"
            min={1}
            max={100}
            step={1}
            inputMode="numeric"
            value={seasonNumber}
            onChange={(event) => setSeasonNumber(event.target.value)}
            placeholder="e.g. 1 (leave blank for full series)"
          />
        </label>

        <label>
          Expected OTT Platform
          <select
            name="platform"
            value={platform}
            onChange={(event) => setPlatform(event.target.value)}
          >
            <option value="">Not specified</option>
            {SERIES_PLATFORM_OPTIONS.map((item) => (
              <option key={item} value={item}>
                {item}
              </option>
            ))}
          </select>
        </label>

        <label>
          TMDB / IMDb Link (optional)
          <input
            name="external_url"
            type="url"
            maxLength={1000}
            pattern="https?://.*"
            value={externalUrl}
            onChange={(event) => setExternalUrl(event.target.value)}
            placeholder="https://www.themoviedb.org/tv/... or https://www.imdb.com/title/..."
          />
        </label>

        <label>
          Email (optional)
          <input
            name="requester_email"
            type="email"
            maxLength={320}
            autoComplete="email"
            value={requesterEmail}
            onChange={(event) => setRequesterEmail(event.target.value)}
            placeholder="you@example.com"
          />
        </label>

        <label>
          WhatsApp / Phone (optional)
          <input
            name="whatsapp_phone"
            type="tel"
            maxLength={40}
            autoComplete="tel"
            value={whatsappPhone}
            onChange={(event) => setWhatsappPhone(event.target.value)}
            placeholder="+91 98765 43210"
          />
        </label>

        <label className="series-anime-toggle">
          <input
            name="is_anime"
            type="checkbox"
            checked={isAnime}
            onChange={(event) => setIsAnime(event.target.checked)}
          />
          <span>This is an Anime / Animated series</span>
        </label>

        <label>
          Notes (optional)
          <textarea
            name="notes"
            maxLength={2000}
            value={notes}
            onChange={(event) => setNotes(event.target.value)}
            placeholder="Season release details, language dubs, or OTT announcement source"
          />
        </label>

        <button type="submit" disabled={submitting}>
          {submitting ? "Checking catalog & submitting…" : "Submit series request"}
        </button>
      </form>

      {result?.error && (
        <div className="request-error" role="alert">
          <p>{result.error}</p>
        </div>
      )}
    </>
  );
}
