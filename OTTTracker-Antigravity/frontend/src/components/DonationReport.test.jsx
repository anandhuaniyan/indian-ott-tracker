// @vitest-environment jsdom
import React from "react";
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import DonationReport from "./DonationReport";
vi.mock("../services/api", () => ({ API: "" }));
afterEach(() => { cleanup(); vi.unstubAllGlobals(); });

it("reports without a screenshot using the signed-in session", async () => {
  const fetch = vi.fn(async () => ({ ok: true, json: async () => ({ request_id: "DON-test" }) }));
  vi.stubGlobal("fetch", fetch);
  render(<DonationReport />);
  fireEvent.click(screen.getByRole("button", { name: "I have donated" }));
  fireEvent.change(screen.getByLabelText("Note (optional)"), { target: { value: "Paid today" } });
  fireEvent.click(screen.getByRole("button", { name: "I have donated" }));
  expect(await screen.findByRole("status")).toHaveTextContent("saved for administrator review");
  const [url, options] = fetch.mock.calls[0];
  expect(url).toBe("/api/v1/support/donations/reports");
  expect(options.credentials).toBe("include");
  expect(options.body.get("note")).toBe("Paid today");
  expect(options.body.has("screenshot")).toBe(false);
  expect(options.body.get("submission_id")).toMatch(/^[a-f0-9-]{36}$/);
  expect(options.headers).toBeUndefined();
});

it("keeps the submission identity on a failed request so retry does not duplicate the report", async () => {
  const fetch = vi.fn().mockResolvedValueOnce({ ok: false, json: async () => ({ detail: "Please try again" }) }).mockResolvedValueOnce({ ok: true, json: async () => ({}) });
  vi.stubGlobal("fetch", fetch);
  render(<DonationReport />);
  fireEvent.click(screen.getByRole("button", { name: "I have donated" }));
  fireEvent.click(screen.getByRole("button", { name: "I have donated" }));
  expect(await screen.findByRole("alert")).toHaveTextContent("Please try again");
  fireEvent.click(screen.getByRole("button", { name: "I have donated" }));
  await screen.findByRole("status");
  expect(fetch.mock.calls[0][1].body.get("submission_id")).toBe(fetch.mock.calls[1][1].body.get("submission_id"));
});
