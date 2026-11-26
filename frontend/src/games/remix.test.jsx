// @vitest-environment jsdom
import { describe, it, expect, vi } from "vitest";
import { ENGINES } from "./ArcadeGame";
import { REMIX, enableRemix, useAbility, remixProgress } from "./remix";
import { seeded, Engine } from "./engine";
import { pixelPattern } from "./puzzleEngines";
import { paintRemix } from "./scenery";

const make = (key) => enableRemix(new ENGINES[key](seeded(42)), key);
describe("19-game expansion", () => {
  it("has a distinct challenge and ability for every game", () => {
    expect(Object.keys(REMIX).sort()).toEqual(Object.keys(ENGINES).sort());
    expect(new Set(Object.values(REMIX).map((v) => v.title)).size).toBe(19);
  });
  for (const key of Object.keys(ENGINES))
    it(`${key}: renders Classic and Remix without mutating simulation`, () => {
      const gradient = { addColorStop: vi.fn() };
      const c = new Proxy(
        {
          createLinearGradient: () => gradient,
          createRadialGradient: () => gradient,
        },
        { get: (o, k) => (k in o ? o[k] : vi.fn()) },
      );
      for (const m of [new ENGINES[key](seeded(42)), make(key)]) {
        c.gameTheme = key;
        c.sceneTime = 0;
        const before = m.score;
        m.draw(c);
        paintRemix(c, m);
        m.effects(c, false);
        expect(m.score).toBe(before);
        m.update(1 / 60);
        expect(Number.isFinite(m.score)).toBe(true);
        if (m.remix)
          expect(remixProgress(m).progress).toBeGreaterThanOrEqual(0);
      }
    });
  it("does not consume gameplay RNG for visual particles", () => {
    const a = new Engine(seeded(7)),
      b = new Engine(seeded(7));
    a.burst(0, 0);
    expect(a.rng()).toBe(b.rng());
  });
  it("rain accelerates planted crops and is charge/cooldown limited", () => {
    const m = make("farm-build");
    m.work(0);
    expect(useAbility(m)).toBe(true);
    expect(useAbility(m)).toBe(false);
    m.update(1);
    expect(m.plots[0].growth).toBeCloseTo(0.25);
    expect(m.remix.uses).toBe(2);
  });
  it("swaps only to a bubble color on the board, never during flight", () => {
    const m = make("bubble-shooter"),
      old = m.next;
    expect(useAbility(m)).toBe(true);
    expect(m.next).not.toBe(old);
    m.action("shoot");
    expect(useAbility(m)).toBe(false);
  });
  it("fruit reserve can swap only once between drops", () => {
    const m = make("fruit-merge"),
      old = m.next;
    expect(useAbility(m)).toBe(true);
    expect(m.remix.reserve).toBe(old);
    expect(useAbility(m)).toBe(false);
    m.action("drop");
    m.cool = 0;
    expect(useAbility(m)).toBe(true);
    expect(m.next).toBe(old);
  });
  it("sort hint returns a legal, distinct source and destination", () => {
    const m = make("color-sort");
    expect(useAbility(m)).toBe(true);
    const [a, b] = m.remix.highlight;
    expect(a).not.toBe(b);
    expect(m.tubes[a].length).toBeGreaterThan(0);
    expect(m.tubes[b].length).toBeLessThan(4);
    expect(!m.tubes[b].length || m.tubes[a].at(-1) === m.tubes[b].at(-1)).toBe(
      true,
    );
  });
  it("ignores keyboard tube numbers that do not exist on the current board", () => {
    const m = new ENGINES["color-sort"](seeded(42));
    expect(() => m.action("8")).not.toThrow();
    expect(m.selected).toBeNull();
  });
  it("flood paint fills only a connected region of the current color", () => {
    const m = make("pixel-art");
    m.paint = 0;
    expect(useAbility(m)).toBe(true);
    expect(m.filled.size).toBeGreaterThan(1);
    expect([...m.filled].every((i) => m.pattern.cells[i] === 0)).toBe(true);
    expect(m.mistakes).toBe(0);
  });
  it("studio artwork is original 16×16 content, not doubled 8×8 cells", () => {
    for (let l = 7; l <= 9; l++) {
      const p = pixelPattern(l);
      expect(p.width).toBe(16);
      expect(p.cells).toHaveLength(256);
      expect(p.cells.some((v, i) => i % 2 === 0 && p.cells[i + 1] !== v)).toBe(
        true,
      );
      expect(p.cells.every((v) => v >= 0 && v <= 4)).toBe(true);
    }
  });
  it("vault survey cannot highlight locked chamber blocks", () => {
    const m = make("block-key");
    expect(useAbility(m)).toBe(true);
    expect(m.remix.highlight.every((i) => i % 8 < 3)).toBe(true);
  });
  it("focus time slows Snake without changing wall collision or adding points", () => {
    const m = make("snake");
    useAbility(m);
    const head = m.body[0];
    m.update(0.23);
    expect(m.body[0]).toBe(head);
    expect(m.score).toBe(0);
    m.remix.active = 0;
    m.body = [143, 142, 141];
    m.update(0.23);
    expect(m.over).toBe(true);
  });
  for (const [key, field, safe] of [
    ["neon-lane", "items", { gem: true }],
    ["orbit-escape", "objects", { bad: false }],
    ["meteor-defender", "meteors", null],
    ["gravity-flip", "hazards", null],
  ]) {
    it(`${key}: clears hazards without awarding score`, () => {
      const m = make(key);
      m[field] = safe ? [safe, { bad: true, gem: false }] : [{}];
      expect(useAbility(m)).toBe(true);
      expect(m[field]).toEqual(safe ? [safe] : []);
      expect(m.score).toBe(0);
    });
  }
  it("stabilizer slows the moving floor", () => {
    const m = make("tower-drop"),
      x = m.moving.x;
    useAbility(m);
    m.update(0.1);
    expect(m.moving.x - x).toBeCloseTo(94 * 0.045);
  });
  it("movie magnet attracts rewards, never bombs", () => {
    const m = make("movie-rush");
    m.items = [
      { x: 50, y: 150, bomb: false },
      { x: 50, y: 150, bomb: true },
    ];
    useAbility(m);
    m.update(0.1);
    expect(m.items[0].x).toBeGreaterThan(50);
    expect(m.items[1].x).toBe(50);
  });
  it("survey lasts for one crossing and crossing counts only once", () => {
    const m = make("bridge-runner");
    useAbility(m);
    m.phase = "walk";
    m.length = 125;
    m.walker = 232;
    m.update(0.1);
    expect(m.phase).toBe("settle");
    expect(m.remix.total).toBe(1);
    expect(m.remix.active).toBe(0);
    m.update(0.1);
    expect(m.remix.total).toBe(1);
  });
  it("time capsule restores only the current question timer", () => {
    const m = make("color-rush");
    m.left = 0.1;
    const answer = m.answer;
    useAbility(m);
    expect(m.left).toBe(m.limit);
    expect(m.answer).toBe(answer);
    expect(m.score).toBe(0);
  });
  it("memory replay preserves sequence and resets partial input", () => {
    const m = make("memory-blitz");
    m.phase = "repeat";
    m.input = 1;
    const seq = [...m.sequence];
    useAbility(m);
    expect(m.phase).toBe("watch");
    expect(m.input).toBe(0);
    expect(m.sequence).toEqual(seq);
    expect(m.size).toBe(3);
  });
  it("number reserve cannot swap mid-drop and does not reset timer", () => {
    const m = make("number-merge-rush");
    m.timer = 0.7;
    useAbility(m);
    expect(m.timer).toBe(0.7);
    expect(useAbility(m)).toBe(false);
    m.drop();
    expect(useAbility(m)).toBe(false);
    m.update(1);
    expect(m.remix.held).toBe(false);
  });
  it("EMP suspends every beam, preserves clock, then restores danger", () => {
    const m = make("laser-maze");
    m.preview = 0;
    m.player = m.lasers.at(-1);
    m.clock = 3.8;
    useAbility(m);
    const clock = m.clock;
    m.update(0.1);
    expect(m.over).toBe(false);
    expect(m.clock).toBeCloseTo(clock);
    m.remix.active = 0;
    m.update(0.1);
    expect(m.empActive).toBe(false);
  });
  it("medals retain the best streak and abilities stop after the run", () => {
    const m = make("movie-rush");
    m.combo = 25;
    m.update(0.01);
    m.combo = 0;
    expect(remixProgress(m).medals).toBe(3);
    m.over = true;
    expect(useAbility(m)).toBe(false);
  });
});
