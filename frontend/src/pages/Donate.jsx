import React, { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import Seo from "../components/Seo";
import { API, userGet } from "../services/api";
import { Nav } from "./Admin";
import DonationReport from "../components/DonationReport";

export const donationMoney = (amount, currency = "SGD") => {
  const formatted = new Intl.NumberFormat("en-SG", { minimumFractionDigits: 2, maximumFractionDigits: 2 }).format(Number(amount));
  return currency === "SGD" ? `S$${formatted}` : `${currency} ${formatted}`;
};
const when = value => new Intl.DateTimeFormat("en-SG", { dateStyle: "medium", timeZone: "Asia/Singapore" }).format(new Date(value));
const request = async (path, method = "GET", body, options = {}) => {
  const response = await fetch(`${API}${path}`, { credentials: "include", method, ...options,
    ...(body ? { headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) } : {}) });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const detail = typeof data.detail === "string" ? data.detail : Array.isArray(data.detail) ? data.detail.map(item => item.msg).filter(Boolean).join("; ") : data.detail?.message;
    const error = new Error(detail || "Request failed");
    error.status = response.status;
    error.safeDetail = [detail, data.message, data.error].find(value => typeof value === "string" && value.trim());
    throw error;
  }
  return data;
};
const Totals = ({ totals = [] }) => totals.length ? totals.map(item => <strong key={item.currency}>{donationMoney(item.amount, item.currency)} </strong>) : <strong>S$0.00</strong>;
function Pagination({ data, page, onChange }) {
  if (!data || data.total <= data.page_size) return null;
  return <nav aria-label="Donation history pages" className="donation-actions"><button className="secondary" disabled={page === 1} onClick={() => onChange(page - 1)}>Previous</button><span>Page {page} of {Math.ceil(data.total / data.page_size)}</span><button className="secondary" disabled={page * data.page_size >= data.total} onClick={() => onChange(page + 1)}>Next</button></nav>;
}

export function DonatePage() {
  const [config, setConfig] = useState();
  const [history, setHistory] = useState();
  const [guest, setGuest] = useState(false);
  const [error, setError] = useState("");
  const [configError, setConfigError] = useState("");
  const [qrFailed, setQrFailed] = useState(false);
  const [page, setPage] = useState(1);
  const [identityVersion, setIdentityVersion] = useState(0);
  useEffect(() => {
    let active = true;
    userGet("/api/v1/support/config").then(data => active && setConfig(data)).catch(reason => active && setConfigError(reason.message));
    const changed = () => { setHistory(undefined); setGuest(false); setError(""); setPage(1); setIdentityVersion(value => value + 1); };
    window.addEventListener("user-auth-changed", changed);
    return () => { active = false; window.removeEventListener("user-auth-changed", changed); };
  }, []);
  useEffect(() => {
    let active = true;
    userGet(`/api/v1/support/donations/me?page=${page}`).then(data => { if (active) { setHistory(data); setGuest(false); setError(""); } }).catch(reason => {
      if (active) { setHistory(undefined); if (reason.status === 401) setGuest(true); else setError(reason.message); }
    });
    return () => { active = false; };
  }, [page, identityVersion]);
  return <main className="support-page donation-page"><Seo title="Support OTTTracker" noindex />
    <header><p className="eyebrow">Voluntary support</p><h1>Support OTTTracker</h1><p>OTTTracker is independently maintained. If you enjoy using the site and would like to support its running costs and continued development, you can make a voluntary donation.</p><p>The site is free to use. Donations do not purchase streaming access, subscriptions, membership or special privileges.</p></header>
    <section className="support-card"><h2>Support OTTTracker via PayNow</h2>
      {configError && <p role="alert">Payment information could not be loaded. Please try again later.</p>}
      {!config && !configError && <p role="status">Loading payment information…</p>}
      {config && (config.configured && !qrFailed ? <div className="paynow-panel"><img src={config.qr_url.startsWith("/donations/") ? config.qr_url : `${API}${config.qr_url}`} width="280" height="280" alt="PayNow donation QR code. Scan with your banking app and verify the recipient before paying." onError={() => setQrFailed(true)} /><p>Open your banking app, scan the QR and enter the amount you would like to donate.</p><p>Verify the recipient shown by your bank before confirming payment.</p></div> : <p role="status">PayNow donations are not available yet. Please check back once payment details have been configured.</p>)}
      <p>After making a donation, the administrator can record it. It will appear in your private donation history if associated with your OTTTracker account. Payments are recorded manually.</p>
      {guest && <p>You can donate without an account. <Link to="/login?returnTo=%2Fdonate">Log in</Link> if you would like your donation associated with your account history.</p>}
    </section>
    {history && <DonationReport key={identityVersion} />}
    {error && <p role="alert" className="user-auth-error">Unable to load your donation history: {error}</p>}
    {!history && !guest && !error && <p role="status">Loading your support…</p>}
    {history && <section className="support-card"><h2>Your support</h2><dl className="support-facts"><div><dt>Total donated</dt><dd><Totals totals={history.totals} /></dd></div><div><dt>Donations</dt><dd>{history.donation_count}</dd></div></dl><p>Totals include confirmed donations only and are shown separately by currency.</p><h3>History</h3>{!history.items.length ? <p>No donations recorded yet.</p> : <ul className="donation-history">{history.items.map((item, index) => <li key={`${page}-${index}`}><time dateTime={item.payment_date}>{when(item.payment_date)}</time><strong>{donationMoney(item.amount, item.currency)}</strong><span>{item.payment_method}</span>{item.status !== "CONFIRMED" && <span>{item.status}</span>}</li>)}</ul>}<Pagination data={history} page={page} onChange={setPage} /></section>}
  </main>;
}

