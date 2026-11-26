// @vitest-environment jsdom
import { describe, it, expect } from "vitest";
import { PremiereEngine, SiegeEngine } from "./featuredEngines";
import { seeded } from "./engine";
import { useAbility } from "./remix";

// Deterministic control-policy checks are a fairness guard, not a substitute for human playtesting.
describe("complete campaign simulations", () => {
  for (const seed of [1, 42, 2026]) {
    it(`Movie Rush seed ${seed}: all three acts can be completed with normal movement`, () => {
      const m = new PremiereEngine(seeded(seed));
      for (let frame = 0; frame < 60 * 125 && !m.over; frame++) {
        if (m.complete) {
          m.chooseUpgrade("repair");
          m.nextLevel();
        }
        const next = m.items
          .filter((o) => o.kind !== "bomb" && o.y < 535)
          .sort((a, b) => b.y - a.y)[0];
        const threat = m.items.find(
          (o) =>
            o.kind === "bomb" &&
            o.y > 440 &&
            Math.abs(o.x - (next?.x ?? m.x)) < 60,
        );
        const target = threat ? (threat.x < 240 ? 430 : 50) : (next?.x ?? 240);
        m.pointer("down", target);
        m.update(1 / 60);
      }
      expect(m.won).toBe(true);
      expect(m.caught).toBeGreaterThan(30);
      expect(m.score).toBeGreaterThan(1000);
    });
    it(`Meteor Defender seed ${seed}: nine waves and all bosses are beatable`, () => {
      const m = new SiegeEngine(seeded(seed));
      for (let frame = 0; frame < 60 * 500 && !m.over; frame++) {
        if (m.complete) {
          m.chooseUpgrade(
            m.lives <= 3
              ? "repair"
              : m.power < 3
                ? "power"
                : m.cooling < 3
                  ? "cooling"
                  : "repair",
          );
          m.nextLevel();
        }
        const enemy = [...m.meteors].sort((a, b) => b.y - a.y)[0];
        if (enemy) {
          const travel = Math.hypot(enemy.x - 240, enemy.y - 548) / 650;
          m.pointer(
            "move",
            enemy.x + (enemy.vx || 0) * travel,
            enemy.y + (enemy.speed || 0) * travel,
          );
        }
        if (m.meteors.filter((e) => !e.boss && e.y > 430).length >= 2)
          useAbility(m);
        m.update(1 / 60);
      }
      expect(
        m.won,
        JSON.stringify({
          level: m.level,
          lives: m.lives,
          over: m.over,
          bosses: m.bosses,
          kills: m.kills,
          accuracy: m.hits / m.shotsFired,
          enemies: m.meteors.length,
          complete: m.complete,
          time: m.time,
        }),
      ).toBe(true);
      expect(m.bosses).toBe(3);
      expect(m.level).toBe(9);
      expect(m.kills).toBeGreaterThan(50);
    });
  }
});
