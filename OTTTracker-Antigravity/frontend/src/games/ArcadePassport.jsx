import React from "react";
import { Link } from "react-router-dom";
import { GAME_BY_KEY } from "./catalogue";
import { useArcadeProfile } from "./progress";

export default function ArcadePassport({ compact = false }) {
  const { profile, summary, theme } = useArcadeProfile();
  const last = profile.recent[0];
  return (
    <section
      className={"arcade-passport" + (compact ? " passport-compact" : "")}
      aria-label="Arcade passport"
    >
      <div className="passport-emblem" aria-hidden="true">
        <svg viewBox="0 0 48 48">
          <path d="m24 3 17 9v21l-17 12-17-12V12Z" />
          <path d="m24 12 4 8 9 1-6 6 2 9-9-5-9 5 2-9-6-6 9-1Z" />
        </svg>
        <span>{summary.level}</span>
      </div>
      <div>
        <p className="game-kicker">YOUR ARCADE PASSPORT</p>
        <h2>
          {summary.medals >= 18
            ? "Arcade virtuoso"
            : summary.medals >= 6
              ? "Rising challenger"
              : "Every great run starts here."}
        </h2>
        <p>
          {summary.medals} medals · {summary.played} games explored · Level{" "}
          {summary.level}
        </p>
        <progress
          value={summary.xp % 300}
          max="300"
          aria-label="Passport level progress"
        />
        <small>
          {summary.next} XP to next level. Medals and first-time plays earn XP.
        </small>
      </div>
      {!compact && (
        <div className="passport-settings">
          <label htmlFor="arcade-theme">Cabinet lighting</label>
          <select
            id="arcade-theme"
            value={profile.theme}
            onChange={(e) => theme(e.target.value)}
          >
            <option value="original">Original</option>
            <option value="glacier" disabled={summary.medals < 3}>
              Glacier · 3 medals
            </option>
            <option value="sunset" disabled={summary.medals < 9}>
              Sunset · 9 medals
            </option>
          </select>
          {last && (
            <Link to={"/games/" + last.key}>
              Play {GAME_BY_KEY[last.key].title} again →
            </Link>
          )}
        </div>
      )}
      <small className="passport-local">
        Saved in this browser only. Not linked to your account or online
        ranking.
      </small>
    </section>
  );
}
