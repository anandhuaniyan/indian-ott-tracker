// @vitest-environment jsdom
import { describe, expect, it } from "vitest";
import { GAMES, SCORE_LIMITS } from "./catalogue";
import { ENGINES } from "./ArcadeGame";
import { seeded } from "./engine";
import {
  canTurn,
  nextSnake,
  spawnFood,
  SnakeEngine,
  overlap,
  TowerEngine,
  bridgeLanding,
  BridgeEngine,
  moviePoints,
  movieDifficulty,
  MovieEngine,
  NeonEngine,
  OrbitEngine,
  MeteorEngine,
  GravityEngine,
} from "./arcadeEngines";
import {
  connectedHex,
  anchoredHex,
  BubbleEngine,
  FruitEngine,
  FRUITS,
} from "./physicsEngines";
import {
  CROPS,
  FarmEngine,
  legalMove,
  pour,
  sortedTubes,
  scrambleSort,
  SortEngine,
  pixelPattern,
  PixelEngine,
  BlockEngine,
  clearGroup,
} from "./puzzleEngines";
import {
  ColorRushEngine,
  MemoryEngine,
  mergeNumbers,
  NumberEngine,
  buildMaze,
  laserPhase,
  LaserEngine,
} from "./challengeEngines";

const advance = (engine, seconds, dt = 1 / 60) => {
  for (let i = 0; i < seconds / dt && !engine.over && !engine.complete; i++)
    engine.update(dt);
};
describe("catalogue and engine contracts", () => {
  it("has twenty-five unique routes and preserves nineteen ranked solo engines", () => {
    expect(GAMES).toHaveLength(25);
    expect(new Set(GAMES.map((g) => g.key)).size).toBe(25);
    const multiplayer = [
      "property-empire",
      "five-lines",
      "color-clash",
      "reverse-chaos",
      "chess",
      "sequence-finder",
    ];
    expect(Object.keys(ENGINES).sort()).toEqual(
      GAMES.filter((g) => !multiplayer.includes(g.key))
        .map((g) => g.key)
        .sort(),
    );
    for (const g of GAMES.filter(g=>g.key!=="chess"&&g.key!=="sequence-finder")) expect(SCORE_LIMITS[g.key]).toBeGreaterThan(0);
    expect(SCORE_LIMITS.chess).toBeUndefined();
    expect(SCORE_LIMITS["sequence-finder"]).toBeUndefined();
  });
  it.each(Object.keys(ENGINES).map((key) => [key]))(
    "%s starts clean and stays finite under simulation",
    (key) => {
      const e = new ENGINES[key](seeded(2));
      expect(e.score).toBe(0);
      expect(e.over).toBe(false);
      expect(e.hud()).toBeTruthy();
      advance(e, 12);
      expect(Number.isFinite(e.score)).toBe(true);
      expect(e.particles.length).toBeLessThanOrEqual(100);
    },
  );
  it("caps cosmetic particles", () => {
    const e = new MovieEngine(seeded());
    for (let i = 0; i < 30; i++) e.burst(1, 1);
    expect(e.particles).toHaveLength(100);
    advance(e, 2);
    expect(e.particles.length).toBeLessThan(100);
  });
});
describe("classic Snake", () => {
  it("prevents reversal through the queued next direction", () => {
    const e = new SnakeEngine(seeded());
    e.action("ArrowUp");
    e.action("ArrowLeft");
    e.action("ArrowDown");
    expect(e.queue).toEqual(["up", "left"]);
    advance(e, 0.23);
    expect(e.dir).toBe("up");
    advance(e, 0.23);
    expect(e.dir).toBe("left");
    expect(canTurn("right", "left")).toBe(false);
  });
  it("grows, allows vacated tail, detects walls and body", () => {
    expect(nextSnake([17, 16], "right", 18).snake).toEqual([18, 17, 16]);
    expect(nextSnake([17, 16, 0, 1], "up", 44).dead).toBe(false);
    expect(nextSnake([15, 14], "right", 20).dead).toBe(true);
    expect(nextSnake([17, 18, 34, 33], "right", 20).dead).toBe(true);
  });
  it("spawns only on free cells and reports a full board", () => {
    expect(spawnFood([0, 1], () => 0)).toBe(2);
    expect(spawnFood(Array.from({ length: 288 }, (_, i) => i))).toBeNull();
  });
  it("supports swipe without immediate reverse", () => {
    const e = new SnakeEngine();
    e.pointer("down", 100, 200);
    e.pointer("up", 100, 100);
    expect(e.queue).toEqual(["up"]);
  });
});
describe("farming economy", () => {
  it("requires growth before harvest and awards active harvesting only", () => {
    const e = new FarmEngine();
    e.work(0);
    e.work(0);
    expect(e.score).toBe(0);
    advance(e, CROPS[0].seconds + 0.1);
    e.work(0);
    expect(e.score).toBe(80);
    expect(e.coins).toBe(8);
    expect(e.plots[0]).toBeNull();
  });
  it("pays orders, charges upgrades and ends after four minutes", () => {
    const e = new FarmEngine();
    for (let i = 0; i < 3; i++) {
      e.work(i);
      e.plots[i].growth = 1;
      e.work(i);
    }
    expect(e.coins).toBe(59);
    expect(e.order).toBe(1);
    e.action("speed");
    expect(e.speed).toBe(1);
    expect(e.coins).toBe(4);
    advance(e, 241);
    expect(e.over).toBe(true);
  });
});
describe("hex bubble simulation", () => {
  it("finds diagonal hex matches and disconnected groups", () => {
    const board = [
      { x: 30, y: 70, row: 0, color: 1 },
      { x: 51, y: 106.37, row: 1, color: 1 },
      { x: 72, y: 142.74, row: 2, color: 1 },
      { x: 400, y: 400, row: 9, color: 2 },
    ];
    expect(connectedHex(board, 0)).toHaveLength(3);
    expect(anchoredHex(board).size).toBe(3);
  });
  it("moves a projectile and bounces off walls", () => {
    const e = new BubbleEngine(seeded());
    e.angle = -Math.PI + 0.3;
    e.action("shoot");
    const x = e.projectile.x;
    advance(e, 0.1);
    expect(e.projectile.x).toBeLessThan(x);
    advance(e, 0.5);
    expect(e.projectile?.vx).toBeGreaterThan(0);
  });
  it("attaches a shot to a valid vacant slot", () => {
    const e = new BubbleEngine(seeded());
    e.action("shoot");
    advance(e, 2);
    expect(e.projectile).toBeNull();
    expect(new Set(e.board.map((b) => b.row + "," + b.col)).size).toBe(
      e.board.length,
    );
  });
});
describe("fruit physics", () => {
  it("has nine increasing fruit sizes", () => {
    expect(FRUITS).toHaveLength(9);
    expect(FRUITS.map((f) => f[1])).toEqual(
      [...FRUITS.map((f) => f[1])].sort((a, b) => a - b),
    );
  });
  it("falls, settles and merges touching twins once", () => {
    const e = new FruitEngine(seeded());
    e.fruits = [
      { id: 1, x: 240, y: 500, vx: 0, vy: 0, level: 0, age: 0 },
      { id: 2, x: 245, y: 500, vx: 0, vy: 0, level: 0, age: 0 },
    ];
    e.id = 3;
    advance(e, 3);
    expect(e.fruits).toHaveLength(1);
    expect(e.fruits[0].level).toBe(1);
    expect(e.fruits[0].y).toBeCloseTo(543, 0);
    expect(e.score).toBe(20);
  });
  it("separates unequal fruits and respects container walls", () => {
    const e = new FruitEngine();
    e.fruits = [
      { id: 1, x: 20, y: 540, vx: -20, vy: 10, level: 3, age: 3 },
      { id: 2, x: 55, y: 530, vx: 0, vy: 0, level: 4, age: 3 },
    ];
    advance(e, 3);
    expect(e.fruits[0].x).toBeGreaterThan(48);
    expect(
      Math.hypot(e.fruits[0].x - e.fruits[1].x, e.fruits[0].y - e.fruits[1].y),
    ).toBeGreaterThan(58);
  });
  it("gives a grace period and resets warning after a transient crossing", () => {
    const e = new FruitEngine();
    e.danger = 2;
    advance(e, 0.1);
    expect(e.danger).toBe(0);
    expect(e.over).toBe(false);
  });
});
describe("sort, art and keys", () => {
  it.each([2, 3, 5, 9])(
    "later key chamber %i is larger and remains solvable",
    (level) => {
      const engine = new BlockEngine();
      engine.level = level;
      engine.load();
      expect(engine.board.length).toBeGreaterThanOrEqual(48);
      for (let i = 0; i < engine.board.length; i++)
        if (i % 8 < 3 && engine.board[i] !== null) engine.choose(i);
      expect(engine.open).toBe(true);
      for (let i = 0; i < engine.board.length; i++)
        if (engine.board[i] !== null) engine.choose(i);
      expect(engine.complete).toBe(true);
    },
  );
  it("only pours matching top runs within capacity", () => {
    expect(legalMove([0], [1])).toBe(false);
    expect(
      pour(
        [
          [0, 0],
          [0, 0, 0],
        ],
        0,
        1,
      ),
    ).toEqual({ tubes: [[0], [0, 0, 0, 0]], count: 1, color: 0 });
    expect(pour([[0], []], 0, 0)).toBeNull();
  });
  it.each([3, 4, 5, 6])(
    "builds provably solvable %i-colour scrambles",
    (colors) => {
      const { tubes, solution } = scrambleSort(colors, colors * 111);
      expect(sortedTubes(tubes)).toBe(false);
      let state = tubes;
      for (const [from, to] of solution) {
        const result = pour(state, from, to);
        expect(result).not.toBeNull();
        state = result.tubes;
      }
      expect(sortedTubes(state)).toBe(true);
    },
  );
  it("undo restores the full prior puzzle", () => {
    const e = new SortEngine();
    const original = JSON.stringify(e.tubes);
    outer: for (let i = 0; i < e.tubes.length; i++)
      for (let j = 0; j < e.tubes.length; j++)
        if (i !== j && legalMove(e.tubes[i], e.tubes[j])) {
          e.choose(i);
          e.choose(j);
          break outer;
        }
    expect(e.moves).toBe(1);
    e.action("undo");
    expect(JSON.stringify(e.tubes)).toBe(original);
  });
  it("has six original artworks and larger later canvases", () => {
    expect(
      new Set(Array.from({ length: 6 }, (_, i) => pixelPattern(i + 1).name))
        .size,
    ).toBe(6);
    expect(pixelPattern(7).cells).toHaveLength(256);
  });
  it("rejects wrong paint and completes only fully painted artwork", () => {
    const e = new PixelEngine();
    e.paint = 4;
    e.paintCell(0);
    expect(e.mistakes).toBe(1);
    expect(e.filled.size).toBe(0);
    e.pattern.cells.forEach((v, i) => {
      e.paint = v;
      e.lastCell = -1;
      e.paintCell(i);
    });
    expect(e.complete).toBe(true);
    expect(e.score).toBe(1485);
  });
  it("blocks the second chamber until every first-chamber block is cleared", () => {
    const e = new BlockEngine();
    e.choose(4);
    expect(e.moves).toBe(0);
    for (let i = 0; i < 48; i++)
      if (i % 8 < 3 && e.board[i] !== null) e.choose(i);
    expect(e.open).toBe(true);
    for (let i = 0; i < 48; i++) if (e.board[i] !== null) e.choose(i);
    expect(e.complete).toBe(true);
    expect(e.keys).toBe(2);
  });
  it("connected groups cannot wrap horizontally", () =>
    expect(clearGroup([null, 1, 1, null], 1, 2)).toHaveLength(1));
});
describe("new arcade mechanics", () => {
  it("Orbit cannot be parked between rings through rapid repeated switches", () => {
    const e = new OrbitEngine();
    e.action("switch");
    for (let i = 0; i < 18; i++) {
      e.action("switch");
      e.update(1 / 60);
    }
    expect(e.ring).toBe(1);
    expect(e.radius).toBeGreaterThan(168);
  });
  it("Neon Lane moves only into valid lanes and collides", () => {
    const e = new NeonEngine();
    e.action("left");
    e.action("left");
    expect(e.lane).toBe(0);
    e.items = [{ lane: 0, z: 0.91, gem: false }];
    e.update(0.02);
    expect(e.over).toBe(true);
  });
  it("Tower Drop trims overlap and rewards perfect drops", () => {
    expect(overlap({ x: 10, w: 30 }, { x: 30, w: 30 })).toBe(10);
    const e = new TowerEngine();
    e.moving.x = 130;
    e.action("drop");
    expect(e.combo).toBe(1);
    expect(e.score).toBe(115);
    e.cool = 0;
    e.moving.x = 450;
    e.action("drop");
    expect(e.over).toBe(true);
  });
  it("Orbit switches rings and awards picked energy", () => {
    const e = new OrbitEngine();
    e.action("switch");
    expect(e.ring).toBe(1);
    e.radius = 170;
    e.objects = [{ at: e.angle + 0.01, ring: 1, bad: false }];
    e.update(0.01);
    expect(e.score).toBe(50);
  });
  it("Meteor shots damage armour before destroying it", () => {
    const e = new MeteorEngine();
    e.meteors = [{ x: 240, y: 300, r: 25, hp: 2, speed: 0 }];
    e.shots = [{ x: 240, y: 300, vx: 0, vy: 0 }];
    e.update(0.01);
    expect(e.meteors[0].hp).toBe(1);
    e.shots = [{ x: 240, y: 300, vx: 0, vy: 0 }];
    e.update(0.01);
    expect(e.score).toBe(50);
  });
  it("Bridge landing rejects short/long bridges and accepts the platform", () => {
    expect(bridgeLanding(100, 100, { x: 210, w: 50 })).toBe(false);
    expect(bridgeLanding(100, 135, { x: 210, w: 50 })).toBe(true);
    expect(bridgeLanding(100, 180, { x: 210, w: 50 })).toBe(false);
    const e = new BridgeEngine();
    e.pointer("down");
    advance(e, 1.5);
    e.pointer("up");
    advance(e, 3);
    expect(e.score).toBeGreaterThan(0);
  });
  it("Gravity Flip changes attraction, never jumps, and hits spikes", () => {
    const e = new GravityEngine();
    e.action("flip");
    advance(e, 0.4);
    expect(e.y).toBeLessThan(145);
    e.hazards = [{ x: 105, top: true, gap: false }];
    e.update(0.01);
    expect(e.over).toBe(true);
  });
});
describe("reaction and maze challenges", () => {
  it("Color Rush obeys the displayed rule, scores correct input, and times out", () => {
    const e = new ColorRushEngine(seeded());
    const score = e.score;
    e.action("answer:" + e.answer);
    expect(e.score).toBeGreaterThan(score);
    expect(e.round).toBe(1);
    advance(e, 6);
    expect(e.over).toBe(true);
  });
  it("Memory Blitz ignores input while showing, then validates each cell", () => {
    const e = new MemoryEngine(seeded());
    e.action("cell:" + e.sequence[0]);
    expect(e.input).toBe(0);
    advance(e, 3);
    expect(e.phase).toBe("repeat");
    e.action("cell:" + e.sequence[0]);
    expect(e.complete).toBe(true);
    e.nextLevel();
    expect(e.sequence).toHaveLength(2);
  });
  it("Number Merge Rush chains both vertical and horizontal matches", () => {
    expect(mergeNumbers([[4, 2], [], [], [], []], 0, 2)).toEqual({
      columns: [[8], [], [], [], []],
      points: 20,
      chain: 2,
    });
    expect(mergeNumbers([[2], [], [], [], []], 1, 2).columns).toEqual([
      [],
      [4],
      [],
      [],
      [],
    ]);
  });
  it("Number Merge Rush auto-drops on deadline and loses at the ceiling", () => {
    const e = new NumberEngine();
    advance(e, 5);
    expect(e.columns[2]).toHaveLength(1);
    e.columns[2] = Array(7).fill(2);
    e.pending = null;
    e.drop();
    expect(e.over).toBe(true);
  });
  it.each([1, 4, 5, 12])(
    "maze %i is connected and every core/exit reachable",
    (level) => {
      const { grid, n } = buildMaze(level),
        seen = new Set([n + 1]),
        todo = [n + 1];
      while (todo.length) {
        const i = todo.pop();
        for (const j of [i - 1, i + 1, i - n, i + n])
          if (grid[j] === 0 && !seen.has(j)) {
            seen.add(j);
            todo.push(j);
          }
      }
      expect(seen.size).toBe(grid.filter((v) => v === 0).length);
      expect(seen.has(n * (n - 1) - 2)).toBe(true);
    },
  );
  it("lasers warn before firing and preview prevents surprise movement", () => {
    expect(laserPhase(3, 0, 1)).toBe("warn");
    expect(laserPhase(4, 0, 1)).toBe("on");
    const e = new LaserEngine();
    e.action("right");
    expect(e.moves).toBe(0);
    advance(e, 2.1);
    e.player = e.lasers[0];
    e.clock = 4;
    e.update(0.01);
    expect(e.over).toBe(true);
  });
});
describe("Movie Rush preserves cinema catcher rules", () => {
  it("draws normal and expert palettes using valid CSS colours", () => {
    const colorTest = document.createElement("span");
    const gradient = {
      addColorStop: (_offset, color) => {
        colorTest.style.color = "";
        colorTest.style.color = color;
        expect(
          colorTest.style.color,
          `Invalid gradient colour ${color}`,
        ).not.toBe("");
      },
    };
    const c = new Proxy(
      {
        createRadialGradient: () => gradient,
        createLinearGradient: () => gradient,
      },
      { get: (object, key) => (key in object ? object[key] : () => {}) },
    );
    for (const score of [0, 450, 500, 550, 1000]) {
      const e = new MovieEngine();
      e.score = score;
      e.items = [
        { x: 100, y: 200, reel: false },
        { x: 200, y: 200, reel: true },
        { x: 300, y: 200, bomb: true },
      ];
      expect(() => e.draw(c)).not.toThrow();
    }
  });
  it("awards 1/2/3 across combo thresholds", () => {
    expect([
      moviePoints(1),
      moviePoints(4),
      moviePoints(5),
      moviePoints(9),
      moviePoints(10),
    ]).toEqual([1, 1, 2, 2, 3]);
  });
  it("starts with three lives and bombs reset combo", () => {
    const e = new MovieEngine();
    e.combo = 8;
    e.catchItem({ bomb: true, x: 240, y: 500 });
    expect(e.lives).toBe(2);
    expect(e.combo).toBe(0);
    e.catchItem({ bomb: true });
    e.catchItem({ bomb: true });
    expect(e.over).toBe(true);
  });
  it("missed good items reset the combo but do not lose lives", () => {
    const e = new MovieEngine();
    e.combo = 12;
    e.items = [{ x: 20, y: 589, bomb: false }];
    e.update(0.1);
    expect(e.combo).toBe(0);
    expect(e.lives).toBe(3);
  });
  it("ramps speed smoothly and transitions palette between 450 and 550", () => {
    expect(movieDifficulty(449).palette).toBe(0);
    expect(movieDifficulty(500).palette).toBe(0.5);
    expect(movieDifficulty(550).palette).toBe(1);
    expect(
      movieDifficulty(500).speed - movieDifficulty(499).speed,
    ).toBeLessThan(1);
  });
});
