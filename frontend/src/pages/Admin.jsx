import React, { useEffect, useState } from "react";
import { Link, Navigate, useLocation, useNavigate, useParams } from "react-router-dom";
import { API, imageUrl } from "../services/api";
import { formatLanguageName, loadLanguageOptions } from "../services/languages";

const call = (path, options) =>
  fetch(`${API}${path}`, { credentials: "include", ...options }).then(
    async (response) => {
      if (!response.ok) {
        const payload = await response.json().catch(() => ({}));
        const detail = payload.detail;
        throw new Error(response.status === 401 ? "Unauthenticated" : (typeof detail === "object" ? detail.message : detail) || "Request failed");
      }
      return response.json();
    },
  );
const json = (method, body) => ({
  method,
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify(body),
});
const formatDateTime = (value) =>
  value ? new Date(value).toLocaleString() : "Never";
const useAdmin = (path, refreshMilliseconds = 0) => {
  const [data, setData] = useState(),
    [error, setError] = useState();
  const load = () =>
    call(path)
      .then((value) => { setData(value); setError(undefined); })
      .catch((reason) => setError(reason.message));
  useEffect(() => {
    load();
    if (!refreshMilliseconds) return undefined;
    const timer = window.setInterval(load, refreshMilliseconds);
    return () => window.clearInterval(timer);
  }, [path, refreshMilliseconds]);
  return [data, error, load];
};
const useLanguageOptions = () => {
  const [items, setItems] = useState([]);
  useEffect(() => {
    let current = true;
    loadLanguageOptions()
      .then((value) => current && setItems(value))
      .catch(() => current && setItems([]));
    return () => {
      current = false;
    };
  }, []);
  return items;
};

export const Nav = () => (
  <nav className="admin-nav">
    <Link to="/admin">Dashboard</Link>
    <Link to="/admin/requests">Requests</Link>
    <Link to="/admin/contact-requests">Contact requests</Link>
    <Link to="/admin/maintenance">Maintenance</Link>
    <Link to="/admin/movies">Movies</Link>
    <Link to="/admin/series">TV Series</Link>
    <Link to="/admin/discovery">Discovery</Link>
    <Link to="/admin/ai-activity">AI activity</Link>
    <Link to="/admin/support">Support</Link>
    <Link to="/admin/donations">Donations</Link>
    <Link to="/admin/games">Games scores</Link>
    <Link to="/admin/readers-corner">Reader's Corner</Link>
    <Link to="/admin/research-history">Research history</Link>
    <Link to="/admin/comments">Comments</Link>
    <Link to="/admin/dream-cast">Dream Cast</Link>
    <Link to="/admin/content-safety">Content safety</Link>
    <Link to="/admin/data-health">Data health</Link>
    <Link to="/admin/images">Images</Link>
    <Link to="/admin/ott-research">OTT research</Link>
    <Link to="/admin/ott-gold-set">OTT gold set</Link>
    <Link to="/admin/jobs">Jobs</Link>
    <Link to="/admin/pinterest">Pinterest</Link>
    <Link to="/admin/instagram">Instagram</Link>
    <Link to="/admin/notifications">Notifications</Link>
    <Link to="/admin/sources">Sources</Link>
    <Link to="/admin/system-health">System health</Link>
  </nav>
);

export function GamesScores() {
  const [query, setQuery] = useState("");
  const [gameKey, setGameKey] = useState("");
  const [removeError, setRemoveError] = useState("");
  const [data, error, reload] = useAdmin(`/api/v1/admin/games/scores?q=${encodeURIComponent(query)}&game_key=${encodeURIComponent(gameKey)}`);
  const remove = async id => {
    if (!window.confirm("Remove this leaderboard score?")) return;
    try { await call(`/api/v1/admin/games/scores/${id}`, { method: "DELETE" }); setRemoveError(""); reload(); }
    catch (failure) { setRemoveError(failure.message || "Could not remove score"); }
  };
  if (error) return <Guard error={error}/>;
  return <Page title="Games leaderboard scores">
    <label className="support-search">Player or exact score<input value={query} onChange={event => setQuery(event.target.value)} placeholder="Search display name or score" /></label>
    <label>Game<select aria-label="Game" value={gameKey} onChange={event=>setGameKey(event.target.value)}><option value="">All games</option>{['farm-build','bubble-shooter','fruit-merge','color-sort','pixel-art','block-key','snake','neon-lane','tower-drop','orbit-escape','color-rush','meteor-defender','bridge-runner','memory-blitz','gravity-flip','number-merge-rush','laser-maze','movie-rush'].map(key=><option key={key} value={key}>{key}</option>)}</select></label>
    {removeError && <p role="alert">{removeError}</p>}
    <div className="table-scroll"><table><thead><tr><th>Game</th><th>Player</th><th>Score</th><th>Action</th></tr></thead><tbody>
      {(data?.scores || []).map(score => <tr key={score.id}><td>{score.game_key}</td><td>{score.player}</td><td>{score.score.toLocaleString()}</td><td><button onClick={() => remove(score.id)}>Remove</button></td></tr>)}
    </tbody></table></div>
  </Page>;
}
const Page = ({ title, children }) => (
  <main>
    <h1>{title}</h1>
    <Nav />
    {children}
  </main>
);
const Guard = ({ error }) =>
  error ? (
    <Page title="Admin">
      <p>
        {error}. <Link to="/admin/login">Sign in</Link>
      </p>
    </Page>
  ) : null;
const Table = ({ headers, rows }) => (
  <div className="table-wrap">
    <table>
      <thead>
        <tr>
          {headers.map((item) => (
            <th key={item}>{item}</th>
          ))}
        </tr>
      </thead>
      <tbody>{rows}</tbody>
    </table>
  </div>
);

const duration = (seconds) => {
  const value = Math.max(0, Math.abs(seconds || 0));
  const hours = Math.floor(value / 3600);
  const minutes = Math.floor((value % 3600) / 60);
  return `${hours}h ${minutes}m`;
};
const when = (value) => value ? new Date(value).toLocaleString() : "Never";
const Status = ({ children }) => {
  const value = String(children || "UNKNOWN");
  const tone = /FAILED|DOWN|CONFLICT|OVERDUE|REJECTED|BLOCKED|RESTRICTED/.test(value)
    ? "danger"
    : /PENDING|POSSIBLE|ATTENTION|URGENT|REVIEW|DEGRADED|STALE|QUEUED|RUNNING/.test(value)
      ? "warning"
      : /HEALTHY|SENT|ADDED|APPROVED|CONFIRMED|COMPLETE|MATCHED|RESTORED|SAFE/.test(value)
        ? "success"
        : "neutral";
  return <strong className={`admin-status admin-status-${tone}`}>{value.replaceAll("_", " ")}</strong>;
};
const sourceStatus = (source) => {
  if (!source.enabled)
    return ["ottplay", "justwatch"].includes(source.source) ? "DISABLED" : "NOT_CONFIGURED";
  return source.status || (source.healthy ? "HEALTHY" : "DEGRADED");
};
const Pager = ({ data, onPage }) => data?.pages > 1 ? (
  <nav className="pager" aria-label="Pagination">
    <button disabled={data.page <= 1} onClick={() => onPage(data.page - 1)}>Previous</button>
    <span>Page {data.page} of {data.pages} · {data.total} records</span>
    <button disabled={data.page >= data.pages} onClick={() => onPage(data.page + 1)}>Next</button>
  </nav>
) : null;

const maintenanceServices = ["Website", "Movies", "Movie Search", "OTT Calendar", "Movie Pages", "Images", "API", "Movie Updates", "Admin Panel", "Background Jobs", "Other"];
const emptyMaintenance = {
  title: "OTT Tracker System Maintenance",
  description: "",
  start_time: "",
  end_time: "",
  affected_services: [],
  impact_level: "LOW",
  impact_message: "Brief interruptions may occur.",
};
const localDateTimeValue = (value) => {
  if (!value) return "";
  const date = new Date(value);
  const offset = date.getTimezoneOffset() * 60000;
  return new Date(date.getTime() - offset).toISOString().slice(0, 16);
};

export function Maintenance() {
  const [data, error, reload] = useAdmin("/api/v1/admin/maintenance", 15000);
  const [form, setForm] = useState(emptyMaintenance);
  const [editingId, setEditingId] = useState(null);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState("");
  if (error) return <Guard error={error} />;
  const updateField = (field, value) => setForm((current) => ({ ...current, [field]: value }));
  const toggleService = (service) => updateField(
    "affected_services",
    form.affected_services.includes(service)
      ? form.affected_services.filter((item) => item !== service)
      : [...form.affected_services, service],
  );
  const payload = () => ({
    ...form,
    start_time: new Date(form.start_time).toISOString(),
    end_time: new Date(form.end_time).toISOString(),
  });
  const submit = (event) => {
    event.preventDefault();
    setSaving(true);
    setMessage("");
    call(
      editingId ? `/api/v1/admin/maintenance/${editingId}` : "/api/v1/admin/maintenance",
      json(editingId ? "PATCH" : "POST", payload()),
    ).then(() => {
      setMessage(editingId ? "Maintenance window updated." : "Maintenance window scheduled.");
      setEditingId(null);
      setForm(emptyMaintenance);
      reload();
    }).catch((reason) => setMessage(reason.message)).finally(() => setSaving(false));
  };
  const edit = (item) => {
    setEditingId(item.id);
    setForm({
      title: item.title,
      description: item.description,
      start_time: localDateTimeValue(item.start_time),
      end_time: localDateTimeValue(item.end_time),
      affected_services: item.affected_services || [],
      impact_level: item.impact_level,
      impact_message: item.impact_message,
    });
  };
  const action = (item, status) => call(
    `/api/v1/admin/maintenance/${item.id}`,
    json("PATCH", { status }),
  ).then(reload).catch((reason) => setMessage(reason.message));
  const remove = (item) => call(
    `/api/v1/admin/maintenance/${item.id}`,
    { method: "DELETE" },
  ).then(reload).catch((reason) => setMessage(reason.message));
  const availableServices = [...new Set([...maintenanceServices, ...(form.affected_services || [])])];
  return <Page title="Maintenance">
    <form className="admin-form maintenance-admin-form" onSubmit={submit}>
      <h2>{editingId ? "Edit maintenance window" : "Schedule maintenance"}</h2>
      <label>Title<input required minLength="3" maxLength="200" value={form.title} onChange={(event) => updateField("title", event.target.value)} /></label>
      <div className="admin-field-grid"><label>Start time<input required type="datetime-local" value={form.start_time} onChange={(event) => updateField("start_time", event.target.value)} /></label><label>End time<input required type="datetime-local" value={form.end_time} onChange={(event) => updateField("end_time", event.target.value)} /></label></div>
      <fieldset><legend>Affected services</legend><div className="maintenance-service-options">{availableServices.map((service) => <label key={service}><input type="checkbox" checked={form.affected_services.includes(service)} onChange={() => toggleService(service)} />{service}</label>)}</div></fieldset>
      <label>Expected impact<select value={form.impact_level} onChange={(event) => updateField("impact_level", event.target.value)}>{["NONE", "LOW", "MEDIUM", "HIGH", "CRITICAL"].map((level) => <option key={level}>{level}</option>)}</select></label>
      <label>Impact message<input required minLength="3" maxLength="500" value={form.impact_message} onChange={(event) => updateField("impact_message", event.target.value)} /></label>
      <label>Description<textarea required minLength="3" maxLength="5000" value={form.description} onChange={(event) => updateField("description", event.target.value)} /></label>
      <div className="admin-actions"><button disabled={saving}>{saving ? "Saving…" : editingId ? "Save changes" : "Schedule maintenance"}</button>{editingId && <button type="button" onClick={() => { setEditingId(null); setForm(emptyMaintenance); }}>Cancel edit</button>}</div>
      {message && <p role="status">{message}</p>}
    </form>
    <section className="maintenance-admin-list" aria-labelledby="maintenance-list-heading"><h2 id="maintenance-list-heading">Maintenance windows</h2>{!data ? <p>Loading…</p> : data.items.length ? data.items.map((item) => <article key={item.id}><header><h3>{item.title}</h3><Status>{item.status}</Status></header><p>{formatDateTime(item.start_time)} – {formatDateTime(item.end_time)}</p><p>{item.impact_level} · {item.impact_message}</p><p>{item.affected_services?.join(", ") || "No affected services specified"}</p><div className="admin-actions"><button onClick={() => edit(item)}>Edit</button>{item.stored_status === "SCHEDULED" && <><button onClick={() => action(item, "COMPLETED")}>Mark completed</button><button onClick={() => action(item, "CANCELLED")}>Cancel maintenance</button></>}{item.stored_status === "CANCELLED" && <button className="danger" onClick={() => remove(item)}>Delete</button>}</div></article>) : <p className="empty">No maintenance windows have been created.</p>}</section>
  </Page>;
}

export function Login() {
  return <Navigate to="/login?returnTo=/admin" replace />;
}

export function Dashboard() {
  const [data, error] = useAdmin("/api/v1/admin/dashboard");
  const navigate = useNavigate();
  if (error) return <Guard error={error} />;
  if (!data)
    return (
      <Page title="Admin dashboard">
        <p>Loading…</p>
      </Page>
    );
  const logout = () =>
    call("/api/v1/auth/logout", { method: "POST" }).then(() =>
      navigate("/login"),
    );
  return (
    <Page title="Admin dashboard">
      <button onClick={logout}>Log out</button>
      <div className="metrics">
        {[
          ["Total movies", data.total_movies, "/admin/movies"],
          ["TV Series Curation", "Manage", "/admin/series"],
          ["Movies added today", data.movies_added_today, "/admin/movies?sort=newest"],
          ["Movies added this week", data.movies_added_this_week, "/admin/movies?sort=newest"],
          ["Discovered today", data.discovered_today, "/admin/discovery"],
          ["Imported today", data.discovery_imported_today, "/admin/discovery?status=IMPORTED"],
          ["Discovery review", data.discovery_review_today, "/admin/discovery?status=NEEDS_REVIEW"],
          ["Requests pending", data.pending_requests, "/admin/requests?status=PENDING"],
          ["Requests reviewing", data.reviewing_requests, "/admin/requests?status=REVIEWING"],
          ["Requests added", data.added_requests, "/admin/requests?status=ADDED"],
          ["Comments pending", data.pending_comments, "/admin/comments?status=PENDING"],
          ["OTT releases confirmed", data.ott_confirmed, "/admin/ott-research"],
          ["Upcoming OTT releases", data.upcoming_ott, "/admin/ott-research?release=UPCOMING"],
          ["OTT missing", data.missing_ott, "/admin/movies?ott=missing"],
          ["OTT needs review", data.ott_needs_review, "/admin/ott-research?status=NEEDS_REVIEW"],
          ["Movies missing images", data.movies_missing_images, "/admin/movies?poster=missing"],
          ["Movies missing IMDb rating", data.movies_missing_imdb_rating, "/admin/movies?imdb=missing"],
          ["Movies missing trailer", data.movies_missing_trailer, "/admin/movies?trailer=missing"],
          ["Failed jobs", data.failed_jobs, "/admin/jobs?status=FAILED"],
        ].map(([label, value, href]) => (
          <Link className="metric-link" to={href} key={label}>
            <strong>{value}</strong>
            <span>{label}</span>
          </Link>
        ))}
      </div>
      {data.language_health && (
        <section className="admin-panel">
          <h2>Language health</h2>
          <div className="metrics">
            <article><strong>{data.language_health.null_original_language_count}</strong><span>Null original language</span></article>
            <article><strong>{data.language_health.unknown_language_count}</strong><span>Unknown language</span></article>
            <article><strong>{data.language_health.unsupported_language_count}</strong><span>Unsupported language</span></article>
            <article><strong>{data.language_health.language_mismatch_count}</strong><span>Language mismatch</span></article>
          </div>
          <div className="admin-language-coverage">
            {data.language_health.by_language.map((item) => (
              <article key={item.code}>
                <h3>{item.language}</h3>
                <dl>
                  <div><dt>Movies</dt><dd>{item.total}</dd></div>
                  <div><dt>Correct</dt><dd>{item.correct}</dd></div>
                  <div><dt>Mismatch</dt><dd>{item.mismatch}</dd></div>
                </dl>
              </article>
            ))}
          </div>
        </section>
      )}
      <section className="admin-panel">
        <h2>Actionable alerts</h2>
        <div className="admin-alerts">
          {(data.alerts || []).map((item) => (
            <Link className={`admin-alert admin-alert-${item.severity}`} to={item.href} key={item.href}>{item.label}</Link>
          ))}
          {!data.alerts?.length && <p className="empty">No current alerts.</p>}
        </div>
      </section>
      <section className="admin-panel">
        <h2>Movie discovery schedule</h2>
        <p>
          Runs at 08:00 and 20:00 in {data.discovery?.timezone}. Next run: {when(data.discovery?.next_run)}.
        </p>
        <div className="metrics">
          {["morning", "evening"].map((slot) => {
            const run = data.discovery?.slots?.[slot];
            return <article className="metric-link" key={slot}>
              <strong>{run ? run.status : "NOT RUN"}</strong>
              <span>{slot[0].toUpperCase() + slot.slice(1)} · {run ? when(run.started_at) : "No history"}</span>
            </article>;
          })}
        </div>
      </section>
      <section className="admin-panel">
        <h2>Quick actions</h2>
        <div className="admin-quick-actions">
          <Link className="button-link" to="/admin/requests?status=PENDING">Review pending requests</Link>
          <Link className="button-link" to="/admin/ott-research?status=CONFLICTING">Review OTT conflicts</Link>
          <Link className="button-link" to="/admin/comments?status=PENDING">Moderate comments</Link>
          <Link className="button-link" to="/admin/requests?email_status=FAILED">Retry failed emails</Link>
          <Link className="button-link" to="/admin/movies?trailer=missing">View missing trailers</Link>
          <Link className="button-link" to="/admin/sources">Run source sync</Link>
        </div>
      </section>
      <section className="admin-panel">
        <header><h2>Research today</h2><Link to="/admin/research-history">Open history</Link></header>
        <div className="admin-source-grid">{[["Automated research", data.research?.automated], ["Manual research", data.research?.manual]].map(([label, values]) => <article key={label}><h3>{label}</h3><dl>{Object.entries(values || {}).map(([name, value]) => <div key={name}><dt>{name.replaceAll("_", " ")}</dt><dd>{value}</dd></div>)}</dl></article>)}</div>
        <h3>Currently running</h3><div className="admin-activity">{(data.research?.currently_running || []).map((run) => <article key={run.run_id}><time>{when(run.started_at || run.created_at)}</time><strong>{run.category}</strong><span>{run.trigger_type.replaceAll("_", " ")}</span><Link to={`/admin/research-history/${run.run_id}`}>View</Link></article>)}{!data.research?.currently_running?.length && <p className="empty">No research is currently running.</p>}</div>
      </section>
      <h2>Source health</h2>
      <div className="admin-source-grid">
        {(data.sources || []).map((source) => (
          <article key={source.source}>
            <header><h3>{source.label}</h3><Status>{sourceStatus(source)}</Status></header>
            <small>Last success: {when(source.last_success)}</small>
            {source.last_error && <p className="admin-safe-error">{source.last_error}</p>}
          </article>
        ))}
      </div>
      <h2>Recent activity</h2>
      <div className="admin-activity">
        {(data.recent_activity || []).map((item) => (
          <article key={item.id}><time>{when(item.timestamp)}</time><strong>{item.event}</strong><span>{item.target}</span><small>{item.status || ""}</small></article>
        ))}
      </div>
      <h2>Job health</h2>
      <Table
        headers={[
          "Task",
          "Cursor / processed",
          "Last success",
          "Last failure",
          "Last error",
        ]}
        rows={data.jobs.map((job) => (
          <tr key={job.task}>
            <td>{job.task}</td>
            <td>
              {job.cursor} / {job.processed_count}
            </td>
            <td>{when(job.last_success)}</td>
            <td>{job.last_failure ? when(job.last_failure) : "—"}</td>
            <td>{job.last_error || "—"}</td>
          </tr>
        ))}
      />
      <h2>Recent notifications</h2>
      {data.recent_notifications.map((item) => (
        <p key={item.id}>
          <strong>{item.severity}</strong> · {item.channel} · {item.message}
        </p>
      ))}
    </Page>
  );
}

