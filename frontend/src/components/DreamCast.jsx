import React, { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { API, imageUrl } from "../services/api";
import "./dream-cast.css";

export async function dreamRequest(path, method = "GET", body, signal) {
  const response = await fetch(`${API}${path}`, { method, credentials: "include", signal, ...(body ? { headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) } : {}) });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const error = new Error(typeof data.detail === "string" ? data.detail : Array.isArray(data.detail) ? data.detail.map(x => x.msg).join("; ") : "Unable to update Dream Cast");
    error.status = response.status; throw error;
  }
  return data;
}

const base = "/api/v1/dream-cast";
const empty = { role: "", original_name: "", original_person_id: null, replacement_name: "", replacement_person_id: null, explanation: "" };

function ActorSearch({ label, kind, form, setForm }) {
  const [items, setItems] = useState([]), [message, setMessage] = useState("");
  const name = form[`${kind}_name`], selected = form[`${kind}_person_id`];
  useEffect(() => {
    if (selected || name.trim().length < 2) { setItems([]); setMessage(""); return; }
    const controller = new AbortController();
    const timer = setTimeout(() => {
      setMessage("Searching actors…");
      dreamRequest(`${base}/people?q=${encodeURIComponent(name.trim())}`, "GET", undefined, controller.signal).then(data => { setItems(data.items); setMessage(data.items.length ? "Choose a person, or keep the typed name." : "No match. Your typed name will be used."); }).catch(e => { if (e.name !== "AbortError") setMessage("Search unavailable. You can use a typed name."); });
    }, 250);
    return () => { clearTimeout(timer); controller.abort(); };
  }, [name, selected]);
  return <div className="dream-actor-search"><label>{label}<input value={name} maxLength={255} required autoComplete="off" onChange={e => { setItems([]); setForm(previous => ({ ...previous, [`${kind}_name`]: e.target.value, [`${kind}_person_id`]: null })); }} /></label>
    {selected ? <small>Selected from OTTTracker’s people database.</small> : <small>{message || "Type a name to search. Text-only suggestions are welcome."}</small>}
    {items.length > 0 && <ul aria-label={`${label} matches`}>{items.map(person => <li key={person.id}><button type="button" onClick={() => { setForm(previous => ({ ...previous, [`${kind}_name`]: person.name, [`${kind}_person_id`]: person.id })); setItems([]); }}>
      <img src={imageUrl(person.profile_path, "w185")} alt="" width="32" height="44" loading="lazy" /><span>{person.name}<small>{[person.department, person.birthday, person.place_of_birth, `Person ${person.id}`].filter(Boolean).join(" · ")}</small></span>
    </button></li>)}</ul>}
  </div>;
}

function Actor({ actor, label }) {
  return <div className="dream-actor"><img src={imageUrl(actor.profile_path, "w185")} alt="" width="40" height="56" loading="lazy" /><span><small>{label}</small><strong>{actor.name}</strong></span></div>;
}

