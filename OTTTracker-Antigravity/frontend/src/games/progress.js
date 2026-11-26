import { useEffect, useState } from "react";
import { GAMES, GAME_BY_KEY } from "./catalogue";

const STORAGE_KEY = "otttracker.arcade.progress.v1";
const EVENT = "otttracker:arcade-progress";
const integer = (value, max = 10000000) =>
  Number.isFinite(value) ? Math.max(0, Math.min(max, Math.floor(value))) : 0;
export const utcDay = (date = new Date()) => date.toISOString().slice(0, 10);
export function dailySeed(gameKey, day = utcDay()) {
  let hash = 2166136261;
  for (const char of `${gameKey}:${day}:arcade-v2`)
    hash = Math.imul(hash ^ char.charCodeAt(0), 16777619);
  return hash >>> 0;
}
export function cleanProfile(raw) {
  const profile = {
    version: 1,
    games: {},
    recent: [],
    favorites: [],
    theme: "original",
  };
  if (!raw || raw.version !== 1) return profile;
  for (const game of GAMES) {
    const old = raw.games?.[game.key];
    if (!old || typeof old !== "object") continue;
    profile.games[game.key] = {
      runs: integer(old.runs, 100000),
      best: integer(old.best),
      medals: integer(old.medals, 3),
      seconds: integer(old.seconds),
      daily: {},
    };
    for (const day of Object.keys(old.daily || {})
      .filter((d) => /^\d{4}-\d{2}-\d{2}$/.test(d))
      .sort()
      .slice(-14))
      profile.games[game.key].daily[day] = integer(old.daily[day]);
  }
  profile.recent = (Array.isArray(raw.recent) ? raw.recent : [])
    .filter((r) => r && GAME_BY_KEY[r.key] && typeof r.id === "string")
    .slice(0, 20)
    .map((r) => ({
      id: r.id.slice(0, 80),
      key: r.key,
      score: integer(r.score),
      medals: integer(r.medals, 3),
      variant: ["classic", "remix", "daily"].includes(r.variant)
        ? r.variant
        : "classic",
      day: typeof r.day === "string" ? r.day.slice(0, 10) : "",
    }));
  profile.favorites = [
    ...new Set(Array.isArray(raw.favorites) ? raw.favorites : []),
  ].filter((k) => GAME_BY_KEY[k]);
  profile.theme = ["original", "glacier", "sunset"].includes(raw.theme)
    ? raw.theme
    : "original";
  return profile;
}
export function readProfile() {
  try {
    return cleanProfile(JSON.parse(localStorage.getItem(STORAGE_KEY)));
  } catch {
    return cleanProfile(null);
  }
}
export function profileSummary(profile) {
  const records = Object.values(profile.games),
    medals = records.reduce((n, g) => n + g.medals, 0),
    played = records.filter((g) => g.runs > 0).length;
  const xp = medals * 100 + played * 25;
  return {
    medals,
    played,
    xp,
    level: 1 + Math.floor(xp / 300),
    next: 300 - (xp % 300),
  };
}
export function mergeRun(profile, key, run) {
  const next = cleanProfile(profile);
  if (!GAME_BY_KEY[key] || !run.id || next.recent.some((r) => r.id === run.id))
    return next;
  const old = next.games[key] || {
    runs: 0,
    best: 0,
    medals: 0,
    seconds: 0,
    daily: {},
  };
  const medals = run.variant === "classic" ? 0 : integer(run.medals, 3),
    score = integer(run.score);
  next.games[key] = {
    ...old,
    runs: Math.min(100000, old.runs + 1),
    best: Math.max(old.best, score),
    medals: Math.max(old.medals, medals),
    seconds: integer(old.seconds + integer(run.seconds)),
  };
  if (run.variant === "daily" && /^\d{4}-\d{2}-\d{2}$/.test(run.day))
    next.games[key].daily[run.day] = Math.max(old.daily[run.day] || 0, score);
  next.recent.unshift({
    id: String(run.id).slice(0, 80),
    key,
    score,
    medals,
    variant: run.variant,
    day: run.day || utcDay(),
  });
  return cleanProfile(next);
}
export function saveProfile(profile) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(cleanProfile(profile)));
    window.dispatchEvent(new Event(EVENT));
    return true;
  } catch {
    return false;
  }
}
export function recordRun(key, run) {
  const profile = mergeRun(readProfile(), key, run);
  return { profile, saved: saveProfile(profile) };
}
export function useArcadeProfile() {
  const [profile, setProfile] = useState(readProfile);
  useEffect(() => {
    const update = () => setProfile(readProfile());
    window.addEventListener(EVENT, update);
    window.addEventListener("storage", update);
    return () => {
      window.removeEventListener(EVENT, update);
      window.removeEventListener("storage", update);
    };
  }, []);
  const favorite = (key) => {
    const next = readProfile();
    next.favorites = next.favorites.includes(key)
      ? next.favorites.filter((k) => k !== key)
      : [...next.favorites, key];
    saveProfile(next);
  };
  const theme = (value) => {
    const next = readProfile();
    const medals = profileSummary(next).medals;
    if (
      value === "original" ||
      (value === "glacier" && medals >= 3) ||
      (value === "sunset" && medals >= 9)
    ) {
      next.theme = value;
      saveProfile(next);
    }
  };
  return { profile, summary: profileSummary(profile), favorite, theme };
}