export function Discovery() {
  const languageOptions = useLanguageOptions();
  const location = useLocation();
  const initial = new URLSearchParams(location.search);
  const [status, setStatus] = useState(initial.get("status") || "NEEDS_REVIEW");
  const [language, setLanguage] = useState("");
  const [page, setPage] = useState(1);
  const path = `/api/v1/admin/discovery?status=${encodeURIComponent(status)}&language=${encodeURIComponent(language)}&page=${page}`;
  const [data, error, reload] = useAdmin(path, 60000);
  const [runMessage, setRunMessage] = useState("");
  const runDiscovery = (deep) => {
    const label = deep ? "deep 365-day reconciliation" : "regular movie discovery";
    if (!window.confirm(`Start ${label} now?`)) return;
    call("/api/v1/admin/discovery/run", json("POST", { deep, confirmed: true }))
      .then((value) => setRunMessage(`Queued ${label}. Research run ${value.run_id}.`))
      .catch((reason) => setRunMessage(reason.message));
  };
  const act = (id, action) => {
    const movieId = action === "match_existing" ? window.prompt("Local movie ID") : undefined;
    if (action === "match_existing" && !movieId) return;
    call(`/api/v1/admin/discovery/${id}`, json("PATCH", {
      action,
      movie_id: movieId ? Number(movieId) : null,
    })).then(reload).catch((reason) => window.alert(reason.message));
  };
  if (error) return <Guard error={error} />;
  return <Page title="Movie discovery">
    <p>
      Automatic scans run at 08:00 and 20:00 in {data?.timezone || "the site timezone"}.
      {data?.next_run && <> Next run: {when(data.next_run)}.</>}
    </p>
    <div className="admin-request-actions">
      <button onClick={() => runDiscovery(false)}>RUN MOVIE DISCOVERY NOW</button>
      <button onClick={() => runDiscovery(true)}>RUN DEEP RECONCILIATION</button>
      <Link className="button-link" to="/admin/research-history?category=DISCOVERY">View research history</Link>
    </div>
    {runMessage && <p role="status">{runMessage}</p>}
    <div className="filters">
      <select value={status} onChange={(event) => { setStatus(event.target.value); setPage(1); }}>
        <option value="NEEDS_REVIEW">Needs review</option>
        <option value="IMPORTED">Imported</option>
        <option value="EXISTING">Already exists</option>
        <option value="FAILED">Failed</option>
        <option value="FILTERED">Filtered</option>
        <option value="IGNORED">Ignored</option>
      </select>
      <select value={language} onChange={(event) => { setLanguage(event.target.value); setPage(1); }}>
        <option value="">All languages</option>
        {languageOptions.map((item) => <option key={item.code} value={item.code}>{item.name}</option>)}
      </select>
      <button onClick={reload}>Refresh</button>
    </div>
    {!data ? <p>Loading…</p> : <>
      <div className="metrics">
        {Object.entries(data.counts || {}).map(([label, value]) => (
          <article className="metric-link" key={label}><strong>{value}</strong><span>{label.replaceAll("_", " ")}</span></article>
        ))}
      </div>
      <Table headers={["Movie", "Identity", "Release", "Status / match", "Last seen", "Actions"]} rows={data.items.map((item) => (
        <tr key={item.id}>
          <td><strong>{item.title}</strong>{item.original_title && item.original_title !== item.title && <small>{item.original_title}</small>}</td>
          <td>{item.source} · {item.tmdb_id || item.external_key}{item.imdb_id && <small>{item.imdb_id}</small>}</td>
          <td>{item.language || "—"} · {item.release_date || "Unknown"}</td>
          <td><Status>{item.status}</Status><small>{item.match_reason || item.last_error || "—"}</small>{item.matched_movie_id && <Link to={`/movies/${item.matched_movie_id}`}>Local movie {item.matched_movie_id}</Link>}</td>
          <td>{when(item.last_seen_at)}</td>
          <td><div className="admin-actions"><button onClick={() => act(item.id, "match_existing")}>Match</button><button onClick={() => act(item.id, "duplicate")}>Duplicate</button><button onClick={() => act(item.id, "wrong_language")}>Wrong language</button><button onClick={() => act(item.id, "tv_series")}>TV</button><button onClick={() => act(item.id, "ignore")}>Ignore</button></div></td>
        </tr>
      ))}/>
      {!data.items.length && <p className="empty">No discovery candidates match these filters.</p>}
      <Pager data={data} onPage={setPage}/>
      <h2>Recent runs</h2>
      <Table headers={["Slot", "Window", "Result", "Counts", "Completed"]} rows={data.runs.map((run) => (
        <tr key={run.id}><td>{run.run_type} · {run.slot}</td><td>{run.window_start} – {run.window_end}</td><td><Status>{run.status}</Status></td><td>{run.candidates_discovered} found · {run.new_movies_imported} imported · {run.needs_review} review · {run.failed} failed</td><td>{when(run.completed_at)}</td></tr>
      ))}/>
    </>}
  </Page>;
}

export function Requests() {
  const location = useLocation();
  const initial = new URLSearchParams(location.search);
  const [status, setStatus] = useState(initial.get("status") || ""),
    [search, setSearch] = useState(initial.get("search") || ""),
    [emailStatus, setEmailStatus] = useState(initial.get("email_status") || ""),
    [local, setLocal] = useState(initial.get("local") || ""),
    [age, setAge] = useState(initial.get("age") || ""),
    [sort, setSort] = useState(initial.get("sort") || "newest"),
    [page, setPage] = useState(Number(initial.get("page")) || 1),
    [query, setQuery] = useState(initial.toString());
  const [reasons, setReasons] = useState({});
  const [actionError, setActionError] = useState();
  const [notifying, setNotifying] = useState(null);
  const [data, error, reload] = useAdmin(`/api/v1/admin/requests?${query}`, 15000);
  const action = (path, options) => {
    setActionError(undefined);
    return call(path, options).then(reload).catch((reason) => setActionError(reason.message));
  };
  const update = (id, value, extra = {}) => action(
    `/api/v1/admin/requests/${id}`,
    json("PATCH", { status: value, ...extra }),
  );
  const retry = (id, kind) => action(
    `/api/v1/admin/requests/${id}/emails/${kind}/retry`,
    { method: "POST" },
  );
  const notifyRequester = (id) => {
    setNotifying(id);
    setActionError(undefined);
    return call(`/api/v1/admin/requests/${id}/notify-requester`, { method: "POST" })
      .then(reload)
      .catch((reason) => setActionError(reason.message))
      .finally(() => setNotifying(null));
  };
  const researchQueue = () => call("/api/v1/admin/research/preview")
    .then((preview) => {
      if (!window.confirm(`Eligible movies: ${preview.eligible_count}\nEstimated batch size: ${preview.batch_size}\n\nStart research?`)) return null;
      return call("/api/v1/admin/research/run", json("POST", { confirmed: true, scope: "full" }));
    })
    .then((value) => value && setActionError(`Research queued. Run ${value.run_id}`))
    .catch((reason) => setActionError(reason.message));
  const researchRequest = (id) => action(
    `/api/v1/admin/research/requests/${encodeURIComponent(id)}`,
    json("POST", { confirmed: true, scope: "full" }),
  );
  const applyFilters = (overrides = {}) => {
    const params = new URLSearchParams();
    const values = { search, status, email_status: emailStatus, local, age, sort, page: overrides.page || 1, ...overrides };
    Object.entries(values).forEach(([key, value]) => value && params.set(key, value));
    setPage(Number(values.page) || 1);
    setQuery(params.toString());
  };
  if (error) return <Guard error={error} />;
  return (
    <Page title="Movie requests">
      <form
        className="toolbar"
        onSubmit={(event) => {
          event.preventDefault();
          applyFilters();
        }}
      >
        <input
          value={search}
          onChange={(event) => setSearch(event.target.value)}
          placeholder="Search title, email or ID"
        />
        <select
          value={status}
          onChange={(event) => setStatus(event.target.value)}
        >
          <option value="">All statuses</option>
          {["PENDING", "REVIEWING", "FOUND", "ADDED", "REJECTED"].map(
            (item) => (
              <option key={item}>{item}</option>
            ),
          )}
        </select>
        <select value={emailStatus} onChange={(event) => setEmailStatus(event.target.value)} aria-label="Email status">
          <option value="">All email states</option>
          <option value="FAILED">Email failed</option>
          <option value="PENDING">Email pending</option>
          <option value="NOT_CONFIGURED">Email not configured</option>
          <option value="SENT">Email sent</option>
        </select>
        <select value={local} onChange={(event) => setLocal(event.target.value)} aria-label="Local movie status">
          <option value="">Any local status</option>
          <option value="exists">Movie exists locally</option>
          <option value="missing">Movie missing locally</option>
        </select>
        <select value={age} onChange={(event) => setAge(event.target.value)} aria-label="Request age">
          <option value="">Any age</option>
          <option value="24">Older than 24 hours</option>
          <option value="36">Older than 36 hours</option>
          <option value="48">Older than 48 hours</option>
        </select>
        <select value={sort} onChange={(event) => setSort(event.target.value)} aria-label="Sort requests">
          <option value="newest">Newest</option><option value="oldest">Oldest</option>
          <option value="highest_age">Highest age</option><option value="recently_updated">Recently updated</option>
        </select>
        <button>Filter</button>
        <button type="button" onClick={reload}>Refresh</button>
      </form>
      {actionError && <p className="admin-error" role="alert">{actionError}</p>}
      <div className="admin-request-actions">
        <button type="button" onClick={researchQueue}>RESEARCH NOW</button>
        <Link className="button-link" to="/admin/research-history?tab=movie_requests">Request research history</Link>
        <Link className="button-link" to="/admin/series?tab=requests">TV Series Requests</Link>
      </div>
      {data?.counters && (
        <div className="admin-counter-tabs" aria-label="Request status counters">
          {Object.entries(data.counters).map(([key, value]) => (
            <button className={status === (key === "ALL" ? "" : key) ? "active" : ""} key={key} onClick={() => { const next = key === "ALL" ? "" : key; setStatus(next); applyFilters({ status: next, page: 1 }); }}>{key.replaceAll("_", " ")} <strong>{value}</strong></button>
          ))}
        </div>
      )}
      {!data ? (
        <p>Loading…</p>
      ) : (
        <div className="admin-request-list">
          {data.items.map((item) => (
            <article className="admin-request-card" key={item.request_id}>
              <img className="admin-request-poster" src={imageUrl(item.poster_path)} alt={`${item.verified_title} poster`} loading="lazy" />
              <div className="admin-request-content">
                <div className="admin-request-heading">
                  <div>
                    <h2>{item.verified_title}</h2>
                    {item.original_title && item.original_title !== item.verified_title && <p>{item.original_title}</p>}
                  </div>
                  <Status>{item.status}</Status>
                  <Status>{item.sla || "NORMAL"}</Status>
                  {item.movie_existed_at_submission && <span className="local-info">Movie exists locally</span>}
                </div>
                <dl className="admin-request-facts">
                  <div><dt>External ID</dt><dd>{item.movie_external_id || "Historical request"}</dd></div>
                  {item.local_movie_id && <div><dt>Local Movie ID</dt><dd>{item.local_movie_id}</dd></div>}
                  <div><dt>IMDb</dt><dd>{item.imdb_id || "—"}</dd></div>
                  <div><dt>Release</dt><dd>{item.release_date || item.release_year || "—"}</dd></div>
                  <div><dt>Language</dt><dd>{item.language_name || item.language || "—"}</dd></div>
                  <div><dt>Director</dt><dd>{item.director || "—"}</dd></div>
                  <div><dt>Requester</dt><dd>{item.email}</dd></div>
                  <div><dt>WhatsApp / Phone</dt><dd>{item.whatsapp_phone || "Not supplied"}</dd></div>
                  <div><dt>Reference</dt><dd>{item.request_id}</dd></div>
                  <div><dt>Created</dt><dd>{new Date(item.created_at).toLocaleString()}</dd></div>
                  <div><dt>Last updated</dt><dd>{when(item.updated_at)}</dd></div>
                  <div><dt>Age</dt><dd>{duration(item.age_seconds)}</dd></div>
                  <div><dt>48-hour target</dt><dd>{duration(item.target_seconds)} {item.target_seconds < 0 ? "overdue" : "remaining"}</dd></div>
                </dl>
                {item.details && <p><strong>User details:</strong> {item.details}</p>}
                <div className="email-states">
                  {Object.entries(item.emails).map(([kind, delivery]) => (
                    <div key={kind}>
                      <strong>{kind.replaceAll("_", " ")} email</strong>
                      <span>{delivery.status}</span>
                      <small>{delivery.sent_at ? new Date(delivery.sent_at).toLocaleString() : delivery.last_error || "Not sent"} · {delivery.attempt_count || 0} attempts</small>
                      {delivery.status !== "SENT" && (kind === "confirmation" || kind === "admin_notification" || kind === "rejection" && item.status === "REJECTED") && (
                        <button onClick={() => retry(item.request_id, kind)}>Retry {kind}</button>
                      )}
                    </div>
                  ))}
                </div>
                <div className="admin-request-actions">
                  <Link className="button-link" to={`/admin/requests/${item.request_id}`}>Open details</Link>
                  <button onClick={() => researchRequest(item.request_id)}>RESEARCH THIS MOVIE</button>
                  {item.status === "PENDING" && <button onClick={() => update(item.request_id, "REVIEWING")}>Review</button>}
                  {["PENDING", "REVIEWING"].includes(item.status) && <button onClick={() => update(item.request_id, "FOUND")}>Mark Found</button>}
                  {["PENDING", "REVIEWING", "FOUND"].includes(item.status) && item.movie_external_id && !item.local_movie_id && (
                    <button onClick={() => action(`/api/v1/admin/deep-search/movies/${item.movie_external_id}/import`, { method: "POST" })}>Add Movie</button>
                  )}
                  {["PENDING", "REVIEWING", "FOUND"].includes(item.status) && <button onClick={() => update(item.request_id, "ADDED")}>Mark Added</button>}
                  {["PENDING", "REVIEWING", "FOUND"].includes(item.status) && (
                    <>
                      <input aria-label={`Public rejection reason for ${item.verified_title}`} value={reasons[item.request_id] || ""} onChange={(event) => setReasons({ ...reasons, [item.request_id]: event.target.value })} placeholder="Optional public rejection reason" />
                      <button onClick={() => update(item.request_id, "REJECTED", { public_rejection_reason: reasons[item.request_id] || null })}>Reject</button>
                    </>
                  )}
                  {item.local_movie_id && <Link className="button-link" to={`/movies/${item.local_movie_id}`}>View Movie</Link>}
                  {item.status === "ADDED" && item.emails?.completion?.status !== "SENT" && (
                    <button disabled={notifying === item.request_id} onClick={() => notifyRequester(item.request_id)}>
                      {notifying === item.request_id ? "Notifying…" : "Notify Requester"}
                    </button>
                  )}
                  {item.emails?.completion?.status === "SENT" && <span className="local-info">✓ Requester notified {when(item.emails.completion.sent_at)}</span>}
                </div>
              </div>
            </article>
          ))}
          {!data.items.length && <p className="empty">No movie requests match these filters.</p>}
          <Pager data={data} onPage={(next) => applyFilters({ page: next })} />
        </div>
      )}
    </Page>
  );
}

