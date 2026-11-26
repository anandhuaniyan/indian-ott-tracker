// @vitest-environment jsdom
import React from "react";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";
import Games, { GAME_CARDS } from "./Games";

const catalogue = vi.fn();
vi.mock("../games/gameApi", () => ({
  gameApi: { catalogue: (...args) => catalogue(...args) },
}));
vi.mock("../components/Seo", () => ({ default: () => null }));

describe("Games landing", () => {
  beforeEach(() =>
    catalogue.mockResolvedValue({
      games: GAME_CARDS.map(([key]) => ({
        key,
        top_scorer:
          key === "snake" ? { player: "Anandhu", score: 12450 } : null,
      })),
    }),
  );
  it("renders solo and multiplayer cards without assuming Remix support", async () => {
    render(
      <MemoryRouter>
        <Games />
      </MemoryRouter>,
    );
    expect(screen.getAllByRole("link", { name: /^Play / })).toHaveLength(25);
    expect(screen.getAllByText("MULTIPLAYER / Room-based play")).toHaveLength(
      5,
    );
    expect(screen.getByText(/GAMES BETA/)).toBeInTheDocument();
    expect(await screen.findByText("Anandhu — 12,450")).toBeInTheDocument();
    expect(screen.getAllByText("No scores yet")).toHaveLength(22);
    expect(screen.getByText("SOLO + MULTIPLAYER / Unranked")).toBeInTheDocument();
  });
});
