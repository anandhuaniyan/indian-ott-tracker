// @vitest-environment jsdom
import React from "react";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import SeriesDeepSearch from "./SeriesDeepSearch";
import { Request } from "../pages/Public";
import * as api from "../services/api";

beforeEach(() => {
  vi.restoreAllMocks();
});

afterEach(() => {
  cleanup();
  vi.unstubAllEnvs();
});

describe("SeriesDeepSearch", () => {
  it("searches TMDB TV only via POST /api/v1/series/deep-search and renders metadata + one-click Request", async () => {
    const postSpy = vi
      .spyOn(api, "post")
      .mockResolvedValueOnce({
        source: "live",
        page: 1,
        total_pages: 1,
        total_results: 2,
        results: [
          {
            id: 1001,
            tmdb_id: 1001,
            name: "Kerala Crime Files",
            original_name: "Kerala Crime Files",
            first_air_year: 2023,
            original_language: "ml",
            original_language_name: "Malayalam",
            number_of_seasons: 2,
            is_anime: false,
            poster_path: "/kcf.jpg",
            overview: "Police procedural set in Kochi.",
            watch_providers_in: [{ name: "JioHotstar", type: "flatrate" }],
            suggested_platform: "JioHotstar",
            in_library: true,
            local_series_id: 77,
            url: "/series/77",
          },
          {
            id: 2002,
            tmdb_id: 2002,
            name: "Brinda",
            original_name: "Brinda",
            first_air_year: 2024,
            original_language: "te",
            original_language_name: "Telugu",
            number_of_seasons: 1,
            is_anime: false,
            poster_path: "/brinda.jpg",
            overview: "Crime thriller starring Trisha.",
            watch_providers_in: [{ name: "SonyLIV", type: "flatrate" }],
            suggested_platform: "SonyLIV",
            in_library: false,
            local_series_id: null,
            url: null,
          },
        ],
      })
      .mockResolvedValueOnce({
        request_id: "SREQ-LIVE99",
        title: "Brinda",
        original_language: "te",
        season_number: 1,
        platform: "SonyLIV",
        request_count: 1,
        duplicate: false,
        already_exists: false,
      });

    render(
      <MemoryRouter>
        <SeriesDeepSearch />
      </MemoryRouter>,
    );

    fireEvent.change(screen.getByLabelText(/TV Series \/ Anime Name/i), {
      target: { value: "Brinda" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Search Series Live" }));

    await waitFor(() => {
      expect(postSpy).toHaveBeenCalledWith(
        "/api/v1/series/deep-search",
        expect.objectContaining({ q: "Brinda", page: 1 }),
      );
    });

    expect(await screen.findByText("Kerala Crime Files")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "View on OTTTracker" })).toHaveAttribute(
      "href",
      "/series/77",
    );
    expect(screen.getByText("JioHotstar")).toBeInTheDocument();
    expect(screen.getByText("2 Seasons")).toBeInTheDocument();
    expect(screen.getByText("Brinda")).toBeInTheDocument();
    expect(screen.getByText("SonyLIV")).toBeInTheDocument();

    const requestButtons = screen.getAllByRole("button", { name: "Request This Series" });
    fireEvent.click(requestButtons[1]);

    await waitFor(() => {
      expect(postSpy).toHaveBeenCalledWith(
        "/api/v1/series/requests",
        expect.objectContaining({
          tmdb_id: 2002,
          title: "Brinda",
          original_language: "te",
          season_number: 1,
          platform: "SonyLIV",
        }),
      );
    });

    expect(await screen.findByText(/Series request queued \(SREQ-LIVE99\)/)).toBeInTheDocument();
  });

  it("integrates inside /request-series and switches to Request movie tab on a single click", async () => {
    vi.stubEnv("VITE_ENABLE_TV", "true");
    vi.spyOn(api, "get").mockResolvedValue([]);

    render(
      <MemoryRouter initialEntries={["/request-series"]}>
        <Routes>
          <Route path="/request-series" element={<Request key="series" defaultTab="series" />} />
        </Routes>
      </MemoryRouter>,
    );

    expect(await screen.findByRole("heading", { name: "Request a TV series" })).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "Series Deep Search" })).toBeInTheDocument();

    // Single click on Request movie tab must switch immediately (not snap back to series)
    const movieTab = screen.getByRole("tab", { name: "Request movie" });
    fireEvent.click(movieTab);

    expect(await screen.findByRole("heading", { name: "Request a movie" })).toBeInTheDocument();
    expect(movieTab).toHaveAttribute("aria-selected", "true");
    expect(screen.queryByRole("heading", { name: "Series Deep Search" })).not.toBeInTheDocument();
  });
});