export function ContactRequests() {
  const { requestId } = useParams();
  const [type, setType] = useState("");
  const [status, setStatus] = useState("");
  const [search, setSearch] = useState(requestId || "");
  const [page, setPage] = useState(1);
  const [message, setMessage] = useState("");
  const query = new URLSearchParams({ ...(type && { request_type: type }), ...(status && { status }), ...(search && { search }), page: String(page), page_size: "50" });
  const [data, error, reload] = useAdmin(`/api/v1/admin/contact-requests?${query}`, 15000);
  const update = (id, action) => {
    setMessage("");
    call(`/api/v1/admin/contact-requests/${encodeURIComponent(id)}`, json("PATCH", { action }))
      .then(() => { setMessage(`${id} updated.`); reload(); })
      .catch((reason) => setMessage(reason.message));
  };
  const research = (item, scope) => {
    if (!item.local_movie_id) return setMessage("This report is not linked to a local movie yet.");
    return call(`/api/v1/admin/research/movies/${item.local_movie_id}`, json("POST", { confirmed: true, scope }))
      .then((value) => setMessage(`Research queued. Run ${value.run_id}.`))
      .catch((reason) => setMessage(reason.message));
  };
  const resendDiscord = (item) => {
    setMessage("");
    return call(`/api/v1/admin/contact-requests/${encodeURIComponent(item.request_id)}/notifications/discord/retry`, { method: "POST" })
      .then((value) => { setMessage(`Discord delivery ${value.status.toLowerCase()}.`); reload(); })
      .catch((reason) => setMessage(reason.message));
  };
  const resendEmail = (item, event = "RECEIVED") => {
    setMessage("");
    return call(`/api/v1/admin/contact-requests/${encodeURIComponent(item.request_id)}/emails/${event}/retry`, { method: "POST" })
      .then((value) => { setMessage(`Email delivery ${value.status.toLowerCase()}.`); reload(); })
      .catch((reason) => setMessage(reason.message));
  };
  const typeTabs = [["", "All"], ["WEBSITE_ISSUE", "Issues"], ["INCORRECT_MOVIE", "Incorrect movie data"], ["INCORRECT_OTT", "Incorrect OTT data"], ["ACCESS_REQUEST", "Access requests"], ["OTHER", "Other"]];
  const statusTabs = [["NEW", "New"], ["IN_PROGRESS", "In progress"], ["RESOLVED", "Resolved"], ["APPROVED", "Approved"], ["REJECTED", "Rejected"]];
  if (error) return <Guard error={error} />;
  return <Page title="Contact requests">
    <p>Private issue, correction, and access submissions. Contact details are visible only in this authenticated admin area.</p>
    <div className="admin-counter-tabs" aria-label="Contact request types">{typeTabs.map(([value, label]) => <button key={label} className={type === value ? "active" : ""} onClick={() => { setType(value); setPage(1); }}>{label} {data?.type_counts?.[value || "ALL"] ?? 0}</button>)}</div>
    <div className="admin-counter-tabs" aria-label="Contact request statuses">{statusTabs.map(([value, label]) => <button key={value} className={status === value ? "active" : ""} onClick={() => { setStatus(status === value ? "" : value); setPage(1); }}>{label} {data?.status_counts?.[value] ?? 0}</button>)}</div>
    <form className="toolbar" onSubmit={(event) => { event.preventDefault(); setPage(1); reload(); }}><label>Search private inbox<input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Name, contact, movie, comment or ID" /></label><button>Search</button><button type="button" onClick={reload}>Refresh</button></form>
    {message && <p role="status">{message}</p>}
    {!data ? <p>Loading…</p> : <div className="admin-contact-list">{data.items.map((item) => <article className="admin-panel" key={item.request_id}>
      <header><div><h2>{item.type_label}</h2><p>{item.request_id} · {when(item.created_at)}</p></div><Status>{item.status}</Status></header>
      <dl className="admin-request-facts">
        <div><dt>Name</dt><dd>{item.name || "Not supplied"}</dd></div><div><dt>WhatsApp</dt><dd>{item.whatsapp ? <a href={`https://wa.me/${item.whatsapp.replace(/\D/g, "")}`}>{item.whatsapp}</a> : "Not supplied"}</dd></div><div><dt>Phone</dt><dd>{item.phone ? <a href={`tel:${item.phone}`}>{item.phone}</a> : "Not supplied"}</dd></div><div><dt>Email</dt><dd>{item.email ? <a href={`mailto:${item.email}`}>{item.email}</a> : "Not supplied"}</dd></div>
        <div><dt>Movie</dt><dd>{item.movie_name || "Not applicable"}</dd></div><div><dt>TMDB ID</dt><dd>{item.tmdb_id || "Not supplied"}</dd></div><div><dt>Issue type</dt><dd>{item.issue_type || "Not supplied"}</dd></div><div><dt>Discord</dt><dd><Status>{item.discord_status}</Status></dd></div>
        <div><dt>Receipt email</dt><dd><Status>{item.receipt_email_status}</Status></dd></div><div><dt>Outcome email</dt><dd><Status>{item.outcome_email_status || "PENDING"}</Status></dd></div>
        {item.request_type === "INCORRECT_OTT" && <><div><dt>Reported platform</dt><dd>{item.expected_ott_platform || "Unknown"}</dd></div><div><dt>Reported OTT date</dt><dd>{item.expected_ott_release_date || "Unknown"}</dd></div></>}
      </dl>
      <h3>Comment</h3><p className="pre-wrap">{item.comment}</p>
      <h3>Screenshot</h3>
      {item.screenshot_url ? <div className="admin-report-screenshot"><a href={`${API}${item.screenshot_url}`} target="_blank" rel="noreferrer"><img src={`${API}${item.screenshot_url}`} alt={`Screenshot attached to ${item.request_id}`} loading="lazy" /></a><a href={`${API}${item.screenshot_url}`} target="_blank" rel="noreferrer">Open full image</a></div> : <p className="empty">No screenshot attached</p>}
      <h3>Discord delivery history</h3>
      <div className="admin-research-grid">{(item.discord_delivery_history || []).map((delivery, index) => <article key={`${delivery.notification_type}-${index}`}><header><strong>{delivery.notification_type.replaceAll("_", " ")}</strong><Status>{delivery.status}</Status></header><p>{delivery.attempt_count} attempt(s) · {delivery.sent_at ? when(delivery.sent_at) : delivery.attempted_at ? when(delivery.attempted_at) : "Not attempted yet"}</p>{delivery.sanitized_error && <small>{delivery.sanitized_error}</small>}</article>)}{!item.discord_delivery_history?.length && <p className="empty">No Discord delivery events recorded.</p>}</div>
      <h3>Email delivery history</h3>
      <div className="admin-research-grid">{(item.email_delivery_history || []).map((delivery, index) => {
        const event = delivery.notification_type.replace("CONTACT_EMAIL_", "");
        return <article key={`${delivery.notification_type}-${index}`}><header><strong>{event.replaceAll("_", " ")}</strong><Status>{delivery.status}</Status></header><p>{delivery.attempt_count} attempt(s)</p><small>Last attempt: {delivery.attempted_at ? when(delivery.attempted_at) : "Not attempted"}<br />Last success: {delivery.sent_at ? when(delivery.sent_at) : "Not sent"}{delivery.sanitized_error && <><br />Last error: {delivery.sanitized_error}</>}</small>{delivery.status !== "SENT" && <button onClick={() => resendEmail(item, event)}>Resend email</button>}</article>;
      })}{!item.email_delivery_history?.length && <p className="empty">{item.email ? "No email delivery event recorded yet." : "No email address was supplied."}</p>}</div>
      <div className="admin-request-actions">
        {item.movie_url && <a className="button-link" href={item.movie_url} rel="noreferrer">Open submitted movie URL</a>}{item.evidence_url && <a className="button-link" href={item.evidence_url} rel="noreferrer">Open evidence</a>}{item.local_movie_id && <Link className="button-link" to={`/movies/${item.local_movie_id}`}>Open Movie</Link>}
        {item.local_movie_id && <><button onClick={() => research(item, "full")}>Research Movie</button><button onClick={() => research(item, "ott")}>Research OTT</button></>}
        {item.status === "NEW" && <button onClick={() => update(item.request_id, "IN_PROGRESS")}>Mark In Progress</button>}
        {!(["RESOLVED", "REJECTED", "APPROVED"].includes(item.status)) && <><button onClick={() => update(item.request_id, "RESOLVED")}>Mark Resolved</button><button onClick={() => update(item.request_id, "REJECTED")}>Reject</button></>}
        {item.request_type === "ACCESS_REQUEST" && !(["APPROVED", "REJECTED"].includes(item.status)) && <button onClick={() => update(item.request_id, "APPROVED")}>Approve</button>}
        {item.request_type === "INCORRECT_OTT" && item.local_movie_id && item.expected_ott_platform && item.evidence_url && item.status !== "RESOLVED" && <button onClick={() => update(item.request_id, "ACCEPT_OTT")}>Accept Manually</button>}
        {item.email && !item.email_delivery_history?.length && <button onClick={() => resendEmail(item)}>Resend email</button>}
        <button onClick={() => resendDiscord(item)}>Resend Discord</button>
      </div>
    </article>)}{!data.items.length && <p className="empty">No contact requests match these filters.</p>}<Pager data={data} onPage={setPage} /></div>}
  </Page>;
}

export function RequestDetail() {
  const { requestId } = useParams();
  const [data, error, reload] = useAdmin(`/api/v1/admin/requests/${encodeURIComponent(requestId)}`, 15000);
  const [actionError, setActionError] = useState("");
  const act = (path, options) => {
    setActionError("");
    return call(path, options).then(reload).catch((reason) => setActionError(reason.message));
  };
  const update = (status) => act(`/api/v1/admin/requests/${requestId}`, json("PATCH", { status }));
  if (error) return <Guard error={error} />;
  if (!data) return <Page title="Request detail"><p>Loading…</p></Page>;
  const localId = data.local?.id || data.local_movie_id;
  return (
    <Page title={`Request ${data.request_id}`}>
      <Link to="/admin/requests">← Back to requests</Link>
      {actionError && <p className="admin-error" role="alert">{actionError}</p>}
      <section className="admin-detail-hero">
        <img src={imageUrl(data.poster_path)} alt={`${data.verified_title} poster`} />
        <div>
          <div className="admin-request-heading"><h2>{data.verified_title}</h2><Status>{data.status}</Status><Status>{data.sla}</Status></div>
          {data.original_title && data.original_title !== data.verified_title && <p>{data.original_title}</p>}
          <dl className="admin-request-facts">
            <div><dt>Requested</dt><dd>{when(data.created_at)}</dd></div>
            <div><dt>Age</dt><dd>{duration(data.age_seconds)}</dd></div>
            <div><dt>Last updated</dt><dd>{when(data.updated_at)}</dd></div>
            <div><dt>Requester</dt><dd><a href={`mailto:${data.email}`}>{data.email}</a></dd></div>
            <div><dt>WhatsApp / Phone</dt><dd>{data.whatsapp_phone ? <a href={`tel:${data.whatsapp_phone}`}>{data.whatsapp_phone}</a> : "Not supplied"}</dd></div>
          </dl>
        </div>
      </section>
      <section className="admin-panel">
        <h2>Verified movie</h2>
        <dl className="admin-request-facts">
          <div><dt>External / TMDB ID</dt><dd>{data.movie_external_id || "Unknown"}</dd></div>
          <div><dt>IMDb ID</dt><dd>{data.imdb_id || "Unknown"}</dd></div>
          <div><dt>Original language</dt><dd>{data.language_name || data.language || "Unknown"}</dd></div>
          <div><dt>Release date</dt><dd>{data.release_date || data.release_year || "Unknown"}</dd></div>
          <div><dt>Runtime</dt><dd>{data.local?.runtime ? `${data.local.runtime} minutes` : "Unknown"}</dd></div>
          <div><dt>Genres</dt><dd>{data.genres?.join(", ") || "Unknown"}</dd></div>
          <div><dt>Director</dt><dd>{data.local?.directors?.join(", ") || data.director || "Unknown"}</dd></div>
          <div><dt>Main cast</dt><dd>{data.local?.cast?.join(", ") || "Unknown"}</dd></div>
        </dl>
        {data.overview && <p>{data.overview}</p>}
      </section>
      <section className="admin-panel">
        <h2>Local database</h2>
        <dl className="admin-request-facts">
          <div><dt>Movie exists locally</dt><dd><Status>{data.local?.exists ? "YES" : "NO"}</Status></dd></div>
          <div><dt>Local movie ID</dt><dd>{localId || "Not associated"}</dd></div>
          <div><dt>Metadata status</dt><dd><Status>{data.local?.metadata_status || "NOT_LOCAL"}</Status></dd></div>
          <div><dt>IMDb rating</dt><dd>{data.imdb_rating ?? "Missing"}</dd></div>
          <div><dt>Added</dt><dd>{when(data.local?.added_at)}</dd></div>
        </dl>
      </section>
      <section className="admin-panel">
        <h2>OTT research</h2>
        <dl className="admin-request-facts">
          <div><dt>Platform</dt><dd>{data.ott?.platform || "Unknown"}</dd></div>
          <div><dt>OTT release date</dt><dd>{data.ott?.release_date || "Unknown"}</dd></div>
          <div><dt>Confidence</dt><dd>{data.ott?.confidence || 0}%</dd></div>
          <div><dt>Research status</dt><dd><Status>{data.ott?.status || "UNKNOWN"}</Status></dd></div>
          <div><dt>Verification</dt><dd><Status>{data.ott?.verification_status || "UNKNOWN"}</Status></dd></div>
          <div><dt>Last check</dt><dd>{when(data.ott?.last_check)}</dd></div>
        </dl>
        <div className="admin-evidence-list">
          {(data.ott?.sources || []).map((source) => <article key={source.id}><strong>{source.name}</strong><p>{source.platform || "No platform"} · {source.date || "No date"} · {source.confidence}%</p>{source.url && <a href={source.url} rel="noreferrer">Open source</a>}</article>)}
          {!data.ott?.sources?.length && <p className="empty">No inspected OTT evidence yet.</p>}
        </div>
      </section>
      <section className="admin-panel">
        <h2>Trailer</h2>
        <p><Status>{data.trailer?.available ? "AVAILABLE" : "MISSING"}</Status> {data.trailer?.name || ""}</p>
        {data.trailer?.video_key && <a href={`https://www.youtube.com/watch?v=${encodeURIComponent(data.trailer.video_key)}`} rel="noreferrer">Open YouTube</a>}
      </section>
      <section className="admin-panel">
        <h2>Data completeness</h2>
        <div className="admin-checklist">{Object.entries(data.data_completeness || {}).map(([label, complete]) => <span key={label} className={complete ? "complete" : "missing"}>{complete ? "✓" : "✕"} {label.replaceAll("_", " ")}</span>)}</div>
      </section>
      <section className="admin-panel">
        <h2>Request details</h2><p className="pre-wrap">{data.details || "No additional details supplied."}</p>
        <h3>Email status</h3>
        <div className="email-states">{Object.entries(data.emails || {}).map(([kind, delivery]) => {
          const retryAllowed = kind === "confirmation" || kind === "admin_notification" || (kind === "rejection" && data.status === "REJECTED");
          return <div key={kind}><strong>{kind.replaceAll("_", " ")}</strong><Status>{delivery.status}</Status><small>{delivery.sent_at ? when(delivery.sent_at) : delivery.last_error || "Not sent"}</small>{delivery.status !== "SENT" && retryAllowed && <button onClick={() => act(`/api/v1/admin/requests/${requestId}/emails/${kind}/retry`, { method: "POST" })}>Retry email</button>}</div>;
        })}</div>
      </section>
      <section className="admin-panel">
        <h2>Research history</h2>
        <p>Discord Notification: <Status>{data.discord_notification_status || "NOT_CONFIGURED"}</Status></p>
        <div className="admin-research-grid">
          {(data.research_history || []).map((run) => <article key={run.run_id}>
            <header><strong>{run.category}</strong><Status>{run.result || run.status}</Status></header>
            <p>{run.trigger_type.replaceAll("_", " ")} · {when(run.started_at || run.created_at)}</p>
            <p>{run.after?.platform || "No platform"} · {run.after?.release_date || "Date not confirmed"} · {run.evidence_created} evidence</p>
            <Link to={`/admin/research-history/${run.run_id}`}>Open run details</Link>
          </article>)}
          {!data.research_history?.length && <p className="empty">No research runs recorded yet.</p>}
        </div>
        <h3>Notification history</h3>
        <div className="admin-research-grid">
          {(data.notification_history || []).map((item, index) => <article key={`${item.event_type}-${item.channel}-${index}`}><header><strong>{item.event_type.replaceAll("_", " ")}</strong><Status>{item.status}</Status></header><p>{item.channel} · {item.attempt_count} attempt(s)</p><small>{item.sent_at ? when(item.sent_at) : item.last_error || "Not sent"}</small></article>)}
          {!data.notification_history?.length && <p className="empty">No additional notification events recorded.</p>}
        </div>
        <h3>Discord delivery history</h3>
        <div className="admin-research-grid">
          {(data.discord_delivery_history || []).map((item, index) => <article key={`${item.notification_type}-${index}`}><header><strong>{item.notification_type.replaceAll("_", " ")}</strong><Status>{item.status}</Status></header><p>DISCORD · {item.attempt_count} attempt(s)</p><small>{item.sent_at ? when(item.sent_at) : item.sanitized_error || "Not attempted yet"}</small></article>)}
          {!data.discord_delivery_history?.length && <p className="empty">No Discord delivery events recorded.</p>}
        </div>
        <h3>User email history</h3>
        <div className="admin-research-grid">{(data.user_email_history || []).map((item, index) => <article key={`${item.event_type}-${index}`}><header><strong>{item.event_type.replaceAll("_", " ")}</strong><Status>{item.status}</Status></header><p>{item.attempt_count} attempt(s) · {item.sent_at ? when(item.sent_at) : item.last_error || "Not sent"}</p></article>)}{!data.user_email_history?.length && <p className="empty">No matched, OTT-found, or needs-information emails yet.</p>}</div>
      </section>
      <section className="admin-panel">
        <h2>Admin actions</h2>
        <div className="admin-request-actions">
          <button onClick={() => act(`/api/v1/admin/research/requests/${encodeURIComponent(requestId)}`, json("POST", { confirmed: true, scope: "full" }))}>RESEARCH THIS MOVIE</button>
          <button onClick={() => act(`/api/v1/admin/research/requests/${encodeURIComponent(requestId)}`, json("POST", { confirmed: true, scope: "tmdb" }))}>Refresh TMDB</button>
          <button onClick={() => act(`/api/v1/admin/research/requests/${encodeURIComponent(requestId)}`, json("POST", { confirmed: true, scope: "imdb" }))}>Refresh IMDb</button>
          <button onClick={() => act(`/api/v1/admin/research/requests/${encodeURIComponent(requestId)}`, json("POST", { confirmed: true, scope: "ott" }))}>Refresh OTT</button>
          <button onClick={() => act(`/api/v1/admin/research/requests/${encodeURIComponent(requestId)}`, json("POST", { confirmed: true, scope: "web" }))}>Run Web Research</button>
          {data.status === "PENDING" && <button onClick={() => update("REVIEWING")}>Start review</button>}
          {["PENDING", "REVIEWING"].includes(data.status) && <button onClick={() => update("FOUND")}>Mark found</button>}
          {!localId && data.movie_external_id && <button onClick={() => act(`/api/v1/admin/deep-search/movies/${data.movie_external_id}/import`, { method: "POST" })}>Add / Import movie</button>}
          {localId && <><Link className="button-link" to={`/movies/${localId}`}>Open local movie</Link><button onClick={() => act(`/api/v1/admin/movies/${localId}/repair`, { method: "POST" })}>Refresh metadata / images / trailer / IMDb</button></>}
          <button onClick={() => act(`/api/v1/admin/requests/${encodeURIComponent(requestId)}/emails/update/NEEDS_INFORMATION`, { method: "POST" })}>Email User</button>
          <button onClick={() => act(`/api/v1/admin/requests/${encodeURIComponent(requestId)}/notifications/telegram/retry`, { method: "POST" })}>Resend Telegram</button>
          <button onClick={() => act(`/api/v1/admin/requests/${encodeURIComponent(requestId)}/notifications/discord/retry`, { method: "POST" })}>Resend Discord</button>
          {localId && data.status !== "ADDED" && <button onClick={() => update("ADDED")}>Mark added</button>}
          {data.status === "ADDED" && data.emails?.completion?.status !== "SENT" && <button onClick={() => act(`/api/v1/admin/requests/${encodeURIComponent(requestId)}/notify-requester`, { method: "POST" })}>Notify Requester</button>}
          {data.emails?.completion?.status === "SENT" && <span className="local-info">✓ Requester notified {when(data.emails.completion.sent_at)}</span>}
          {!(["ADDED", "REJECTED"].includes(data.status)) && <button onClick={() => update("REJECTED")}>Reject</button>}
        </div>
      </section>
    </Page>
  );
}

export function Comments() {
  const initial = new URLSearchParams(useLocation().search);
  const [status, setStatus] = useState(initial.get("status") || ""),
    [today, setToday] = useState(initial.get("today") === "true");
  const [actionError, setActionError] = useState();
  const [data, error, reload] = useAdmin(`/api/v1/admin/comments?${new URLSearchParams({ ...(status && { status }), ...(today && { today: "true" }) })}`, 15000);
  const action = (id, options) => {
    setActionError(undefined);
    call(`/api/v1/admin/comments/${id}`, options).then(reload).catch((reason) => setActionError(reason.message));
  };
  if (error) return <Guard error={error} />;
  return (
    <Page title="Comments">
      <div className="toolbar">
        <label>Status<select value={status} onChange={(event) => setStatus(event.target.value)}><option value="">All statuses</option>{["PENDING", "APPROVED", "HIDDEN", "REJECTED"].map((item) => <option key={item}>{item}</option>)}</select></label>
        <label><input type="checkbox" checked={today} onChange={(event) => setToday(event.target.checked)} /> Submitted today</label>
        <button type="button" onClick={reload}>Refresh</button>
      </div>
      {actionError && <p className="admin-error" role="alert">{actionError}</p>}
      {!data ? <p>Loading…</p> : data.items.length ? (
        <div className="admin-comment-list">
          {data.items.map((item) => (
            <article className="admin-comment-card" key={item.id}>
              <header><div className="admin-comment-subject"><img src={imageUrl(item.poster_path)} alt="" loading="lazy" /><div><h2>{item.display_name}</h2><Link to={`/movies/${item.movie_id}`}>{item.movie_title}</Link></div></div><Status>{item.status}</Status></header>
              <p>{item.comment}</p>
              <dl className="admin-request-facts">
                <div><dt>Date</dt><dd>{new Date(item.created_at).toLocaleString()}</dd></div>
                <div><dt>Email (private)</dt><dd>{item.email || "—"}</dd></div>
              </dl>
              <div className="admin-request-actions">
                <button onClick={() => action(item.id, json("PATCH", { status: "APPROVED" }))}>Approve</button>
                <button onClick={() => action(item.id, json("PATCH", { status: "HIDDEN" }))}>Hide</button>
                <button onClick={() => action(item.id, json("PATCH", { status: "REJECTED" }))}>Reject</button>
                <button onClick={() => action(item.id, { method: "DELETE" })}>Delete</button>
              </div>
            </article>
          ))}
        </div>
      ) : <p className="empty">No comments match this filter.</p>}
    </Page>
  );
}

