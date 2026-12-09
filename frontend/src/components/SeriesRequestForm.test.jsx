// @vitest-environment jsdom
import React from "react";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { afterEach, beforeEach, expect, it, vi } from "vitest";
import SeriesRequestForm from "./SeriesRequestForm";
import { SeriesAdmin } from "../pages/Admin";
import { Request } from "../pages/Public";
import { SeriesGrid } from "../features/tv/components";
import * as api from "../services/api";

beforeEach(() => {
  vi.restoreAllMocks();
});

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

it("submits a valid Request a Series form and displays reference confirmation", async () => {
  const postSpy = vi.spyOn(api, "post").mockResolvedValueOnce({
    request_id: "SREQ-ABC123",
    title: "Kerala Crime Files",
    original_language: "ml",
    language_name: "Malayalam",
    is_anime: false,
    season_number: 2,
    platform: "JioHotstar",
    request_count: 1,
    status: "pending",
    duplicate: false,
    already_exists: false,
  });

  render(
    <MemoryRouter initialEntries={["/request-series"]}>
      <Routes>
        <Route path="/request-series" element={<SeriesRequestForm />} />
      </Routes>
    </MemoryRouter>
  );

  fireEvent.change(screen.getByLabelText("Series Title *"), { target: { value: "Kerala Crime Files" } });
  fireEvent.change(screen.getByLabelText("Original Language *"), { target: { value: "ml" } });
  fireEvent.change(screen.getByLabelText("Season (optional)"), { target: { value: "2" } });
  fireEvent.change(screen.getByLabelText("Expected OTT Platform"), { target: { value: "JioHotstar" } });
  fireEvent.change(screen.getByLabelText("Email (optional)"), { target: { value: "viewer@example.com" } });
  fireEvent.change(screen.getByLabelText("WhatsApp / Phone (optional)"), { target: { value: "+919876543210" } });

  fireEvent.click(screen.getByRole("button", { name: "Submit series request" }));

  await waitFor(() => {
    expect(postSpy).toHaveBeenCalledWith(
      "/api/v1/series/requests",
      expect.objectContaining({
        title: "Kerala Crime Files",
        original_language: "ml",
        season_number: 2,
        platform: "JioHotstar",
        requester_email: "viewer@example.com",
        whatsapp_phone: "+919876543210",
      })
    );
  });

  expect(await screen.findByRole("heading", { name: "Series request received" })).toBeInTheDocument();
  expect(screen.getByText(/Request reference: SREQ-ABC123/)).toBeInTheDocument();
});

it("displays Already on OTTTracker — View Series link when series exists in catalog", async () => {
  vi.spyOn(api, "post").mockResolvedValueOnce({
    already_exists: true,
    duplicate: false,
    detail: "Suzhal is already available on OTTTracker.",
    series: {
      id: 42,
      name: "Suzhal",
      poster_path: "/suzhal.jpg",
      url: "/series/42",
    },
  });

  render(
    <MemoryRouter>
      <SeriesRequestForm />
    </MemoryRouter>
  );

  fireEvent.change(screen.getByLabelText("Series Title *"), { target: { value: "Suzhal" } });
  fireEvent.click(screen.getByRole("button", { name: "Submit series request" }));

  const viewLink = await screen.findByRole("link", { name: /Already on OTTTracker — View Series/i });
  expect(viewLink).toHaveAttribute("href", "/series/42");
});

it("renders Series Requests moderation tab in Admin SeriesAdmin and performs Approve / Reject", async () => {
  const requestsPayload = {
    counters: { ALL: 1, pending: 1, approved: 0, added: 0, rejected: 0 },
    total: 1,
    page: 1,
    page_size: 25,
    pages: 1,
    items: [
      {
        id: 1,
        request_id: "SREQ-MOD1",
        title: "Panchayat Season 4",
        original_language: "hi",
        language_name: "Hindi",
        is_anime: false,
        season_number: 4,
        platform: "Prime Video",
        external_url: "https://www.themoviedb.org/tv/102203",
        tmdb_id: 102203,
        notes: "New season coming",
        requester_email: "user@example.com",
        request_count: 5,
        status: "pending",
        admin_notes: null,
        resolved_series_id: null,
        created_at: "2026-12-01T10:00:00Z",
      },
    ],
  };

  const fetchMock = vi.fn().mockImplementation((url, opts) => {
    if (url.includes("/api/v1/admin/series/requests/SREQ-MOD1") && opts?.method === "PATCH") {
      return Promise.resolve({
        ok: true,
        json: async () => ({ ...requestsPayload.items[0], status: "approved" }),
      });
    }
    if (url.includes("/api/v1/admin/series/requests")) {
      return Promise.resolve({
        ok: true,
        json: async () => requestsPayload,
      });
    }
    return Promise.resolve({
      ok: true,
      json: async () => [],
    });
  });
  vi.stubGlobal("fetch", fetchMock);

  render(
    <MemoryRouter initialEntries={["/admin/series?tab=requests"]}>
      <SeriesAdmin />
    </MemoryRouter>
  );

  expect(await screen.findByText("Panchayat Season 4")).toBeInTheDocument();
  expect(screen.getByText("Prime Video")).toBeInTheDocument();
  expect(screen.getByText("5")).toBeInTheDocument();

  fireEvent.click(screen.getByRole("button", { name: "Approve" }));

  await waitFor(() => {
    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining("/api/v1/admin/series/requests/SREQ-MOD1"),
      expect.objectContaining({
        method: "PATCH",
        body: JSON.stringify({ status: "approved" }),
      })
    );
  });
});

