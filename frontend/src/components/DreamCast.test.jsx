// @vitest-environment jsdom
import React from "react";
import { MemoryRouter } from "react-router-dom";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import DreamCast from "./DreamCast";

afterEach(() => { cleanup(); vi.unstubAllGlobals(); });
const movie = { id: 1, title: "Example Film" };
const suggestion = id => ({ id, movie_id: 1, role: `Role ${id}`, original: { name: "Original", person_id: 1 }, replacement: { name: "Replacement", person_id: 2 }, nickname: "MovieFan", explanation: "A fresh perspective", proposal_key: `key${id}`, likes: 2, dislikes: 1, my_reaction: 0, is_owner: false });
const response = (data, status = 200) => ({ ok: status < 400, status, json: async () => data });
function mock({ loggedIn = true, voteFailure = false, owner = false, empty = false } = {}) {
  let count = 0;
  const fetch = vi.fn(async (url, options) => {
    if (url.endsWith("/me")) return response(loggedIn ? { nickname: "MyNickname", suspended: false } : { detail: "Login required" }, loggedIn ? 200 : 401);
    if (url.includes("/people?")) return response({ items: [{ id: 9, name: "Found Actor", birthday: "1980-01-01", department: "Acting" }] });
    if (url.endsWith("/reaction")) return voteFailure ? response({ detail: "Unable to save vote" }, 503) : response({ ...suggestion(1), my_reaction: JSON.parse(options.body).value, likes: 3 });
    if (options.method === "POST" || options.method === "PUT" || options.method === "DELETE") return response({});
    if (url.includes("cursor=")) return response({ items: [4, 5, 6].map(suggestion), next_cursor: null });
    count++;
    return response({ items: empty ? [] : [1, 2, 3].map(id => ({ ...suggestion(id), is_owner: owner })), next_cursor: empty ? null : "token:3" });
  });
  vi.stubGlobal("fetch", fetch);
  return fetch;
}
function mount(cast = []) { return render(<MemoryRouter><DreamCast movie={movie} cast={cast} /></MemoryRouter>); }

it("loads three suggestions asynchronously and pages and collapses", async () => {
  const fetch = mock(); mount();
  expect(screen.getByText("Loading community suggestions…")).toBeInTheDocument();
  await screen.findByText("Role 1"); expect(screen.queryByText("Role 4")).not.toBeInTheDocument();
  fireEvent.click(screen.getByRole("button", { name: "View More" })); await screen.findByText("Role 6");
  expect(fetch.mock.calls.some(([url]) => url.includes("cursor=token%3A3"))).toBe(true);
  fireEvent.click(screen.getByRole("button", { name: "Show Less" })); await waitFor(() => expect(screen.queryByText("Role 4")).not.toBeInTheDocument());
});

it("optimistically reacts and rolls back a failed request", async () => {
  mock({ voteFailure: true }); mount(); await screen.findByText("Role 1");
  await screen.findByRole("button", { name: "+ Suggest Dream Cast" });
  fireEvent.click(screen.getAllByRole("button", { name: "Like 2" })[0]);
  expect(screen.getByRole("button", { name: "Like 3" })).toHaveAttribute("aria-pressed", "true");
  await screen.findByText("Unable to save vote");
  expect(screen.getAllByRole("button", { name: "Like 2" })[0]).toHaveAttribute("aria-pressed", "false");
});

it("successful reaction updates totals and selecting it again removes the vote", async () => {
  const fetch = mock(); mount(); await screen.findByRole("button", { name: "+ Suggest Dream Cast" }); await screen.findByText("Role 1");
  fireEvent.click(screen.getAllByRole("button", { name: "Like 2" })[0]);
  await screen.findByText("Reaction saved: 3 likes and 1 dislikes.");
  fireEvent.click(screen.getByRole("button", { name: "Like 3" }));
  await waitFor(() => expect(fetch.mock.calls.filter(([url]) => url.endsWith("/reaction"))).toHaveLength(2));
  expect(JSON.parse(fetch.mock.calls.filter(([url]) => url.endsWith("/reaction"))[1][1].body).value).toBe(0);
});

it("preserves anonymous reading and provides a login return URL", async () => {
  mock({ loggedIn: false }); mount(); await screen.findByText("Role 1");
  expect(screen.getByRole("link", { name: "+ Suggest Dream Cast" })).toHaveAttribute("href", "/login?returnTo=%2Fmovies%2F1");
  expect(screen.getAllByRole("button", { name: "Like 2" })[0]).toBeDisabled();
});

it("has a clean empty state and prepopulates missing characters for manual entry", async () => {
  const fetch = mock({ empty: true }); mount([{ name: "Original", person_id: 1, character: "" }]);
  await screen.findByText("Who would you cast?"); await screen.findByRole("button", { name: "+ Suggest Dream Cast" });
  fireEvent.click(screen.getByRole("button", { name: "+ Suggest Dream Cast" }));
  expect(screen.getByLabelText("Character or role")).toHaveValue(""); expect(screen.getByLabelText("Original actor")).toHaveValue("Original");
  fireEvent.change(screen.getByLabelText("Character or role"), { target: { value: "Uncredited role" } });
  fireEvent.change(screen.getByLabelText("Suggested actor"), { target: { value: "Found" } });
  fireEvent.click(await screen.findByRole("button", { name: /Found Actor/ }));
  fireEvent.click(screen.getByRole("button", { name: "Save suggestion" }));
  await screen.findByText("Your Dream Cast suggestion is live.");
  const body = JSON.parse(fetch.mock.calls.find(([, o]) => o.method === "POST")[1].body);
  expect(body.replacement_person_id).toBe(9); expect(body.role).toBe("Uncredited role"); expect(body.nickname).toBe("MyNickname");
});

it("owner controls disable self-voting and require deletion confirmation", async () => {
  const fetch = mock({ owner: true }); mount(); await screen.findByRole("button", { name: "+ Suggest Dream Cast" }); await screen.findByText("Role 1");
  expect(screen.getAllByRole("button", { name: "Like 2" })[0]).toBeDisabled();
  fireEvent.click(screen.getAllByRole("button", { name: "Delete" })[0]);
  expect(fetch.mock.calls.some(([, o]) => o.method === "DELETE")).toBe(false);
  fireEvent.click(screen.getByRole("button", { name: "Confirm deletion" })); await screen.findByText("Suggestion deleted.");
});

it("reports a suggestion with a bounded plain-text explanation", async () => {
  const fetch = mock(); mount(); await screen.findByRole("button", { name: "+ Suggest Dream Cast" }); await screen.findByText("Role 1");
  fireEvent.click(screen.getAllByRole("button", { name: "Report" })[0]);
  fireEvent.change(screen.getByLabelText("Why are you reporting this?"), { target: { value: "Abusive content" } });
  fireEvent.click(screen.getByRole("button", { name: "Submit report" })); await screen.findByText("Report submitted for administrator review.");
  expect(JSON.parse(fetch.mock.calls.find(([url]) => url.endsWith("/reports"))[1].body)).toEqual({ reason: "Abusive content" });
});
