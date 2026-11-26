// @vitest-environment jsdom
import React from "react";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, beforeEach, expect, it, vi } from "vitest";
import { AdminDonationsPage, DonatePage, donationMoney } from "./Donate";

const userGet = vi.fn();
vi.mock("../services/api", () => ({ API: "", userGet: (...args) => userGet(...args) }));
vi.mock("./Admin", () => ({ Nav: () => <nav>Admin navigation</nav> }));
beforeEach(() => { userGet.mockReset(); });
afterEach(() => { cleanup(); vi.unstubAllGlobals(); });
const renderPage = page => render(<MemoryRouter>{page}</MemoryRouter>);

it("formats SGD consistently", () => {
  expect(donationMoney("10.00")).toBe("S$10.00");
  expect(donationMoney("1250.00", "SGD")).toBe("S$1,250.00");
  expect(donationMoney("12.34", "USD")).toBe("USD 12.34");
});
it("offers public PayNow and optional login", async () => {
  userGet.mockImplementation(path => path.endsWith("/config") ? Promise.resolve({ configured: true, qr_url: "/media/qr.png", recipient_label: "Operator", instructions: "Scan using your banking app." }) : Promise.reject(Object.assign(new Error("Unauthenticated"), { status: 401 })));
  renderPage(<DonatePage />);
  expect(screen.getByRole("heading", { name: "Support OTTTracker" })).toBeInTheDocument();
  expect(await screen.findByRole("img", { name: /PayNow donation QR code/ })).toHaveAttribute("src", "/media/qr.png");
  expect(screen.getByRole("heading", { name: "Support OTTTracker via PayNow" })).toBeInTheDocument();
  expect(screen.queryByText("Operator")).not.toBeInTheDocument();
  expect(screen.getByText(/enter the amount you would like to donate/)).toBeInTheDocument();
  expect(await screen.findByRole("link", { name: "Log in" })).toHaveAttribute("href", "/login?returnTo=%2Fdonate");
  expect(screen.queryByRole("heading", { name: "Your support" })).not.toBeInTheDocument();
  expect(screen.queryByRole("button", { name: "I have donated" })).not.toBeInTheDocument();
});
it("shows setup notice when no QR exists", async () => {
  userGet.mockImplementation(path => Promise.resolve(path.endsWith("/config") ? { configured: false } : { totals: [], donation_count: 0, items: [], total: 0 }));
  renderPage(<DonatePage />);
  expect(await screen.findByText(/PayNow donations are not available yet/)).toBeInTheDocument();
});
it("loads the donation static asset from the frontend origin", async () => {
  userGet.mockImplementation(path => path.endsWith("/config") ? Promise.resolve({ configured: true, qr_url: "/donations/paynow-qr.png", recipient_label: "Private name" }) : Promise.reject(Object.assign(new Error("Unauthenticated"), { status: 401 })));
  renderPage(<DonatePage />);
  expect(await screen.findByRole("img", { name: /PayNow donation QR code/ })).toHaveAttribute("src", "/donations/paynow-qr.png");
  expect(screen.queryByText("Private name")).not.toBeInTheDocument();
});
it("renders private history and clears it after logout", async () => {
  const data = { totals: [{ currency: "SGD", amount: "100.30" }], donation_count: 3, total: 3, page_size: 25, items: [{ amount: "50.00", currency: "SGD", payment_date: "2026-10-01T00:00:00+08:00", payment_method: "PayNow", status: "CONFIRMED", admin_note: "never-render" }] };
  userGet.mockImplementation(path => Promise.resolve(path.endsWith("/config") ? { configured: false } : data));
  renderPage(<DonatePage />);
  expect(await screen.findByText("S$100.30")).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "I have donated" })).toBeInTheDocument();
  expect(screen.getByText("S$50.00")).toBeInTheDocument();
  expect(screen.queryByText("never-render")).not.toBeInTheDocument();
  userGet.mockRejectedValue(Object.assign(new Error("Unauthenticated"), { status: 401 }));
  fireEvent(window, new Event("user-auth-changed"));
  await waitFor(() => expect(screen.queryByText("S$100.30")).not.toBeInTheDocument());
  expect(screen.queryByRole("button", { name: "I have donated" })).not.toBeInTheDocument();
});
it("admin confirms one selected recipient before queuing a voluntary reminder", async () => {
  const fetch = vi.fn(async (url, options) => ({ ok: true, json: async () => url.includes("overview") ? { items: [{ user_id: 7, display_name: "Anandhu", email: "anandhu@example.com" }] } : options.method === "POST" ? { delivery_status: "PENDING" } : { totals: [], donors: 0, transactions: 0, total: 0, items: [] } }));
  vi.stubGlobal("fetch", fetch);
  renderPage(<AdminDonationsPage />);
  fireEvent.click(await screen.findByRole("button", { name: "Remind donation" }));
  expect(screen.getByRole("button", { name: "Send reminder" })).toBeDisabled();
  fireEvent.click(await screen.findByRole("button", { name: /Anandhu.*anandhu@example.com/ }));
  expect(screen.getByRole("button", { name: "Send reminder" })).toBeDisabled();
  fireEvent.click(screen.getByRole("checkbox", { name: /Send this user a voluntary donation reminder/ }));
  fireEvent.click(screen.getByRole("button", { name: "Send reminder" }));
  expect(await screen.findByText("Donation reminder queued for email delivery.")).toBeInTheDocument();
  const posts = fetch.mock.calls.filter(([, options]) => options.method === "POST");
  expect(posts).toHaveLength(1);
  expect(posts[0][0]).toBe("/api/v1/admin/support/users/7/donation-reminder");
});
it("shows private reports separately and preselects their verified account for manual recording", async () => {
  vi.stubGlobal("fetch", vi.fn(async url => ({ ok: true, json: async () => url.includes("donation-reports") ? { total: 1, items: [{ request_id: "DON-test", status: "NEW", note: "Paid today", has_screenshot: true, user: { user_id: 7, display_name: "Anandhu", email: "anandhu@example.com" } }] } : { totals: [], donors: 0, transactions: 0, total: 0, items: [] } })));
  renderPage(<AdminDonationsPage />);
  expect(await screen.findByText("Paid today")).toBeInTheDocument();
  expect(screen.getByRole("link", { name: "Review report" })).toHaveAttribute("href", "/admin/contact-requests/DON-test");
  fireEvent.click(screen.getByRole("button", { name: "Add donation for this user" }));
  expect(screen.getByText(/Selected:/)).toHaveTextContent("Anandhu");
  expect(screen.getByLabelText("Amount")).toHaveValue(null);
});
it.each([
  "The user's email must be verified before sending a reminder.",
  "A donation reminder was already requested for this user on 04 Oct 2026, 02:21 SGT.",
  "Rate limit reached. Try again later.",
  "Email delivery is not configured.",
])("shows reminder rejection clearly: %s", async detail => {
  vi.stubGlobal("fetch", vi.fn(async (url, options) => ({ ok: options.method !== "POST", status: options.method === "POST" ? 429 : 200, json: async () => options.method === "POST" ? { detail } : url.includes("overview") ? { items: [{ user_id: 7, display_name: "Test user", email: "test@example.invalid" }] } : { totals: [], donors: 0, transactions: 0, total: 0, items: [] } })));
  renderPage(<AdminDonationsPage />);
  fireEvent.click(await screen.findByRole("button", { name: "Remind donation" }));
  fireEvent.click(await screen.findByRole("button", { name: /Test user.*test@example.invalid/ }));
  fireEvent.click(screen.getByRole("checkbox", { name: /Send this user a voluntary donation reminder/ }));
  fireEvent.click(screen.getByRole("button", { name: "Send reminder" }));
  expect(await screen.findByRole("alert")).toHaveTextContent(detail);
  expect(screen.getByRole("button", { name: "Send reminder" })).toBeEnabled();
});
it("admin searches users and records a dated donation", async () => {
  const fetch = vi.fn(async (url, options) => ({ ok: true, json: async () => url.includes("overview") ? { items: [{ user_id: 7, display_name: "Anandhu", email: "anandhu@example.com" }] } : options.method === "POST" ? {} : { totals: [{ amount: "100.00", currency: "SGD" }], donors: 1, transactions: 3, total: 0, items: [] } }));
  vi.stubGlobal("fetch", fetch);
  renderPage(<AdminDonationsPage />);
  expect(await screen.findByText("S$100.00")).toBeInTheDocument();
  fireEvent.click(screen.getByRole("button", { name: "+ Add Donation" }));
  fireEvent.change(screen.getByLabelText("Search user by email or display name"), { target: { value: "anandhu" } });
  fireEvent.click(await screen.findByRole("button", { name: /Anandhu.*anandhu@example.com/ }));
  fireEvent.change(screen.getByLabelText("Amount"), { target: { value: "50.00" } });
  fireEvent.change(screen.getByLabelText("Donation date"), { target: { value: "2026-10-01" } });
  fireEvent.change(screen.getByLabelText("Private admin note (optional)"), { target: { value: "Private note" } });
  fireEvent.click(screen.getByRole("button", { name: "Save Donation" }));
  expect(await screen.findByText("Donation recorded.")).toBeInTheDocument();
  const call = fetch.mock.calls.find(([, options]) => options.method === "POST");
  expect(call[0]).toBe("/api/v1/admin/support/users/7/contributions");
  expect(JSON.parse(call[1].body)).toMatchObject({ amount: "50.00", payment_date: "2026-10-01T00:00:00+08:00", admin_note: "Private note" });
});
