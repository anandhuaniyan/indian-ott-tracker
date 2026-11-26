// @vitest-environment jsdom
import { describe, it, expect, vi } from "vitest";
import {
  PremiereEngine,
  SiegeEngine,
  segmentHit,
  BOSS_NAMES,
} from "./featuredEngines";
import { createGameEngine } from "./ArcadeGame";
import { seeded } from "./engine";
import { useAbility, remixProgress } from "./remix";

const movie = () => new PremiereEngine(seeded(4));
const siege = () => new SiegeEngine(seeded(4));
const treat = (m, kind = "popcorn", x = m.x) =>
  m.catchItem({ kind, x, y: 505 });
const run = (m, seconds) => {
  for (let i = 0; i < seconds * 60 && !m.over && !m.complete; i++)
    m.update(1 / 60);
};

describe("Movie Rush director campaign", () => {
  it("starts with a readable, playable opening act", () => {
    const m = movie();
    expect(m.level).toBe(1);
    expect(m.items).toHaveLength(0);
    expect(m.lives).toBe(3);
    expect(m.feature().title).toBe("Opening night");
  });
  it("gives a precision bonus only inside the center zone", () => {
    const a = movie(),
      b = movie();
    treat(a);
    treat(b, "popcorn", b.x + 20);
    expect(a.score).toBe(b.score + 5);
    expect(a.perfect).toBe(1);
    expect(b.perfect).toBe(0);
  });
  it("completes each director goal only once and restores a magnet", () => {
    const m = movie();
    for (let i = 0; i < 8; i++) treat(m);
    expect(m.contracts).toBe(1);
    expect(m.remix.uses).toBe(4);
    const score = m.score;
    treat(m);
    expect(m.score - score).toBeLessThan(200);
    expect(m.contracts).toBe(1);
  });
  it("activates Spotlight after ten catches and doubles the next catch", () => {
    const m = movie();
    for (let i = 0; i < 10; i++) treat(m, "reel");
    expect(m.spotlight).toBe(6);
    const score = m.score;
    treat(m, "reel");
    expect(m.score - score).toBe(70);
  });
  it("guards absorb a bomb and briefly prevent chained damage", () => {
    const m = movie();
    treat(m, "shield");
    treat(m, "bomb");
    expect(m.lives).toBe(3);
    expect(m.shield).toBe(0);
    treat(m, "bomb");
    expect(m.lives).toBe(3);
    m.invulnerable = 0;
    treat(m, "bomb");
    expect(m.lives).toBe(2);
  });
  it("a depleted audience loses a life and resets safely", () => {
    const m = movie();
    m.audience = 10;
    m.x = 40;
    m.targetX = 40;
    m.items = [{ kind: "popcorn", x: 430, y: 576, speed: 10 }];
    m.update(0);
    expect(m.lives).toBe(2);
    expect(m.audience).toBe(50);
    expect(m.missed).toBe(1);
  });
  it("missed guards do not penalize the audience", () => {
    const m = movie();
    m.items = [{ kind: "shield", x: 430, y: 576, speed: 10 }];
    m.update(0);
    expect(m.audience).toBe(80);
    expect(m.missed).toBe(0);
  });
  it("magnet moves treats but not bombs, and spends a single charge", () => {
    const m = movie();
    m.items = [
      { kind: "reel", bomb: false, x: 80, y: 200, speed: 100 },
      { kind: "bomb", bomb: true, x: 80, y: 250, speed: 100 },
    ];
    expect(useAbility(m)).toBe(true);
    expect(useAbility(m)).toBe(false);
    m.update(0.1);
    expect(m.items[0].x).toBeGreaterThan(80);
    expect(m.items[1].x).toBe(80);
    expect(m.remix.uses).toBe(2);
  });
  it("rejects upgrades before intermission and requires an explicit selection", () => {
    const m = movie();
    expect(m.chooseUpgrade("basket")).toBe(false);
    m.elapsed = 40;
    m.update(0);
    expect(m.complete).toBe(true);
    m.nextLevel();
    expect(m.level).toBe(1);
    expect(m.chooseUpgrade("bogus")).toBe(false);
    m.chooseUpgrade("basket");
    m.nextLevel();
    expect(m.level).toBe(2);
    expect(m.basket).toBe(46);
    m.nextLevel();
    expect(m.basket).toBe(46);
  });
  it.each(["basket", "magnet", "repair"])(
    "applies %s once at a real act boundary",
    (id) => {
      const m = movie();
      m.lives = 1;
      m.remix.uses = 0;
      m.elapsed = 40;
      m.update(0);
      m.chooseUpgrade(id);
      m.nextLevel();
      expect(m.level).toBe(2);
      expect(m.elapsed).toBe(0);
      expect(m.selectedUpgrade).toBeNull();
      if (id === "repair") expect(m.lives).toBe(2);
      if (id === "magnet") expect(m.remix.uses).toBe(2);
    },
  );
  it("finishes all three acts with a victory, no fourth act or simulation drift", () => {
    const m = movie();
    for (let i = 1; i <= 3; i++) {
      m.elapsed = 40;
      m.update(0);
      if (i < 3) {
        m.chooseUpgrade("basket");
        m.nextLevel();
      }
    }
    expect(m.won).toBe(true);
    expect(m.over).toBe(true);
    const before = m.score;
    m.update(3);
    expect(m.score).toBe(before);
    expect(m.level).toBe(3);
  });
  it("does not turn a lethal collision into a victory at the timer boundary", () => {
    const m = movie();
    m.level = 3;
    m.lives = 1;
    m.elapsed = 40;
    m.items = [{ kind: "bomb", x: 240, y: 510, speed: 1 }];
    m.update(0);
    expect(m.over).toBe(true);
    expect(m.won).toBe(false);
  });
  it("ignores hover until a drag begins and contains movement", () => {
    const m = movie();
    m.pointer("move", 0);
    expect(m.targetX).toBe(240);
    m.pointer("down", 999);
    m.update(0.1);
    expect(m.x).toBeLessThanOrEqual(480 - m.basket);
    m.pointer("up", 999);
    m.pointer("move", 0);
    expect(m.targetX).toBe(480 - m.basket);
  });
});

