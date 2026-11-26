import { get } from "./api";

export const PUBLIC_LANGUAGE_NAMES = {
  ml: "Malayalam", ta: "Tamil", te: "Telugu", hi: "Hindi", kn: "Kannada",
  bn: "Bengali", mr: "Marathi", pa: "Punjabi", gu: "Gujarati", or: "Odia",
  as: "Assamese", en: "English", ko: "Korean", ja: "Japanese", zh: "Chinese",
  es: "Spanish", fr: "French", de: "German", it: "Italian", pt: "Portuguese",
  ru: "Russian", ar: "Arabic", tr: "Turkish", th: "Thai", id: "Indonesian",
};

export function loadLanguageOptions() {
  return get("/api/v1/languages", { maxAge: 60 * 60 * 1000 })
    .then((items) => (Array.isArray(items) ? items : []));
}

export function formatLanguageName(code, storedName) {
  if (storedName) return storedName;
  const normalized = String(code || "").trim().toLowerCase();
  if (!normalized) return "";
  if (PUBLIC_LANGUAGE_NAMES[normalized]) return PUBLIC_LANGUAGE_NAMES[normalized];
  try {
    const intlName = new Intl.DisplayNames(["en"], { type: "language" }).of(normalized);
    if (intlName && intlName.toLowerCase() !== normalized) return intlName;
  } catch {}
  return normalized.toUpperCase();
}

export function languageName(code, storedName) {
  return formatLanguageName(code, storedName);
}