const emptyForm = () => ({ amount: "", currency: "SGD", payment_date: new Intl.DateTimeFormat("en-CA", { timeZone: "Asia/Singapore", year: "numeric", month: "2-digit", day: "2-digit" }).format(new Date()), payment_method: "PayNow", status: "CONFIRMED", reference: "", admin_note: "" });
const currencies = ["SGD", "USD", "EUR", "GBP", "INR", "MYR", "AUD", "CAD", "NZD", "HKD"];

export function AdminDonationsPage() {
  const [data, setData] = useState();
  const [search, setSearch] = useState("");
  const [page, setPage] = useState(1);
  const [refresh, setRefresh] = useState(0);
  const [users, setUsers] = useState([]);
  const [userSearch, setUserSearch] = useState("");
  const [selected, setSelected] = useState();
  const [form, setForm] = useState(emptyForm);
  const [editing, setEditing] = useState();
  const [showForm, setShowForm] = useState(false);
  const [showReminders, setShowReminders] = useState(false);
  const [reminderConfirm, setReminderConfirm] = useState(false);
  const [reminderFeedback, setReminderFeedback] = useState(null);
  const [recipientsLoading, setRecipientsLoading] = useState(false);
  const reminderInFlight = useRef(false);
  const [reports, setReports] = useState();
  const [reportPage, setReportPage] = useState(1);
  const [deleting, setDeleting] = useState();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const dialog = useRef(null);
  useEffect(() => {
    let active = true;
    request(`/api/v1/admin/support/contributions?search=${encodeURIComponent(search)}&page=${page}`).then(result => active && setData(result)).catch(reason => active && setError(reason.message));
    return () => { active = false; };
  }, [search, page, refresh]);
  useEffect(() => {
    let active = true;
    request(`/api/v1/admin/support/donation-reports?page=${reportPage}`).then(result => active && setReports(result)).catch(reason => active && setError(reason.message));
    return () => { active = false; };
  }, [reportPage, refresh]);
  useEffect(() => {
    if (!showForm && !showReminders) return;
    let active = true;
    if (showReminders) setRecipientsLoading(true);
    const timer = setTimeout(() => request("/api/v1/admin/support/overview?search=" + encodeURIComponent(userSearch)).then(result => { if (active) setUsers(result.items); }).catch(reason => {
      if (!active) return;
      if (showReminders) setReminderFeedback({ error: true, text: reason.status === 401 || reason.status === 403 ? "Your admin session has expired. Please sign in again." : "Unable to load recipients. Please try searching again." });
      else setError(reason.message);
    }).finally(() => { if (active) setRecipientsLoading(false); }), 250);
    return () => { active = false; clearTimeout(timer); };
  }, [userSearch, showForm, showReminders]);
  useEffect(() => { if (deleting) dialog.current?.showModal(); }, [deleting]);
  const start = (item, user) => {
    setShowReminders(false); setReminderConfirm(false);
    setEditing(item); setSelected(user || item?.user); setUserSearch(""); setError(""); setNotice("");
    setForm(item ? { amount: item.amount, currency: item.currency, payment_date: new Intl.DateTimeFormat("en-CA", { timeZone: "Asia/Singapore", year: "numeric", month: "2-digit", day: "2-digit" }).format(new Date(item.payment_date)), payment_method: item.payment_method, status: item.status, reference: item.payment_reference || "", admin_note: item.admin_note || "" } : emptyForm());
    setShowForm(true);
  };
  const remind = async event => {
    event.preventDefault();
    if (reminderInFlight.current) return;
    if (!selected?.user_id || !reminderConfirm) {
      setReminderFeedback({ error: true, text: "Choose a recipient and confirm the voluntary email reminder first." });
      return;
    }
    reminderInFlight.current = true;
    setBusy(true);
    setReminderFeedback({ error: false, text: "Queuing reminder…" });
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 20000);
    try {
      const result = await request("/api/v1/admin/support/users/" + selected.user_id + "/donation-reminder", "POST", undefined, { signal: controller.signal });
      setReminderFeedback({ error: false, text: result.delivery_status === "SENT" ? "Donation reminder delivery is confirmed." : ["PENDING", "QUEUED"].includes(result.delivery_status) ? "Donation reminder queued for email delivery." : "Reminder saved, but email delivery needs attention. Review its delivery status in the private inbox." });
      setReminderConfirm(false);
    } catch (reason) {
      const safe = reason.status >= 400 && reason.status < 500 && reason.safeDetail && !/traceback|stack trace|sqlalchemy|\bat \w+\s*\(/i.test(reason.safeDetail) ? reason.safeDetail.slice(0, 700) : null;
      const text = reason.status === 401 || reason.status === 403 ? "Your admin session has expired. Please sign in again."
        : reason.status === 429 ? safe || "Too many reminder attempts. Please try again later."
        : reason.status === 404 ? "This user account is inactive or no longer available."
        : reason.status === 409 ? safe || "This user does not have a verified email address."
        : safe || "Unable to queue the donation reminder. Delivery status is uncertain; check the private inbox before trying again.";
      setReminderFeedback({ error: true, text });
    } finally {
      clearTimeout(timeout);
      reminderInFlight.current = false;
      setBusy(false);
    }
  };
  const save = async event => {
    event.preventDefault();
    if (!selected) { setError("Select a registered user before saving."); return; }
    setBusy(true); setError("");
    try {
      const body = { ...form, payment_date: `${form.payment_date}T00:00:00+08:00`, ...(editing ? { user_id: selected.user_id } : {}) };
      await request(editing ? `/api/v1/admin/support/contributions/${editing.reference}` : `/api/v1/admin/support/users/${selected.user_id}/contributions`, editing ? "PATCH" : "POST", body);
      setShowForm(false); setRefresh(value => value + 1); setNotice(editing ? "Donation updated." : "Donation recorded.");
    } catch (reason) { setError(reason.message); } finally { setBusy(false); }
  };
  const remove = async () => {
    setBusy(true); setError("");
    try { await request(`/api/v1/admin/support/contributions/${deleting.reference}`, "DELETE"); dialog.current.close(); setDeleting(undefined); setRefresh(value => value + 1); setPage(1); setNotice("Donation deleted."); }
    catch (reason) { setError(reason.message); } finally { setBusy(false); }
  };
  const field = (key, label, options = {}) => <label>{label}<input {...options} value={form[key]} onChange={event => setForm({ ...form, [key]: event.target.value })} /></label>;
  return <main className="donation-admin"><Seo title="Donations management" noindex /><h1>Donations</h1><Nav />
    {error && <p role="alert" className="user-auth-error">{error}</p>}{notice && <p role="status">{notice}</p>}
    {data && <><dl className="support-facts"><div><dt>Total donations</dt><dd><Totals totals={data.totals} /></dd></div><div><dt>Total donors</dt><dd>{data.donors}</dd></div><div><dt>Transactions</dt><dd>{data.transactions}</dd></div></dl><p>Confirmed totals by currency. Donors count distinct registered accounts with confirmed donations.</p><button onClick={() => start()}>+ Add Donation</button></>}
    {showForm && <section className="support-card"><h2>{editing ? "Edit donation" : "Add donation"}</h2><form className="donation-form" onSubmit={save}><fieldset disabled={busy}><legend>Registered user</legend><label>Search user by email or display name<input type="search" maxLength="200" value={userSearch} onChange={event => setUserSearch(event.target.value)} /></label>{selected && <p>Selected: <strong>{selected.display_name || "Registered user"}</strong> · {selected.email}</p>}<ul className="donation-user-results">{users.map(user => <li key={user.user_id}><button type="button" className="secondary" aria-pressed={selected?.user_id === user.user_id} onClick={() => setSelected(user)}>{user.display_name || "Registered user"}<small>{user.email}</small></button></li>)}</ul>{!users.length && <p>No matching users.</p>}</fieldset><fieldset disabled={busy}><legend>Donation details</legend><div className="donation-form-grid">
      {field("amount", "Amount", { type: "number", min: "0.01", max: "9999999999.99", step: "0.01", required: true })}
      <label>Currency<select value={form.currency} onChange={event => setForm({ ...form, currency: event.target.value })}>{currencies.map(currency => <option key={currency}>{currency}</option>)}</select></label>
      {field("payment_date", "Donation date", { type: "date", required: true })}{field("payment_method", "Payment method", { required: true, maxLength: 80 })}
      <label>Status<select value={form.status} onChange={event => setForm({ ...form, status: event.target.value })}>{["CONFIRMED", "PENDING", "FAILED", "REFUNDED", "CANCELLED"].map(value => <option key={value}>{value}</option>)}</select></label>
      {field("reference", "Payment reference (optional)", { maxLength: 200 })}
      <label className="donation-wide">Private admin note (optional)<textarea maxLength="4000" value={form.admin_note} onChange={event => setForm({ ...form, admin_note: event.target.value })} /></label>
    </div></fieldset><div className="donation-actions"><button disabled={busy} type="submit">{busy ? "Saving…" : "Save Donation"}</button><button disabled={busy} type="button" className="secondary" onClick={() => setShowForm(false)}>Cancel</button></div></form></section>}
    {data && <section className="support-card" aria-labelledby="donation-reminders-title"><h2 id="donation-reminders-title">Donation reminders</h2><p>Email one registered user a voluntary reminder. Reminders never change donation records and are limited to one per user every 7 days.</p>
      {!showReminders ? <button type="button" className="secondary" onClick={() => { setShowForm(false); setShowReminders(true); setSelected(undefined); setUserSearch(""); setUsers([]); setReminderConfirm(false); setReminderFeedback({ error: false, text: "Choose a recipient, then confirm before sending a voluntary reminder." }); }}>Remind donation</button> :
      <form className="donation-form" onSubmit={remind}><fieldset disabled={busy}><legend>Choose a recipient</legend>{recipientsLoading && <p role="status">Loading recipients…</p>}{!recipientsLoading && !users.length && <p>No matching users. Search by email or display name.</p>}<label>Search reminder recipient<input type="search" maxLength="200" value={userSearch} onChange={event => { setUserSearch(event.target.value); setSelected(undefined); setReminderConfirm(false); setReminderFeedback(null); }} /></label><ul className="donation-user-results">{users.map(user => <li key={user.user_id}><button type="button" className="secondary" aria-pressed={selected?.user_id === user.user_id} onClick={() => { setSelected(user); setReminderConfirm(false); setReminderFeedback({ error: false, text: "Confirm the checkbox below to enable Send reminder." }); }}>{user.display_name || "Registered user"}<small>{user.email}</small></button></li>)}</ul>
      {selected && <><p>Recipient: <strong>{selected.display_name || "Registered user"}</strong> · {selected.email}</p><label className="donation-reminder-confirm"><input type="checkbox" checked={reminderConfirm} onChange={event => setReminderConfirm(event.target.checked)} />Send this user a voluntary donation reminder by email.</label></>}</fieldset><div className="donation-actions"><button type="submit" disabled={busy || !selected || !reminderConfirm}>{busy ? "Queuing…" : "Send reminder"}</button><button type="button" className="secondary" disabled={busy} onClick={() => { setShowReminders(false); setReminderFeedback(null); }}>Cancel</button></div></form>}
      {reminderFeedback && <p role={reminderFeedback.error ? "alert" : "status"} className={reminderFeedback.error ? "user-auth-error" : undefined} aria-atomic="true">{reminderFeedback.text}</p>}
    </section>}
    {data && reports && <section className="support-card"><h2>Reported donations</h2><p>Reports are unverified and do not count toward donation totals. Check the payment before recording a donation.</p><ul className="donation-reports">{reports.items.map(report => <li key={report.request_id}><strong>{report.user?.display_name || "Registered user"}</strong><p>{report.user?.email}</p><p>{report.note}</p><small>{report.status}{report.has_screenshot ? " · Screenshot attached" : " · No screenshot"}</small><div className="donation-actions"><Link className="button-link" to={`/admin/contact-requests/${report.request_id}`}>Review report</Link>{report.user && report.status !== "RESOLVED" && <button type="button" className="secondary" onClick={() => start(undefined, report.user)}>Add donation for this user</button>}</div></li>)}</ul>{!reports.items.length && <p>No donation reports yet.</p>}<Pagination data={reports} page={reportPage} onChange={setReportPage} /></section>}
    <label className="donation-search">Search donations<input type="search" maxLength="200" value={search} onChange={event => { setSearch(event.target.value); setPage(1); }} placeholder="User, method or reference" /></label>
    {data && <><div className="donation-table-scroll" tabIndex="0" role="region" aria-label="Donation transactions"><table><thead><tr><th>User</th><th>Amount</th><th>Date</th><th>Method</th><th>Reference</th><th>Status</th><th>Actions</th></tr></thead><tbody>{data.items.map(item => <tr key={item.reference}><td data-label="User">{item.user.display_name || "Registered user"}<small>{item.user.email}</small></td><td data-label="Amount">{donationMoney(item.amount, item.currency)}</td><td data-label="Date">{when(item.payment_date)}</td><td data-label="Method">{item.payment_method}</td><td data-label="Reference">{item.payment_reference || "—"}</td><td data-label="Status">{item.status}</td><td data-label="Actions"><div className="donation-actions"><button className="secondary" onClick={() => start(item)}>Edit</button><button className="secondary" onClick={() => setDeleting(item)}>Delete</button></div></td></tr>)}</tbody></table></div>{!data.items.length && <p>No donations found.</p>}<Pagination data={data} page={page} onChange={setPage} /></>}
    <dialog ref={dialog} className="donation-dialog" aria-labelledby="delete-donation-title" onCancel={event => { if (busy) event.preventDefault(); else setDeleting(undefined); }} onClose={() => setDeleting(undefined)}><h2 id="delete-donation-title">Delete donation?</h2>{deleting && <><p>{deleting.user.display_name || "Registered user"}<br />{deleting.user.email}</p><p>{donationMoney(deleting.amount, deleting.currency)} · {when(deleting.payment_date)}</p></>}<p>This cannot be undone.</p>{error && <p role="alert">{error}</p>}<div className="donation-actions"><button autoFocus disabled={busy} className="secondary" onClick={() => dialog.current.close()}>Cancel</button><button disabled={busy} onClick={remove}>{busy ? "Deleting…" : "Delete"}</button></div></dialog>
  </main>;
}
