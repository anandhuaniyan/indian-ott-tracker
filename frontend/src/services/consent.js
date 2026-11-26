// Share validation between the preference UI and optional script loaders.
export function readConsent() {
  try {
    const value = JSON.parse(localStorage.getItem("ott-consent") || "null");
    return value && !Array.isArray(value) && value.necessary === true &&
      typeof value.analytics === "boolean" && typeof value.advertising === "boolean"
      // Advertising is unavailable in this candidate, including old grants.
      ? { ...value, advertising: false } : null;
  } catch { return null; }
}