it("renders Series tab in unified Request page and empty-search SeriesGrid CTA", async () => {
  vi.stubEnv("VITE_ENABLE_TV", "true");
  vi.spyOn(api, "get").mockResolvedValue([]);

  render(
    <MemoryRouter initialEntries={["/request-series"]}>
      <Routes>
        <Route path="/request-series" element={<Request defaultTab="series" />} />
      </Routes>
    </MemoryRouter>
  );

  expect(await screen.findByRole("heading", { name: "Request a TV series" })).toBeInTheDocument();
  expect(screen.getByRole("tab", { name: "Request series" })).toHaveAttribute("aria-selected", "true");
  expect(screen.getByRole("tab", { name: "Request movie" })).toBeInTheDocument();

  cleanup();

  render(
    <MemoryRouter>
      <SeriesGrid items={[]} searchQuery="Missing Show" />
    </MemoryRouter>
  );
  const cta = screen.getByRole("link", { name: "Request a Series" });
  expect(cta).toHaveAttribute("href", "/request-series?title=Missing+Show");
  vi.unstubAllEnvs();
});

it("displays confirmation email feedback and triggers Admin Notify Requester / Resend Discord", async () => {
  vi.spyOn(api, "post").mockResolvedValueOnce({
    request_id: "SREQ-EMAIL1",
    title: "Poacher",
    verified_title: "Poacher",
    original_language: "ml",
    language_name: "Malayalam",
    season_number: 1,
    poster_path: "/poacher.jpg",
    confirmation_email_status: "SENT",
    request_count: 1,
    status: "pending",
  });

  render(
    <MemoryRouter initialEntries={["/request-series"]}>
      <Routes>
        <Route path="/request-series" element={<SeriesRequestForm />} />
      </Routes>
    </MemoryRouter>
  );

  fireEvent.change(screen.getByLabelText("Series Title *"), { target: { value: "Poacher" } });
  fireEvent.click(screen.getByRole("button", { name: "Submit series request" }));
  expect(await screen.findByText("Confirmation email sent.")).toBeInTheDocument();

  cleanup();

  const addedPayload = {
    counters: { ALL: 1, pending: 0, approved: 0, added: 1, rejected: 0 },
    total: 1,
    page: 1,
    page_size: 25,
    pages: 1,
    items: [
      {
        id: 2,
        request_id: "SREQ-MOD2",
        title: "Poacher",
        verified_title: "Poacher",
        original_language: "ml",
        language_name: "Malayalam",
        is_anime: false,
        season_number: 1,
        platform: "Prime Video",
        requester_email: "viewer@example.com",
        whatsapp_phone: "+919876543210",
        request_count: 3,
        status: "added",
        resolved_series_id: 77,
        emails: {
          confirmation: { status: "FAILED" },
          admin_notification: { status: "SENT" },
          completion: { status: "PENDING" },
          rejection: { status: "PENDING" },
        },
        discord_notification_status: "SENT",
        created_at: "2026-12-01T10:00:00Z",
      },
    ],
  };

  const fetchMock = vi.fn().mockImplementation((url, opts) => {
    if (url.includes("/notify-requester") && opts?.method === "POST") {
      return Promise.resolve({ ok: true, json: async () => ({ status: "SENT" }) });
    }
    if (url.includes("/notifications/discord/retry") && opts?.method === "POST") {
      return Promise.resolve({ ok: true, json: async () => ({ status: "SENT" }) });
    }
    if (url.includes("/api/v1/admin/series/requests")) {
      return Promise.resolve({ ok: true, json: async () => addedPayload });
    }
    return Promise.resolve({ ok: true, json: async () => [] });
  });
  vi.stubGlobal("fetch", fetchMock);

  render(
    <MemoryRouter initialEntries={["/admin/series?tab=requests"]}>
      <SeriesAdmin />
    </MemoryRouter>
  );

  expect(await screen.findByText("Discord: SENT")).toBeInTheDocument();
  expect(screen.getByText("WhatsApp: +919876543210")).toBeInTheDocument();

  fireEvent.click(screen.getByRole("button", { name: "Notify Requester" }));
  await waitFor(() => {
    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining("/api/v1/admin/series/requests/SREQ-MOD2/notify-requester"),
      expect.objectContaining({ method: "POST" })
    );
  });

  fireEvent.click(screen.getByRole("button", { name: "Resend Discord" }));
  await waitFor(() => {
    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining("/api/v1/admin/series/requests/SREQ-MOD2/notifications/discord/retry"),
      expect.objectContaining({ method: "POST" })
    );
  });
});
