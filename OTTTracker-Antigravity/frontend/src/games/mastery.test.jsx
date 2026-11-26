// @vitest-environment jsdom
import { describe, it, expect, vi } from "vitest";
import { createGameEngine, ENGINES } from "./ArcadeGame";
import { drawMastery, MASTER_RULES } from "./mastery";
import { useAbility } from "./remix";

describe("mastery challenges", () => {
  it("documents every engine", () =>
    expect(Object.keys(MASTER_RULES).sort()).toEqual(
      Object.keys(ENGINES).sort(),
    ));
  for (const key of Object.keys(ENGINES)) {
    it(`${key}: daily runs reproduce gameplay and safely render mastery`, () => {
      const a = createGameEngine(key, "daily", "2026-10-02"),
        b = createGameEngine(key, "daily", "2026-10-02");
      const gradient = { addColorStop: vi.fn() };
      const c = new Proxy(
        {
          createLinearGradient: () => gradient,
          createRadialGradient: () => gradient,
        },
        { get: (o, k) => (k in o ? o[k] : vi.fn()) },
      );
      for (let i = 0; i < 120; i++) {
        if (!a.over && !a.complete) a.update(1 / 60);
        if (!b.over && !b.complete) b.update(1 / 60);
      }
      const before = JSON.stringify(a);
      a.draw(c);
      drawMastery(c, a, key);
      expect(a.score).toBe(b.score);
      expect(JSON.stringify(a)).toBe(before);
      expect(a.rng()).toBe(b.rng());
      expect(Number.isFinite(a.score)).toBe(true);
      expect(createGameEngine(key).mastery).toBeUndefined();
    });
  }
  it("daily maze and sort layouts change by day", () => {
    for (const [key, field] of [
      ["laser-maze", "grid"],
      ["color-sort", "tubes"],
    ]) {
      expect(createGameEngine(key, "daily", "2026-10-02")[field]).not.toEqual(
        createGameEngine(key, "daily", "2026-10-03")[field],
      );
    }
  });
  it("garden rocks kill the snake and never contain food", () => {
    const m = createGameEngine("snake", "remix");
    m.food = 52;
    m.update(0);
    expect(m.mastery.rocks.has(m.food)).toBe(false);
    m.body = [51, 50, 49];
    m.tick = 0;
    m.update(0.23);
    expect(m.over).toBe(true);
  });
  it("reverse memory accepts only the reversed sequence", () => {
    const m = createGameEngine("memory-blitz", "remix");
    m.sequence = [0, 1, 2];
    m.phase = "repeat";
    m.mastery.reverse = true;
    for (const n of [2, 1, 0]) m.action("cell:" + n);
    expect(m.over).toBe(false);
    expect(m.complete).toBe(true);
    expect(m.score).toBe(300);
  });
  it("prism shots occur exactly every sixth successful shot", () => {
    const m = createGameEngine("bubble-shooter", "remix");
    m.shots = 5;
    m.action("shoot");
    expect(m.projectile.prism).toBe(true);
    expect(m.projectile.banks).toBe(0);
  });
  it("precision streaks reward correct cells but reset on mistakes", () => {
    const m = createGameEngine("pixel-art", "remix");
    for (let i = 0; i < 10; i++) {
      m.paint = m.pattern.cells[i];
      m.paintCell(i);
    }
    expect(m.mastery.chain).toBe(10);
    expect(m.score).toBe(50);
    m.paint = (m.pattern.cells[10] + 1) % 5;
    m.paintCell(10);
    expect(m.mastery.chain).toBe(0);
  });
  it("crop rotation gives the promised bonus only after a different harvest", () => {
    const m = createGameEngine("farm-build", "remix");
    m.crop = 0;
    m.work(0);
    m.plots[0].growth = 1;
    m.work(0);
    m.crop = 1;
    m.work(0);
    m.plots[0].growth = 1;
    const before = m.coins;
    m.work(0);
    expect(m.coins - before).toBe(21);
    expect(m.mastery.lastCrops[0]).toBe(1);
  });
  it("a relic is optional, collectible once and expires", () => {
    const m = createGameEngine("laser-maze", "remix");
    m.player = m.mastery.relic;
    m.update(0);
    expect(m.score).toBe(250);
    m.update(0);
    expect(m.score).toBe(250);
    m.nextLevel();
    m.mastery.relicTime = 0;
    m.player = m.mastery.relic;
    m.update(0);
    expect(m.score).toBe(250);
  });
  it("featured meteor campaign spawns its boss at the sector boundary", () => {
    const m = createGameEngine("meteor-defender", "remix");
    m.level = 3;
    m.spawned = m.quota;
    m.update(0);
    const boss = m.meteors.find((o) => o.boss);
    expect(boss.hp).toBe(36);
    boss.hp = 1;
    boss.y = 200;
    m.shots.push({ x: 240, y: 148, vx: 0, vy: 0, damage: 2, life: 1 });
    m.update(0);
    expect(m.score).toBe(500);
  });
  it("eliminated film answers cannot be selected", () => {
    const m = createGameEngine("cine-guess", "remix");
    useAbility(m);
    const eliminated = m.options.findIndex((o) => o.eliminated),
      before = m.score;
    m.action("option:" + eliminated);
    expect(m.score).toBe(before);
    expect(m.over).toBe(false);
  });
});