export function DataHealth() {
  const [status, setStatus] = useState("open"),
    [type, setType] = useState("");
  const [data, error] = useAdmin(
    `/api/v1/admin/data-health?status=${status}&issue_type=${encodeURIComponent(type)}`,
  );
  if (error) return <Guard error={error} />;
  const healthHref = (category, label) => {
    if (category === "trailers" && label === "missing") return "/admin/movies?trailer=missing";
    if (category === "ratings" && label === "imdb_missing") return "/admin/movies?imdb=missing";
    if (category === "identifiers" && label === "missing_imdb") return "/admin/movies?imdb=missing";
    if (category === "images" && label === "missing_poster") return "/admin/movies?poster=missing";
    if (category === "ott") return label === "needs_review" ? "/admin/ott-research?status=NEEDS_REVIEW" : "/admin/ott-research";
    if (category === "requests") return `/admin/requests?${label === "overdue" ? "age=48" : `status=${label.toUpperCase()}`}`;
    if (category === "comments") return "/admin/comments?status=PENDING";
    if (category === "jobs") return `/admin/jobs?status=${label.toUpperCase()}`;
    return `/admin/data-health?issue_type=${encodeURIComponent(label)}`;
  };
  return (
    <Page title="Data health">
      <div className="toolbar">
        <select
          value={status}
          onChange={(event) => setStatus(event.target.value)}
        >
          <option value="open">Open</option>
          <option value="resolved">Resolved</option>
          <option value="all">All</option>
        </select>
        <input
          value={type}
          onChange={(event) => setType(event.target.value)}
          placeholder="Issue type"
        />
      </div>
      {!data ? (
        <p>Loading…</p>
      ) : (
        <>
          <h2>Complete operational coverage</h2>
          <div className="admin-health-groups">
            {Object.entries(data.summary || {}).map(([category, values]) => (
              <section key={category}><h3>{category.replaceAll("_", " ")}</h3><div className="metrics">{Object.entries(values).map(([label, value]) => <Link className="metric-link" to={healthHref(category, label)} key={label}><strong>{value}</strong><span>{label.replaceAll("_", " ")}</span></Link>)}</div></section>
            ))}
          </div>
          <h2>IMDb coverage</h2>
          <div className="metrics">
            {Object.entries(data.imdb || {}).map(([label, value]) => (
              <article key={label}>
                <strong>{typeof value === "boolean" ? (value ? "Yes" : "No") : value ?? "Never"}</strong>
                <span>{label.replaceAll("_", " ")}</span>
              </article>
            ))}
          </div>
          <h2>OTT coverage</h2>
          <div className="metrics">
            {Object.entries(data.ott || {}).filter(([label]) => label !== "percentages").map(([label, value]) => (
              <article key={label}>
                <strong>{value}</strong>
                <span>{label.replaceAll("_", " ")}</span>
                {label !== "total_movies" && data.ott?.percentages?.[label] != null && (
                  <small>{data.ott.percentages[label]}%</small>
                )}
              </article>
            ))}
          </div>
          <h2>Data-quality issues</h2>
          <p>{data.total} issues</p>
          <Table
            headers={[
              "Movie",
              "Issue",
              "Severity",
              "Description",
              "Created",
              "Status",
            ]}
            rows={data.items.map((item) => (
              <tr key={item.id}>
                <td>{item.movie || `Movie ${item.movie_id}`}</td>
                <td>{item.issue_type}</td>
                <td>{item.severity}</td>
                <td>{item.description || "—"}</td>
                <td>{item.created_at}</td>
                <td>{item.status}</td>
              </tr>
            ))}
          />
        </>
      )}
    </Page>
  );
}

export function ContentSafety() {
  const location = useLocation();
  const initialMovie = new URLSearchParams(location.search).get("movie") || "";
  const [state, setState] = useState("ALL");
  const [search, setSearch] = useState("");
  const [page, setPage] = useState(1);
  const [reason, setReason] = useState("Administrator reviewed this title");
  const [message, setMessage] = useState("");
  const query = new URLSearchParams({ state, page: String(page), page_size: "50" });
  if (search) query.set("search", search);
  if (initialMovie) query.set("movie_id", initialMovie);
  const [data, error, reload] = useAdmin(`/api/v1/admin/content-safety?${query}`);
  const update = (movieId, classification) => {
    setMessage("");
    call(`/api/v1/admin/content-safety/movies/${movieId}`, json("PATCH", {
      classification,
      reason,
    }))
      .then(() => { setMessage(`Movie ${movieId} changed to ${classification}.`); reload(); })
      .catch((failure) => setMessage(failure.message));
  };
  if (error) return <Guard error={error} />;
  return (
    <Page title="Content safety history">
      <p>Every restrictive visibility change and restoration is retained here. Movies are never deleted by this workflow.</p>
      {data && <div className="metrics">
        <article><strong>{data.counts.restricted}</strong><span>Currently restricted</span></article>
        <article><strong>{data.counts.blocked}</strong><span>Currently blocked</span></article>
        <article><strong>{data.counts.restored}</strong><span>Restorations recorded</span></article>
        <article><strong>{data.counts.notification_failed}</strong><span>Discord failures</span></article>
      </div>}
      <div className="admin-counter-tabs" aria-label="Content safety filters">
        {["ALL", "RESTRICTED", "BLOCKED", "RESTORED", "AUTO", "MANUAL"].map((value) => (
          <button key={value} className={state === value ? "active" : ""} onClick={() => { setState(value); setPage(1); }}>{value}</button>
        ))}
      </div>
      <div className="toolbar">
        <input aria-label="Search safety history" value={search} onChange={(event) => { setSearch(event.target.value); setPage(1); }} placeholder="Title or IMDb ID" />
        <button type="button" onClick={reload}>Refresh</button>
      </div>
      <label className="admin-safety-reason">Reason for manual action
        <input value={reason} minLength="3" maxLength="1000" onChange={(event) => setReason(event.target.value)} />
      </label>
      {message && <p className="admin-message" role="status">{message}</p>}
      {!data ? <p>Loading…</p> : data.items.length ? <div className="admin-safety-list">
        {data.items.map((item) => <article className="admin-panel" key={item.id}>
          <header className="admin-safety-header">
            <div><h2>{item.title}</h2><p>{item.release_date?.slice(0, 4) || "Year unknown"} · {item.language_name}</p></div>
            <Status>{item.new_classification}</Status>
          </header>
          <dl className="admin-request-facts">
            <div><dt>Transition</dt><dd>{item.previous_classification} → {item.new_classification}</dd></div>
            <div><dt>Risk score</dt><dd>{item.risk_score}/100</dd></div>
            <div><dt>Action</dt><dd>{item.action.replaceAll("_", " ")}</dd></div>
            <div><dt>Source</dt><dd>{item.classification_source}</dd></div>
            <div><dt>Visibility</dt><dd>{item.public_visibility_before} → {item.public_visibility_after}</dd></div>
            <div><dt>Changed</dt><dd>{when(item.created_at)}</dd></div>
          </dl>
          <p><strong>Reason:</strong> {(item.reasons || []).join("; ")}</p>
          <details>
            <summary>Open details</summary>
            <dl className="admin-request-facts">
              <div><dt>Original title</dt><dd>{item.original_title || "—"}</dd></div>
              <div><dt>TMDB ID</dt><dd>{item.tmdb_id}</dd></div>
              <div><dt>IMDb ID</dt><dd>{item.imdb_id || "—"}</dd></div>
              <div><dt>Certification</dt><dd>{item.certification || "Unknown"}</dd></div>
              <div><dt>TMDB adult signal</dt><dd>{item.tmdb_adult ? "Yes" : "No"}</dd></div>
              <div><dt>Discord</dt><dd>{item.notification_status} ({item.notification_attempts} attempts)</dd></div>
            </dl>
            {item.notification_error && <p className="admin-error">{item.notification_error}</p>}
          </details>
          <div className="admin-request-actions">
            <button disabled={reason.trim().length < 3} onClick={() => update(item.movie_id, "SAFE")}>Restore as safe</button>
            <button disabled={reason.trim().length < 3} onClick={() => update(item.movie_id, "MATURE")}>Restore as mature</button>
            <button disabled={reason.trim().length < 3} onClick={() => update(item.movie_id, "RESTRICTED")}>Restrict</button>
            <button disabled={reason.trim().length < 3} onClick={() => update(item.movie_id, "BLOCKED")}>Block</button>
          </div>
        </article>)}
      </div> : <p className="empty">No content-safety transitions match this filter.</p>}
      <Pager data={data} onPage={setPage} />
    </Page>
  );
}

export function Images() {
  const [status, setStatus] = useState("unresolved");
  const [data, error, reload] = useAdmin(
    `/api/v1/admin/images?status=${status}`,
  );
  const retry = (item) =>
    call(
      item.person_id
        ? `/api/v1/admin/images/people/${item.person_id}/retry`
        : `/api/v1/admin/images/${item.movie_id}/retry?image_type=${item.type.includes("backdrop") ? "backdrop" : item.type.includes("logo") ? "logo" : "poster"}`,
      { method: "POST" },
    ).then(reload);
  if (error) return <Guard error={error} />;
  return (
    <Page title="Image health">
      <select
        value={status}
        onChange={(event) => setStatus(event.target.value)}
      >
        <option value="unresolved">Unresolved</option>
        <option value="recovered">Recovered</option>
        <option value="">All</option>
      </select>
      {data && (
        <>
          <div className="metrics">
            {Object.entries(data.counts).map(([label, value]) => (
              <article key={label}>
                <strong>{value}</strong>
                <span>{label}</span>
              </article>
            ))}
          </div>
          <Table
            headers={[
              "Movie or person",
              "Type",
              "Description",
              "Status",
              "Action",
            ]}
            rows={data.items.map((item) => (
              <tr key={item.id}>
                <td>{item.subject}</td>
                <td>{item.type}</td>
                <td>{item.description || "—"}</td>
                <td>{item.status}</td>
                <td>
                  {(item.movie_id || item.person_id) &&
                    item.status === "unresolved" && (
                      <button onClick={() => retry(item)}>Retry</button>
                    )}
                </td>
              </tr>
            ))}
          />
        </>
      )}
    </Page>
  );
}

export function OttResearch() {
  const initial = new URLSearchParams(useLocation().search);
  const [status, setStatus] = useState(initial.get("status") || ""),
    [data, error, reload] = useAdmin(
      `/api/v1/admin/ott-research?status=${status}`,
    );
  const [overview] = useAdmin("/api/v1/admin/ott-overview");
  const [command, commandError, reloadCommand] = useAdmin("/api/v1/admin/ott-command-center", 30000);
  const [releases] = useAdmin(`/api/v1/admin/ott-releases?${initial.get("release") ? `status=${initial.get("release")}` : "page_size=20"}`);
  const [detail, setDetail] = useState(null);
  const [actionError, setActionError] = useState("");
  const [message, setMessage] = useState("");
  const [manual, setManual] = useState({
    platform: "", ott_release_date: "", source_url: "",
    source_name: "", country: "IN", summary: "",
  });
  const action = (id, value) =>
    call(
      `/api/v1/admin/ott-research/${id}/action`,
      json("POST", { action: value }),
    ).then(reload);
  const inspect = (movieId) =>
    call(`/api/v1/admin/ott-research/movies/${movieId}`)
      .then((value) => {
        setDetail(value);
        setManual((current) => ({
          ...current,
          platform: value.canonical?.platform || "",
          ott_release_date: value.canonical?.ott_release_date || "",
        }));
        setActionError("");
      })
      .catch((reason) => setActionError(reason.message));
  const evidenceAction = (id, value) =>
    call(`/api/v1/admin/ott-evidence/${id}`, json("PATCH", { action: value }))
      .then(() => inspect(detail.movie.id))
      .then(reload)
      .catch((reason) => setActionError(reason.message));
  const verify = (event) => {
    event.preventDefault();
    call(
      `/api/v1/admin/ott-research/movies/${detail.movie.id}/verify`,
      json("POST", { ...manual, ott_release_date: manual.ott_release_date || null }),
    )
      .then(() => inspect(detail.movie.id))
      .then(reload)
      .catch((reason) => setActionError(reason.message));
  };
  const runIntelligence = (period) =>
    call(`/api/v1/admin/ott-intelligence/${period}/run`, { method: "POST" })
      .then(() => setMessage(`${period} OTT intelligence run queued`))
      .catch((reason) => setActionError(reason.message));
  const generateGoldSet = () =>
    call("/api/v1/admin/ott-gold-set/generate", { method: "POST" })
      .then((value) => { setMessage(`Gold set contains ${value.total} movies`); reloadCommand(); })
      .catch((reason) => setActionError(reason.message));
  const runEligibleQueue = () => call("/api/v1/admin/research/preview")
    .then((preview) => {
      if (!window.confirm(`Eligible movies: ${preview.eligible_count}\nEstimated batch size: ${preview.batch_size}\n\nStart research?`)) return null;
      return call("/api/v1/admin/research/run", json("POST", { confirmed: true, scope: "full" }));
    })
    .then((value) => value && setMessage(`Research queued. Run ${value.run_id}.`))
    .catch((reason) => setActionError(reason.message));
  const researchMovie = (movieId) => call(`/api/v1/admin/research/movies/${movieId}`, json("POST", { confirmed: true, scope: "full" }))
    .then((value) => setMessage(`Movie research queued. Run ${value.run_id}.`))
    .catch((reason) => setActionError(reason.message));
  const intelligence = command?.gold_set && command?.summary && Array.isArray(command?.providers)
    ? command
    : null;
  if (error) return <Guard error={error} />;
  return (
    <Page title="OTT research">
      <div className="admin-subnav"><Link to="/admin/ott-research">Research queue</Link><Link to="/admin/research-history">Research history</Link><Link to="/admin/sources">Source health</Link><Link to="/admin/sources?source=ottplay&view=unmatched">OTTplay unmatched</Link></div>
      <section className="admin-panel"><header><h2>Manual research</h2></header><p>Runs the current bounded eligible queue through the same provider, evidence, and reconciliation services as scheduled research.</p><button onClick={runEligibleQueue}>RUN OTT RESEARCH NOW</button></section>
      {message && <p role="status">{message}</p>}
      {commandError && <p className="admin-error" role="alert">{commandError}</p>}
      {intelligence && <>
        <section className="admin-panel">
          <header><h2>OTT intelligence command center</h2><Status>{intelligence.gold_set.gate_passed ? "ACCURACY_GATE_PASSED" : "ACCURACY_GATE_BLOCKED"}</Status></header>
          <div className="admin-request-actions"><button onClick={() => runIntelligence("daily")}>Run daily collection</button><button onClick={() => runIntelligence("weekly")}>Run weekly verification</button><button onClick={generateGoldSet}>Create / complete gold set</button></div>
          <p>Country: India · Gold set: {intelligence.gold_set.verified}/{intelligence.gold_set.target} manually verified · Automatic publication: {intelligence.gold_set.automatic_publication_enabled ? "enabled" : "disabled"}</p>
          <div className="metrics">{Object.entries(intelligence.summary).map(([label, value]) => <article key={label}><strong>{value}</strong><span>{label.replaceAll("_", " ")}</span></article>)}</div>
        </section>
        {intelligence.web_research && <section className="admin-panel">
          <header><h2>One-shot web research</h2><Status>{intelligence.web_research.status}</Status></header>
          <p>Last researched: {formatDateTime(intelligence.web_research.last_researched_at)}</p>
          <div className="metrics">
            <article><strong>{intelligence.web_research.web_researched ?? 0}</strong><span>researched</span></article>
            <article><strong>{intelligence.web_research.platforms_confirmed ?? 0}</strong><span>platforms confirmed</span></article>
            <article><strong>{intelligence.web_research.dates_confirmed ?? 0}</strong><span>dates confirmed</span></article>
            <article><strong>{intelligence.web_research.needs_review ?? 0}</strong><span>manual queue</span></article>
          </div>
          {intelligence.web_research.last_error && <p className="admin-safe-error">{intelligence.web_research.last_error}</p>}
        </section>}
        <h2>Independent provider health</h2>
        <div className="admin-source-grid">{intelligence.providers.map((provider) => <article key={provider.provider}><header><h3>{provider.provider.replaceAll("_", " ")}</h3><Status>{provider.status}</Status></header><p>{provider.enabled ? "Enabled" : "Disabled"} · {provider.requests} calls · {provider.latency_ms ?? "—"} ms</p><p>Success: {provider.success_rate ?? "—"}% · Matches/call: {provider.match_rate ?? "—"}%</p>{provider.last_error && <p className="admin-safe-error">{provider.last_error}</p>}</article>)}</div>
        <h2>Source agreement</h2>
        <div className="admin-source-grid">{Object.entries(intelligence.source_agreement || {}).map(([source, value]) => <article key={source}><h3>{source.replaceAll("_", " ")}</h3><p>Platform agreement: {value.platform_agreement ?? "Not measured"}{value.platform_agreement != null && "%"}</p><p>Date agreement: {value.date_agreement ?? "Not measured"}{value.date_agreement != null && "%"}</p><small>{value.platform_compared} platform comparisons · {value.date_compared} date comparisons</small></article>)}</div>
      </>}
      <select
        value={status}
        onChange={(event) => setStatus(event.target.value)}
      >
        <option value="">All states</option>
        <option value="ELIGIBLE">Eligible</option>
        <option value="WAITING_RELEASE">Waiting for release</option>
        <option value="UNKNOWN">Unknown</option>
        <option value="RESEARCHING">Researching</option>
        <option value="POSSIBLE">Possible</option>
        <option value="CONFIRMED">Confirmed</option>
        <option value="NOT_FOUND">Not found</option>
        <option value="CONFLICTING">Conflicting</option>
        <option value="NEEDS_REVIEW">Needs review</option>
      </select>
      {actionError && <p className="admin-error" role="alert">{actionError}</p>}
      {data && (
        <>
          <div className="metrics">
            <article>
              <strong>{data.daily_usage.remaining}</strong>
              <span>Daily movie slots remaining</span>
            </article>
            <article>
              <strong>{data.tavily_usage.remaining}</strong>
              <span>Tavily application credits remaining</span>
            </article>
            <article>
              <strong>{data.coverage?.movies_with_confirmed_ott_date ?? 0}</strong>
              <span>Confirmed OTT dates</span>
            </article>
            <article>
              <strong>{data.coverage?.movies_with_platform_but_missing_date ?? 0}</strong>
              <span>Platform known, date unknown</span>
            </article>
            <article>
              <strong>{data.coverage?.movies_with_conflicting_evidence ?? 0}</strong>
              <span>Conflicting</span>
            </article>
            <article>
              <strong>{data.coverage?.movies_needing_review ?? 0}</strong>
              <span>Needs review</span>
            </article>
          </div>
          {(command?.by_language || overview?.by_language) && <><h2>OTT coverage by language</h2><div className="admin-language-coverage">{(command?.by_language || overview.by_language).map((item) => <article key={item.code}><h3>{item.language}</h3><dl><div><dt>Movies</dt><dd>{item.movies}</dd></div><div><dt>Researched</dt><dd>{item.researched ?? 0} ({item.research_coverage_percent ?? 0}%)</dd></div><div><dt>Complete</dt><dd>{item.complete ?? item.date_confirmed ?? item.confirmed_date ?? 0}</dd></div><div><dt>Missing platform</dt><dd>{item.missing_platform ?? item.unknown ?? item.missing ?? 0}</dd></div><div><dt>Missing OTT date</dt><dd>{item.missing_date ?? Math.max(0, item.movies - (item.date_confirmed ?? item.confirmed_date ?? 0))}</dd></div><div><dt>Platform known / date unknown</dt><dd>{item.platform_known_date_unknown ?? Math.max(0, (item.platform_known ?? 0) - (item.date_confirmed ?? item.confirmed_date ?? 0))}</dd></div><div><dt>Needs review</dt><dd>{item.needs_review ?? item.conflicts ?? 0}</dd></div></dl></article>)}</div></>}
          {(command?.by_year || overview?.by_year)?.length > 0 && <><h2>OTT coverage by year</h2><Table headers={["Year", "Movies", "Researched", "Complete", "Missing platform", "Missing date", "Platform / no date", "Needs review"]} rows={(command?.by_year || overview.by_year).map((item) => <tr key={item.year}><td>{item.year}</td><td>{item.movies}</td><td>{item.researched} ({item.research_coverage_percent}%)</td><td>{item.complete} ({item.complete_percent}%)</td><td>{item.missing_platform}</td><td>{item.missing_date}</td><td>{item.platform_known_date_unknown}</td><td>{item.needs_review}</td></tr>)} /></>}
          {releases?.items?.some((item) => Object.hasOwn(item, "source_count")) && <><h2>OTT release records</h2><div className="admin-release-grid">{releases.items.map((item) => <article key={item.id}><img src={imageUrl(item.poster)} alt="" loading="lazy" /><div><Link to={`/movies/${item.movie_id}`}><strong>{item.movie}</strong></Link><p>{item.language || "Unknown language"} · {item.platform}</p><p>{item.ott_release_date || "Date unknown"}</p><Status>{item.status}</Status><button onClick={() => inspect(item.movie_id)}>Evidence ({item.source_count})</button></div></article>)}</div></>}
          <Table
            headers={[
              "Movie / theatrical release",
              "Release / eligibility",
              "Research status",
              "OTT platform / date",
              "Source / confidence",
              "Attempts / checks",
              "Actions",
            ]}
            rows={data.items.map((item) => (
              <tr key={item.movie_id}>
                <td>
                  <Link to={`/movies/${item.movie_id}`}>{item.movie}</Link>
                  <small>{item.original_language || "Unknown language"}</small>
                  <small>{item.theatrical_release_date || "Unknown"}</small>
                </td>
                <td>
                  {item.release_status}
                  <small>{item.eligibility_label}</small>
                </td>
                <td>
                  {item.status.replaceAll("_", " ")}
                  <small>{(item.verification_status || "UNKNOWN").replaceAll("_", " ")}</small>
                </td>
                <td>
                  {item.platform || "Not announced"}
                  <small>{item.date || "Not announced"}</small>
                </td>
                <td>
                  {item.url ? (
                    <a href={item.url} rel="noreferrer">
                      {item.source || "Source"}
                    </a>
                  ) : (
                    item.source || "—"
                  )}
                  <small>{item.confidence}% confidence</small>
                  <small>{item.sources ?? 0} evidence source{item.sources === 1 ? "" : "s"}</small>
                </td>
                <td>
                  {item.attempts}
                  <small>Last: {item.last_check || "never"}</small>
                  <small>Next: {item.next_check || "unscheduled"}</small>
                </td>
                <td>
                  {item.id && item.eligibility === "ELIGIBLE" && (
                    <>
                      <button onClick={() => action(item.id, "requeue")}>
                        Requeue
                      </button>{" "}
                      <button onClick={() => action(item.id, "retry")}>
                        Retry
                      </button>{" "}
                    </>
                  )}
                  {item.id && (
                    <button onClick={() => action(item.id, "needs_review")}>
                      Review
                    </button>
                  )}
                  <button onClick={() => researchMovie(item.movie_id)}>RESEARCH THIS MOVIE</button>
                  <button onClick={() => inspect(item.movie_id)}>Inspect evidence</button>
                </td>
              </tr>
            ))}
          />
          {detail && (
            <section className="admin-evidence" aria-label="OTT evidence detail">
              <header>
                <h2>{detail.movie.title}: evidence</h2>
                <button onClick={() => setDetail(null)}>Close</button>
              </header>
              <p>{detail.movie.original_language || "Unknown language"} · Theatrical {detail.movie.theatrical_release_date || "unknown"}</p>
              <h3>Current canonical result</h3>
              <p>{detail.canonical ? `${detail.canonical.platform} · ${detail.canonical.ott_release_date || "date not confirmed"} · ${detail.canonical.verification_status} · ${detail.canonical.confidence}%` : "No canonical OTT availability"}</p>
              <div className="admin-evidence-list">
                {detail.evidence.length ? detail.evidence.map((item) => (
                  <article key={item.id}>
                    <strong>{item.source_name || item.source_type}</strong>
                    <p>{item.fact_type || "EVIDENCE"} · {item.platform_found || "No platform"} · {item.release_date_found || "No date"} · {item.result_status}</p>
                    <p>Match {item.movie_match_confidence}% · Platform {item.platform_confidence}% · Date {item.date_confidence}%</p>
                    <small>{item.verification_method || "UNKNOWN METHOD"}{item.research_run_id ? ` · Research run ${item.research_run_id}` : ""}</small>
                    <p>{item.evidence_summary || "No summary"}</p>
                    <a href={item.source_url} rel="noreferrer">Open source</a>
                    {!item.rejected_at && (
                      <>
                        <button onClick={() => evidenceAction(item.id, "trust")}>Mark trusted</button>
                        <button onClick={() => evidenceAction(item.id, "reject")}>Reject</button>
                      </>
                    )}
                    {item.rejected_at && <small>Rejected: {item.rejection_reason || "No reason supplied"}</small>}
                  </article>
                )) : <p className="empty">No inspected source evidence yet.</p>}
              </div>
              {detail.decisions?.length > 0 && <><h3>Reconciliation decisions</h3><div className="admin-evidence-list">{detail.decisions.map((item) => <article key={item.id}><header><strong>{item.platform || "No platform"}</strong><Status>{item.state}</Status></header><p>{item.release_date || "Date not confirmed"} · Health {item.health_score}/100</p><p>{item.reason}</p><small>Supporting evidence: {(item.supporting_evidence_ids || []).join(", ") || "none"}</small></article>)}</div></>}
              {detail.observations?.length > 0 && <><h3>Availability observations</h3><div className="admin-evidence-list">{detail.observations.map((item) => <article key={item.id}><strong>{item.provider || "No India availability returned"}</strong><p>{item.availability_type} · {item.available ? "Available" : "Not observed"} · {when(item.observed_at)}</p><small>{item.source_type}</small></article>)}</div></>}
              <form onSubmit={verify} className="admin-manual-ott">
                <h3>Manual verification</h3>
                <label>Platform<input required value={manual.platform} onChange={(event) => setManual({ ...manual, platform: event.target.value })} /></label>
                <label>OTT release date (optional when only platform is verified)<input type="date" value={manual.ott_release_date} onChange={(event) => setManual({ ...manual, ott_release_date: event.target.value })} /></label>
                <label>Source URL<input required type="url" pattern="https://.*" value={manual.source_url} onChange={(event) => setManual({ ...manual, source_url: event.target.value })} /></label>
                <label>Source name<input value={manual.source_name} onChange={(event) => setManual({ ...manual, source_name: event.target.value })} /></label>
                <label>Country<input required value={manual.country} onChange={(event) => setManual({ ...manual, country: event.target.value.toUpperCase() })} /></label>
                <label>Verification notes<textarea value={manual.summary} onChange={(event) => setManual({ ...manual, summary: event.target.value })} /></label>
                <button type="submit">Mark confirmed</button>
              </form>
            </section>
          )}
        </>
      )}
    </Page>
  );
}

