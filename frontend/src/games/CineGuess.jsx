import React, { useState, useEffect, useRef, useCallback } from "react";
import { Link } from "react-router-dom";
import { GAME_BY_KEY } from "./catalogue";
import { GameLayout, Result, useGameRun } from "./GameLayout";
import {
  CINE_MOVIES,
  OTT_PLATFORMS,
  searchMovieTitles,
  pickGameMovies,
  getDailyChallengeMovie,
} from "./cineGuessData";
import "./cineguess.css";

const TOTAL_ROUNDS = 5;
const CLUE_POINTS = [1000, 750, 500, 250];
const OTT_BONUS_POINTS = 500;

export default function CineGuess() {
  const game = GAME_BY_KEY["cine-guess"] || {
    key: "cine-guess",
    title: "CineGuess OTT",
    category: "Puzzle",
    tagline: "Decode the clues. Find where it streams.",
    instructions:
      "Decipher the emojis, release year, cast, and plot teaser. Guess the Indian blockbuster, then pick the OTT platform for bonus points!",
    color: "#f59e0b",
  };

  const run = useGameRun("cine-guess");

  // Game flow state
  const [gameState, setGameState] = useState("welcome"); // welcome, playing, ott_bonus, round_summary, game_over
  const [mode, setMode] = useState("showdown"); // showdown, daily, endless
  const [playlist, setPlaylist] = useState([]);
  const [roundIdx, setRoundIdx] = useState(0);

  // Current round movie state
  const [currentMovie, setCurrentMovie] = useState(null);
  const [revealedClues, setRevealedClues] = useState(1); // 1..4
  const [guesses, setGuesses] = useState([]); // list of wrong guesses this round
  const [isMovieSolved, setIsMovieSolved] = useState(false);
  const [roundEarnedPoints, setRoundEarnedPoints] = useState(0);

  // OTT stage state
  const [selectedOtt, setSelectedOtt] = useState(null);
  const [isOttCorrect, setIsOttCorrect] = useState(null);
  const [eliminatedOtts, setEliminatedOtts] = useState([]);

  // Stats & Streaks
  const [totalScore, setTotalScore] = useState(0);
  const [streak, setStreak] = useState(0);
  const [maxStreak, setMaxStreak] = useState(0);
  const [roundHistory, setRoundHistory] = useState([]); // { movie, cluesUsed, movieSolved, ottCorrect, points }

  // Lifelines
  const [lifelines, setLifelines] = useState({
    hint: 1,
    fiftyFifty: 1,
    skip: 1,
  });

  // Autocomplete search state
  const [inputVal, setInputVal] = useState("");
  const [suggestions, setSuggestions] = useState([]);
  const [highlightIdx, setHighlightIdx] = useState(-1);
  const [toastMessage, setToastMessage] = useState("");
  const inputRef = useRef(null);
  const toastTimer = useRef(null);
  const solvedClues = useRef(1);
  useEffect(() => () => clearTimeout(toastTimer.current), []);

  // Toast helper
  const showToast = useCallback((msg) => {
    setToastMessage(msg);
    clearTimeout(toastTimer.current);
    toastTimer.current = setTimeout(() => setToastMessage(""), 2200);
  }, []);

  // Start new game run
  const startGame = (chosenMode = "showdown") => {
    setMode(chosenMode);
    run.begin({
      localOnly: chosenMode !== "showdown",
      variant:
        chosenMode === "daily"
          ? "daily"
          : chosenMode === "showdown"
            ? "classic"
            : "remix",
    });

    let movies = [];
    if (chosenMode === "daily") {
      movies = [getDailyChallengeMovie()];
    } else if (chosenMode === "endless") {
      movies = pickGameMovies(20, Date.now());
    } else {
      movies = pickGameMovies(TOTAL_ROUNDS, Date.now());
    }

    setPlaylist(movies);
    setRoundIdx(0);
    setTotalScore(0);
    setStreak(0);
    setMaxStreak(0);
    setRoundHistory([]);
    setLifelines({ hint: 1, fiftyFifty: 1, skip: 1 });

    setupRound(movies[0], 0);
    setGameState("playing");
  };

  // Setup single round
  const setupRound = (movie, idx) => {
    setCurrentMovie(movie);
    setRoundIdx(idx);
    setRevealedClues(1);
    solvedClues.current = 1;
    setGuesses([]);
    setIsMovieSolved(false);
    setRoundEarnedPoints(0);
    setSelectedOtt(null);
    setIsOttCorrect(null);
    setEliminatedOtts([]);
    setInputVal("");
    setSuggestions([]);
    setHighlightIdx(-1);
  };

  // Search input handler
  const handleInputChange = (e) => {
    const val = e.target.value;
    setInputVal(val);
    if (val.trim().length > 0) {
      const results = searchMovieTitles(val, 6);
      setSuggestions(results);
      setHighlightIdx(-1);
    } else {
      setSuggestions([]);
    }
  };

  // Pick suggestion
  const handleSelectSuggestion = (movie) => {
    setInputVal(movie.title);
    setSuggestions([]);
    submitGuess(movie.title);
  };

  // Keyboard navigation for dropdown
  const handleKeyDown = (e) => {
    if (suggestions.length === 0) {
      if (e.key === "Enter" && inputVal.trim()) {
        submitGuess(inputVal.trim());
      }
      return;
    }

    if (e.key === "ArrowDown") {
      e.preventDefault();
      setHighlightIdx((prev) => (prev + 1) % suggestions.length);
    } else if (e.key === "ArrowUp") {
      e.preventDefault();
      setHighlightIdx((prev) =>
        prev <= 0 ? suggestions.length - 1 : prev - 1,
      );
    } else if (e.key === "Enter") {
      e.preventDefault();
      if (highlightIdx >= 0 && highlightIdx < suggestions.length) {
        handleSelectSuggestion(suggestions[highlightIdx]);
      } else {
        submitGuess(inputVal.trim());
      }
    } else if (e.key === "Escape") {
      setSuggestions([]);
    }
  };

  // Check and submit movie guess
  const submitGuess = (guessTitle) => {
    if (!guessTitle || isMovieSolved) return;
    const cleanGuess = guessTitle.trim().toLowerCase();
    const isCorrect =
      cleanGuess === currentMovie.title.toLowerCase() ||
      currentMovie.aliases.some((a) => a.toLowerCase() === cleanGuess);

    if (isCorrect) {
      // Calculate score for movie
      const clueCostIdx = Math.min(revealedClues - 1, CLUE_POINTS.length - 1);
      const basePts = CLUE_POINTS[clueCostIdx];
      const streakMultiplier = 1 + streak * 0.2; // +20% per streak level
      const earned = Math.round(basePts * streakMultiplier);

      const newStreak = streak + 1;
      setStreak(newStreak);
      setMaxStreak((prev) => Math.max(prev, newStreak));
      setRoundEarnedPoints(earned);
      setTotalScore(totalScore + earned);
      run.setScore(totalScore + earned);
      solvedClues.current = revealedClues;
      setIsMovieSolved(true);
      setRevealedClues(4); // Reveal all clues on win!
      showToast("🎉 Correct Film! +" + earned.toLocaleString() + " pts");
      setGameState("ott_bonus");
    } else {
      // Wrong guess
      if (!guesses.includes(guessTitle)) {
        const updatedGuesses = [...guesses, guessTitle];
        setGuesses(updatedGuesses);

        if (revealedClues < 4) {
          setRevealedClues((prev) => prev + 1);
          showToast("❌ Not quite! Clue #" + (revealedClues + 1) + " unlocked");
        } else {
          showToast("❌ Still incorrect! Try another title or reveal");
        }
      }
    }
    setInputVal("");
    setSuggestions([]);
  };

  // Unlock next clue manually
  const unlockNextClue = () => {
    if (revealedClues < 4) {
      setRevealedClues((prev) => prev + 1);
    }
  };

  // Lifeline: Cast Hint
  const useCastHint = () => {
    if (lifelines.hint <= 0 || revealedClues >= 3) return;
    setLifelines((prev) => ({ ...prev, hint: prev.hint - 1 }));
    setRevealedClues(3);
    showToast("💡 Lead Cast revealed!");
  };

  // Lifeline: 50-50 OTT
  const useFiftyFifty = () => {
    if (lifelines.fiftyFifty <= 0 || !currentMovie) return;
    setLifelines((prev) => ({ ...prev, fiftyFifty: prev.fiftyFifty - 1 }));
    const wrongOtts = OTT_PLATFORMS.filter(
      (p) => p.key !== currentMovie.platformKey,
    )
      .slice(0, 4)
      .map((p) => p.key);
    setEliminatedOtts(wrongOtts);
    showToast("⚡ 4 wrong OTT platforms eliminated!");
  };

  // Lifeline: Skip Reel
  const useSkipReel = () => {
    if (lifelines.skip <= 0) return;
    setLifelines((prev) => ({ ...prev, skip: prev.skip - 1 }));
    setStreak(0);
    showToast("⏭️ Film skipped! Moving to next round.");
    finishRound(false, false, 0);
  };

  // OTT Platform Guess Handler
  const handleOttGuess = (platformKey) => {
    if (selectedOtt || eliminatedOtts.includes(platformKey)) return;
    setSelectedOtt(platformKey);
    const correct = platformKey === currentMovie.platformKey;
    setIsOttCorrect(correct);

    let bonus = 0;
    if (correct) {
      bonus = OTT_BONUS_POINTS;
      setRoundEarnedPoints((prev) => prev + bonus);
      setTotalScore(totalScore + bonus);
      run.setScore(totalScore + bonus);
      showToast("🍿 Stream Spotted! +500 Bonus");
    } else {
      showToast("📺 Actually streams on " + currentMovie.platform);
    }
  };

  // Advance to next round or end game
  const finishRound = (
    movieSolved = isMovieSolved,
    ottCorrect = isOttCorrect,
    roundPts = roundEarnedPoints,
  ) => {
    const record = {
      movie: currentMovie,
      cluesUsed: movieSolved ? solvedClues.current : revealedClues,
      movieSolved,
      ottCorrect,
      points: roundPts,
    };
    const nextHistory = [...roundHistory, record];
    setRoundHistory(nextHistory);

    const nextIdx = roundIdx + 1;
    if (nextIdx < playlist.length) {
      setupRound(playlist[nextIdx], nextIdx);
      setGameState("playing");
    } else {
      // Completed game
      setGameState("game_over");
      const solved = nextHistory.filter((r) => r.movieSolved).length;
      run.finish(totalScore, {
        medals:
          mode === "showdown"
            ? 0
            : solved === playlist.length
              ? 3
              : solved >= playlist.length / 2
                ? 2
                : solved > 0
                  ? 1
                  : 0,
      });
    }
  };

  // Share results to clipboard (Wordle style)
  const copyShareResults = () => {
    const totalClues = roundHistory.reduce((acc, r) => acc + r.cluesUsed, 0);
    const lines = [
      `🎬 CineGuess OTT · Score: ${totalScore.toLocaleString()} pts`,
      `🔥 Best Streak: ${maxStreak}x | Rounds: ${roundHistory.length}`,
      "",
    ];

    roundHistory.forEach((r, i) => {
      const clueBox = r.movieSolved
        ? r.cluesUsed === 1
          ? "🟩"
          : r.cluesUsed === 2
            ? "🟨"
            : "🟧"
        : "🟥";
      const ottBox = r.ottCorrect ? "📺" : "⚪";
      lines.push(`R${i + 1}: ${clueBox} ${ottBox} ${r.movie.title}`);
    });

    lines.push("");
    lines.push("Play at: otttracker.in/games/cine-guess");

    const textToCopy = lines.join("\n");
    if (navigator.clipboard) {
      navigator.clipboard
        .writeText(textToCopy)
        .then(() => {
          showToast("📋 Result copied to clipboard!");
        })
        .catch(() =>
          showToast(
            "Clipboard unavailable. Your results are still shown below.",
          ),
        );
    }
  };

  // Get ranking title based on score
  const getRankTitle = (pts) => {
    if (pts >= 6000) return "🏆 Box Office Mogul";
    if (pts >= 4000) return "🌟 National Award Winner";
    if (pts >= 2500) return "🎬 Cinephile Maestro";
    if (pts >= 1200) return "🍿 Blockbuster Buff";
    return "🎟️ Weekend Streamer";
  };

  return (
    <GameLayout game={game} run={run}>
      <div className="cineguess-container">
        {toastMessage && (
          <div className="cg-toast" role="status">
            {toastMessage}
          </div>
        )}

        {/* 1. WELCOME SCREEN */}
        {gameState === "welcome" && (
          <section className="cg-card cg-welcome">
            <span className="cg-badge-pill">🎬 Indian Cinema Detective</span>
            <h2>Guess the Blockbuster & Where to Stream</h2>
            <p className="cg-welcome-desc">
              Decode the emoji cipher, release info, cast, and plot teaser.
              Identify beloved hits across Bollywood, Tollywood, Kollywood,
              Mollywood & Sandalwood, then spot their legal streaming home!
            </p>

            <div className="cg-modes-grid">
              <button
                type="button"
                className={`cg-mode-btn ${mode === "showdown" ? "active" : ""}`}
                onClick={() => setMode("showdown")}
              >
                <span className="cg-mode-icon">🏆</span>
                <span className="cg-mode-title">Blockbuster Showdown</span>
                <span className="cg-mode-sub">
                  5 curated films. Maximize score & streak.
                </span>
              </button>

              <button
                type="button"
                className={`cg-mode-btn ${mode === "daily" ? "active" : ""}`}
                onClick={() => setMode("daily")}
              >
                <span className="cg-mode-icon">📅</span>
                <span className="cg-mode-title">Daily Cine Clue</span>
                <span className="cg-mode-sub">
                  1 daily mystery. Local challenge, unranked.
                </span>
              </button>

              <button
                type="button"
                className={`cg-mode-btn ${mode === "endless" ? "active" : ""}`}
                onClick={() => setMode("endless")}
              >
                <span className="cg-mode-icon">⚡</span>
                <span className="cg-mode-title">Stream Marathon</span>
                <span className="cg-mode-sub">
                  20-film marathon. Local challenge, unranked.
                </span>
              </button>
            </div>

            <button
              type="button"
              className="cg-start-btn"
              onClick={() => startGame(mode)}
            >
              Start Screening 🍿
            </button>
          </section>
        )}

        {/* 2. PLAYING STAGE */}
        {(gameState === "playing" || gameState === "ott_bonus") &&
          currentMovie && (
            <>
              {/* HUD Header */}
              <div className="cg-hud">
                <div className="cg-hud-item">
                  <span className="cg-hud-label">Film Reel</span>
                  <span className="cg-hud-value">
                    {roundIdx + 1} / {playlist.length}
                  </span>
                </div>

                <div className="cg-hud-item">
                  <span className="cg-hud-label">Score</span>
                  <span className="cg-hud-value">
                    {totalScore.toLocaleString()}
                  </span>
                </div>

                {streak > 1 && (
                  <div className="cg-streak-pill">
                    <span>🔥 {streak}x Streak</span>
                  </div>
                )}

                <div className="cg-hud-item">
                  <span className="cg-hud-label">Round Value</span>
                  <span className="cg-hud-value" style={{ color: "#fbbf24" }}>
                    {isMovieSolved
                      ? "+" + roundEarnedPoints.toLocaleString()
                      : CLUE_POINTS[revealedClues - 1] + " pts"}
                  </span>
                </div>
              </div>

              {/* CLUE 1: POSTER + EMOJI CIPHER & TAGLINE */}
              <section className="cg-card cg-emoji-stage">
                {currentMovie.posterPath && (
                  <div className="cg-poster-wrap">
                    <img
                      src={`https://image.tmdb.org/t/p/w500${currentMovie.posterPath}`}
                      alt="Blurred movie poster clue"
                      className={`cg-poster-img blurred-${isMovieSolved ? 0 : Math.max(0, 4 - (revealedClues - 1))}`}
                      loading="lazy"
                    />
                    <div className="cg-poster-overlay">
                      <span className="cg-poster-badge">🎬 Visual Clue</span>
                      {!isMovieSolved && (
                        <span className="cg-poster-blur-label">
                          {revealedClues === 1 ? "Poster heavily blurred — guess from emoji!" :
                           revealedClues === 2 ? "Slightly clearer — use the clues below!" :
                           revealedClues === 3 ? "Almost clear — you should know this!" :
                           "Revealed — last chance!"}
                        </span>
                      )}
                    </div>
                  </div>
                )}
                <div className="cg-emoji-banner" aria-label="Emoji clue">
                  {currentMovie.emojis}
                </div>
                <p className="cg-tagline-quote">"{currentMovie.tagline}"</p>
              </section>

              {/* CLUES LIST ACCORDION */}
              <div className="cg-clues-list">
                {/* Clue 2: Year, Language, Genre */}
                <div
                  className={`cg-clue-row ${revealedClues >= 2 ? "unlocked" : "locked"}`}
                >
                  <div className="cg-clue-header">
                    <span>🎬 Clue 2: Film Specs</span>
                    {revealedClues < 2 && (
                      <button
                        type="button"
                        className="cg-unlock-btn"
                        onClick={unlockNextClue}
                      >
                        Unlock (-250 pts)
                      </button>
                    )}
                  </div>
                  {revealedClues >= 2 ? (
                    <div className="cg-clue-body">
                      <div>
                        <strong>{currentMovie.year}</strong> •{" "}
                        <span style={{ color: "#60a5fa" }}>
                          {currentMovie.language} Cinema
                        </span>
                      </div>
                      <div className="cg-tags-flex">
                        {currentMovie.genres.map((g) => (
                          <span key={g} className="cg-tag-pill">
                            {g}
                          </span>
                        ))}
                      </div>
                    </div>
                  ) : (
                    <div className="cg-clue-body" style={{ color: "#64748b" }}>
                      Release year, language industry & genres hidden.
                    </div>
                  )}
                </div>

                {/* Clue 3: Cast & Director */}
                <div
                  className={`cg-clue-row ${revealedClues >= 3 ? "unlocked" : "locked"}`}
                >
                  <div className="cg-clue-header">
                    <span>🌟 Clue 3: Cast & Direction</span>
                    {revealedClues < 3 && (
                      <button
                        type="button"
                        className="cg-unlock-btn"
                        onClick={unlockNextClue}
                      >
                        Unlock (-250 pts)
                      </button>
                    )}
                  </div>
                  {revealedClues >= 3 ? (
                    <div className="cg-clue-body">
                      <div>
                        <strong>Directed by:</strong> {currentMovie.director}
                      </div>
                      <div>
                        <strong>Starring:</strong>{" "}
                        {currentMovie.cast.join(", ")}
                      </div>
                      <div>
                        <strong>Music Maestro:</strong> {currentMovie.music}
                      </div>
                    </div>
                  ) : (
                    <div className="cg-clue-body" style={{ color: "#64748b" }}>
                      Star cast, director & music composer hidden.
                    </div>
                  )}
                </div>

                {/* Clue 4: Plot Synopsis */}
                <div
                  className={`cg-clue-row ${revealedClues >= 4 ? "unlocked" : "locked"}`}
                >
                  <div className="cg-clue-header">
                    <span>📖 Clue 4: The Synopsis</span>
                    {revealedClues < 4 && (
                      <button
                        type="button"
                        className="cg-unlock-btn"
                        onClick={unlockNextClue}
                      >
                        Unlock (-250 pts)
                      </button>
                    )}
                  </div>
                  {revealedClues >= 4 ? (
                    <div className="cg-clue-body">
                      <p style={{ margin: 0 }}>{currentMovie.synopsis}</p>
                    </div>
                  ) : (
                    <div className="cg-clue-body" style={{ color: "#64748b" }}>
                      Spoiler-free premise teaser hidden.
                    </div>
                  )}
                </div>
              </div>

              {/* GUESS INPUT & AUTOCOMPLETE (Active when movie not yet solved) */}
              {!isMovieSolved && (
                <section className="cg-card cg-input-card">
                  <div className="cg-input-wrapper">
                    <span className="cg-search-icon">🔍</span>
                    <input
                      ref={inputRef}
                      type="text"
                      className="cg-movie-input"
                      placeholder="Type movie name (e.g. Manjummel Boys, RRR, Jawan...)"
                      value={inputVal}
                      onChange={handleInputChange}
                      onKeyDown={handleKeyDown}
                      aria-label="Guess movie title"
                      autoFocus
                    />

                    {suggestions.length > 0 && (
                      <ul className="cg-dropdown" role="listbox">
                        {suggestions.map((m, i) => (
                          <li
                            key={m.id}
                            className={`cg-dropdown-item ${i === highlightIdx ? "focused" : ""}`}
                            onClick={() => handleSelectSuggestion(m)}
                            role="option"
                            aria-selected={i === highlightIdx}
                          >
                            <span className="cg-item-title">{m.title}</span>
                            <span className="cg-item-meta">
                              {m.year} • {m.language}
                            </span>
                          </li>
                        ))}
                      </ul>
                    )}
                  </div>

                  <div className="cg-actions-bar">
                    <button
                      type="button"
                      className="cg-submit-btn"
                      disabled={!inputVal.trim()}
                      onClick={() => submitGuess(inputVal.trim())}
                    >
                      Submit Guess 🍿
                    </button>

                    {lifelines.hint > 0 && revealedClues < 3 && (
                      <button
                        type="button"
                        className="cg-secondary-btn"
                        onClick={useCastHint}
                        title="Reveal cast; movie value becomes 500 points"
                      >
                        💡 Cast Hint ({lifelines.hint})
                      </button>
                    )}

                    {lifelines.skip > 0 && (
                      <button
                        type="button"
                        className="cg-secondary-btn"
                        onClick={useSkipReel}
                      >
                        ⏭️ Skip Reel ({lifelines.skip})
                      </button>
                    )}
                  </div>

                  {/* Wrong Guesses Display */}
                  {guesses.length > 0 && (
                    <div className="cg-guesses-history">
                      {guesses.map((g, i) => (
                        <div key={i} className="cg-guess-pill wrong">
                          <span>❌ {g}</span>
                          <span>Incorrect</span>
                        </div>
                      ))}
                    </div>
                  )}
                </section>
              )}

              {/* 3. OTT BONUS ROUND STAGE (Triggered after movie solved) */}
              {isMovieSolved && (
                <section className="cg-ott-stage">
                  <div>
                    <span className="cg-ott-kicker">STREAM SPOTTER BONUS</span>
                    <h3>Where does {currentMovie.title} stream legally?</h3>
                    <p
                      style={{
                        color: "#94a3b8",
                        fontSize: "0.9rem",
                        margin: "0.25rem 0 0",
                      }}
                    >
                      Pick the correct streaming platform for +500 bonus points!
                    </p>
                  </div>

                  {lifelines.fiftyFifty > 0 && !selectedOtt && (
                    <button
                      type="button"
                      className="cg-secondary-btn"
                      style={{ alignSelf: "flex-start" }}
                      onClick={useFiftyFifty}
                    >
                      ⚡ 50:50 Lifeline ({lifelines.fiftyFifty})
                    </button>
                  )}

                  <div className="cg-ott-grid">
                    {OTT_PLATFORMS.map((platform) => {
                      const isEliminated = eliminatedOtts.includes(
                        platform.key,
                      );
                      const isPicked = selectedOtt === platform.key;
                      const isActual =
                        selectedOtt &&
                        platform.key === currentMovie.platformKey;

                      return (
                        <button
                          key={platform.key}
                          type="button"
                          disabled={Boolean(selectedOtt) || isEliminated}
                          className={`cg-ott-btn ${isActual ? "correct-choice" : ""} ${isPicked && !isActual ? "wrong-choice" : ""}`}
                          style={{
                            "--ott-bg": platform.badgeBg,
                            "--ott-border": platform.border,
                            opacity: isEliminated ? 0.25 : 1,
                          }}
                          onClick={() => handleOttGuess(platform.key)}
                        >
                          {platform.iconText}
                        </button>
                      );
                    })}
                  </div>

                  {selectedOtt && (
                    <>
                      <div className="cg-funfact-box">
                        <strong>Trivia: </strong>
                        {currentMovie.funFact}
                      </div>

                      <div
                        style={{
                          display: "flex",
                          gap: "0.75rem",
                          flexWrap: "wrap",
                          alignItems: "center",
                        }}
                      >
                        <button
                          type="button"
                          className="cg-start-btn"
                          style={{ maxWidth: "260px" }}
                          onClick={() => finishRound()}
                        >
                          {roundIdx + 1 < playlist.length
                            ? "Next Film 🍿 →"
                            : "See Final Box Office 🏆"}
                        </button>

                        <Link
                          to={`/search?q=${encodeURIComponent(currentMovie.title)}`}
                          target="_blank"
                          rel="noreferrer"
                          style={{
                            color: "#60a5fa",
                            fontSize: "0.85rem",
                            textDecoration: "underline",
                          }}
                        >
                          View {currentMovie.title} on OTTTracker ↗
                        </Link>
                      </div>
                    </>
                  )}
                </section>
              )}
            </>
          )}

        {/* 4. GAME OVER / FINAL BOX OFFICE SUMMARY */}
        {gameState === "game_over" && (
          <section className="cg-card cg-gameover-card">
            <span className="cg-trophy-icon">🏆</span>
            <span className="cg-badge-pill">SCREENING COMPLETE</span>
            <div className="cg-score-giant">{totalScore.toLocaleString()}</div>
            <h3 className="cg-rank-title">{getRankTitle(totalScore)}</h3>

            <div className="cg-recap-table">
              {roundHistory.map((item, i) => (
                <div key={i} className="cg-recap-row">
                  <span>
                    #{i + 1} {item.movie.title} ({item.movie.year})
                  </span>
                  <span>
                    {item.movieSolved ? "🟩" : "🟥"}{" "}
                    {item.ottCorrect ? "📺" : "⚪"} • +
                    {item.points.toLocaleString()} pts
                  </span>
                </div>
              ))}
            </div>

            <div
              style={{
                display: "flex",
                gap: "1rem",
                flexWrap: "wrap",
                justifyContent: "center",
                width: "100%",
              }}
            >
              <button
                type="button"
                className="cg-share-btn"
                onClick={copyShareResults}
              >
                📋 Copy Result Card
              </button>

              <button
                type="button"
                className="cg-start-btn"
                style={{ maxWidth: "220px" }}
                onClick={() => startGame(mode)}
              >
                Play Another Reel 🍿
              </button>
            </div>

            <Result result={run.result} />
          </section>
        )}
      </div>
    </GameLayout>
  );
}
