import React from "react";
import { Link } from "react-router-dom";
import { imageUrl } from "../services/api";
import Seo from "./Seo";
export function Card({ movie }) {
  const releaseDate = movie.ott_release_date || movie.theatrical_release_date || movie.release_date;
  return <Link className="card" to={`/movies/${movie.id}`}>
    <img loading="lazy" src={imageUrl(movie.poster_path)} alt={`${movie.title} poster`} onError={event => {
      if (event.currentTarget.getAttribute("src") !== "/placeholder.svg") event.currentTarget.src = "/placeholder.svg";
    }} />
    <div>
      <strong>{movie.title}</strong>
      <small>{releaseDate ? <time dateTime={releaseDate}>{releaseDate}</time> : "Release date unavailable"}</small>
      {movie.ott_release_date && <small>{movie.ott_platform} · OTT</small>}
      <small>{movie.rating != null ? `IMDb ★ ${Number(movie.rating).toFixed(1)}` : movie.rating_status === "pending" ? "IMDb rating pending" : "IMDb rating unavailable"}</small>
    </div>
  </Link>;
}
export function Loading() { return <main className="loading" aria-live="polite">Loading movies…</main>; }
export function Failure({ error }) { return <main className="loading"><Seo title="Page unavailable" description="This OTT Tracker page is unavailable." noindex /><h1>Unable to load this page</h1><p>{error}</p><Link to="/">Return home</Link></main>; }