function GoldSetCase({ item, onSaved }) {
  const [message, setMessage] = useState("");
  const submit = (event) => {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    call(`/api/v1/admin/ott-gold-set/${item.id}`, json("PATCH", {
      expected_platform: form.get("expected_platform") || null,
      expected_release_date: form.get("expected_release_date") || null,
      expected_availability_type: form.get("expected_availability_type") || null,
      expected_state: form.get("expected_state"),
      source_url: form.get("source_url") || null,
      notes: form.get("notes") || null,
    })).then(() => { setMessage("Ground truth saved"); onSaved(); }).catch((reason) => setMessage(reason.message));
  };
  return <article className="admin-panel">
    <header><div><h2>{item.movie}</h2><p>{item.year || "Unknown year"} · {item.language} · {item.category}</p></div><Status>{item.manually_verified_at ? "VERIFIED" : "UNVERIFIED"}</Status></header>
    <Link to={`/movies/${item.movie_id}`}>Open movie</Link>
    <form className="admin-manual-ott" onSubmit={submit}>
      <label>Expected platform<input name="expected_platform" defaultValue={item.expected_platform || ""} /></label>
      <label>Expected OTT date<input name="expected_release_date" type="date" defaultValue={item.expected_release_date || ""} /></label>
      <label>Availability type<select name="expected_availability_type" defaultValue={item.expected_availability_type || ""}><option value="">Unknown</option>{["SUBSCRIPTION", "FREE", "ADS", "RENT", "BUY", "CHANNEL"].map((value) => <option key={value}>{value}</option>)}</select></label>
      <label>Expected state<select name="expected_state" defaultValue={item.expected_state}>{["UNKNOWN", "PLATFORM_ONLY", "UPCOMING_CONFIRMED", "RELEASED_CONFIRMED", "NOT_FOUND"].map((value) => <option key={value}>{value}</option>)}</select></label>
      <label>Trusted source URL<input name="source_url" type="url" pattern="https://.*" defaultValue={item.source_url || ""} /></label>
      <label>Manual verification notes<textarea name="notes" defaultValue={item.notes || ""} /></label>
      <button>Save verified ground truth</button>
    </form>
    {message && <p role="status">{message}</p>}
  </article>;
}

export function OttGoldSet() {
  const languageOptions = useLanguageOptions();
  const [language, setLanguage] = useState("");
  const [verified, setVerified] = useState("");
  const [page, setPage] = useState(1);
  const [data, error, reload] = useAdmin(`/api/v1/admin/ott-gold-set?${new URLSearchParams({ page: String(page), page_size: "25", ...(language && { language }), ...(verified && { verified }) })}`);
  const [message, setMessage] = useState("");
  const generate = () => call("/api/v1/admin/ott-gold-set/generate", { method: "POST" }).then((value) => { setMessage(`${value.total}/${value.target} gold-set movies selected`); reload(); }).catch((reason) => setMessage(reason.message));
  if (error) return <Guard error={error} />;
  return <Page title="OTT accuracy gold set">
    <p>These cases must be manually verified before the new multi-provider engine may publish automatically. Unknown is a valid expected result.</p>
    <div className="toolbar"><select aria-label="Language" value={language} onChange={(event) => { setLanguage(event.target.value); setPage(1); }}><option value="">All languages</option>{languageOptions.map((item) => <option key={item.code} value={item.code}>{item.name}</option>)}</select><select aria-label="Verification state" value={verified} onChange={(event) => { setVerified(event.target.value); setPage(1); }}><option value="">All cases</option><option value="false">Unverified</option><option value="true">Verified</option></select><button onClick={generate}>Create / complete 100-movie set</button></div>
    {message && <p role="status">{message}</p>}
    {data?.accuracy && <section className="admin-panel"><header><h2>Accuracy gate</h2><Status>{data.accuracy.gate_passed ? "PASSED" : "BLOCKED"}</Status></header><p>{data.accuracy.verified}/{data.accuracy.target} verified · Platform precision {data.accuracy.platform_precision == null ? "not measured" : `${(data.accuracy.platform_precision * 100).toFixed(1)}%`} · Date precision {data.accuracy.date_precision == null ? "not measured" : `${(data.accuracy.date_precision * 100).toFixed(1)}%`} · False dates {data.accuracy.false_dates}</p></section>}
    {!data ? <p>Loading…</p> : <div className="admin-source-grid">{data.items.map((item) => <GoldSetCase key={item.id} item={item} onSaved={reload} />)}</div>}
    <Pager data={data} onPage={setPage} />
  </Page>;
}

export function Movies() {
  const languageOptions = useLanguageOptions();
  const initial = new URLSearchParams(useLocation().search);
  const [search, setSearch] = useState(initial.get("search") || ""),
    [language, setLanguage] = useState(initial.get("language") || ""),
    [year, setYear] = useState(initial.get("year") || ""),
    [platform, setPlatform] = useState(initial.get("platform") || ""),
    [ott, setOtt] = useState(initial.get("ott") || ""),
    [trailer, setTrailer] = useState(initial.get("trailer") || ""),
    [imdb, setImdb] = useState(initial.get("imdb") || ""),
    [poster, setPoster] = useState(initial.get("poster") || ""),
    [metadata, setMetadata] = useState(initial.get("metadata") || ""),
    [sort, setSort] = useState(initial.get("sort") || "updated"),
    [query, setQuery] = useState(initial.toString()),
    [message, setMessage] = useState("");
  const [data, error, reload] = useAdmin(`/api/v1/admin/movies?${query}`);
  const apply = (page = 1) => {
    const params = new URLSearchParams();
    Object.entries({ search, language, year, platform, ott, trailer, imdb, poster, metadata, sort, page }).forEach(([key, value]) => value && params.set(key, value));
    setQuery(params.toString());
  };
  const repair = (id, label = "Repair") => call(`/api/v1/admin/movies/${id}/repair`, { method: "POST" }).then(() => setMessage(`${label} queued for movie ${id}`)).catch((reason) => setMessage(reason.message));
  const research = (id, scope = "full") => call(`/api/v1/admin/research/movies/${id}`, json("POST", { confirmed: true, scope })).then((value) => setMessage(`${scope.toUpperCase()} research queued for movie ${id}. Run ${value.run_id}`)).catch((reason) => setMessage(reason.message));
  if (error) return <Guard error={error} />;
  return <Page title="Movies">
    <form className="admin-filter-grid" onSubmit={(event) => { event.preventDefault(); apply(); }}>
      <input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Title, local ID, TMDB ID or IMDb ID" />
      <select value={language} onChange={(event) => setLanguage(event.target.value)}><option value="">All languages</option>{languageOptions.map((item) => <option key={item.code} value={item.code}>{item.name}</option>)}</select>
      <input type="number" min="1888" max="2100" value={year} onChange={(event) => setYear(event.target.value)} placeholder="Year" />
      <input value={platform} onChange={(event) => setPlatform(event.target.value)} placeholder="OTT platform" />
      <select value={ott} onChange={(event) => setOtt(event.target.value)}><option value="">Any OTT state</option><option value="confirmed">OTT confirmed</option><option value="missing">OTT missing</option><option value="needs_review">OTT needs review</option></select>
      <select value={trailer} onChange={(event) => setTrailer(event.target.value)}><option value="">Any trailer state</option><option value="missing">Trailer missing</option></select>
      <select value={imdb} onChange={(event) => setImdb(event.target.value)}><option value="">Any IMDb state</option><option value="missing">IMDb missing</option></select>
      <select value={poster} onChange={(event) => setPoster(event.target.value)}><option value="">Any poster state</option><option value="missing">Poster missing</option></select>
      <select value={metadata} onChange={(event) => setMetadata(event.target.value)}><option value="">Any metadata state</option><option value="incomplete">Metadata incomplete</option></select>
      <select value={sort} onChange={(event) => setSort(event.target.value)}><option value="updated">Recently updated</option><option value="newest">Recently added</option><option value="oldest">Oldest added</option><option value="title">Title</option><option value="year">Release year</option></select>
      <button>Apply filters</button><button type="button" onClick={reload}>Refresh</button>
    </form>
    {message && <p role="status">{message}</p>}
    {!data ? <p>Loading…</p> : <><p>{data.total} movies</p><div className="admin-movie-grid">{data.items.map((movie) => <article key={movie.id}><img src={imageUrl(movie.poster_path)} alt={`${movie.title} poster`} loading="lazy" /><div><header><div><h2>{movie.title}</h2>{movie.original_title && movie.original_title !== movie.title && <small>{movie.original_title}</small>}</div><Status>{movie.metadata_health}</Status></header><dl className="admin-request-facts"><div><dt>Year / language</dt><dd>{movie.year || "Unknown"} · {movie.language || "Unknown"}</dd></div><div><dt>TMDB / IMDb</dt><dd>{movie.tmdb_id} · {movie.imdb_id || "Missing"}</dd></div><div><dt>IMDb rating</dt><dd>{movie.imdb_rating ?? "Missing"}</dd></div><div><dt>Theatrical</dt><dd>{movie.theatrical_date || "Unknown"}</dd></div><div><dt>OTT</dt><dd>{movie.ott_platform || "Missing"} · {movie.ott_release_date || "Date unknown"}</dd></div><div><dt>Trailer</dt><dd>{movie.trailer ? "Available" : "Missing"}</dd></div><div><dt>Image health</dt><dd>{movie.image_health}</dd></div><div><dt>Updated</dt><dd>{when(movie.updated_at)}</dd></div></dl>{movie.metadata_missing?.length > 0 && <p className="admin-safe-error">Missing: {movie.metadata_missing.join(", ")}</p>}<div className="admin-request-actions"><Link className="button-link" to={`/movies/${movie.id}`}>Open movie</Link><button onClick={() => repair(movie.id, "Metadata refresh")}>Refresh metadata</button><button onClick={() => research(movie.id)}>RESEARCH THIS MOVIE</button><button onClick={() => repair(movie.id, "Trailer search")}>Find trailer</button><button onClick={() => repair(movie.id, "Image refresh")}>Refresh images</button><button onClick={() => research(movie.id, "imdb")}>Refresh IMDb</button>{movie.trailer_key && <a className="button-link" href={`https://www.youtube.com/watch?v=${encodeURIComponent(movie.trailer_key)}`} rel="noreferrer">YouTube</a>}</div></div></article>)}</div><Pager data={data} onPage={apply} /></>}
  </Page>;
}

