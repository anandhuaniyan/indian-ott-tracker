import React, { useRef, useState } from "react";
import { API } from "../services/api";

export default function DonationReport() {
  const [open, setOpen] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const submissionId = useRef();
  const submit = async event => {
    event.preventDefault();
    const form = event.currentTarget;
    const body = new FormData(form);
    const file = body.get("screenshot");
    if (file?.size && (!['image/png', 'image/jpeg', 'image/webp'].includes(file.type) || file.size > 5 * 1024 * 1024)) {
      setError("Choose a PNG, JPG or WEBP screenshot up to 5 MB."); return;
    }
    if (!file?.size) body.delete("screenshot");
    submissionId.current ||= crypto.randomUUID();
    body.set("submission_id", submissionId.current);
    setBusy(true); setError(""); setNotice("");
    try {
      const response = await fetch(`${API}/api/v1/support/donations/reports`, { method: "POST", credentials: "include", body });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(typeof data.detail === "string" ? data.detail : "Unable to submit your donation report. Please try again.");
      setNotice("Your donation report is saved for administrator review. Your donation history will update after the administrator verifies and records it.");
      setOpen(false); submissionId.current = undefined;
    } catch (reason) { setError(reason.message); } finally { setBusy(false); }
  };
  return <section className="support-card donation-report"><h2>Already donated?</h2>
    <p>Let the administrator know so your payment can be checked and recorded under your account.</p>
    {notice && <p role="status">{notice}</p>}
    {!open ? <button type="button" onClick={() => { setOpen(true); setNotice(""); }}>I have donated</button> :
      <form className="donation-form" onSubmit={submit}><fieldset disabled={busy}>
        <legend>Notify the administrator</legend>
        <label>Note (optional)<textarea name="note" maxLength="1000" placeholder="Amount, payment date or anything that helps identify your payment" /></label>
        <label>Payment screenshot (optional)<input name="screenshot" type="file" accept="image/png,image/jpeg,image/webp" /></label>
        <small>PNG, JPG or WEBP, up to 5 MB.</small>
        <p>Your account name, email and note will be included in the private administrator email and Discord notification. An attached screenshot is included in the email and available in the private admin inbox. Hide unrelated balances and transactions before attaching it.</p>
      </fieldset>{error && <p role="alert">{error}</p>}
      <div className="donation-actions"><button disabled={busy} type="submit">{busy ? "Submitting…" : "I have donated"}</button><button disabled={busy} type="button" className="secondary" onClick={() => setOpen(false)}>Cancel</button></div>
    </form>}
  </section>;
}
