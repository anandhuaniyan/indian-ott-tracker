// @vitest-environment jsdom
import React from "react";
import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { afterEach, expect, it, vi } from "vitest";
import { Movie } from "./Public";

const get = vi.fn();
vi.mock("../services/api", () => ({
  get: (...args) => get(...args),
  userGet: () => Promise.reject(new Error("Unauthenticated")),
  post: vi.fn(), authenticatedPut: vi.fn(), imageUrl: path => path || "/placeholder.svg",
}));
afterEach(() => { cleanup(); vi.unstubAllGlobals(); get.mockReset(); });

for (const mobile of [false, true]) {
  it(`integrates independent ${mobile ? "mobile" : "desktop"} previews without changing people links, gallery data, SEO or Comments`, async () => {
    vi.stubGlobal("matchMedia", vi.fn(() => ({ matches: mobile, addEventListener: vi.fn(), removeEventListener: vi.fn() })));
    const people = Array.from({ length: 40 }, (_, id) => ({ person_id: id + 1, name: `Person ${id + 1}`, order: id, character: "Role", job: "Director", profile_path: `/person-${id}.jpg` }));
    const images = ["poster", "backdrop", "logo"].flatMap(type => Array.from({ length: 12 }, (_, id) => ({ type, url: `/${type}-${id}.jpg` })));
    const releases = Array.from({ length: 12 }, (_, i) => ({ country: "IN", date: `Release ${i}`, type: "Theatrical" }));
    const detail = { movie: { id: 1, title: "Collection movie", original_language: "en", spoken_languages: [], production_countries: [], production_companies: [], ott: [] }, cast: people, crew: people, crew_by_role: {}, images, releases, ratings: [], community_rating: { count: 0, average: null }, keywords: [], alternative_titles: [], external_ids: [], videos: [] };
    get.mockImplementation(path => Promise.resolve(path.includes("public-comments") ? { items: [], pages: 1 } : detail));
    render(<MemoryRouter initialEntries={["/movies/1"]}><Routes><Route path="/movies/:id" element={<Movie />} /></Routes></MemoryRouter>);
    const cast = await screen.findByRole("region", { name: "Cast" });
    const crew = screen.getByRole("region", { name: "Crew" });
    const pictures = screen.getByRole("region", { name: "Pictures" });
    const releaseSection = screen.getByRole("region", { name: "Release information" });
    expect(releaseSection.querySelectorAll("p")).toHaveLength(5);
    fireEvent.click(within(releaseSection).getByRole("button", { name: "View More" }));
    expect(releaseSection.querySelectorAll("p")).toHaveLength(12);
    expect(within(pictures).getByRole("button", { name: "View More Pictures" })).toBeInTheDocument();
    fireEvent.click(within(releaseSection).getByRole("button", { name: "Show Less" }));
    expect(releaseSection.querySelectorAll("p")).toHaveLength(5);
    expect(detail.releases).toHaveLength(12);
    const posterGrid = pictures.querySelector(".movie-poster-gallery");
    expect(posterGrid).not.toHaveClass("poster");
    expect(posterGrid.querySelectorAll(".movie-picture.poster")).toHaveLength(mobile ? 4 : 8);
    const limit = mobile ? 4 : 8;
    for (const section of [cast, crew, pictures]) expect(within(section).getAllByRole("img")).toHaveLength(limit);
    expect(within(cast).getAllByRole("link")[0]).toHaveAttribute("href", "/people/1");
    expect(within(crew).getAllByRole("link")[0]).toHaveAttribute("href", "/people/1");
    fireEvent.click(within(cast).getByRole("button", { name: "View More Cast" }));
    expect(within(cast).getAllByRole("img")).toHaveLength(40);
    expect(within(crew).getAllByRole("img")).toHaveLength(limit);
    fireEvent.click(within(crew).getByRole("button", { name: "View More Crew" }));
    fireEvent.click(within(pictures).getByRole("button", { name: "View More Pictures" }));
    expect(within(crew).getAllByRole("img")).toHaveLength(40);
    expect(within(pictures).getAllByRole("img")).toHaveLength(36);
    expect(within(pictures).getByAltText("Collection movie backdrop 12")).toHaveAttribute("loading", "lazy");
    expect(within(pictures).getByAltText("Collection movie logo 12")).toBeInTheDocument();
    const comments = screen.getByRole("region", { name: "Comments" });
    expect(pictures.compareDocumentPosition(comments) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(within(comments).getByRole("button", { name: "Submit comment" })).toBeInTheDocument();
    for (const section of [cast, crew, pictures]) {
      fireEvent.click(within(section).getByRole("button", { name: "Show Less" }));
      expect(within(section).getAllByRole("img")).toHaveLength(limit);
    }
    const movieJson = [...document.querySelectorAll('script[type="application/ld+json"]')].map(s => JSON.parse(s.textContent)).flat().find(s => s["@type"] === "Movie");
    expect(movieJson.actor).toHaveLength(40);
    expect(detail.cast).toHaveLength(40);
    expect(detail.images).toHaveLength(36);
  });
}
