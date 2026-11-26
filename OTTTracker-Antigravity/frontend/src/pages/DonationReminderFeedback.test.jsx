// @vitest-environment jsdom
import React from "react";
import { cleanup, fireEvent, render, screen, within, waitFor, act } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, expect, it, vi } from "vitest";
import { AdminDonationsPage } from "./Donate";

vi.mock("../services/api", () => ({ API: "", userGet: vi.fn() }));
vi.mock("./Admin", () => ({ Nav: () => <nav>Admin navigation</nav> }));
afterEach(() => { cleanup(); vi.unstubAllGlobals(); });
const response = (status, body) => ({ ok: status < 400, status, json: async () => body });
async function setup(post) {
  const fetch = vi.fn((url, options) => options.method === "POST" ? post() : Promise.resolve(response(200, url.includes("overview") ? { items: [{ user_id: 999, display_name: "Mock recipient", email: "mock@example.invalid" }] } : { totals: [], donors: 0, transactions: 0, items: [], total: 0 })));
  vi.stubGlobal("fetch", fetch);
  render(<MemoryRouter><AdminDonationsPage /></MemoryRouter>);
  fireEvent.click(await screen.findByRole("button", { name: "Remind donation" }));
  const section = screen.getByRole("region", { name: "Donation reminders" });
  expect(within(section).getByText("Choose a recipient, then confirm before sending a voluntary reminder.")).toBeInTheDocument();
  fireEvent.click(await screen.findByRole("button", { name: /Mock recipient/ }));
  expect(within(section).getByRole("status")).toHaveTextContent("Confirm the checkbox");
  fireEvent.click(screen.getByRole("checkbox"));
  return { fetch, section, button: screen.getByRole("button", { name: "Send reminder" }) };
}

it("shows immediate local progress, queues once on double click and keeps the result by the controls", async () => {
  let resolve;
  const pending = new Promise(done => { resolve = done; });
  const { fetch, section, button } = await setup(() => pending);
  fireEvent.click(button);
  expect(button).toBeDisabled();
  expect(within(section).getByRole("status")).toHaveTextContent("Queuing reminder");
  fireEvent.click(button);
  fireEvent.submit(button.closest("form"));
  expect(fetch.mock.calls.filter(([, options]) => options.method === "POST")).toHaveLength(1);
  await act(async () => resolve(response(200, { delivery_status: "PENDING" })));
  expect(within(section).getByRole("status")).toHaveTextContent("Donation reminder queued for email delivery.");
  expect(within(section).getByText("Send reminder")).toBeDisabled();
  expect(within(section).queryByText(/email sent/i)).not.toBeInTheDocument();
});

it.each([
  [429, { detail: "Already requested on 04 Oct 2026, 02:21 SGT. Available after 7 days." }, "Already requested on 04 Oct"],
  [429, {}, "Too many reminder attempts"],
  [429, { message: "Rate limit reached. Try later." }, "Rate limit reached"],
  [409, { detail: "The user's email must be verified before sending a reminder." }, "email must be verified"],
  [404, { detail: "Active registered user not found" }, "account is inactive"],
  [401, { detail: "Unauthenticated" }, "admin session has expired"],
  [403, { error: "Administrator access required" }, "admin session has expired"],
  [500, { detail: "Traceback: secret internal exception" }, "Unable to queue the donation reminder"],
  [409, { error: "This user does not have a verified email address." }, "verified email address"],
])("displays safe feedback for HTTP %s near the reminder controls", async (status, body, text) => {
  const { section, button } = await setup(() => Promise.resolve(response(status, body)));
  fireEvent.click(button);
  expect(await within(section).findByRole("alert")).toHaveTextContent(text);
  expect(section).not.toHaveTextContent("secret internal exception");
  expect(button).toBeEnabled();
});

it("handles network failure without exposing browser internals", async () => {
  const { section, button } = await setup(() => Promise.reject(new TypeError("private network internals")));
  fireEvent.click(button);
  expect(await within(section).findByRole("alert")).toHaveTextContent("Delivery status is uncertain");
  expect(section).not.toHaveTextContent("private network internals");
  expect(button).toBeEnabled();
});

it("provides guidance if a form submission lacks confirmation and never posts", async () => {
  const { fetch, section, button } = await setup(() => Promise.resolve(response(200, {})));
  fireEvent.click(screen.getByRole("checkbox"));
  fireEvent.submit(button.closest("form"));
  expect(within(section).getByRole("alert")).toHaveTextContent("Choose a recipient and confirm");
  expect(fetch.mock.calls.some(([, options]) => options.method === "POST")).toBe(false);
});
