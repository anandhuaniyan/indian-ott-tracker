import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Nav } from "./Admin";
import { dreamRequest } from "../components/DreamCast";

const base = "/api/v1/admin/dream-cast";
export default function DreamCastAdmin() {
  const [items, setItems] = useState([]), [q, setQ] = useState(""), [userId, setUserId] = useState(""), [reported, setReported] = useState(false), [next, setNext] = useState(null), [error, setError] = useState(""), [busy, setBusy] = useState(false), [authorized, setAuthorized] = useState(false), [selected, setSelected] = useState(null), [reason, setReason] = useState(""), [suspend, setSuspend] = useState(false), [activity, setActivity] = useState(null);
  const load = async (after = 0) => {
    setBusy(true); setError("");
    try { const data = await dreamRequest(`${base}?q=${encodeURIComponent(q)}&reported=${reported}&after=${after}${userId ? `&user_id=${userId}` : ""}`); setItems(previous => after ? [...previous, ...data.items] : data.items); setNext(data.next_after); setAuthorized(true); }
    catch (e) { setError(e.message); } finally { setBusy(false); }
  };
  useEffect(() => { load(); }, []);
  const moderate = async e => {
    e.preventDefault(); setBusy(true); setError("");
    try { await dreamRequest(`${base}/${selected.id}`, "PUT", { reason, hidden: !selected.hidden, suspend_owner: suspend }); setSelected(null); await load(); }
    catch (e) { setError(e.message); } finally { setBusy(false); }
  };
  return <main><Nav /><h1>Dream Cast moderation</h1>{error && <p role="alert">{error}</p>}{!authorized ? <p><Link to="/admin/login">Admin login</Link> is required.</p> : <section className="dream-cast">
    <form className="dream-admin-controls" onSubmit={e => { e.preventDefault(); load(); }}><label>Movie, nickname, role or actor<input value={q} maxLength={100} onChange={e => setQ(e.target.value)} /></label><label>Account ID<input type="number" min="1" value={userId} onChange={e => setUserId(e.target.value)} /></label><label><input type="checkbox" checked={reported} onChange={e => setReported(e.target.checked)} /> Unresolved reports only</label><button disabled={busy}>Search</button></form>
    {items.map(item => <article className="dream-proposal" key={item.id}><h2>{item.movie_title} · {item.role}</h2><p>{item.original.name} → {item.replacement.name}</p><p>{item.nickname} · Account {item.user_id} · {item.likes} likes · {item.dislikes} dislikes · {item.hidden ? "Hidden" : "Visible"}{item.suspended ? " · Suspended" : ""}</p><p>{item.explanation}</p>
      {item.reports.map(report => <p key={report.id}>{report.resolved ? "Resolved" : "Open"} report by account {report.user_id}: {report.reason}</p>)}
      <div className="dream-actions"><button type="button" disabled={busy} onClick={() => { setSelected(item); setReason(""); setSuspend(item.suspended); }}>{item.hidden ? "Restore / review account" : "Remove / review account"}</button><button type="button" disabled={busy} onClick={async () => { try { setActivity(await dreamRequest(`${base}/users/${item.user_id}/activity`)); } catch (e) { setError(e.message); } }}>Review account activity</button></div>
    </article>)}
    {selected && <form onSubmit={moderate}><h2>{selected.hidden ? "Restore" : "Remove"} suggestion #{selected.id}</h2><label>Moderation reason<textarea required minLength={3} maxLength={500} value={reason} onChange={e => setReason(e.target.value)} /></label><label><input type="checkbox" checked={suspend} onChange={e => setSuspend(e.target.checked)} /> Suspend this account’s Dream Cast participation and reset its public nickname</label><div className="dream-actions"><button disabled={busy}>Confirm moderation</button><button type="button" onClick={() => setSelected(null)}>Cancel</button></div></form>}
    {activity && <article><h2>Account {activity.user_id} activity</h2><p>{activity.submissions} submissions · {activity.reactions} active reactions · {activity.reports} reports</p><p>Recent active reactions (up to 50):</p><ul>{activity.recent_reactions.map(r => <li key={r.suggestion_id}>Suggestion {r.suggestion_id}: {r.value === 1 ? "Like" : "Dislike"} · {r.created_at}</li>)}</ul><button type="button" onClick={() => setActivity(null)}>Close activity</button></article>}
    {!items.length && <p>No matching suggestions.</p>}{next && <button disabled={busy} onClick={() => load(next)}>View More</button>}
  </section>}</main>;
}
