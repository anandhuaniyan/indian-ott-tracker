import React, { useEffect, useRef, useState } from "react";
import { readConsent as read } from "../services/consent";


export default function Consent() {
  const [open, setOpen] = useState(!read());
  const [analytics, setAnalytics] = useState(Boolean(read()?.analytics));
  const [error, setError] = useState("");
  const banner = useRef(null);
  const previousFocus = useRef(null);
  useEffect(() => {
    if (!open) return;
    previousFocus.current = document.activeElement;
    banner.current?.focus();
  }, [open]);
  useEffect(() => {
    const show = () => { const value = read(); setAnalytics(Boolean(value?.analytics)); setOpen(true); };
    window.addEventListener("open-cookie-preferences", show);
    return () => window.removeEventListener("open-cookie-preferences", show);
  }, []);
  if (!open) return null;
  const save = (choices = { analytics }) => {
    const wasAnalytics = read()?.analytics;
    choices = { analytics: choices.analytics === true, advertising: false };
    try {
      localStorage.setItem("ott-consent", JSON.stringify({ necessary: true, ...choices, updatedAt: new Date().toISOString() }));
    } catch {
      setError("Your browser could not save preferences. Allow site storage and try again. Optional cookies remain unchanged.");
      return;
    }
    setAnalytics(choices.analytics);
    setError("");
    setOpen(false);
    previousFocus.current?.focus();
    window.dispatchEvent(new Event("consent-updated"));
    // On withdrawal start a fresh document without optional GA. Granting does
    // not reload and therefore cannot duplicate the initial consented view.
    if (wasAnalytics && !choices.analytics && import.meta.env.MODE !== "test") location.reload();
  };
  return <aside ref={banner} tabIndex={-1} className="consent" role="dialog" aria-label="Cookie preferences" aria-describedby="consent-description" onKeyDown={event => { if (event.key === 'Escape') { event.preventDefault(); save({ analytics: false }); } }}>
    <strong>Your privacy choices</strong>
    <p id="consent-description">Necessary storage keeps this site working. If configured, Google Analytics loads only after you allow analytics and measures page and feature usage. Advertising is disabled. You can change or revoke your choices at any time using Cookie preferences in the footer.</p>
    <label><input type="checkbox" checked disabled/> Necessary</label>
    <label><input type="checkbox" checked={analytics} onChange={event => setAnalytics(event.target.checked)}/> Analytics</label>
    <label><input type="checkbox" checked={false} disabled/> Advertising</label>
    <p><a href="/privacy">Privacy policy</a> · <a href="/cookies">Cookie policy</a></p>
    {error && <p role="alert">{error}</p>}
    <div><button onClick={() => save({ analytics: true })}>Allow All</button><button onClick={() => save({ analytics: false })}>Reject optional</button><button onClick={() => save()}>Save choices</button></div>
  </aside>;
}