export default function DreamCast({ movie, cast = [] }) {
  const [items, setItems] = useState([]), [cursor, setCursor] = useState(null), [sort, setSort] = useState("popular"), [busy, setBusy] = useState(false), [loading, setLoading] = useState(true), [error, setError] = useState(""), [notice, setNotice] = useState("");
  const [account, setAccount] = useState(null), [nickname, setNickname] = useState(""), [open, setOpen] = useState(false), [editing, setEditing] = useState(null), [form, setForm] = useState(empty), [reporting, setReporting] = useState(null), [reason, setReason] = useState("");
  const [pending, setPending] = useState(new Set()), [deleting, setDeleting] = useState(null);
  const generation = useRef(0), pendingIds = useRef(new Set()), formRef = useRef(null);
  const suggestRef = useRef(null), wasOpen = useRef(false);
  const login = `/login?returnTo=${encodeURIComponent(`/movies/${movie.id}`)}`;
  const load = async (next = null) => {
    const current = ++generation.current;
    setLoading(true); setError("");
    try {
      const data = await dreamRequest(`${base}/movies/${movie.id}?sort=${sort}${next ? `&cursor=${encodeURIComponent(next)}` : ""}`);
      if (generation.current !== current) return;
      setItems(previous => next ? [...previous, ...data.items.filter(x => !previous.some(p => p.id === x.id))] : data.items); setCursor(data.next_cursor);
    } catch (e) { if (generation.current === current) setError(e.message); }
    finally { if (generation.current === current) setLoading(false); }
  };
  useEffect(() => {
    setItems([]); setCursor(null); setOpen(false); setReporting(null); setDeleting(null); load();
    return () => { generation.current++; };
  }, [movie.id, sort]);
  useEffect(() => {
    let alive = true;
    dreamRequest(`${base}/me`).then(data => { if (alive) { setAccount(data); setNickname(data.nickname || `MovieFan_${Math.random().toString(36).slice(2, 10)}`); } }).catch(e => { if (alive) { setAccount(null); if (e.status !== 401) setNotice("Account status unavailable. Try again later."); } });
    return () => { alive = false; };
  }, [movie.id]);
  useEffect(() => {
    if (open) formRef.current?.querySelector("input,select")?.focus();
    else if (wasOpen.current) suggestRef.current?.focus();
    wasOpen.current = open;
  }, [open]);
  const begin = item => {
    setEditing(item?.id || null);
    setForm(item ? { role: item.role, original_name: item.original.name, original_person_id: item.original.person_id, replacement_name: item.replacement.name, replacement_person_id: item.replacement.person_id, explanation: item.explanation } : { ...empty, ...(cast[0] ? { original_name: cast[0].name, original_person_id: cast[0].person_id, role: cast[0].character || "" } : {}) });
    setOpen(true); setError(""); setNotice("");
  };
  const save = async e => {
    e.preventDefault(); setBusy(true); setError("");
    try {
      await dreamRequest(editing ? `${base}/suggestions/${editing}` : `${base}/movies/${movie.id}`, editing ? "PUT" : "POST", { ...form, nickname });
      setOpen(false); setNotice(editing ? "Suggestion updated. Changing the casting proposal resets its votes." : "Your Dream Cast suggestion is live."); await load();
    } catch (e) { setError(e.message); } finally { setBusy(false); }
  };
  const vote = async (item, value) => {
    if (pendingIds.current.has(item.id)) return;
    pendingIds.current.add(item.id); setPending(new Set(pendingIds.current));
    const desired = item.my_reaction === value ? 0 : value;
    const optimistic = { ...item, my_reaction: desired, likes: item.likes - (item.my_reaction === 1 ? 1 : 0) + (desired === 1 ? 1 : 0), dislikes: item.dislikes - (item.my_reaction === -1 ? 1 : 0) + (desired === -1 ? 1 : 0) };
    const current = generation.current;
    setItems(previous => previous.map(x => x.id === item.id ? optimistic : x)); setError("");
    try {
      const updated = await dreamRequest(`${base}/suggestions/${item.id}/reaction`, "PUT", { value: desired });
      if (generation.current === current) { setItems(previous => previous.map(x => x.id === item.id ? updated : x)); setNotice(`Reaction saved: ${updated.likes} likes and ${updated.dislikes} dislikes.`); }
    } catch (e) { if (generation.current === current) { setItems(previous => previous.map(x => x.id === item.id ? item : x)); setError(e.message); } }
    finally { pendingIds.current.delete(item.id); setPending(new Set(pendingIds.current)); }
  };
  const run = async work => { setBusy(true); setError(""); try { await work(); } catch (e) { setError(e.message); } finally { setBusy(false); } };
  const groups = new Map();
  items.forEach(item => { if (!groups.has(item.proposal_key)) groups.set(item.proposal_key, []); groups.get(item.proposal_key).push(item); });
  return <section className="dream-cast" aria-labelledby="dream-cast-title">
    <header><div><p className="dream-eyebrow">Your Movie, Your Choice</p><h2 id="dream-cast-title">Dream Cast</h2><p>Imagine a different cast. Share your pick with the community.</p></div>
      {account ? <button ref={suggestRef} type="button" disabled={account.suspended || busy} onClick={() => begin(null)}>+ Suggest Dream Cast</button> : <Link className="dream-signin" to={login}>+ Suggest Dream Cast</Link>}
    </header>
    <p className="dream-disclaimer">Community casting ideas · Separate from the actual movie cast</p>
    <div className="dream-toolbar"><label>Sort by <select value={sort} onChange={e => setSort(e.target.value)} disabled={busy}><option value="popular">Most Popular</option><option value="newest">Newest</option><option value="liked">Most Liked</option></select></label>
      {account && <details><summary>Public nickname</summary><form onSubmit={e => { e.preventDefault(); run(async () => { const saved = await dreamRequest(`${base}/me`, "PUT", { nickname }); setNickname(saved.nickname); setNotice("Public nickname updated across your suggestions."); await load(); }); }}><label>Dream Cast nickname<input value={nickname} minLength={3} maxLength={40} required onChange={e => setNickname(e.target.value)} /></label><button disabled={busy || account.suspended}>Save nickname</button></form></details>}
    </div>
    {account?.suspended && <p role="status">Your Dream Cast participation is suspended. Contact support for help.</p>}
    {open && <form ref={formRef} className="dream-form" onSubmit={save}><h3>{editing ? "Edit your suggestion" : "Suggest Dream Cast"}</h3><p>{movie.title}</p><fieldset disabled={busy}><legend>Casting proposal</legend>
      {!editing && cast.length > 0 && <label>Start with an existing cast member<select defaultValue="0" onChange={e => { const person = cast[Number(e.target.value)]; setForm(previous => ({ ...previous, original_name: person.name, original_person_id: person.person_id, role: person.character || "" })); }}>{cast.map((person, index) => <option key={`${person.person_id}-${index}`} value={index}>{person.name}{person.character ? ` — ${person.character}` : " — role not credited"}</option>)}</select></label>}
      <label>Character or role<input value={form.role} maxLength={150} required onChange={e => setForm(previous => ({ ...previous, role: e.target.value }))} /></label>
      <div className="dream-pair"><ActorSearch label="Original actor" kind="original" form={form} setForm={setForm} /><ActorSearch label="Suggested actor" kind="replacement" form={form} setForm={setForm} /></div>
      <label>Explanation (optional)<textarea value={form.explanation} maxLength={500} onChange={e => setForm(previous => ({ ...previous, explanation: e.target.value }))} /></label><small>{form.explanation.length}/500 characters</small>
      <label>Public display nickname<input value={nickname} minLength={3} maxLength={40} required onChange={e => setNickname(e.target.value)} /></label><small>Your nickname is public and updates across all your suggestions. Use a pseudonym; keep personal details private.</small>
    </fieldset><div className="dream-actions"><button disabled={busy} type="submit">{busy ? "Saving…" : "Save suggestion"}</button><button disabled={busy} type="button" onClick={() => setOpen(false)}>Cancel</button></div></form>}
    {loading && !items.length ? <div className="dream-empty" role="status">Loading community suggestions…</div> : !items.length && !error && <div className="dream-empty"><strong>Who would you cast?</strong><p>Be the first to imagine a new cast for {movie.title}.</p></div>}
    <div className="dream-list">{Array.from(groups.values()).map(group => <article key={group[0].proposal_key} className="dream-proposal"><h3>{group[0].role}</h3><div className="dream-pair"><Actor actor={group[0].original} label="Original actor" /><Actor actor={group[0].replacement} label="Community pick" /></div>
      {group.length > 1 && <small>{group.length} independently submitted suggestions</small>}
      {group.map(item => <div className="dream-attribution" key={item.id}><p><strong>{item.nickname}</strong>{item.explanation && <span> · {item.explanation}</span>}</p><div className="dream-actions">
        {[1, -1].map(value => <button key={value} type="button" aria-pressed={item.my_reaction === value} disabled={!account || account.suspended || item.is_owner || pending.has(item.id) || busy} onClick={() => vote(item, value)}>{value === 1 ? "Like" : "Dislike"} {value === 1 ? item.likes : item.dislikes}</button>)}
        {item.is_owner ? <><button type="button" disabled={busy} onClick={() => begin(item)}>Edit</button><button type="button" disabled={busy} onClick={() => setDeleting(item.id)}>Delete</button></> : account && <button type="button" disabled={busy || account.suspended} onClick={() => { setReporting(item.id); setReason(""); }}>Report</button>}
      </div>{item.is_owner && <small>You cannot vote on your own suggestion.</small>}
      {deleting === item.id && <div className="dream-confirm"><p>Delete this suggestion and its reactions?</p><button type="button" disabled={busy} onClick={() => run(async () => { await dreamRequest(`${base}/suggestions/${item.id}`, "DELETE"); setDeleting(null); setNotice("Suggestion deleted."); await load(); })}>Confirm deletion</button><button type="button" onClick={() => setDeleting(null)}>Cancel</button></div>}
      {reporting === item.id && <form onSubmit={e => { e.preventDefault(); run(async () => { await dreamRequest(`${base}/suggestions/${item.id}/reports`, "POST", { reason }); setReporting(null); setNotice("Report submitted for administrator review."); }); }}><label>Why are you reporting this?<textarea required minLength={3} maxLength={500} value={reason} onChange={e => setReason(e.target.value)} /></label><button disabled={busy}>Submit report</button><button type="button" onClick={() => setReporting(null)}>Cancel</button></form>}
      </div>)}
    </article>)}</div>
    {!account && items.length > 0 && <p><Link to={login}>Sign in</Link> to like, dislike or report a suggestion.</p>}
    <div className="dream-actions">{cursor && <button type="button" disabled={loading || busy} onClick={() => load(cursor)}>{loading ? "Loading…" : "View More"}</button>}{items.length > 3 && <button type="button" disabled={loading || busy} onClick={() => load()}>Show Less</button>}{error && <button type="button" disabled={loading} onClick={() => load()}>Refresh Dream Cast</button>}</div>
    {error && <p role="alert">{error}</p>}<p role="status" aria-live="polite">{notice}</p>
  </section>;
}
