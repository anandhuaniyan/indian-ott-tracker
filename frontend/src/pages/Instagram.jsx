import React, { useEffect, useState } from "react";
import { Link, Navigate, useLocation } from "react-router-dom";
import { API } from "../services/api";
import { Nav } from "./Admin";
export const errors = {
 state_validation: "Authorization expired or your admin session changed. Start again.",
 access_denied: "Authorization was cancelled.",
 token_exchange: "Meta could not complete authorization. Start again.",
 token_expired: "The Meta token is invalid or expired. Reconnect your account.",
 insufficient_permissions: "Required account permissions were not granted.",
 account_not_found: "No linked Instagram account was found. Check the configured Facebook Page.",
 account_mismatch: "The verified account does not match the configured account.",
 ambiguous_accounts: "Configure the intended Facebook Page before connecting.",
 capability_check: "Account access or publishing permission checks could not complete.",
 db_storage: "The connection could not be saved. Please retry.",
 configuration: "The Instagram account configuration needs review.",
};
export default function Instagram() {
 const query = new URLSearchParams(useLocation().search);
 const [status, setStatus] = useState(null), [unauthorized, setUnauthorized] = useState(false);
 const [error, setError] = useState(""), [busy, setBusy] = useState(false);
 useEffect(() => {
  let active = true;
  fetch(`${API}/api/v1/instagram/auth/status`, {credentials:"include"}).then(async response => {
   if ([401,403].includes(response.status)) { if(active) setUnauthorized(true); return; }
   if (!response.ok) throw new Error();
   const data = await response.json(); if(active) setStatus(data);
  }).catch(() => active && setError("Connection status is temporarily unavailable."));
  return () => {active=false;};
 }, []);
 if(unauthorized) return <Navigate to="/admin/login" replace/>;
 async function connect() {
  setBusy(true); setError("");
  try {
   const response = await fetch(`${API}/api/v1/instagram/auth/url`, {credentials:"include"});
   if(!response.ok) throw new Error();
   const data = await response.json(), url = new URL(data.url);
   if(url.protocol !== "https:" || url.hostname !== "www.facebook.com") throw new Error();
   window.location.assign(url.href);
  } catch {setError("Could not start secure authorization. Sign in again or retry shortly."); setBusy(false);}
 }
 const callbackError = query.get("oauth")==="failed" ? ((Object.hasOwn(errors, query.get("stage")) ? errors[query.get("stage")] : null) || "Instagram authorization failed. Please retry.") : "";
 return <main className="admin-page"><Nav/><h1>Instagram connection</h1>
  {(callbackError || error) && <p role="alert">{callbackError || error}</p>}
  {query.get("oauth") === "connected" && status?.connected && <p role="status">Instagram authorization completed.</p>}
  <p role="status">{status ? (status.connected ? "Account connected" : "Account not connected") : "Checking connection…"}</p>
  {status?.connected && <p>Token expires: {new Date(status.expires_at).toLocaleString()}</p>}
  <p>Connection checks do not guarantee that a future post can be published. No posts are published from this page.</p>
  <button type="button" disabled={busy || !status} onClick={connect}>{busy ? "Opening Meta…" : "Connect Instagram"}</button>
  <p><Link to="/admin">Back to dashboard</Link></p>
 </main>;
}
