import React, { useCallback, useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { gameApi } from "./gameApi";
import Seo from "../components/Seo";
import ArcadePassport from "./ArcadePassport";
import { recordRun, utcDay, useArcadeProfile } from "./progress";
import "./games.css";
import "./mobile-games.css";
import "./control-layout.css";

export function Leaderboard({ leaders, error }) {
  return (
    <aside className="game-leaderboard" aria-label="Top 5 leaderboard">
      <p className="game-kicker">THE HIGH SCORES</p>
      <h2>Top 5 players</h2>
      {error ? (
        <p role="status">Leaderboard unavailable. Your game still works.</p>
      ) : leaders.length ? (
        <ol>
          {leaders.map((e) => (
            <li key={e.rank + "-" + e.player}>
              <span className="leader-rank">
                {String(e.rank).padStart(2, "0")}
              </span>
              <span>{e.player}</span>
              <strong>{e.score.toLocaleString()}</strong>
            </li>
          ))}
        </ol>
      ) : (
        <p className="game-empty">No scores yet. Be the first!</p>
      )}
      <p className="game-board-note">
        One personal best per player.
        <br />A separate leaderboard for every game.
      </p>
    </aside>
  );
}

export function useGameRun(gameKey) {
  const [score, setScore] = useState(0),
    [best, setBest] = useState(0),
    [leaders, setLeaders] = useState([]),
    [result, setResult] = useState(null),
    [boardError, setBoardError] = useState(false);
  const generation = useRef(0),
    boardRevision = useRef(0),
    alive = useRef(false),
    session = useRef(null),
    finished = useRef(false);
  useEffect(() => {
    alive.current = true;
    let active = true;
    const revision = boardRevision.current;
    ++generation.current;
    setScore(0);
    setResult(null);
    setBest(0);
    setLeaders([]);
    setBoardError(false);
    gameApi
      .leaderboard(gameKey)
      .then((d) => {
        if (active && revision === boardRevision.current) {
          setLeaders(d.leaders);
          setBoardError(false);
        }
      })
      .catch(() => {
        if (active && revision === boardRevision.current) setBoardError(true);
      });
    gameApi
      .personalBest(gameKey)
      .then((d) => {
        if (active) setBest((previous) => Math.max(previous, d.personal_best));
      })
      .catch(() => {});
    return () => {
      active = false;
      alive.current = false;
      generation.current++;
    };
  }, [gameKey]);
  const localRun = useRef(false);
  const runInfo = useRef(null);
  const begin = useCallback(
    ({
      localOnly = false,
      variant = localOnly ? "remix" : "classic",
      day = utcDay(),
    } = {}) => {
      const id = ++generation.current;
      runInfo.current = {
        id: `${Date.now()}-${id}-${Math.random().toString(36).slice(2)}`,
        variant,
        day,
      };
      localRun.current = localOnly;
      finished.current = false;
      setScore(0);
      setResult(null);
      // Capture the promise: finishing waits for this exact run's token.
      session.current = localOnly
        ? null
        : gameApi
            .session(gameKey)
            .then((data) => ({ data, id }))
            .catch((error) => ({ error, id }));
    },
    [gameKey],
  );
  const finish = useCallback(
    async (value, stats = {}) => {
      if (finished.current) return;
      finished.current = true;
      const id = generation.current,
        clean = Math.max(0, Math.floor(value));
      setScore(clean);
      const localProgress = runInfo.current
        ? recordRun(gameKey, {
            ...runInfo.current,
            score: clean,
            medals: stats.medals || 0,
            seconds: stats.seconds || 0,
          })
        : null;
      if (localRun.current) {
        setResult({
          local: true,
          variant: runInfo.current?.variant,
          progressSaved: localProgress?.saved,
        });
        return;
      }
      setResult({ saving: true });
      const pending = await session.current;
      if (!alive.current || id !== generation.current) return;
      if (pending?.error) {
        setResult({ error: pending.error.message });
        return;
      }
      if (!pending?.data?.can_submit) {
        setResult({ anonymous: true });
        return;
      }
      try {
        const d = await gameApi.submit(
          gameKey,
          pending.data.session_token,
          clean,
        );
        if (alive.current && id === generation.current) {
          boardRevision.current++;
          setResult(d);
          setBest(d.personal_best);
          setLeaders(d.leaders || []);
          setBoardError(false);
        }
      } catch (error) {
        if (alive.current && id === generation.current)
          setResult({ error: error.message });
      }
    },
    [gameKey],
  );
  return { score, setScore, best, leaders, result, begin, finish, boardError };
}
export function GameLayout({ game, run, children, focusView = false }) {
  const { profile } = useArcadeProfile();
  return (
    <main
      className={"game-page" + (focusView ? " game-focus" : "")}
      data-cabinet={profile.theme}
      style={{ "--game-accent": game.color }}
    >
      <Seo title={game.title + " · Games"} description={game.instructions} />
      <Link className="game-back" to="/games">
        ← All games
      </Link>
      <header className="game-heading">
        <div>
          <p className="game-kicker">{game.category} / OTTTRACKER ARCADE</p>
          <h1>{game.title}</h1>
          <p>{game.tagline}</p>
        </div>
        <div className="game-scoreboard">
          <span>
            THIS RUN<strong>{run.score.toLocaleString()}</strong>
          </span>
          <span>
            PERSONAL BEST<strong>{run.best.toLocaleString()}</strong>
          </span>
        </div>
      </header>
      <div className="game-layout">
        <section className="game-stage-card">{children}</section>
        <div>
          <ArcadePassport compact />
          <Leaderboard leaders={run.leaders} error={run.boardError} />
          <section className="game-guide">
            <h2>How to play</h2>
            <p>{game.instructions}</p>
            <p>
              Play freely. <Link to="/login">Sign in</Link> before starting to
              save your best. Leaving the tab pauses play.
            </p>
          </section>
        </div>
      </div>
    </main>
  );
}
export function Result({ result }) {
  if (!result) return null;
  return (
    <div className="game-save-status" role="status">
      {result.local ? (
        <>
          {result.variant === "remix"
            ? "Remix complete."
            : "Local challenge complete."}{" "}
          Local run only — Classic leaderboard unchanged.
          {result.progressSaved === false && (
            <p>
              Browser storage is unavailable; this run’s passport progress could
              not be saved.
            </p>
          )}
        </>
      ) : result.saving ? (
        "Saving score…"
      ) : result.error ? (
        "Score not saved: " + result.error
      ) : result.anonymous ? (
        <>
          <Link to="/login">Sign in</Link> before your next run to save scores.
        </>
      ) : (
        <>
          {result.new_high_score
            ? "New high score! "
            : result.top_five
              ? "You made the Top 5! "
              : ""}
          {result.new_personal_best ? "New personal best. " : ""}Score saved.
        </>
      )}
    </div>
  );
}

// Room-based games do not use the solo arcade score/session contract.
export default function MultiplayerLayout({ title, instructions, children }) {
  return (
    <main className="game-page">
      <Seo title={title + " · Games"} description={instructions} />
      <Link className="game-back" to="/games">
        ← All games
      </Link>
      <header className="game-heading">
        <div>
          <p className="game-kicker">MULTIPLAYER / OTTTRACKER ARCADE</p>
          <h1>{title}</h1>
          <p>{instructions}</p>
        </div>
      </header>
      {children}
    </main>
  );
}
