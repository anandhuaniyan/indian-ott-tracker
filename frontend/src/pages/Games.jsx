import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import Seo from "../components/Seo";
import { gameApi } from "../games/gameApi";
import { GAMES } from "../games/catalogue";
import GameArt from "../games/GameArt";
import { REMIX } from "../games/remixCatalogue";
import ArcadePassport from "../games/ArcadePassport";
import { useArcadeProfile } from "../games/progress";
import "../games/games.css";
export const GAME_CARDS = GAMES.map((g) => [g.key, g.title, g.tagline]);
export default function Games() {
  const { profile, favorite } = useArcadeProfile();
  const [tops, setTops] = useState({}),
    [category, setCategory] = useState("All"),
    [error, setError] = useState(false),
    [loaded, setLoaded] = useState(false);
  useEffect(() => {
    let active = true;
    gameApi
      .catalogue()
      .then((data) => {
        if (active) {
          setTops(
            Object.fromEntries(data.games.map((g) => [g.key, g.top_scorer])),
          );
          setLoaded(true);
        }
      })
      .catch(() => {
        if (active) setError(true);
      });
    return () => {
      active = false;
    };
  }, []);
  const visible = GAMES.filter(
    (g) =>
      category === "All" ||
      g.category === category ||
      (category === "Favourites" && profile.favorites.includes(g.key)),
  );
  return (
    <main className="games-page" data-cabinet={profile.theme}>
      <Seo
        title="Games"
        description="Nineteen original browser games. Play the OTTTracker arcade free on desktop and mobile."
      />
      <section className="games-hero">
        <div>
          <p className="game-kicker">GAMES BETA · PRESS PAUSE ON THE SCROLL</p>
          <h1>
            A little play.
            <br />
            <span>A new high score.</span>
          </h1>
          <p>
            Nineteen small worlds, one more try. Original arcade, puzzle and
            reaction games — now with richer worlds, Remix abilities and
            three-medal challenges.
          </p>
          <p className="games-hero-note">
            FREE TO PLAY <span>•</span> NO DOWNLOAD <span>•</span> YOUR NEXT
            PERSONAL BEST
          </p>
        </div>
        <div className="games-hero-art">
          <GameArt game={GAMES[17]} />
          <span>NOW SHOWING / MOVIE RUSH</span>
        </div>
      </section>
      <ArcadePassport />
      <div className="games-filterbar">
        <div className="games-filters" aria-label="Game categories">
          {[
            "All",
            "Arcade",
            "Puzzle",
            "Reaction",
            "Strategy",
            "Favourites",
          ].map((name) => (
            <button
              key={name}
              aria-pressed={name === category}
              onClick={() => setCategory(name)}
            >
              {name}
            </button>
          ))}
        </div>
        <p>{visible.length} games. Find your favourite.</p>
      </div>
      <section className="games-grid" aria-label="Games">
        {visible.map((game) => (
          <article
            className={"game-card game-card-" + game.key}
            key={game.key}
            style={{ "--game-accent": game.color }}
          >
            <button
              className="game-favorite"
              onClick={() => favorite(game.key)}
              aria-pressed={profile.favorites.includes(game.key)}
              aria-label={
                (profile.favorites.includes(game.key)
                  ? "Unfavourite "
                  : "Favourite ") + game.title
              }
            >
              <svg viewBox="0 0 24 24" aria-hidden="true">
                <path d="m12 2 3 6 7 1-5 5 1 7-6-3-6 3 1-7-5-5 7-1Z" />
              </svg>
            </button>
            <Link
              to={"/games/" + game.key}
              className="game-card-link"
              aria-label={"Play " + game.title}
            >
              <div className="game-card-art">
                <span className="game-card-number">
                  {String(game.index + 1).padStart(2, "0")}
                </span>
                <GameArt game={game} />
                <span className="game-card-category">{game.category}</span>
              </div>
              <div className="game-card-copy">
                <h2>{game.title}</h2>
                <p>{game.tagline}</p>
                <span className="game-remix-tag">
                  {game.key==="sequence-finder"?"SOLO + MULTIPLAYER / Unranked":REMIX[game.key]
                    ? "REMIX / " + REMIX[game.key].title
                    : "MULTIPLAYER / Room-based play"}
                </span>
                {!!profile.games[game.key]?.medals && (
                  <span className="game-earned">
                    {profile.games[game.key].medals} / 3 medals earned
                  </span>
                )}
                <div className="game-card-bottom">
                  <p className="game-top">
                    {game.key==="sequence-finder"?"Practice points · no ranked scores":game.key==="chess"?"Chess ratings · starts at 1,000":tops[game.key]
                      ? tops[game.key].player +
                        " — " +
                        tops[game.key].score.toLocaleString()
                      : error
                        ? "Scores unavailable"
                        : loaded
                          ? "No scores yet"
                          : "Loading scores…"}
                  </p>
                  <span className="game-play">Play ↗</span>
                </div>
              </div>
            </Link>
          </article>
        ))}
      </section>
      {!visible.length && (
        <p className="game-empty">
          Save a favourite with the star on any game card. It will appear here.
        </p>
      )}
    </main>
  );
}
