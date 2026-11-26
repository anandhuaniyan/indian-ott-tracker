// @vitest-environment jsdom
import React from "react";
import { render } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import GameArt from "./GameArt";
import { GAME_BY_KEY } from "./catalogue";

describe("premium multiplayer catalogue artwork", () => {
  it.each(["property-empire", "five-lines", "color-clash", "reverse-chaos"])("renders scalable decorative art for %s", (key) => {
    const { container } = render(<GameArt game={GAME_BY_KEY[key]} />);
    const svg = container.querySelector("svg");
    expect(svg).toHaveAttribute("viewBox", "0 0 330 265");
    expect(svg).toHaveAttribute("aria-hidden", "true");
    expect(svg).toHaveAttribute("focusable", "false");
    expect(svg).toHaveAttribute("data-game-art", key);
    expect(container.querySelectorAll("animate, foreignObject")).toHaveLength(0);
  });

  it("keeps definition IDs unique even for duplicate game instances", () => {
    const { container } = render(<><GameArt game={GAME_BY_KEY["color-clash"]} /><GameArt game={GAME_BY_KEY["color-clash"]} /></>);
    const ids = [...container.querySelectorAll("[id]")].map((node) => node.id);
    expect(new Set(ids).size).toBe(ids.length);
    for (const node of container.querySelectorAll("[fill], [stroke], [clip-path]")) {
      for (const attribute of ["fill", "stroke", "clip-path"]) {
        const value = node.getAttribute(attribute);
        if (value?.startsWith("url(#")) expect(ids).toContain(value.slice(5, -1));
      }
    }
  });

  it("reuses the original city asset without requesting external imagery", () => {
    const { container } = render(<GameArt game={GAME_BY_KEY["property-empire"]} />);
    expect(container.querySelector("image")).toHaveAttribute("href", "/games/multiplayer/property-city-v2.png");
  });

  it("gives the two card games distinct scenes and drawn action symbols", () => {
    const { container: normal } = render(<GameArt game={GAME_BY_KEY["color-clash"]} />);
    const { container: chaos } = render(<GameArt game={GAME_BY_KEY["reverse-chaos"]} />);
    expect(normal.innerHTML).not.toBe(chaos.innerHTML);
    expect(chaos.querySelectorAll("text")).toHaveLength(0);
    expect(chaos.querySelectorAll("path").length).toBeGreaterThan(20);
  });

  it("does not replace the existing arcade art", () => {
    const { container } = render(<GameArt game={GAME_BY_KEY["movie-rush"]} />);
    expect(container.querySelector("svg")).not.toHaveAttribute("data-game-art");
  });
});
