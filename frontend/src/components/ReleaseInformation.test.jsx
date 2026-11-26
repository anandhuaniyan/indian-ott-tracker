// @vitest-environment jsdom
import React from "react";
import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, expect, it } from "vitest";
import ReleaseInformation from "./ReleaseInformation";

afterEach(cleanup);

for (const count of [0, 3, 5, 6, 120]) {
  it(`preserves all ${count} ordered release records while previewing at most five`, () => {
    const entries = Array.from({ length: count }, (_, index) => ({
      country: "IN", date: `2026-10-${String(index + 1).padStart(2, "0")}`,
      type: "Theatrical", certification: index % 2 ? "" : "PG",
      note: index % 2 ? "" : `Details ${index}`,
    }));
    const original = JSON.stringify(entries);
    const text = item => `${item.country}: ${item.date} · ${item.type}${item.certification ? ` · ${item.certification}` : ""}${item.note ? ` · ${item.note}` : ""}`;
    render(<ReleaseInformation entries={entries} />);
    const section = screen.getByRole("region", { name: "Release information" });
    const paragraphs = () => [...section.querySelectorAll("p")].map(p => p.textContent);
    expect(paragraphs()).toEqual(entries.slice(0, 5).map(text));
    expect(within(section).getByRole("heading")).toBeVisible();
    if (count <= 5) {
      expect(within(section).queryByRole("button")).not.toBeInTheDocument();
    } else {
      const button = within(section).getByRole("button", { name: "View More" });
      expect(button).toHaveAttribute("aria-expanded", "false");
      expect(document.getElementById(button.getAttribute("aria-controls"))).toContainElement(section.querySelector("p"));
      expect(button.parentElement).toHaveClass("movie-collection-controls");
      fireEvent.click(button);
      expect(paragraphs()).toEqual(entries.map(text));
      expect(button).toHaveTextContent("Show Less");
      expect(button).toHaveAttribute("aria-expanded", "true");
      expect(within(section).getByRole("heading")).toBeVisible();
      fireEvent.click(button);
      expect(paragraphs()).toEqual(entries.slice(0, 5).map(text));
      expect(button).toHaveTextContent("View More");
      expect(within(section).getByRole("heading")).toBeVisible();
    }
    expect(JSON.stringify(entries)).toBe(original);
  });
}
