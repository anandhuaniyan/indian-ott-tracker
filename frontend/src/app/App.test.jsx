// @vitest-environment jsdom
import React from "react";
import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import App from "./App";

const userGet = vi.fn();
const userPost = vi.fn();
vi.mock("../services/api", async (original) => ({
  ...(await original()),
  userGet: (...args) => userGet(...args),
  userPost: (...args) => userPost(...args),
}));
vi.mock("../components/Seo", () => ({ default: () => null }));
vi.mock("../features/tv/TvApp", () => ({ default: () => <main>Series catalogue page</main> }));
vi.mock("../pages/Public", () => ({
  Home: () => <main>Home page</main>,
  Updates: () => <main>OTT Updates page</main>,
  UpdateArticle: () => <main>OTT Update article</main>,
  Discover: () => null, Browse: () => null, Ott: () => null,
  OttPlatform: () => null, Movie: () => null, Person: () => null,
  Calendar: () => null, Request: ({ defaultTab = "movie" }) => <main>{defaultTab === "series" ? "Request series page" : "Request movie page"}</main>, Legal: () => null,
  ContactPage: () => null, TrustPage: () => null,
}));
vi.mock("../pages/Admin", () => ({
  Login: () => null, Dashboard: () => <main>Admin dashboard</main>,
  Requests: () => null, RequestDetail: () => null, ContactRequests: () => null,
  Maintenance: () => null, Movies: () => null, Discovery: () => null,
  ResearchHistory: () => null, ResearchRunDetail: () => null, Comments: () => null,
  ContentSafety: () => null, DataHealth: () => null, Images: () => null,
  OttResearch: () => null, OttGoldSet: () => null, Jobs: () => null,
  Notifications: () => null, Sources: () => null, SystemHealth: () => null,
  Pinterest: () => null,
}));

const renderApp = (path = "/") => render(<MemoryRouter initialEntries={[path]}><App /></MemoryRouter>);

beforeEach(() => {
  userGet.mockReset();
  userPost.mockReset();
  vi.stubEnv("VITE_ENABLE_OTT_UPDATES", "false");
});
afterEach(() => { cleanup(); vi.unstubAllEnvs(); });