function SeriesRequestsPanel({ languageOptions }) {
  const [status, setStatus] = useState("");
  const [language, setLanguage] = useState("");
  const [search, setSearch] = useState("");
  const [sort, setSort] = useState("most_requested");
  const [page, setPage] = useState(1);
  const [query, setQuery] = useState("sort=most_requested");
  const [message, setMessage] = useState("");
  const [reasons, setReasons] = useState({});
  const [resolvedIds, setResolvedIds] = useState({});
  const [candidatesByReq, setCandidatesByReq] = useState({});
  const [busyId, setBusyId] = useState(null);

  const [data, error, reload] = useAdmin(`/api/v1/admin/series/requests?${query}`);

  const applyFilters = (overrides = {}) => {
    const params = new URLSearchParams();
    const values = {
      status,
      language,
      search: search.trim(),
      sort,
      page: overrides.page || 1,
      ...overrides,
    };
    Object.entries(values).forEach(([k, v]) => {
      if (v !== "" && v !== undefined && v !== null) params.set(k, String(v));
    });
    setPage(Number(values.page) || 1);
    setQuery(params.toString());
  };

  const updateRequest = async (requestId, payload) => {
    setBusyId(requestId);
    setMessage("");
    try {
      await call(`/api/v1/admin/series/requests/${encodeURIComponent(requestId)}`, json("PATCH", payload));
      setMessage(`Series request ${requestId} updated.`);
      reload();
    } catch (err) {
      setMessage(`Failed to update ${requestId}: ${err.message}`);
    } finally {
      setBusyId(null);
    }
  };

  const importFromTmdb = async (requestId, tmdbId = null) => {
    setBusyId(requestId);
    setMessage("");
    try {
      const response = await fetch(`${API}/api/v1/admin/series/requests/${encodeURIComponent(requestId)}/tmdb-import`, {
        credentials: "include",
        ...json("POST", tmdbId ? { tmdb_id: Number(tmdbId) } : {}),
      });
      const payload = await response.json().catch(() => ({}));
      if (response.status === 409 && Array.isArray(payload.candidates)) {
        setCandidatesByReq((prev) => ({ ...prev, [requestId]: payload.candidates }));
        setMessage(`Multiple TMDB matches found for ${requestId}. Select one below.`);
        return;
      }
      if (!response.ok) {
        throw new Error(payload.detail || "TMDB import failed");
      }
      setCandidatesByReq((prev) => {
        const next = { ...prev };
        delete next[requestId];
        return next;
      });
      setMessage(`Imported series for ${requestId} and marked added.`);
      reload();
    } catch (err) {
      setMessage(`TMDB import error: ${err.message}`);
    } finally {
      setBusyId(null);
    }
  };

  const deleteRequest = async (requestId) => {
    setBusyId(requestId);
    setMessage("");
    try {
      await call(`/api/v1/admin/series/requests/${encodeURIComponent(requestId)}`, { method: "DELETE" });
      setMessage(`Series request ${requestId} deleted.`);
      reload();
    } catch (err) {
      setMessage(`Failed to delete ${requestId}: ${err.message}`);
    } finally {
      setBusyId(null);
    }
  };

  const notifyRequester = async (requestId) => {
    setBusyId(requestId);
    setMessage("");
    try {
      const value = await call(
        `/api/v1/admin/series/requests/${encodeURIComponent(requestId)}/notify-requester`,
        { method: "POST" },
      );
      setMessage(
        value.status === "SENT"
          ? `Completion email sent for ${requestId}.`
          : `Completion email ${String(value.status || "updated").toLowerCase()} for ${requestId}.`,
      );
      reload();
    } catch (err) {
      setMessage(`Notify failed for ${requestId}: ${err.message}`);
    } finally {
      setBusyId(null);
    }
  };

  const retryEmail = async (requestId, kind) => {
    setBusyId(requestId);
    setMessage("");
    try {
      const value = await call(
        `/api/v1/admin/series/requests/${encodeURIComponent(requestId)}/emails/${encodeURIComponent(kind)}/retry`,
        { method: "POST" },
      );
      setMessage(`${kind.replaceAll("_", " ")} email ${String(value.status || "updated").toLowerCase()}.`);
      reload();
    } catch (err) {
      setMessage(`Email retry failed: ${err.message}`);
    } finally {
      setBusyId(null);
    }
  };

  const retryNotification = async (requestId, channel) => {
    setBusyId(requestId);
    setMessage("");
    try {
      const value = await call(
        `/api/v1/admin/series/requests/${encodeURIComponent(requestId)}/notifications/${encodeURIComponent(channel)}/retry`,
        { method: "POST" },
      );
      setMessage(`${channel} notification ${String(value.status || "updated").toLowerCase()}.`);
      reload();
    } catch (err) {
      setMessage(`${channel} retry failed: ${err.message}`);
    } finally {
      setBusyId(null);
    }
  };

  if (error) return <p className="admin-error" role="alert">{error}</p>;

  return (
    <section aria-label="TV Series Requests Moderation">
      <form
        className="admin-filter-grid"
        onSubmit={(event) => {
          event.preventDefault();
          applyFilters({ page: 1 });
        }}
      >
        <input
          value={search}
          onChange={(event) => setSearch(event.target.value)}
          placeholder="Search title, email, platform or ID"
          aria-label="Search series requests"
        />
        <select
          value={language}
          onChange={(event) => setLanguage(event.target.value)}
          aria-label="Filter requests by language"
        >
          <option value="">All languages</option>
          {languageOptions.map((item) => (
            <option key={item.code} value={item.code}>{item.name}</option>
          ))}
        </select>
        <select
          value={sort}
          onChange={(event) => setSort(event.target.value)}
          aria-label="Sort series requests"
        >
          <option value="most_requested">Most Requested</option>
          <option value="newest">Newest</option>
          <option value="oldest">Oldest</option>
        </select>
        <button type="submit">Apply filters</button>
        <button type="button" onClick={reload}>Refresh</button>
      </form>

      {data?.counters && (
        <div className="admin-counter-tabs" aria-label="Series request status counters" style={{ margin: "1rem 0" }}>
          {Object.entries(data.counters).map(([key, count]) => (
            <button
              key={key}
              type="button"
              className={status === (key === "ALL" ? "" : key) ? "active" : ""}
              onClick={() => {
                const next = key === "ALL" ? "" : key;
                setStatus(next);
                applyFilters({ status: next, page: 1 });
              }}
            >
              {key.toUpperCase()} <strong>{count}</strong>
            </button>
          ))}
        </div>
      )}

      {message && <p role="status" className="admin-status-message">{message}</p>}

      {!data ? (
        <p>Loading series requests…</p>
      ) : !data.items?.length ? (
        <p className="empty">No series requests match these filters.</p>
      ) : (
        <>
          <p>{data.total} series request{data.total === 1 ? "" : "s"} found</p>
          <div className="admin-series-table-wrap" style={{ overflowX: "auto" }}>
            <table className="admin-table" style={{ width: "100%", borderCollapse: "collapse" }}>
              <thead>
                <tr style={{ textAlign: "left", borderBottom: "1px solid var(--border-color, #444)" }}>
                  <th style={{ padding: "0.75rem 0.5rem" }}>Title &amp; Season</th>
                  <th style={{ padding: "0.75rem 0.5rem" }}>Language</th>
                  <th style={{ padding: "0.75rem 0.5rem" }}>Platform</th>
                  <th style={{ padding: "0.75rem 0.5rem" }}>Votes</th>
                  <th style={{ padding: "0.75rem 0.5rem" }}>Status</th>
                  <th style={{ padding: "0.75rem 0.5rem" }}>Submitted</th>
                  <th style={{ padding: "0.75rem 0.5rem" }}>Notes / Link</th>
                  <th style={{ padding: "0.75rem 0.5rem" }}>Actions</th>
                </tr>
              </thead>
              <tbody>
                {data.items.map((req) => (
                  <tr key={req.request_id} style={{ borderBottom: "1px solid var(--border-color, #2a2a2a)", verticalAlign: "top" }}>
                    <td style={{ padding: "0.65rem 0.5rem" }}>
                      <div style={{ display: "flex", gap: "0.6rem", alignItems: "flex-start" }}>
                        {req.poster_path && (
                          <img
                            src={imageUrl(req.poster_path)}
                            alt=""
                            style={{ width: "36px", height: "54px", objectFit: "cover", borderRadius: "4px", flexShrink: 0 }}
                            loading="lazy"
                          />
                        )}
                        <div>
                          <strong>{req.verified_title || req.title}</strong>
                          {req.original_title && req.original_title !== (req.verified_title || req.title) && (
                            <div style={{ fontSize: "0.78rem", opacity: 0.75 }}>{req.original_title}</div>
                          )}
                          <div style={{ fontSize: "0.82rem", opacity: 0.85, marginTop: "0.2rem" }}>
                            {req.season_number ? `Season ${req.season_number}` : "Full Series"}
                            {req.is_anime ? " · Anime" : ""}
                            {` · ${req.request_id}`}
                          </div>
                          {req.resolved_series_id && (
                            <div style={{ marginTop: "0.25rem" }}>
                              <Link to={`/series/${req.resolved_series_id}`}>View Series #{req.resolved_series_id}</Link>
                            </div>
                          )}
                        </div>
                      </div>
                    </td>
                    <td style={{ padding: "0.65rem 0.5rem" }}>
                      <span className="tv-offer-badge" style={{ padding: "2px 8px", borderRadius: "12px", fontSize: "0.82rem", border: "1px solid rgba(255,255,255,0.15)" }}>
                        {req.language_name || formatLanguageName(req.original_language)}
                      </span>
                    </td>
                    <td style={{ padding: "0.65rem 0.5rem" }}>{req.platform || "—"}</td>
                    <td style={{ padding: "0.65rem 0.5rem" }}>
                      <strong>{req.request_count}</strong>
                    </td>
                    <td style={{ padding: "0.65rem 0.5rem" }}>
                      <Status>{String(req.status || "pending").toUpperCase()}</Status>
                    </td>
                    <td style={{ padding: "0.65rem 0.5rem", fontSize: "0.85rem" }}>
                      {when(req.created_at)}
                    </td>
                    <td style={{ padding: "0.65rem 0.5rem", maxWidth: "260px", fontSize: "0.85rem" }}>
                      {req.notes && <p style={{ margin: "0 0 0.25rem" }}>{req.notes}</p>}
                      {req.requester_email && <div style={{ opacity: 0.8 }}>Email: {req.requester_email}</div>}
                      {req.whatsapp_phone && <div style={{ opacity: 0.8 }}>WhatsApp: {req.whatsapp_phone}</div>}
                      {req.external_url && /^https?:\/\//i.test(req.external_url) && (
                        <div>
                          <a href={req.external_url} target="_blank" rel="noopener noreferrer">External link</a>
                        </div>
                      )}
                      {req.tmdb_id && <div style={{ opacity: 0.8 }}>TMDB ID: {req.tmdb_id}</div>}
                      {req.public_rejection_reason && (
                        <div style={{ color: "#ff9b9b", marginTop: "0.25rem" }}>Rejection: {req.public_rejection_reason}</div>
                      )}
                      {req.admin_notes && <div style={{ color: "#ffbf47", marginTop: "0.25rem" }}>Admin: {req.admin_notes}</div>}
                      {req.emails && (
                        <div style={{ fontSize: "0.76rem", opacity: 0.85, marginTop: "0.3rem" }}>
                          {req.requester_email && <div>Confirm email: {req.emails.confirmation?.status || "PENDING"}</div>}
                          <div>Admin email: {req.emails.admin_notification?.status || "PENDING"}</div>
                          {req.status === "added" && req.requester_email && (
                            <div>Completion email: {req.emails.completion?.status || "PENDING"}</div>
                          )}
                          {req.status === "rejected" && req.requester_email && (
                            <div>Rejection email: {req.emails.rejection?.status || "PENDING"}</div>
                          )}
                        </div>
                      )}
                      {req.discord_notification_status && (
                        <div style={{ fontSize: "0.76rem", opacity: 0.85 }}>
                          Discord: {req.discord_notification_status}
                        </div>
                      )}
                    </td>
                    <td style={{ padding: "0.65rem 0.5rem" }}>
                      <div style={{ display: "flex", flexWrap: "wrap", gap: "0.4rem", alignItems: "center" }}>
                        {req.status === "pending" && (
                          <button
                            type="button"
                            className="admin-btn sm"
                            disabled={busyId === req.request_id}
                            onClick={() => updateRequest(req.request_id, { status: "approved" })}
                          >
                            Approve
                          </button>
                        )}
                        {["pending", "approved"].includes(req.status) && (
                          <>
                            <input
                              type="number"
                              min="1"
                              placeholder="Series ID (opt)"
                              aria-label={`Resolved series ID for ${req.title}`}
                              value={resolvedIds[req.request_id] || ""}
                              onChange={(event) => setResolvedIds({ ...resolvedIds, [req.request_id]: event.target.value })}
                              style={{ width: "110px", padding: "0.3rem 0.45rem" }}
                            />
                            <button
                              type="button"
                              className="admin-btn sm primary"
                              disabled={busyId === req.request_id}
                              onClick={() => updateRequest(req.request_id, {
                                status: "added",
                                ...(resolvedIds[req.request_id] ? { resolved_series_id: Number(resolvedIds[req.request_id]) } : {}),
                              })}
                            >
                              Mark Added
                            </button>
                            <button
                              type="button"
                              className="admin-btn sm"
                              disabled={busyId === req.request_id}
                              onClick={() => importFromTmdb(req.request_id)}
                            >
                              Import TMDB
                            </button>
                            <input
                              type="text"
                              placeholder="Rejection note"
                              aria-label={`Rejection reason for ${req.title}`}
                              value={reasons[req.request_id] || ""}
                              onChange={(event) => setReasons({ ...reasons, [req.request_id]: event.target.value })}
                              style={{ width: "130px", padding: "0.3rem 0.45rem" }}
                            />
                            <button
                              type="button"
                              className="admin-btn sm"
                              disabled={busyId === req.request_id}
                              onClick={() => updateRequest(req.request_id, {
                                status: "rejected",
                                public_rejection_reason: reasons[req.request_id] || null,
                                admin_notes: reasons[req.request_id] || null,
                              })}
                            >
                              Reject
                            </button>
                          </>
                        )}
                        {req.status === "added" && req.requester_email && req.emails?.completion?.status !== "SENT" && (
                          <button
                            type="button"
                            className="admin-btn sm"
                            disabled={busyId === req.request_id}
                            onClick={() => notifyRequester(req.request_id)}
                          >
                            Notify Requester
                          </button>
                        )}
                        {req.emails?.completion?.status === "SENT" && (
                          <span className="local-info" style={{ fontSize: "0.78rem" }}>
                            ✓ Requester notified
                          </span>
                        )}
                        {req.requester_email && req.emails?.confirmation && req.emails.confirmation.status !== "SENT" && (
                          <button
                            type="button"
                            className="admin-btn sm"
                            disabled={busyId === req.request_id}
                            onClick={() => retryEmail(req.request_id, "confirmation")}
                          >
                            Retry Confirmation
                          </button>
                        )}
                        {req.emails?.admin_notification && req.emails.admin_notification.status !== "SENT" && (
                          <button
                            type="button"
                            className="admin-btn sm"
                            disabled={busyId === req.request_id}
                            onClick={() => retryEmail(req.request_id, "admin_notification")}
                          >
                            Retry Admin Email
                          </button>
                        )}
                        {req.status === "rejected" && req.requester_email && req.emails?.rejection && req.emails.rejection.status !== "SENT" && (
                          <button
                            type="button"
                            className="admin-btn sm"
                            disabled={busyId === req.request_id}
                            onClick={() => retryEmail(req.request_id, "rejection")}
                          >
                            Retry Rejection Email
                          </button>
                        )}
                        <button
                          type="button"
                          className="admin-btn sm"
                          disabled={busyId === req.request_id}
                          onClick={() => retryNotification(req.request_id, "discord")}
                        >
                          Resend Discord
                        </button>
                        <button
                          type="button"
                          className="admin-btn sm"
                          disabled={busyId === req.request_id}
                          onClick={() => retryNotification(req.request_id, "telegram")}
                        >
                          Resend Telegram
                        </button>
                        <button
                          type="button"
                          className="admin-btn sm"
                          disabled={busyId === req.request_id}
                          onClick={() => deleteRequest(req.request_id)}
                        >
                          Delete
                        </button>
                      </div>
                      {candidatesByReq[req.request_id]?.length > 0 && (
                        <div style={{ marginTop: "0.5rem", display: "grid", gap: "0.25rem" }}>
                          <small>Choose TMDB series match:</small>
                          {candidatesByReq[req.request_id].map((cand) => (
                            <button
                              key={cand.tmdb_id}
                              type="button"
                              className="admin-btn sm"
                              onClick={() => importFromTmdb(req.request_id, cand.tmdb_id)}
                            >
                              Import: {cand.name} ({cand.first_air_date?.slice(0, 4) || "?"} · {cand.original_language})
                            </button>
                          ))}
                        </div>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <Pager data={data} onPage={(next) => applyFilters({ page: next })} />
        </>
      )}
    </section>
  );
}

export function SeriesAdmin() {
  const languageOptions = useLanguageOptions();
  const initial = new URLSearchParams(useLocation().search);
  const [activeTab, setActiveTab] = useState(initial.get("tab") === "requests" ? "requests" : "catalog");
  const [search, setSearch] = useState(initial.get("search") || "");
  const [visibility, setVisibility] = useState(initial.get("visibility") || "");
  const [language, setLanguage] = useState(initial.get("language") || "");
  const [page, setPage] = useState(parseInt(initial.get("page") || "1", 10));
  const [query, setQuery] = useState(initial.toString());
  const [message, setMessage] = useState("");
  const [syncing, setSyncing] = useState(false);
  const [previewing, setPreviewing] = useState(false);
  const [previewData, setPreviewData] = useState(null);

  const [data, error, reload] = useAdmin(`/api/v1/admin/series?${query}`);

  const apply = (newPage = 1) => {
    setPage(newPage);
    const params = new URLSearchParams();
    if (search.trim()) params.set("search", search.trim());
    if (visibility) params.set("visibility", visibility);
    if (language) params.set("language", language);
    if (newPage > 1) params.set("page", String(newPage));
    setQuery(params.toString());
  };

  const toggleVisibility = async (id, currentVis) => {
    const nextVis = currentVis === "PUBLIC" ? "HIDDEN" : "PUBLIC";
    try {
      await call(`/api/v1/admin/series/${id}/visibility`, json("PATCH", { visibility: nextVis }));
      setMessage(`Series ${id} visibility updated to ${nextVis}`);
      reload();
    } catch (err) {
      setMessage(`Failed to update visibility: ${err.message}`);
    }
  };

  const triggerSync = async (kind = "availability") => {
    setSyncing(true);
    setMessage("");
    try {
      const res = await call("/api/v1/admin/series/sync", json("POST", { kind }));
      setMessage(res.message || `Sync job (${kind}) dispatched`);
      reload();
    } catch (err) {
      setMessage(`Sync trigger failed: ${err.message}`);
    } finally {
      setSyncing(false);
    }
  };

  const loadSocialPreview = async () => {
    setPreviewing(true);
    try {
      const res = await call("/api/v1/admin/series/social-preview?platform=all&limit=5");
      setPreviewData(res);
      setMessage("Loaded social publishing candidate previews");
    } catch (err) {
      setMessage(`Failed to load social preview: ${err.message}`);
    } finally {
      setPreviewing(false);
    }
  };

  if (error) return <Guard error={error} />;

  const summary = data?.summary || { total_series: 0, public_count: 0, hidden_count: 0, active_ott_count: 0 };

  return (
    <Page title="TV Series Management & Curation">
      <div className="admin-counter-tabs" role="tablist" aria-label="TV Series admin sections" style={{ marginBottom: "1rem" }}>
        <button
          type="button"
          role="tab"
          aria-selected={activeTab === "catalog"}
          className={activeTab === "catalog" ? "active" : ""}
          onClick={() => setActiveTab("catalog")}
        >
          Series Catalog
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={activeTab === "requests"}
          className={activeTab === "requests" ? "active" : ""}
          onClick={() => setActiveTab("requests")}
        >
          Series Requests
        </button>
      </div>

      {activeTab === "requests" ? (
        <SeriesRequestsPanel languageOptions={languageOptions} />
      ) : (
        <>
          {/* Quick catalog summary counters */}
      <div className="metrics" style={{ marginBottom: "1.5rem" }}>
        {[
          ["Total Series", summary.total_series, "/admin/series"],
          ["Public Series", summary.public_count, "/admin/series?visibility=PUBLIC"],
          ["Hidden Series", summary.hidden_count, "/admin/series?visibility=HIDDEN"],
          ["Active OTT Offers", summary.active_ott_count, "/admin/series"],
        ].map(([label, val, link]) => (
          <div key={label} className="metric-box">
            <Link to={link}>
              <h3>{label}</h3>
              <p className="metric-number">{val}</p>
            </Link>
          </div>
        ))}
      </div>

      {/* Action Buttons */}
      <div className="toolbar" style={{ display: "flex", gap: "0.75rem", flexWrap: "wrap", marginBottom: "1rem" }}>
        <button
          className="admin-btn primary"
          onClick={() => triggerSync("availability")}
          disabled={syncing}
        >
          {syncing ? "Syncing..." : "Sync OTT Availability"}
        </button>
        <button
          className="admin-btn"
          onClick={() => triggerSync("metadata")}
          disabled={syncing}
        >
          Sync Metadata
        </button>
        <button
          className="admin-btn"
          onClick={loadSocialPreview}
          disabled={previewing}
        >
          {previewing ? "Loading Preview..." : "Preview Series Social Posts"}
        </button>
        <button type="button" onClick={reload}>Refresh</button>
      </div>

      {message && <p role="status" className="admin-status-message">{message}</p>}

      {/* Social Preview Panel */}
      {previewData && (
        <div className="admin-panel" style={{ margin: "1rem 0", padding: "1rem", border: "1px solid var(--border-color, #333)", borderRadius: "8px" }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <h2>Queued Series Social Post Previews</h2>
            <button type="button" onClick={() => setPreviewData(null)}>Close Preview</button>
          </div>
          <div style={{ display: "flex", gap: "2rem", margin: "0.5rem 0 1rem" }}>
            <div>
              <strong>Pinterest Daily Allowance:</strong>{" "}
              {previewData.platforms?.pinterest?.daily_allowance?.remaining_allowance ?? "N/A"} remaining
              {" "}({previewData.platforms?.pinterest?.daily_allowance?.total_published_today ?? 0} / {previewData.platforms?.pinterest?.daily_allowance?.daily_cap ?? 15} used)
            </div>
            <div>
              <strong>Instagram Daily Allowance:</strong>{" "}
              {previewData.platforms?.instagram?.daily_allowance?.remaining_allowance ?? "N/A"} remaining
              {" "}({previewData.platforms?.instagram?.daily_allowance?.total_published_today ?? 0} / {previewData.platforms?.instagram?.daily_allowance?.daily_cap ?? 10} used)
            </div>
          </div>
          <div className="social-candidates-list" style={{ display: "grid", gap: "1rem" }}>
            {["instagram", "pinterest"].map((plat) => {
              const cands = previewData.platforms?.[plat]?.candidates || [];
              return (
                <div key={plat}>
                  <h3 style={{ textTransform: "capitalize" }}>{plat} Candidates ({cands.length})</h3>
                  {cands.length === 0 ? (
                    <p style={{ opacity: 0.7 }}>No eligible candidates waiting or daily limit reached.</p>
                  ) : (
                    <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(280px, 1fr))", gap: "1rem" }}>
                      {cands.map((c) => (
                        <div key={c.show_id} style={{ border: "1px solid #444", borderRadius: "6px", padding: "0.75rem" }}>
                          {c.poster_url && (
                            <img src={c.poster_url} alt={c.name} style={{ width: "100%", maxHeight: "160px", objectFit: "cover", borderRadius: "4px" }} onError={(e) => { e.currentTarget.style.display = "none"; }} />
                          )}
                          <h4 style={{ margin: "0.5rem 0 0.25rem" }}>{c.name}</h4>
                          <p style={{ margin: "0.25rem 0", fontSize: "0.85rem" }}>
                            <strong>Platform:</strong> {c.ott_platform} · <strong>Language:</strong> {formatLanguageName(c.original_language)}
                          </p>
                          <small style={{ display: "block", color: "var(--muted, #888)", maxHeight: "60px", overflow: "hidden" }}>
                            {plat === "pinterest" ? c.pin_description : c.caption}
                          </small>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* Filter Toolbar */}
      <form
        className="admin-filter-grid"
        onSubmit={(event) => {
          event.preventDefault();
          apply(1);
        }}
      >
        <input
          value={search}
          onChange={(event) => setSearch(event.target.value)}
          placeholder="Search by series title..."
          aria-label="Search series"
        />
        <select
          value={language}
          onChange={(event) => setLanguage(event.target.value)}
          aria-label="Filter by language"
        >
          <option value="">All languages</option>
          {languageOptions.map((item) => (
            <option key={item.code} value={item.code}>{item.name}</option>
          ))}
        </select>
        <select
          value={visibility}
          onChange={(event) => setVisibility(event.target.value)}
          aria-label="Filter by visibility"
        >
          <option value="">All visibility</option>
          <option value="PUBLIC">Public</option>
          <option value="HIDDEN">Hidden</option>
          <option value="DRAFT">Draft</option>
        </select>
        <button type="submit">Apply filters</button>
      </form>

      {/* Series Listing */}
      {!data ? (
        <p>Loading…</p>
      ) : (
        <>
          <p>{data.total} series found</p>
          <div className="admin-series-table-wrap" style={{ overflowX: "auto" }}>
            <table className="admin-table" style={{ width: "100%", borderCollapse: "collapse" }}>
              <thead>
                <tr style={{ textAlign: "left", borderBottom: "1px solid var(--border-color, #444)" }}>
                  <th style={{ padding: "0.75rem 0.5rem" }}>Poster</th>
                  <th style={{ padding: "0.75rem 0.5rem" }}>Title</th>
                  <th style={{ padding: "0.75rem 0.5rem" }}>Language</th>
                  <th style={{ padding: "0.75rem 0.5rem" }}>Seasons / Episodes</th>
                  <th style={{ padding: "0.75rem 0.5rem" }}>OTT Offers</th>
                  <th style={{ padding: "0.75rem 0.5rem" }}>Visibility</th>
                  <th style={{ padding: "0.75rem 0.5rem" }}>Actions</th>
                </tr>
              </thead>
              <tbody>
                {data.items.map((series) => (
                  <tr key={series.id} style={{ borderBottom: "1px solid var(--border-color, #2a2a2a)" }}>
                    <td style={{ padding: "0.5rem" }}>
                      {series.poster_path ? (
                        <img
                          src={imageUrl(series.poster_path)}
                          alt={`${series.name} poster`}
                          style={{ width: "42px", height: "60px", objectFit: "cover", borderRadius: "3px" }}
                          loading="lazy"
                          onError={(e) => { e.currentTarget.style.display = "none"; }}
                        />
                      ) : (
                        <div style={{ width: "42px", height: "60px", background: "#333", borderRadius: "3px" }} />
                      )}
                    </td>
                    <td style={{ padding: "0.5rem" }}>
                      <Link to={`/series/${series.id}`} style={{ fontWeight: 600, color: "var(--accent, #f5c518)" }}>
                        {series.name}
                      </Link>
                      {series.original_name && series.original_name !== series.name && (
                        <div style={{ fontSize: "0.8rem", opacity: 0.7 }}>{series.original_name}</div>
                      )}
                    </td>
                    <td style={{ padding: "0.5rem" }}>
                      {formatLanguageName(series.original_language)}
                    </td>
                    <td style={{ padding: "0.5rem" }}>
                      {series.number_of_seasons}S · {series.number_of_episodes}E
                    </td>
                    <td style={{ padding: "0.5rem" }}>
                      <span className="tv-offer-badge" style={{ padding: "2px 8px", background: series.ott_offer_count > 0 ? "rgba(46,125,50,0.2)" : "rgba(255,255,255,0.05)", borderRadius: "12px", fontSize: "0.85rem", border: "1px solid rgba(255,255,255,0.1)" }}>
                        {series.ott_offer_count} {series.ott_offer_count === 1 ? "offer" : "offers"}
                      </span>
                    </td>
                    <td style={{ padding: "0.5rem" }}>
                      <Status>{series.visibility}</Status>
                    </td>
                    <td style={{ padding: "0.5rem" }}>
                      <button
                        className="admin-btn sm"
                        onClick={() => toggleVisibility(series.id, series.visibility)}
                        aria-label={`${series.visibility === "PUBLIC" ? "Hide" : "Show"} ${series.name}`}
                      >
                        {series.visibility === "PUBLIC" ? "Hide" : "Make Public"}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <Pager data={data} onPage={apply} />
        </>
      )}
        </>
      )}
    </Page>
  );
}

export { SeriesAdmin as Series };

export function Sources() {
  const initial = new URLSearchParams(useLocation().search);
  const [selected, setSelected] = useState(initial.get("source") || "ottplay");
  const [data, error, reload] = useAdmin("/api/v1/admin/sources", 15000);
  const [releases, releaseError, reloadReleases] = useAdmin(`/api/v1/admin/sources/${selected}/releases?status=UNMATCHED`, 15000);
  const [message, setMessage] = useState("");
  const run = (source) => call(`/api/v1/admin/sources/${source}/run`, { method: "POST" }).then(() => { setMessage(`${source} sync queued`); reload(); }).catch((reason) => setMessage(reason.message));
  const updateRelease = (id, action, movieId = null) => call(`/api/v1/admin/sources/releases/${id}`, json("PATCH", { action, movie_id: movieId })).then(() => { setMessage(`Release marked ${action}`); reloadReleases(); reload(); }).catch((reason) => setMessage(reason.message));
  const emailAction = (path) => call(path, { method: "POST" }).then((result) => { setMessage(result.sent ? "Email sent" : `${result.attempted || 0} failed emails attempted`); reload(); }).catch((reason) => setMessage(reason.message));
  if (error || releaseError) return <Guard error={error || releaseError} />;
  return <Page title="Integration and source health">
    {message && <p role="status">{message}</p>}
    <div className="admin-source-grid">{(data?.items || []).map((source) => <article key={source.source}><header><h2>{source.label}</h2><Status>{sourceStatus(source)}</Status></header><dl><div><dt>Enabled</dt><dd>{source.enabled ? "Yes" : "No"}</dd></div>{source.integration_mode && <div><dt>Mode</dt><dd>{source.integration_mode}</dd></div>}<div><dt>Last check</dt><dd>{when(source.last_check)}</dd></div><div><dt>Last success</dt><dd>{when(source.last_success)}</dd></div><div><dt>Next run</dt><dd>{when(source.next_run)}</dd></div></dl>{source.stats && <dl>{Object.entries(source.stats).map(([label, value]) => <div key={label}><dt>{label.replaceAll("_", " ")}</dt><dd>{value}</dd></div>)}</dl>}{source.usage && <p>{source.usage.used} of {source.usage.limit} application credits used</p>}{source.last_error && <p className="admin-safe-error">{source.last_error}</p>}{["ottplay", "justwatch"].includes(source.source) && <div className="admin-request-actions"><button disabled={!source.configured || ["RUNNING", "QUEUED"].includes(source.status)} onClick={() => run(source.source)}>Run sync</button><button onClick={() => setSelected(source.source)}>View unmatched</button></div>}</article>)}</div>
    <section className="admin-panel"><h2>Email health</h2>{data?.email && <><div className="metrics">{Object.entries(data.email).filter(([, value]) => typeof value === "number").map(([label, value]) => <article key={label}><strong>{value}</strong><span>{label.replaceAll("_", " ")}</span></article>)}</div><p>SMTP: <Status>{data.email.smtp_configured ? "CONFIGURED" : "NOT_CONFIGURED"}</Status> · Last success: {when(data.email.last_successful_email)}</p><div className="admin-request-actions"><button onClick={() => emailAction("/api/v1/admin/email/retry-failed")}>Retry failed emails</button><button onClick={() => emailAction("/api/v1/admin/email/test")}>Send test email</button></div></>}</section>
    <section className="admin-panel"><h2>{selected === "ottplay" ? "OTTplay" : "JustWatch"} unmatched releases</h2><div className="toolbar"><button className={selected === "ottplay" ? "active" : ""} onClick={() => setSelected("ottplay")}>OTTplay</button><button className={selected === "justwatch" ? "active" : ""} onClick={() => setSelected("justwatch")}>JustWatch</button></div>{!releases ? <p>Loading…</p> : releases.items.length ? <div className="admin-unmatched-list">{releases.items.map((item) => <article key={item.id}><header><div><h3>{item.title}</h3><p>{item.language || "Unknown language"} · {item.platform || "Unknown platform"} · {item.date || "Date unknown"}</p></div><Status>{item.status}</Status></header>{item.source_url && <a href={item.source_url} rel="noreferrer">Open source</a>}<h4>Potential local matches</h4><div className="admin-match-list">{item.potential_matches.map((movie) => <button key={movie.id} onClick={() => updateRelease(item.id, "match", movie.id)}>{movie.title} ({movie.year || "?"}, {movie.language || "?"})</button>)}{!item.potential_matches.length && <span>No likely title match.</span>}</div><div className="admin-request-actions"><button onClick={() => updateRelease(item.id, "ignore")}>Ignore</button><button onClick={() => updateRelease(item.id, "tv_series")}>Mark TV / Series</button><button onClick={() => updateRelease(item.id, "duplicate")}>Duplicate</button></div></article>)}</div> : <p className="empty">No unmatched releases from this configured adapter.</p>}</section>
  </Page>;
}

export function ResearchHistory() {
  const languageOptions = useLanguageOptions();
  const initial = new URLSearchParams(useLocation().search);
  const [tab, setTab] = useState(initial.get("tab") || "all");
  const [category, setCategory] = useState(initial.get("category") || "");
  const [result, setResult] = useState(initial.get("result") || "");
  const [language, setLanguage] = useState(initial.get("language") || "");
  const [page, setPage] = useState(1);
  const query = new URLSearchParams({ tab, page: String(page), page_size: "50", ...(category && { category }), ...(result && { result }), ...(language && { language }) });
  const [data, error, reload] = useAdmin(`/api/v1/admin/research-history?${query}`, 15000);
  if (error) return <Guard error={error} />;
  return <Page title="Research history">
    <div className="admin-counter-tabs">{[["all", "All"], ["automated", "Automated"], ["manual", "Manual"], ["movie_requests", "Movie requests"], ["failed", "Failed"], ["needs_review", "Needs review"]].map(([value, label]) => <button key={value} className={tab === value ? "active" : ""} onClick={() => { setTab(value); setPage(1); }}>{label}</button>)}</div>
    <div className="admin-filter-grid">
      <select aria-label="Research category" value={category} onChange={(event) => { setCategory(event.target.value); setPage(1); }}><option value="">All categories</option>{["DISCOVERY", "FULL", "OTT", "WEB", "IMDB", "TMDB"].map((value) => <option key={value}>{value}</option>)}</select>
      <select aria-label="Research result" value={result} onChange={(event) => { setResult(event.target.value); setPage(1); }}><option value="">All results</option>{["UPDATED", "NO_CHANGE", "LOW_CONFIDENCE", "NEEDS_REVIEW", "CONFLICTING", "NOT_FOUND", "TECHNICAL_FAILURE", "FAILED"].map((value) => <option key={value}>{value}</option>)}</select>
      <select aria-label="Movie language" value={language} onChange={(event) => { setLanguage(event.target.value); setPage(1); }}><option value="">All languages</option>{languageOptions.map((item) => <option key={item.code} value={item.code}>{item.name}</option>)}</select>
      <button onClick={reload}>Refresh</button>
    </div>
    {!data ? <p>Loading…</p> : <>
      <p>{data.total} recorded runs</p>
      <div className="admin-research-grid">{data.items.map((run) => <article key={run.run_id}>
        <header><div>{run.movie?.poster_path && <img src={imageUrl(run.movie.poster_path)} alt="" loading="lazy" />}<div><h2>{run.movie?.title || run.category}</h2><small>{run.movie ? `${run.movie.year || "?"} · ${run.movie.language || "?"}` : "Batch operation"}</small></div></div><Status>{run.result || run.status}</Status></header>
        <dl className="admin-request-facts"><div><dt>Trigger</dt><dd>{run.trigger_type.replaceAll("_", " ")}</dd></div><div><dt>Started</dt><dd>{when(run.started_at || run.created_at)}</dd></div><div><dt>Completed</dt><dd>{when(run.completed_at)}</dd></div><div><dt>TMDB / IMDb</dt><dd>{run.movie?.tmdb_id || "—"} · {run.movie?.imdb_id || "—"}</dd></div><div><dt>Platform</dt><dd>{run.before.platform || "Unknown"} → {run.after.platform || "Unknown"}</dd></div><div><dt>OTT date</dt><dd>{run.before.release_date || "Unknown"} → {run.after.release_date || "Unknown"}</dd></div><div><dt>Evidence</dt><dd>{run.evidence_created}</dd></div><div><dt>Confidence</dt><dd>{run.confidence == null ? "—" : `${run.confidence}%`}</dd></div></dl>
        <Link className="button-link" to={`/admin/research-history/${run.run_id}`}>View details</Link>
      </article>)}</div>
      {!data.items.length && <p className="empty">No research runs match these filters.</p>}
      <Pager data={data} onPage={setPage} />
    </>}
  </Page>;
}

export function ResearchRunDetail() {
  const { runId } = useParams();
  const [data, error, reload] = useAdmin(`/api/v1/admin/research-history/${encodeURIComponent(runId)}`, 10000);
  if (error) return <Guard error={error} />;
  if (!data) return <Page title="Research run"><p>Loading…</p></Page>;
  return <Page title={`Research run ${data.run_id}`}>
    <Link to="/admin/research-history">← Back to research history</Link>
    <button onClick={reload}>Refresh</button>
    <section className="admin-panel"><header><div><h2>{data.movie?.title || data.category}</h2><p>{data.movie?.original_title || ""}</p></div><Status>{data.result || data.status}</Status></header><dl className="admin-request-facts"><div><dt>Trigger</dt><dd>{data.trigger_type.replaceAll("_", " ")}</dd></div><div><dt>Initiated by</dt><dd>{data.initiated_by}</dd></div><div><dt>Started</dt><dd>{when(data.started_at)}</dd></div><div><dt>Completed</dt><dd>{when(data.completed_at)}</dd></div><div><dt>TMDB / IMDb</dt><dd>{data.movie?.tmdb_id || "—"} · {data.movie?.imdb_id || "—"}</dd></div><div><dt>Language</dt><dd>{data.movie?.language || "—"}</dd></div><div><dt>Theatrical release</dt><dd>{data.movie?.theatrical_release_date || "—"}</dd></div><div><dt>Providers</dt><dd>{data.providers_attempted.join(", ") || "None"}</dd></div></dl></section>
    <section className="admin-panel"><h2>Database change</h2><div className="research-before-after"><article><h3>Before</h3><p>Platform: {data.before.platform || "Unknown"}</p><p>OTT date: {data.before.release_date || "Unknown"}</p><p>IMDb rating: {data.before.imdb_rating ?? "Unknown"}</p></article><article><h3>After</h3><p>Platform: {data.after.platform || "Unknown"}</p><p>OTT date: {data.after.release_date || "Unknown"}</p><p>IMDb rating: {data.after.imdb_rating ?? "Unknown"}</p></article></div><p>Changed fields: {data.database_changes.join(", ") || "None — NO_CHANGE is retained for audit."}</p></section>
    <section className="admin-panel"><h2>Web search queries</h2>{data.queries_attempted.length ? <ul>{data.queries_attempted.map((query) => <li key={query}>{query}</li>)}</ul> : <p className="empty">No configured web search query was sent.</p>}</section>
    <section className="admin-panel"><h2>Evidence and sources</h2><div className="admin-evidence-list">{data.evidence.map((item) => <article key={item.id}><header><strong>{item.source_name || "Source"}</strong><Status>{item.disposition}</Status></header><p>{item.source_title || "Untitled source"}</p><p>{item.platform || "No platform claim"} · {item.ott_date || "No date claim"} · {item.confidence}%</p><p>{item.summary || "No summary"}</p>{item.source_url && <a href={item.source_url} rel="noreferrer">Open source</a>}<small>Published {item.published_date || "unknown"} · Checked {when(item.checked_date)}</small></article>)}</div>{!data.evidence.length && <p className="empty">No source evidence was created in this run.</p>}</section>
    <section className="admin-panel"><h2>Reconciliation decisions</h2>{data.decisions.map((item, index) => <article key={`${item.platform}-${index}`}><header><strong>{item.platform || "No platform"}</strong><Status>{item.state}</Status></header><p>{item.release_date || "Date not confirmed"} · {item.confidence}%</p><p>{item.reason}</p></article>)}{!data.decisions.length && <p className="empty">No reconciliation decision was created.</p>}</section>
    <section className="admin-panel"><h2>Notifications and errors</h2><pre className="pre-wrap">{JSON.stringify(data.notification_results, null, 2)}</pre>{data.errors.length ? data.errors.map((item, index) => <p className="admin-safe-error" key={index}>{item.step}: {item.error}</p>) : <p>No errors.</p>}</section>
  </Page>;
}

export function SystemHealth() {
  const [health, healthError, reload] = useAdmin("/api/v1/admin/system-health", 30000);
  const [audit, auditError] = useAdmin("/api/v1/admin/audit");
  const [testMessage, setTestMessage] = useState("");
  const testOmdb = () => call("/api/v1/admin/system-health/omdb/test", { method: "POST" }).then((value) => { setTestMessage(`OMDb ${value.connection}; response ${value.response}.`); reload(); }).catch((reason) => setTestMessage(reason.message));
  const error = healthError || auditError;
  if (error) return <Guard error={error} />;
  return <Page title="System health">
    <button onClick={reload}>Refresh health</button>{testMessage && <p role="status">{testMessage}</p>}
    <div className="admin-source-grid">{(health?.services || []).map((service) => <article key={service.name}><header><h2>{service.name}</h2><Status>{service.status}</Status></header><p>Last heartbeat: {when(service.last_heartbeat)}</p>{service.queue_depth != null && <p>Queue depth: {service.queue_depth}</p>}{service.last_error && <p className="admin-safe-error">{service.last_error}</p>}</article>)}</div>
    <h2>Providers</h2>
    <div className="admin-source-grid">{(health?.providers || []).map((provider) => <article key={provider.name}><header><h2>{provider.name}</h2><Status>{provider.status}</Status></header><p>Configured: {provider.configured ? "Yes" : "No"}</p>{provider.notification_method && <p>Method: {provider.notification_method.replaceAll("_", " ")}</p>}{provider.missing?.length > 0 && <p>Missing: {provider.missing.join(", ")}</p>}<p>Last successful request: {when(provider.last_successful_request)}</p><p>Last failed request: {when(provider.last_failed_request)}</p>{provider.requests_today != null && <p>Requests today: {provider.requests_today}</p>}{provider.last_rating_updated && <p>Last rating updated: {when(provider.last_rating_updated)}</p>}{provider.last_error && <p className="admin-safe-error">{provider.last_error}</p>}{provider.name === "OMDb" && <button disabled={!provider.configured} onClick={testOmdb}>TEST PROVIDER</button>}</article>)}</div>
    <h2>Automations</h2>
    <div className="admin-source-grid">{(health?.automations || []).map((automation) => <article key={automation.name}><header><h2>{automation.name}</h2><Status>{automation.status}</Status></header><p>Last run: {when(automation.last_run)}</p><p>Last success: {when(automation.last_success)}</p><p>Last failure: {when(automation.last_failure)}</p><p>Next run: {when(automation.next_run)}</p>{automation.last_error && <p className="admin-safe-error">{automation.last_error}</p>}</article>)}</div>
    <h2>Administrator audit trail</h2>{audit && <Table headers={["Timestamp", "Action", "Target", "Summary"]} rows={audit.items.map((item) => <tr key={item.id}><td>{when(item.timestamp)}</td><td>{item.action.replaceAll("_", " ")}</td><td>{item.target_type} {item.target_id || ""}</td><td>{item.summary || "—"}</td></tr>)} />}
  </Page>;
}

export function Jobs() {
  const initial = new URLSearchParams(useLocation().search);
  const [status, setStatus] = useState(initial.get("status") || "");
  const [jobs, jobsError, reloadJobs] = useAdmin("/api/v1/admin/jobs");
  const [backfills, backfillError, reloadBackfills] = useAdmin(
    "/api/v1/admin/backfills",
  );
  const [message, setMessage] = useState(""),
    [movieId, setMovieId] = useState("");
  const start = (operation) =>
    call(`/api/v1/admin/backfills/${operation}/start`, { method: "POST" })
      .then((result) => {
        setMessage(result.detail || `${result.task} queued`);
        reloadJobs();
        reloadBackfills();
      })
      .catch((reason) => setMessage(reason.message));
  const repair = (event) => {
    event.preventDefault();
    call(`/api/v1/admin/movies/${movieId}/repair`, { method: "POST" })
      .then(() => setMessage(`Movie ${movieId} repair queued`))
      .catch((reason) => setMessage(reason.message));
  };
  const error = jobsError || backfillError;
  if (error) return <Guard error={error} />;
  const labels = {
    metadata: "Metadata",
    people: "People",
    images: "Images",
    "imdb-ids": "IMDb ID recovery",
    imdb: "IMDb ratings",
    ott: "OTT queue",
    all: "Run sequential repair",
  };
  return (
    <Page title="Job status">
      <h2>Accelerated data repair</h2>
      <p>
        Each action resumes its persistent checkpoint. Completed backfills do
        not restart.
      </p>
      <div className="toolbar">
        {Object.entries(labels).map(([key, label]) => (
          <button key={key} onClick={() => start(key)}>
            {label}
          </button>
        ))}
      </div>
      <form className="toolbar" onSubmit={repair}>
        <input
          aria-label="Movie database ID"
          type="number"
          min="1"
          required
          value={movieId}
          onChange={(event) => setMovieId(event.target.value)}
          placeholder="Movie database ID"
        />
        <button>Repair one movie</button>
      </form>
      {message && <p role="status">{message}</p>}
      {backfills && (
        <>
          <h2>Backfill progress</h2>
          <div className="backfill-grid">
            {backfills.progress.map((item) => (
              <article className="backfill-card" key={item.operation}>
                <header>
                  <h3>{item.operation}</h3>
                  <Status>{item.status}</Status>
                </header>
                <div className="backfill-progress-copy">
                  <strong>{item.progress_percent != null ? `${item.progress_percent}%` : "Not counted"}</strong>
                  <span>{item.processed.toLocaleString()} / {item.total ? item.total.toLocaleString() : "not counted"}</span>
                </div>
                {item.total > 0 && <progress max={item.total} value={item.processed} aria-label={`${item.operation} progress`} />}
                <dl className="backfill-facts">
                  <div><dt>Remaining</dt><dd>{item.remaining?.toLocaleString() ?? "—"}</dd></div>
                  <div><dt>Failures</dt><dd>{item.failed.toLocaleString()}</dd></div>
                  <div><dt>Checkpoint</dt><dd>{item.cursor?.toLocaleString() || "—"}</dd></div>
                  <div><dt>Current batch</dt><dd>{item.current_batch?.toLocaleString() || "—"}</dd></div>
                  <div><dt>Last attempt</dt><dd>{when(item.last_attempt)}</dd></div>
                  <div><dt>Last successful update</dt><dd>{when(item.last_success)}</dd></div>
                  <div><dt>Throughput</dt><dd>{item.throughput_per_minute != null ? `${item.throughput_per_minute}/min` : "—"}</dd></div>
                  <div><dt>Failure classes</dt><dd>{item.retryable_failures} retryable · {item.permanent_failures} permanent</dd></div>
                </dl>
                {item.explanation && <p className="backfill-explanation">{item.explanation}</p>}
                {item.last_error && <div className="backfill-error"><strong>Last error</strong><p>{item.last_error}</p></div>}
              </article>
            ))}
          </div>
          <h2>Database coverage</h2>
          <div className="metrics">
            {Object.entries(backfills.coverage).map(([label, value]) => (
              <article key={label}>
                <strong>{value}</strong>
                <span>{label.replaceAll("_", " ")}</span>
              </article>
            ))}
          </div>
          <h2>Provider configuration</h2>
          <div className="metrics">
            {Object.entries(backfills.configuration).map(([label, value]) => (
              <article key={label}>
                <strong>{value ? "Ready" : "Missing"}</strong>
                <span>{label.replaceAll("_", " ")}</span>
              </article>
            ))}
          </div>
        </>
      )}
      {jobs && (
        <>
          <h2>All jobs</h2>
          <div className="toolbar">
            <select aria-label="Job status" value={status} onChange={(event) => setStatus(event.target.value)}>
              <option value="">All statuses</option>
              {["FAILED", "RUNNING", "QUEUED", "COMPLETED", "IDLE", "DISABLED"].map((value) => <option key={value}>{value}</option>)}
            </select>
          </div>
          <Table
            headers={[
              "Task",
              "Status",
              "Last success",
              "Last failure",
              "Last error",
              "Cursor / processed / total",
              "Checkpoint",
              "Progress",
            ]}
            rows={jobs.filter((item) => !status || item.status === status).map((item) => (
              <tr key={item.task}>
                <td>{item.task}</td>
                <td>{item.status}</td>
                <td>{item.last_success || "Never"}</td>
                <td>{item.last_failure || "—"}</td>
                <td>{item.last_error || "—"}</td>
                <td>
                  {item.cursor} / {item.processed_count} /{" "}
                  {item.total_count || "—"}
                </td>
                <td>
                  {item.details?.language
                    ? `${item.details.language} · ${item.details.current_year || "—"} · page ${item.details.page || "—"}`
                    : "—"}
                </td>
                <td>{item.progress}</td>
              </tr>
            ))}
          />
        </>
      )}
    </Page>
  );
}

export function Notifications() {
  const [channel, setChannel] = useState(""),
    [severity, setSeverity] = useState("");
  const [data, error] = useAdmin(
    `/api/v1/admin/notifications?channel=${channel}&severity=${severity}`,
  );
  if (error) return <Guard error={error} />;
  return (
    <Page title="Notifications">
      <div className="toolbar">
        <input
          value={channel}
          onChange={(event) => setChannel(event.target.value)}
          placeholder="Channel"
        />
        <input
          value={severity}
          onChange={(event) => setSeverity(event.target.value)}
          placeholder="Severity"
        />
      </div>
      {data && (
        <Table
          headers={[
            "Timestamp",
            "Channel",
            "Severity",
            "Message",
            "Fingerprint",
            "Status",
          ]}
          rows={data.items.map((item) => (
            <tr key={item.id}>
              <td>{item.timestamp}</td>
              <td>{item.channel}</td>
              <td>{item.severity}</td>
              <td>{item.message}</td>
              <td>{item.fingerprint}</td>
              <td>{item.status}</td>
            </tr>
          ))}
        />
      )}
    </Page>
  );
}

export function Pinterest() {
  const [tab, setTab] = useState("pins");
  const [statusFilter, setStatusFilter] = useState("");
  const [typeFilter, setTypeFilter] = useState("");
  const [stats, statsError, reloadStats] = useAdmin("/api/v1/pinterest/stats");
  const [pins, pinsError, reloadPins] = useAdmin(
    `/api/v1/pinterest/pins?status=${statusFilter}&pin_type=${typeFilter}`,
  );
  const [boards, boardsError] = useAdmin("/api/v1/pinterest/boards");
  const [authStatus, authError] = useAdmin("/api/v1/pinterest/auth/status");
  const [templates] = useAdmin("/api/v1/pinterest/templates");
  const [newPinMovieId, setNewPinMovieId] = useState("");
  const [newPinTemplate, setNewPinTemplate] = useState("");
  const [creating, setCreating] = useState(false);
  const [syncing, setSyncing] = useState(false);
  const [message, setMessage] = useState("");

  const createPin = () => {
    if (!newPinMovieId) return;
    setCreating(true);
    setMessage("");
    call("/api/v1/pinterest/pins", json("POST", {
      movie_id: parseInt(newPinMovieId, 10),
      force_template: newPinTemplate || null,
    }))
      .then((result) => {
        setMessage(`Pin created: ${result.pin_type} (status: ${result.status})`);
        setNewPinMovieId("");
        reloadPins();
        reloadStats();
      })
      .catch((err) => setMessage(`Error: ${err.message}`))
      .finally(() => setCreating(false));
  };

  const syncBoards = () => {
    setSyncing(true);
    call("/api/v1/pinterest/boards/sync", { method: "POST" })
      .then((result) => {
        setMessage(`Synced ${result.synced} boards`);
      })
      .catch((err) => setMessage(`Sync error: ${err.message}`))
      .finally(() => setSyncing(false));
  };

  const pinAction = (pinId, action) => {
    call(`/api/v1/pinterest/pins/${pinId}/action`, json("POST", { action }))
      .then(() => { reloadPins(); reloadStats(); })
      .catch((err) => setMessage(`Action error: ${err.message}`));
  };

  const assignBoard = (pinId, boardId) => {
    call(`/api/v1/pinterest/pins/${pinId}/assign-board`, json("POST", { board_id: parseInt(boardId, 10) }))
      .then(() => { reloadPins(); setMessage("Board assigned"); })
      .catch((err) => setMessage(`Board error: ${err.message}`));
  };

  const openAuth = () => {
    call("/api/v1/pinterest/auth/url")
      .then((result) => { window.open(result.url, "_blank"); setMessage("Complete authorization in the new window, then paste the code."); })
      .catch((err) => setMessage(`Auth error: ${err.message}`));
  };

  return (
    <Page title="Pinterest">
      {message && <p className="admin-message">{message}</p>}

      <div className="admin-tabs">
        <button className={tab === "pins" ? "active" : ""} onClick={() => setTab("pins")}>Pins</button>
        <button className={tab === "boards" ? "active" : ""} onClick={() => setTab("boards")}>Boards</button>
        <button className={tab === "create" ? "active" : ""} onClick={() => setTab("create")}>Create Pin</button>
        <button className={tab === "settings" ? "active" : ""} onClick={() => setTab("settings")}>Settings</button>
      </div>

      {tab === "pins" && (
        <>
          <h2>Pin Queue</h2>
          {stats && (
            <div className="metrics">
              <article><strong>{stats.total_pins}</strong><span>Total pins</span></article>
              <article><strong>{stats.published}</strong><span>Published</span></article>
              {Object.entries(stats.by_status || {}).map(([s, count]) => (
                <article key={s}><strong>{count}</strong><span>{s}</span></article>
              ))}
            </div>
          )}
          <div className="toolbar">
            <select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
              <option value="">All statuses</option>
              {["PENDING", "READY_FOR_REVIEW", "APPROVED", "PUBLISHED", "FAILED", "SKIPPED", "RIGHTS_REVIEW"].map((s) => (
                <option key={s}>{s}</option>
              ))}
            </select>
            <select value={typeFilter} onChange={(e) => setTypeFilter(e.target.value)}>
              <option value="">All types</option>
              {["NOW_STREAMING", "OTT_RELEASE", "COMING_SOON", "MOVIE_DISCOVERY", "HIGHLY_RATED", "THIS_WEEK_ON_OTT"].map((t) => (
                <option key={t}>{t}</option>
              ))}
            </select>
          </div>
          {pinsError ? <Guard error={pinsError} /> : !pins ? <p>Loading...</p> : (
            <Table
              headers={["Movie", "Type", "Template", "Status", "Board", "Image", "Actions"]}
              rows={pins.items.map((pin) => (
                <tr key={pin.id}>
                  <td>{pin.movie_title || `Movie ${pin.movie_id}`}</td>
                  <td><Status>{pin.pin_type}</Status></td>
                  <td>{pin.template}</td>
                  <td><Status>{pin.status}</Status></td>
                  <td>
                    {pin.board_name || (
                      <select value="" onChange={(e) => e.target.value && assignBoard(pin.id, e.target.value)}>
                        <option value="">Assign board</option>
                        {(boards?.boards || []).map((b) => (
                          <option key={b.id} value={b.id}>{b.name}</option>
                        ))}
                      </select>
                    )}
                  </td>
                  <td>
                    {pin.image_path ? (
                      <a href={pin.image_path} target="_blank" rel="noopener noreferrer">View</a>
                    ) : "—"}
                  </td>
                  <td>
                    {pin.status === "READY_FOR_REVIEW" && (
                      <>
                        <button className="admin-btn-sm success" onClick={() => pinAction(pin.id, "approve")}>Approve</button>
                        <button className="admin-btn-sm danger" onClick={() => pinAction(pin.id, "reject")}>Reject</button>
                      </>
                    )}
                    {pin.status === "APPROVED" && (
                      <button className="admin-btn-sm primary" onClick={() => pinAction(pin.id, "publish")}>Publish</button>
                    )}
                    {pin.status === "FAILED" && (
                      <button className="admin-btn-sm warning" onClick={() => pinAction(pin.id, "retry")}>Retry</button>
                    )}
                    <button className="admin-btn-sm" onClick={() => pinAction(pin.id, "regenerate")}>Regenerate</button>
                  </td>
                </tr>
              ))}
            />
          )}
        </>
      )}

      {tab === "boards" && (
        <>
          <h2>Pinterest Boards</h2>
          <button className="admin-btn" onClick={syncBoards} disabled={syncing}>
            {syncing ? "Syncing..." : "Sync from Pinterest"}
          </button>
          {boardsError ? <Guard error={boardsError} /> : !boards ? <p>Loading...</p> : (
            <Table
              headers={["Name", "Language", "Pins", "Actions"]}
              rows={boards.boards.map((b) => (
                <tr key={b.id}>
                  <td><a href={b.url || "#"} target="_blank" rel="noopener noreferrer">{b.name}</a></td>
                  <td>{b.language_code || "—"}</td>
                  <td>{b.pin_count}</td>
                  <td>—</td>
                </tr>
              ))}
            />
          )}
        </>
      )}

      {tab === "create" && (
        <>
          <h2>Create New Pin</h2>
          <div className="admin-form">
            <label>Movie ID <input type="number" value={newPinMovieId} onChange={(e) => setNewPinMovieId(e.target.value)} placeholder="e.g. 123" /></label>
            <label>Template
              <select value={newPinTemplate} onChange={(e) => setNewPinTemplate(e.target.value)}>
                <option value="">Auto-detect</option>
                {(templates?.templates || []).map((t) => (
                  <option key={t.name} value={t.name}>{t.name} — {t.badge}</option>
                ))}
              </select>
            </label>
            <button className="admin-btn primary" onClick={createPin} disabled={creating || !newPinMovieId}>
              {creating ? "Creating..." : "Generate Pin"}
            </button>
          </div>
        </>
      )}

      {tab === "settings" && (
        <>
          <h2>Pinterest Connection</h2>
          {authError ? <Guard error={authError} /> : !authStatus ? <p>Loading...</p> : (
            <div className="admin-form">
              <p>Status: {authStatus.connected ? <Status>CONNECTED</Status> : <Status>NOT_CONNECTED</Status>}</p>
              {authStatus.expires_at && <p>Token expires: {authStatus.expires_at}</p>}
              {!authStatus.connected && (
                <button className="admin-btn primary" onClick={openAuth}>Connect Pinterest Account</button>
              )}
              <h3>Developer Setup Required</h3>
              <ol>
                <li>Create a Pinterest business account at <a href="https://help.pinterest.com/business/article/create-an-advertiser-account" target="_blank" rel="noopener noreferrer">pinterest.com</a></li>
                <li>Go to <a href="https://developers.pinterest.com/apps/" target="_blank" rel="noopener noreferrer">developers.pinterest.com/apps</a></li>
                <li>Accept Developer Terms and click <strong>Connect app</strong></li>
                <li>Set Redirect URI to: <code>https://otttracker.in/api/v1/integrations/pinterest/callback</code></li>
                <li>Request scopes: <code>boards:read, boards:write, pins:read, pins:write</code></li>
                <li>Add App ID and App Secret to your <code>.env</code> file</li>
              </ol>
            </div>
          )}
        </>
      )}
    </Page>
  );
}
