// @vitest-environment jsdom
import { beforeEach, describe, expect, it, vi } from "vitest";
import {
  cleanProfile,
  mergeRun,
  profileSummary,
  dailySeed,
  readProfile,
  recordRun,
} from "./progress";
beforeEach(() => {
  localStorage.clear();
  vi.restoreAllMocks();
});
describe("local arcade passport", () => {
  it("rejects malformed storage without blocking play", () => {
    localStorage.setItem("otttracker.arcade.progress.v1", "{broken");
    expect(readProfile()).toEqual(cleanProfile(null));
    const clean = cleanProfile({
      version: 1,
      games: { snake: { runs: -3, best: Infinity, medals: 50 } },
      favorites: ["snake", "snake", "bogus"],
    });
    expect(clean.games.snake).toMatchObject({ runs: 0, best: 0, medals: 3 });
    expect(clean.favorites).toEqual(["snake"]);
  });
  it("counts a finished run once and retains best medals", () => {
    const run = {
      id: "one",
      score: 500,
      medals: 2,
      variant: "remix",
      seconds: 12,
    };
    let p = mergeRun(null, "snake", run);
    p = mergeRun(p, "snake", run);
    expect(p.games.snake.runs).toBe(1);
    p = mergeRun(p, "snake", { ...run, id: "two", score: 10, medals: 1 });
    expect(p.games.snake).toMatchObject({
      runs: 2,
      best: 500,
      medals: 2,
      seconds: 24,
    });
    expect(profileSummary(p).xp).toBe(225);
  });
  it("does not grant mastery medals for Classic and separates daily records", () => {
    let p = mergeRun(null, "snake", {
      id: "a",
      score: 999,
      medals: 3,
      variant: "classic",
    });
    expect(p.games.snake.medals).toBe(0);
    p = mergeRun(p, "snake", {
      id: "b",
      score: 100,
      variant: "daily",
      day: "2026-10-02",
    });
    p = mergeRun(p, "snake", {
      id: "c",
      score: 20,
      variant: "daily",
      day: "2026-10-02",
    });
    expect(p.games.snake.daily["2026-10-02"]).toBe(100);
    expect(p.games.snake.best).toBe(999);
  });
  it("survives browser storage denial", () => {
    vi.spyOn(Storage.prototype, "setItem").mockImplementation(() => {
      throw new Error("denied");
    });
    expect(
      recordRun("snake", { id: "x", score: 10, variant: "remix" }).saved,
    ).toBe(false);
  });
  it("derives stable game-specific and date-specific challenge seeds", () => {
    expect(dailySeed("snake", "2026-10-02")).toBe(
      dailySeed("snake", "2026-10-02"),
    );
    expect(dailySeed("snake", "2026-10-02")).not.toBe(
      dailySeed("snake", "2026-10-03"),
    );
    expect(dailySeed("snake", "2026-10-02")).not.toBe(
      dailySeed("movie-rush", "2026-10-02"),
    );
  });
});