describe("role-aware primary navigation", () => {
  it.each([
    ["anonymous", null],
    ["normal user", { id: 1, role: "USER", email: "viewer@example.com" }],
  ])("hides Admin for %s", async (_label, identity) => {
    if (identity) userGet.mockResolvedValue(identity);
    else userGet.mockRejectedValue(new Error("Unauthenticated"));
    renderApp();
    await waitFor(() => expect(userGet).toHaveBeenCalled());
    expect(screen.queryByRole("link", { name: "Admin" })).not.toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Donate" })).toHaveAttribute("href", "/donate");
    expect(screen.queryByRole("link", { name: "Reader's Corner" })).not.toBeInTheDocument();
  });

  it("shows Admin after Request a movie and keeps trailing OTT, Games, Donate last", async () => {
    userGet.mockResolvedValue({ id: 2, role: "ADMIN", email: "owner@example.com" });
    renderApp();
    const nav = screen.getByRole("navigation", { name: "Primary navigation" });
    const admin = await within(nav).findByRole("link", { name: "Admin" });
    expect(admin).toHaveAttribute("href", "/admin");
    const links = within(nav).getAllByRole("link");
    expect(links.map((link) => link.textContent)).toEqual([
      "Discover",
      "Search",
      "OTT Calendar",
      "Request a movie",
      "Admin",
      "OTT",
      "Games",
      "Donate",
    ]);
  });

  it("shows Support only for an eligible authenticated user", async () => {
    userGet.mockResolvedValue({ id: 3, role: "USER", email: "supporter@example.com", support_eligible: true });
    const { unmount } = renderApp();
    expect(await screen.findByRole("link", { name: "Support" })).toHaveAttribute("href", "/support");
    unmount();
    userGet.mockResolvedValue({ id: 4, role: "USER", email: "viewer@example.com", support_eligible: false });
    renderApp();
    await waitFor(() => expect(screen.getByText("viewer@example.com")).toBeInTheDocument());
    expect(screen.queryByRole("link", { name: "Support" })).not.toBeInTheDocument();
  });

  it("preserves the same role visibility on a mobile viewport", async () => {
    Object.defineProperty(window, "innerWidth", { configurable: true, value: 375 });
    userGet.mockResolvedValue({ id: 2, role: "ADMIN", email: "owner@example.com" });
    const { unmount } = renderApp();
    expect(await screen.findByRole("link", { name: "Admin" })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Donate" })).toHaveAttribute("href", "/donate");
    unmount();
    userGet.mockResolvedValue({ id: 1, role: "USER", email: "viewer@example.com" });
    renderApp();
    await waitFor(() => expect(screen.getByText("viewer@example.com")).toBeInTheDocument());
    expect(screen.queryByRole("link", { name: "Admin" })).not.toBeInTheDocument();
  });
});

describe("OTT Updates feature flag", () => {
  it("hides navigation and redirects direct routes while disabled", async () => {
    userGet.mockRejectedValue(new Error("Unauthenticated"));
    renderApp("/updates");
    expect(await screen.findByText("Home page")).toBeInTheDocument();
    expect(screen.queryByRole("link", { name: "OTT Updates" })).not.toBeInTheDocument();
    expect(screen.queryByText("OTT Updates page")).not.toBeInTheDocument();
  });

  it("remains hidden for an administrator while disabled", async () => {
    userGet.mockResolvedValue({ id: 2, role: "ADMIN", email: "owner@example.com" });
    renderApp();
    expect(await screen.findByRole("link", { name: "Admin" })).toBeInTheDocument();
    expect(screen.queryByRole("link", { name: "OTT Updates" })).not.toBeInTheDocument();
  });

  it("restores navigation and route behavior when enabled", async () => {
    vi.stubEnv("VITE_ENABLE_OTT_UPDATES", "true");
    userGet.mockRejectedValue(new Error("Unauthenticated"));
    renderApp("/updates");
    expect(await screen.findByText("OTT Updates page")).toBeInTheDocument();
    expect(screen.getAllByRole("link", { name: "OTT Updates" }).length).toBeGreaterThan(0);
  });
});

describe("symmetrical media navigation (Movies vs Series)", () => {
  it("hides media switcher when TV feature flag is disabled", async () => {
    vi.stubEnv("VITE_ENABLE_TV", "false");
    userGet.mockRejectedValue(new Error("Unauthenticated"));
    renderApp("/");
    expect(screen.queryByRole("tablist", { name: "Media types" })).not.toBeInTheDocument();
    expect(screen.queryByRole("tab", { name: "Series" })).not.toBeInTheDocument();
  });

  it("renders symmetrical Movies and Series tabs with correct active states on home page", async () => {
    vi.stubEnv("VITE_ENABLE_TV", "true");
    userGet.mockRejectedValue(new Error("Unauthenticated"));
    renderApp("/");

    const switcher = screen.getByRole("tablist", { name: "Media types" });
    expect(switcher).toBeInTheDocument();

    const moviesTab = within(switcher).getByRole("tab", { name: "Movies" });
    const seriesTab = within(switcher).getByRole("tab", { name: "Series" });

    expect(moviesTab).toHaveAttribute("href", "/");
    expect(moviesTab).toHaveAttribute("aria-selected", "true");
    expect(moviesTab).toHaveClass("active");

    expect(seriesTab).toHaveAttribute("href", "/series");
    expect(seriesTab).toHaveAttribute("aria-selected", "false");
    expect(seriesTab).not.toHaveClass("active");
  });

  it("renders symmetrical tabs with Series active when on /series and allows one-click switch back to Movies", async () => {
    vi.stubEnv("VITE_ENABLE_TV", "true");
    userGet.mockRejectedValue(new Error("Unauthenticated"));
    renderApp("/series");

    expect(await screen.findByText("Series catalogue page")).toBeInTheDocument();

    const switcher = screen.getByRole("tablist", { name: "Media types" });
    const moviesTab = within(switcher).getByRole("tab", { name: "Movies" });
    const seriesTab = within(switcher).getByRole("tab", { name: "Series" });

    expect(seriesTab).toHaveAttribute("aria-selected", "true");
    expect(seriesTab).toHaveClass("active");

    expect(moviesTab).toHaveAttribute("aria-selected", "false");
    expect(moviesTab).not.toHaveClass("active");
    expect(moviesTab).toHaveAttribute("href", "/");

    // Click Movies to switch back to Movies catalogue
    fireEvent.click(moviesTab);
    expect(await screen.findByText("Home page")).toBeInTheDocument();
    expect(moviesTab).toHaveAttribute("aria-selected", "true");
    expect(moviesTab).toHaveClass("active");
    expect(seriesTab).toHaveAttribute("aria-selected", "false");
  });

  it("switches from Movies to Series on click", async () => {
    vi.stubEnv("VITE_ENABLE_TV", "true");
    userGet.mockRejectedValue(new Error("Unauthenticated"));
    renderApp("/");

    expect(await screen.findByText("Home page")).toBeInTheDocument();
    const seriesTab = screen.getByRole("tab", { name: "Series" });

    fireEvent.click(seriesTab);
    expect(await screen.findByText("Series catalogue page")).toBeInTheDocument();
    expect(seriesTab).toHaveAttribute("aria-selected", "true");
    expect(seriesTab).toHaveClass("active");
  });

  it("swaps primary navigation links between Movies and Series modes with identical trailing tabs", async () => {
    vi.stubEnv("VITE_ENABLE_TV", "true");
    vi.stubEnv("VITE_ENABLE_TV_ACCOUNT", "true");
    userGet.mockRejectedValue(new Error("Unauthenticated"));
    const { unmount } = renderApp("/");

    const movieNav = screen.getByRole("navigation", { name: "Primary navigation" });
    expect(within(movieNav).getAllByRole("link").map((link) => link.textContent)).toEqual([
      "Discover",
      "Search",
      "OTT Calendar",
      "Request a movie",
      "OTT",
      "Games",
      "Donate",
    ]);
    expect(within(movieNav).getByRole("link", { name: "Discover" })).toHaveAttribute("href", "/discover");
    expect(within(movieNav).getByRole("link", { name: "Search" })).toHaveAttribute("href", "/search");
    expect(within(movieNav).getByRole("link", { name: "OTT Calendar" })).toHaveAttribute("href", "/calendar/this-week");
    expect(within(movieNav).getByRole("link", { name: "Request a movie" })).toHaveAttribute("href", "/request-movie");
    expect(within(movieNav).getByRole("link", { name: "OTT" })).toHaveAttribute("href", "/ott");
    expect(within(movieNav).getByRole("link", { name: "Games" })).toHaveAttribute("href", "/games");
    expect(within(movieNav).getByRole("link", { name: "Donate" })).toHaveAttribute("href", "/donate");
    expect(within(movieNav).queryByRole("link", { name: "Reader's Corner" })).not.toBeInTheDocument();

    expect(within(movieNav).queryByRole("link", { name: "All Series" })).not.toBeInTheDocument();
    expect(within(movieNav).queryByRole("link", { name: "Anime" })).not.toBeInTheDocument();
    expect(screen.queryByText("TV Series", { selector: "summary" })).not.toBeInTheDocument();
    unmount();

    renderApp("/series");
    expect(await screen.findByText("Series catalogue page")).toBeInTheDocument();

    const seriesNav = screen.getByRole("navigation", { name: "Primary navigation" });
    expect(within(seriesNav).getAllByRole("link").map((link) => link.textContent)).toEqual([
      "All Series",
      "Discover",
      "OTT Calendar",
      "Anime",
      "Request a series",
      "OTT",
      "Games",
      "Donate",
    ]);
    // Series-specific tabs
    expect(within(seriesNav).getByRole("link", { name: "All Series" })).toHaveAttribute("href", "/series");
    expect(within(seriesNav).getByRole("link", { name: "Discover" })).toHaveAttribute("href", "/series/discover");
    expect(within(seriesNav).getByRole("link", { name: "OTT Calendar" })).toHaveAttribute("href", "/series/calendar");
    expect(within(seriesNav).getByRole("link", { name: "Anime" })).toHaveAttribute("href", "/anime");
    expect(within(seriesNav).queryByRole("link", { name: "Watchlist" })).not.toBeInTheDocument();
    expect(within(seriesNav).getByRole("link", { name: "Request a series" })).toHaveAttribute("href", "/request-series");
    expect(within(seriesNav).getByRole("link", { name: "OTT" })).toHaveAttribute("href", "/series/ott");

    // Shared common trailing tabs stay present and hidden Reader's Corner stays off
    expect(within(seriesNav).getByRole("link", { name: "Games" })).toHaveAttribute("href", "/games");
    expect(within(seriesNav).getByRole("link", { name: "Donate" })).toHaveAttribute("href", "/donate");
    expect(within(seriesNav).queryByRole("link", { name: "Reader's Corner" })).not.toBeInTheDocument();

    // Movie-only links are replaced/hidden
    expect(within(seriesNav).queryByRole("link", { name: "Search" })).not.toBeInTheDocument();
    expect(within(seriesNav).queryByRole("link", { name: "Request a movie" })).not.toBeInTheDocument();
    expect(screen.queryByText("TV Series", { selector: "summary" })).not.toBeInTheDocument();
  });

  it("preserves active Series mode and Series navigation when navigating to shared routes", async () => {
    vi.stubEnv("VITE_ENABLE_TV", "true");
    userGet.mockRejectedValue(new Error("Unauthenticated"));
    renderApp("/series");
    expect(await screen.findByText("Series catalogue page")).toBeInTheDocument();

    const switcher = screen.getByRole("tablist", { name: "Media types" });
    const seriesTab = within(switcher).getByRole("tab", { name: "Series" });
    const moviesTab = within(switcher).getByRole("tab", { name: "Movies" });
    expect(seriesTab).toHaveClass("active");

    const nav = screen.getByRole("navigation", { name: "Primary navigation" });
    expect(within(nav).getByRole("link", { name: "All Series" })).toBeInTheDocument();

    // Click Games (shared global route)
    const gamesLink = within(nav).getByRole("link", { name: "Games" });
    fireEvent.click(gamesLink);

    // Stays in Series mode on shared route
    expect(seriesTab).toHaveClass("active");
    expect(seriesTab).toHaveAttribute("aria-selected", "true");
    expect(moviesTab).not.toHaveClass("active");
    expect(moviesTab).toHaveAttribute("aria-selected", "false");
    expect(within(nav).getByRole("link", { name: "All Series" })).toBeInTheDocument();
    expect(within(nav).getByRole("link", { name: "Discover" })).toHaveAttribute("href", "/series/discover");
    expect(within(nav).getByRole("link", { name: "OTT" })).toHaveAttribute("href", "/series/ott");
    expect(within(nav).getByRole("link", { name: "OTT Calendar" })).toHaveAttribute("href", "/series/calendar");
    expect(within(nav).getByRole("link", { name: "Anime" })).toHaveAttribute("href", "/anime");

    // Reader's Corner nav entry is disabled via feature flag
    expect(within(nav).queryByRole("link", { name: "Reader's Corner" })).not.toBeInTheDocument();

    // Click Donate (shared global route)
    const donateLink = within(nav).getByRole("link", { name: "Donate" });
    fireEvent.click(donateLink);
    expect(seriesTab).toHaveClass("active");
    expect(within(nav).getByRole("link", { name: "All Series" })).toBeInTheDocument();

    // Clicking Movies while on /donate explicitly switches back to Movies mode and navigates to /
    fireEvent.click(moviesTab);
    expect(await screen.findByText("Home page")).toBeInTheDocument();
    expect(moviesTab).toHaveClass("active");
    expect(moviesTab).toHaveAttribute("aria-selected", "true");
    expect(seriesTab).not.toHaveClass("active");
    expect(within(nav).getByRole("link", { name: "Discover" })).toHaveAttribute("href", "/discover");
    expect(within(nav).queryByRole("link", { name: "All Series" })).not.toBeInTheDocument();
  });

  it("preserves Movies mode when navigating to shared routes from Movies", async () => {
    vi.stubEnv("VITE_ENABLE_TV", "true");
    userGet.mockRejectedValue(new Error("Unauthenticated"));
    renderApp("/");
    expect(await screen.findByText("Home page")).toBeInTheDocument();

    const switcher = screen.getByRole("tablist", { name: "Media types" });
    const moviesTab = within(switcher).getByRole("tab", { name: "Movies" });
    const seriesTab = within(switcher).getByRole("tab", { name: "Series" });
    expect(moviesTab).toHaveClass("active");

    const nav = screen.getByRole("navigation", { name: "Primary navigation" });
    const gamesLink = within(nav).getByRole("link", { name: "Games" });
    fireEvent.click(gamesLink);

    expect(moviesTab).toHaveClass("active");
    expect(moviesTab).toHaveAttribute("aria-selected", "true");
    expect(seriesTab).not.toHaveClass("active");
    expect(within(nav).getByRole("link", { name: "Discover" })).toHaveAttribute("href", "/discover");
    expect(within(nav).queryByRole("link", { name: "All Series" })).not.toBeInTheDocument();
  });

  it("navigates deterministically in a single click between Series mode, /request-series, /request-movie, /request, and back", async () => {
    vi.stubEnv("VITE_ENABLE_TV", "true");
    vi.stubEnv("VITE_ENABLE_TV_ACCOUNT", "true");
    userGet.mockResolvedValue({ id: 2, role: "ADMIN", display_name: "Administrator", email: "admin@example.com" });

    renderApp("/series");
    expect(await screen.findByText("Series catalogue page")).toBeInTheDocument();

    const switcher = screen.getByRole("tablist", { name: "Media types" });
    const moviesTab = within(switcher).getByRole("tab", { name: "Movies" });
    const seriesTab = within(switcher).getByRole("tab", { name: "Series" });
    expect(seriesTab).toHaveAttribute("aria-selected", "true");

    // Click "Request a series" in primary nav -> single click activates Request a series
    const nav = screen.getByRole("navigation", { name: "Primary navigation" });
    fireEvent.click(within(nav).getByRole("link", { name: "Request a series" }));
    expect(await screen.findByText("Request series page")).toBeInTheDocument();
    expect(seriesTab).toHaveAttribute("aria-selected", "true");

    // Click "Request a movie" in footer -> single click switches to Movie mode and loads /request-movie
    const footer = screen.getByRole("contentinfo");
    fireEvent.click(within(footer).getByRole("link", { name: "Request a movie" }));
    expect(await screen.findByText("Request movie page")).toBeInTheDocument();
    expect(moviesTab).toHaveAttribute("aria-selected", "true");
    expect(seriesTab).toHaveAttribute("aria-selected", "false");
    expect(within(nav).getByRole("link", { name: "Discover" })).toHaveAttribute("href", "/discover");

    // Click Series toggle pill -> single click returns to Series mode & /series
    fireEvent.click(seriesTab);
    expect(await screen.findByText("Series catalogue page")).toBeInTheDocument();
    expect(seriesTab).toHaveAttribute("aria-selected", "true");
    expect(moviesTab).toHaveAttribute("aria-selected", "false");
  });
});
