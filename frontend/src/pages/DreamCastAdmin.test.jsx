// @vitest-environment jsdom
import React from "react";
import { MemoryRouter } from "react-router-dom";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import DreamCastAdmin from "./DreamCastAdmin";

const request = vi.fn();
vi.mock("../components/DreamCast", () => ({ dreamRequest: (...args) => request(...args) }));
afterEach(() => { cleanup(); request.mockReset(); });
const row = { id: 1, movie_title: "Example Film", role: "Hero", original: { name: "Original" }, replacement: { name: "Replacement" }, nickname: "CinemaFan", user_id: 12, likes: 2, dislikes: 1, hidden: false, reports: [{ id: 2, user_id: 14, reason: "Abusive", resolved: false }] };
const mount = () => render(<MemoryRouter><DreamCastAdmin /></MemoryRouter>);

it("requires administrator authorization before showing moderation controls", async () => {
  request.mockRejectedValue(new Error("Admin login required")); mount();
  await screen.findByRole("alert"); expect(screen.queryByRole("button", { name: "Search" })).not.toBeInTheDocument();
});

it("searches and moderates reported entries with an explicit reason and suspension", async () => {
  request.mockResolvedValue({ items: [row], next_after: null }); mount(); await screen.findByText("Example Film · Hero");
  fireEvent.change(screen.getByLabelText("Movie, nickname, role or actor"), { target: { value: "CinemaFan" } });
  fireEvent.change(screen.getByLabelText("Account ID"), { target: { value: "12" } });
  fireEvent.click(screen.getByLabelText("Unresolved reports only")); fireEvent.click(screen.getByRole("button", { name: "Search" }));
  await waitFor(() => expect(request.mock.calls.some(([url]) => url.includes("q=CinemaFan&reported=true") && url.includes("user_id=12"))).toBe(true));
  fireEvent.click(screen.getByRole("button", { name: "Remove / review account" }));
  fireEvent.change(screen.getByLabelText("Moderation reason"), { target: { value: "Abuse confirmed" } });
  fireEvent.click(screen.getByLabelText("Suspend this account’s Dream Cast participation and reset its public nickname"));
  fireEvent.click(screen.getByRole("button", { name: "Confirm moderation" }));
  await waitFor(() => expect(request).toHaveBeenCalledWith("/api/v1/admin/dream-cast/1", "PUT", { reason: "Abuse confirmed", hidden: true, suspend_owner: true }));
});
