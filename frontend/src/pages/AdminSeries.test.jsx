// @vitest-environment jsdom
import React from "react";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, expect, it, vi } from "vitest";
import { SeriesAdmin } from "./Admin";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

it("renders TV Series admin dashboard with summary counters, series table, and actions", async () => {
  const mockSeriesData = {
    summary: {
      total_series: 42,
      public_count: 30,
      hidden_count: 12,
      active_ott_count: 25,
    },
    total: 2,
    page: 1,
    page_size: 25,
    pages: 1,
    items: [
      {
        id: 1,
        tmdb_id: 101,
        name: "Kerala Crime Files",
        original_name: "Kerala Crime Files",
        original_language: "ml",
        first_air_date: "2023-06-23",
        poster_path: "/kcf.jpg",
        number_of_seasons: 1,
        number_of_episodes: 6,
        popularity: 85.0,
        visibility: "PUBLIC",
        ott_offer_count: 2,
      },
      {
        id: 2,
        tmdb_id: 102,
        name: "Secret Show",
        original_name: "Secret Show",
        original_language: "en",
        first_air_date: "2023-06-21",
        poster_path: "/secret.jpg",
        number_of_seasons: 2,
        number_of_episodes: 12,
        popularity: 45.0,
        visibility: "HIDDEN",
        ott_offer_count: 0,
      },
    ],
  };

  const fetchMock = vi.fn().mockImplementation((url, opts) => {
    if (url.includes("/api/v1/admin/series/1/visibility") && opts?.method === "PATCH") {
      return Promise.resolve({
        ok: true,
        json: async () => ({ status: "SUCCESS", tv_show_id: 1, visibility: "HIDDEN" }),
      });
    }
    if (url.includes("/api/v1/admin/series/sync") && opts?.method === "POST") {
      return Promise.resolve({
        ok: true,
        json: async () => ({ status: "QUEUED", kind: "availability", message: "Sync job (availability) dispatched" }),
      });
    }
    if (url.includes("/api/v1/admin/series/social-preview")) {
      return Promise.resolve({
        ok: true,
        json: async () => ({
          status: "SUCCESS",
          platforms: {
            pinterest: {
              daily_allowance: { remaining_allowance: 12, total_published_today: 3, daily_cap: 15 },
              candidates: [],
            },
            instagram: {
              daily_allowance: { remaining_allowance: 8, total_published_today: 2, daily_cap: 10 },
              candidates: [
                {
                  show_id: 1,
                  name: "Kerala Crime Files",
                  ott_platform: "Disney+ Hotstar",
                  original_language: "ml",
                  poster_url: "https://example.com/kcf.jpg",
                  caption: "Great crime thriller",
                },
              ],
            },
          },
        }),
      });
    }
    return Promise.resolve({
      ok: true,
      json: async () => mockSeriesData,
    });
  });

  vi.stubGlobal("fetch", fetchMock);

  render(
    <MemoryRouter>
      <SeriesAdmin />
    </MemoryRouter>,
  );

  // 1. Verify Header & Summary Counters
  expect(await screen.findByRole("heading", { name: "TV Series Management & Curation" })).toBeInTheDocument();
  expect(screen.getByText("Total Series")).toBeInTheDocument();
  expect(screen.getByText("42")).toBeInTheDocument();
  expect(screen.getByText("Public Series")).toBeInTheDocument();
  expect(screen.getByText("30")).toBeInTheDocument();
  expect(screen.getByText("Hidden Series")).toBeInTheDocument();
  expect(screen.getByText("12")).toBeInTheDocument();
  expect(screen.getByText("Active OTT Offers")).toBeInTheDocument();
  expect(screen.getByText("25")).toBeInTheDocument();

  // 2. Verify Table content with formatted language and offer count
  expect(screen.getByRole("link", { name: "Kerala Crime Files" })).toBeInTheDocument();
  expect(screen.getByText("Malayalam")).toBeInTheDocument();
  expect(screen.getByText("1S · 6E")).toBeInTheDocument();
  expect(screen.getByText("2 offers")).toBeInTheDocument();
  expect(screen.getByText("PUBLIC")).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "Hide Kerala Crime Files" })).toBeInTheDocument();

  expect(screen.getByRole("link", { name: "Secret Show" })).toBeInTheDocument();
  expect(screen.getByText("HIDDEN")).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "Show Secret Show" })).toBeInTheDocument();

  // 3. Test Visibility Toggle
  fireEvent.click(screen.getByRole("button", { name: "Hide Kerala Crime Files" }));
  await waitFor(() => {
    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining("/api/v1/admin/series/1/visibility"),
      expect.objectContaining({ method: "PATCH" }),
    );
  });

  // 4. Test Sync Trigger
  fireEvent.click(screen.getByRole("button", { name: "Sync OTT Availability" }));
  await waitFor(() => {
    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining("/api/v1/admin/series/sync"),
      expect.objectContaining({ method: "POST" }),
    );
  });

  // 5. Test Social Preview
  fireEvent.click(screen.getByRole("button", { name: "Preview Series Social Posts" }));
  expect(await screen.findByText("Queued Series Social Post Previews")).toBeInTheDocument();
  expect(screen.getByText(/Pinterest Daily Allowance:/)).toBeInTheDocument();
  expect(screen.getByText(/12 remaining/)).toBeInTheDocument();
  expect(screen.getByText(/Instagram Daily Allowance:/)).toBeInTheDocument();
  expect(screen.getByText(/8 remaining/)).toBeInTheDocument();
});