describe("Meteor Defender siege campaign", () => {
  it("aligns muzzle origin with the crosshair even for close, off-center targets", () => {
    const m = siege();
    m.intro = 0;
    m.pointer("move", 70, 510);
    m.shoot();
    const s = m.shots[0];
    expect(m.aim.y).toBe(510);
    expect((s.x - 240) * s.vy - (s.y - 548) * s.vx).toBeCloseTo(0, 6);
    expect(segmentHit(s.x, s.y, s.x + s.vx, s.y + s.vy, 70, 510, 1)).toBe(true);
  });
  it("auto fire waits for the wave introduction", () => {
    const m = siege();
    m.update(0.1);
    expect(m.shotsFired).toBe(0);
    run(m, 2);
    expect(m.shotsFired).toBeGreaterThan(0);
  });
  it("switches between precision damage and three-lane coverage", () => {
    const m = siege();
    m.intro = 0;
    m.shoot();
    expect(m.shots).toHaveLength(1);
    expect(m.shots[0].damage).toBe(2);
    m.fire = 0;
    m.shots = [];
    m.action("2");
    m.shoot();
    expect(m.shots).toHaveLength(3);
    expect(m.shots[0].damage).toBe(1);
    expect(new Set(m.shots.map((s) => s.vx)).size).toBe(3);
  });
  it("caps firing frequency and can disable auto fire", () => {
    const m = siege();
    m.intro = 0;
    m.shoot();
    m.shoot();
    expect(m.shotsFired).toBe(1);
    m.action("auto");
    expect(m.autoFire).toBe(false);
    m.update(0.3);
    expect(m.shotsFired).toBe(1);
  });
  it("swept collision catches a projectile crossing a small enemy", () => {
    expect(segmentHit(10, 100, 10, 0, 10, 50, 3)).toBe(true);
    expect(segmentHit(10, 100, 10, 0, 20, 50, 3)).toBe(false);
    expect(segmentHit(10, 10, 10, 10, 10, 10, 1)).toBe(true);
  });
  it("splitters produce two shootable shards and score once", () => {
    const m = siege(),
      enemy = { type: "splitter", x: 200, y: 220, hp: 0 };
    m.destroy(enemy);
    m.destroy(enemy);
    expect(m.kills).toBe(1);
    expect(m.meteors).toHaveLength(2);
    expect(m.meteors.every((e) => e.type === "shard" && e.hp === 1)).toBe(true);
  });
  it("shockwave cannot bypass a boss or award free kills", () => {
    const m = siege();
    m.spawnBoss();
    const boss = m.meteors[0];
    m.spawnEnemy();
    m.telegraphs = [{ x: 100, left: 1 }];
    useAbility(m);
    expect(m.meteors).toEqual([boss]);
    expect(boss.hp).toBe(boss.maxHp);
    expect(boss.attack).toBe(3);
    expect(m.kills).toBe(0);
    expect(m.score).toBe(0);
    expect(m.telegraphs).toHaveLength(0);
  });
  it.each([1, 2, 3])(
    "sector %s boss has a distinct name and scaled armor/attack",
    (sector) => {
      const m = siege();
      m.level = sector * 3;
      m.spawnBoss();
      const boss = m.meteors[0];
      expect(boss.name).toBe(BOSS_NAMES[sector - 1]);
      expect(boss.maxHp).toBe(24 + sector * 12);
      boss.attack = 0;
      m.autoFire = false;
      m.update(0.01);
      expect(m.telegraphs).toHaveLength(sector);
    },
  );
  it("warning lines mature into destructible missiles rather than instant damage", () => {
    const m = siege();
    m.autoFire = false;
    m.telegraphs = [{ x: 100, left: 0.5 }];
    m.update(0.49);
    expect(m.lives).toBe(5);
    expect(m.meteors).toHaveLength(0);
    m.update(0.02);
    expect(m.meteors[0]).toMatchObject({ type: "missile", hp: 2 });
    expect(m.lives).toBe(5);
  });
  it("starts a boss only after the third wave is cleared", () => {
    const m = siege();
    m.level = 3;
    m.spawned = m.quota;
    m.update(0);
    expect(m.bossSpawned).toBe(true);
    expect(m.complete).toBe(false);
    m.update(0);
    expect(m.meteors.filter((e) => e.boss)).toHaveLength(1);
  });
  it("requires upgrade selection and applies each choice only once", () => {
    const m = siege();
    m.spawned = m.quota;
    m.update(0);
    expect(m.complete).toBe(true);
    m.nextLevel();
    expect(m.level).toBe(1);
    m.chooseUpgrade("power");
    m.nextLevel();
    expect(m.power).toBe(1);
    expect(m.level).toBe(2);
    m.nextLevel();
    expect(m.power).toBe(1);
  });
  it("repair is capped and fully upgraded weapons stop being offered", () => {
    const m = siege();
    m.complete = true;
    m.power = 3;
    m.cooling = 3;
    m.remix.uses = 5;
    expect(m.upgrades().map((u) => u.id)).toEqual(["repair"]);
    m.chooseUpgrade("repair");
    m.nextLevel();
    expect(m.lives).toBe(5);
    expect(m.remix.uses).toBe(5);
  });
  it("counts actual destroyed threats for medals, not bonus points", () => {
    const m = siege();
    m.score = 10000;
    expect(remixProgress(m).value).toBe(0);
    m.kills = 10;
    expect(remixProgress(m).value).toBe(10);
  });
  it("loses when base shields reach zero and no longer simulates", () => {
    const m = siege();
    m.lives = 1;
    m.meteors = [{ x: 50, y: 530, hp: 1, speed: 0, vx: 0, flash: 0 }];
    m.update(0);
    expect(m.over).toBe(true);
    expect(m.won).toBe(false);
    const time = m.time;
    m.update(1);
    expect(m.time).toBe(time);
  });
  it("wins only after the ninth wave and its boss are gone", () => {
    const m = siege();
    m.level = 9;
    m.spawned = m.quota;
    m.update(0);
    expect(m.over).toBe(false);
    const boss = m.meteors[0];
    boss.hp = 0;
    m.destroy(boss);
    m.update(0);
    expect(m.won).toBe(true);
    expect(m.over).toBe(true);
    expect(m.score).toBe(2500);
  });
});

