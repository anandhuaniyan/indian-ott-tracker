// @vitest-environment jsdom
import React from "react";
import { act, cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import MovieCollection from "./MovieCollection";

afterEach(() => { cleanup(); vi.unstubAllGlobals(); });

function viewport(mobile) {
  const query = { matches: mobile, addEventListener: vi.fn(), removeEventListener: vi.fn() };
  vi.stubGlobal("matchMedia", vi.fn(() => query));
  return query;
}

function collection(title, count) {
  const items = Array.from({ length: count }, (_, id) => ({ id }));
  return <MovieCollection title={title} items={items}>{visible => visible.map(item =>
    <img key={item.id} src={`/image-${item.id}.jpg`} alt={`${title} ${item.id}`} loading="lazy" />,
  )}</MovieCollection>;
}

for (const mobile of [false, true]) {
  const limit = mobile ? 4 : 8;
  for (const title of ["Cast", "Crew", "Pictures"]) {
    it(`${title}: ${mobile ? "mobile" : "desktop"} previews ${limit}, expands large lists, and collapses`, () => {
      viewport(mobile);
      render(collection(title, 200));
      const section = screen.getByRole("region", { name: title });
      expect(within(section).getAllByRole("img")).toHaveLength(limit);
      const button = screen.getByRole("button", { name: `View More ${title}` });
      expect(button).toHaveAttribute("aria-expanded", "false");
      expect(document.getElementById(button.getAttribute("aria-controls"))).toContainElement(within(section).getAllByRole("img")[0]);
      fireEvent.click(button);
      expect(within(section).getAllByRole("img")).toHaveLength(200);
      expect(button).toHaveAccessibleName("Show Less");
      expect(button).toHaveAttribute("aria-expanded", "true");
      fireEvent.click(button);
      expect(within(section).getAllByRole("img")).toHaveLength(limit);
      expect(button).toHaveAccessibleName(`View More ${title}`);
    });
    for (const count of [0, limit - 1, limit]) {
      it(`${title}: ${mobile ? "mobile" : "desktop"} does not offer expansion for ${count} items`, () => {
        viewport(mobile);
        render(collection(title, count));
        expect(screen.queryAllByRole("img")).toHaveLength(count);
        expect(screen.queryByRole("button")).not.toBeInTheDocument();
        if (!count) expect(screen.queryByRole("region")).not.toBeInTheDocument();
      });
    }
  }
}

it("updates the collapsed preview at the breakpoint and removes the resize subscription", () => {
  const query = viewport(false);
  const { unmount } = render(collection("Cast", 12));
  expect(screen.getAllByRole("img")).toHaveLength(8);
  query.matches = true;
  const update = query.addEventListener.mock.calls[0][1];
  // MediaQueryList changes, rather than every resize, drive preview updates.
  act(() => update());
  expect(screen.getAllByRole("img")).toHaveLength(4);
  unmount();
  expect(query.removeEventListener).toHaveBeenCalledWith("change", update);
});