describe("featured integration and rendering", () => {
  for (const key of ["movie-rush", "meteor-defender"]) {
    it(`${key}: keeps Classic separate and Daily deterministic`, () => {
      expect(createGameEngine(key, "classic").featured).toBeUndefined();
      const a = createGameEngine(key, "daily", "2026-10-03"),
        b = createGameEngine(key, "daily", "2026-10-03");
      run(a, 8);
      run(b, 8);
      expect(JSON.stringify(a)).toBe(JSON.stringify(b));
    });
    it(`${key}: draws every campaign stage without mutating game state or RNG`, () => {
      const m = createGameEngine(key, "remix"),
        gradient = { addColorStop: vi.fn() },
        c = new Proxy(
          {
            createLinearGradient: () => gradient,
            createRadialGradient: () => gradient,
          },
          { get: (o, k) => (k in o ? o[k] : vi.fn()) },
        );
      for (const level of key === "movie-rush" ? [1, 2, 3] : [1, 3, 6, 9]) {
        m.level = level;
        if (m.spawnBoss) {
          m.meteors = [];
          m.spawnBoss();
        } else
          for (const kind of ["popcorn", "reel", "gold", "bomb", "shield"])
            m.items.push({ x: 240, y: 250, kind, spin: 0 });
        for (const reduced of [false, true]) {
          m.reducedMotion = reduced;
          const before = JSON.stringify(m);
          m.draw(c);
          expect(JSON.stringify(m)).toBe(before);
        }
      }
    });
  }
});
