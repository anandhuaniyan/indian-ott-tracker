import {
  Engine,
  COLORS,
  clamp,
  pick,
  rect,
  tile,
  circle,
  line,
  text,
  diamond,
  bubble,
  stars,
  backdrop,
  city,
  distance,
} from "./engine";

export const DIRECTIONS = {
  left: [-1, 0],
  right: [1, 0],
  up: [0, -1],
  down: [0, 1],
};
export const directionKey = (k) =>
  ({
    ArrowLeft: "left",
    a: "left",
    ArrowRight: "right",
    d: "right",
    ArrowUp: "up",
    w: "up",
    ArrowDown: "down",
    s: "down",
  })[k];
export const canTurn = (a, b) =>
  (a !== b && DIRECTIONS[a][0] + DIRECTIONS[b][0] !== 0) ||
  (a !== b && DIRECTIONS[a][1] + DIRECTIONS[b][1] !== 0);
export function spawnFood(body, rng = Math.random) {
  const free = Array.from({ length: 288 }, (_, i) => i).filter(
    (i) => !body.includes(i),
  );
  return free.length ? free[pick(free.length, rng)] : null;
}
export function nextSnake(body, dir, food) {
  const [dx, dy] = DIRECTIONS[dir],
    x = (body[0] % 16) + dx,
    y = Math.floor(body[0] / 16) + dy,
    n = y * 16 + x,
    grow = n === food;
  if (
    x < 0 ||
    x >= 16 ||
    y < 0 ||
    y >= 18 ||
    body.slice(0, grow ? undefined : -1).includes(n)
  )
    return { dead: true, snake: body };
  return {
    dead: false,
    snake: [n, ...(grow ? body : body.slice(0, -1))],
    ate: grow,
  };
}
export class SnakeEngine extends Engine {
  constructor(rng) {
    super(rng);
    this.body = [137, 136, 135];
    this.dir = "right";
    this.queue = [];
    this.food = spawnFood(this.body, this.rng);
    this.tick = 0;
  }
  action(k) {
    const d = directionKey(k) || k;
    if (
      DIRECTIONS[d] &&
      this.queue.length < 2 &&
      canTurn(this.queue.at(-1) || this.dir, d)
    )
      this.queue.push(d);
  }
  update(dt) {
    super.update(dt);
    this.tick += dt;
    const speed = Math.max(0.085, 0.22 - this.score * 0.00009);
    if (this.tick >= speed) {
      this.tick -= speed;
      this.dir = this.queue.shift() || this.dir;
      const move = nextSnake(this.body, this.dir, this.food);
      this.over = move.dead;
      this.body = move.snake;
      if (move.ate) {
        this.score += 50;
        this.burst(
          48 + (this.food % 16) * 24,
          80 + Math.floor(this.food / 16) * 24,
          "#b5d876",
        );
        this.food = spawnFood(this.body, this.rng);
        if (this.food === null) this.over = true;
      }
    }
  }
  pointer(type, x, y) {
    if (type === "cancel") this.swipe = null;
    if (type === "down") this.swipe = { x, y };
    if (type === "up" && this.swipe) {
      const dx = x - this.swipe.x,
        dy = y - this.swipe.y;
      if (Math.hypot(dx, dy) > 15)
        this.action(
          Math.abs(dx) > Math.abs(dy)
            ? dx > 0
              ? "right"
              : "left"
            : dy > 0
              ? "down"
              : "up",
        );
      this.swipe = null;
    }
  }
  controls() {
    return ["up", "left", "down", "right"].map((k) => ({
      id: k,
      label: k[0].toUpperCase() + k.slice(1),
    }));
  }
  hud() {
    return `${this.mastery ? "GARDEN" : "CLASSIC"} · ${this.body.length - 3} eaten · ${Math.round(1 / Math.max(0.085, 0.22 - this.score * 0.00009))} cells/s`;
  }
  draw(c) {
    backdrop(c, "#252e24", "#17271d");
    rect(c, 30, 58, 420, 464, "#899e68", 14);
    rect(c, 40, 68, 400, 444, "#b8ca91", 5);
    for (let i = 0; i < 288; i++)
      rect(
        c,
        46 + (i % 16) * 24,
        76 + Math.floor(i / 16) * 24,
        22,
        22,
        "#2437280d",
        2,
      );
    this.body.forEach((n, i) =>
      rect(
        c,
        46 + (n % 16) * 24,
        76 + Math.floor(n / 16) * 24,
        22,
        22,
        i ? "#405a35" : "#233d24",
        5,
      ),
    );
    const head = this.body[0];
    circle(
      c,
      52 + (head % 16) * 24,
      82 + Math.floor(head / 16) * 24,
      2,
      "#e7efd0",
    );
    if (this.food !== null) {
      diamond(
        c,
        57 + (this.food % 16) * 24,
        87 + Math.floor(this.food / 16) * 24,
        9,
        "#864c37",
      );
    }
    text(
      c,
      this.mastery ? "GARDEN RUN · AVOID THE ROCKS" : "NO WRAP · PURE CLASSIC",
      240,
      558,
      15,
      "#c7d6b0",
    );
  }
}

export class NeonEngine extends Engine {
  constructor(rng) {
    super(rng);
    this.lane = 1;
    this.visual = 1;
    this.items = [];
    this.spawn = 0;
  }
  action(k) {
    if (["ArrowLeft", "a", "left"].includes(k))
      this.lane = Math.max(0, this.lane - 1);
    if (["ArrowRight", "d", "right"].includes(k))
      this.lane = Math.min(2, this.lane + 1);
  }
  pointer(t, x) {
    if (t === "down") this.action(x < 240 ? "left" : "right");
  }
  update(dt) {
    super.update(dt);
    this.visual += (this.lane - this.visual) * Math.min(1, dt * 16);
    this.spawn -= dt;
    const speed = 0.22 + Math.min(0.2, this.time * 0.0015);
    if (this.spawn <= 0) {
      const safe = pick(3, this.rng);
      for (let lane = 0; lane < 3; lane++)
        if (lane === safe || this.rng() > 0.3)
          this.items.push({ lane, z: 0, gem: lane === safe });
      this.spawn = Math.max(0.95, 1.8 - this.time * 0.007);
    }
    this.items = this.items.filter((o) => {
      o.z += dt * speed;
      if (o.z > 0.91 && !o.checked) {
        o.checked = true;
        if (o.lane === this.lane) {
          if (o.gem) {
            this.score += 25;
            this.burst(240 + (o.lane - 1) * 123, 500, "#6deafa");
          } else this.over = true;
        } else if (!o.gem) this.score += 5;
      }
      return o.z < 1.15;
    });
  }
  controls() {
    return [
      { id: "left", label: "← Left" },
      { id: "right", label: "Right →" },
    ];
  }
  hud() {
    return `Energy ${Math.floor(this.score / 25)} · Speed ${(1 + this.time * 0.006).toFixed(1)}×`;
  }
  draw(c) {
    backdrop(c, "#10142d", "#1c1435");
    stars(c);
    city(c);
    circle(c, 240, 140, 56, "#ec77c055");
    for (let i = 0; i < 4; i++)
      line(
        c,
        [
          [210 + i * 20, 180],
          [-15 + i * 170, 590],
        ],
        "#58e2f078",
        2,
      );
    for (let i = 0; i < 14; i++) {
      const z = ((i / 14 + this.time * 0.16) % 1) ** 2;
      line(
        c,
        [
          [210 - 235 * z, 180 + 410 * z],
          [270 + 235 * z, 180 + 410 * z],
        ],
        "#ad5df443",
        1,
      );
    }
    this.items.forEach((o) => {
      const z = o.z ** 1.6,
        y = 180 + 370 * z,
        x = 240 + (o.lane - 1) * 135 * z,
        s = 8 + 30 * z;
      if (o.gem) diamond(c, x, y, s * 0.5, "#84f2ef");
      else {
        tile(c, x - s, y - s * 0.45, s * 2, s, "#f36d9b", 4);
        for (let j = -1; j < 2; j++)
          line(
            c,
            [
              [x + j * s * 0.5, y],
              [x + (j + 0.4) * s * 0.5, y + s * 0.45],
            ],
            "#3b193d",
            4,
          );
      }
    });
    const x = 240 + (this.visual - 1) * 123;
    c.fillStyle = "#33548f";
    c.beginPath();
    c.moveTo(x, 487);
    c.lineTo(x + 24, 544);
    c.lineTo(x, 532);
    c.lineTo(x - 24, 544);
    c.closePath();
    c.fill();
    bubble(c, x, 516, 6, "#e0fbff");
    line(
      c,
      [
        [x - 17, 549],
        [x, 488],
        [x + 17, 549],
        [x, 536],
        [x - 17, 549],
      ],
      "#91f4fa",
      5,
    );
    line(
      c,
      [
        [x - 7, 553],
        [x, 577],
        [x + 7, 553],
      ],
      "#cf79fc",
      4,
    );
  }
}

export function overlap(a, b) {
  return Math.max(0, Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x));
}
export class TowerEngine extends Engine {
  constructor(rng) {
    super(rng);
    this.stack = [{ x: 130, w: 220 }];
    this.moving = { x: 30, w: 220 };
    this.direction = 1;
    this.combo = 0;
    this.slice = null;
    this.cool = 0;
  }
  action(k) {
    if (!["tap", " ", "drop"].includes(k) || this.cool > 0) return;
    const prev = this.stack.at(-1),
      m = this.moving,
      delta = m.x - prev.x,
      perfect = Math.abs(delta) < 7,
      w = overlap(m, prev);
    if (w <= 0) {
      this.over = true;
      return;
    }
    if (perfect) {
      this.combo++;
      m.x = clamp(prev.x - 3, 20, 440);
      m.w = Math.min(230, prev.w + 6);
      this.score += 100 + this.combo * 15;
      this.say(`Perfect · ${this.combo} combo`);
    } else {
      this.combo = 0;
      this.slice = {
        x: delta > 0 ? prev.x + prev.w : m.x,
        w: Math.abs(delta),
        y: 440 - Math.min(10, this.stack.length) * 24,
        vy: 0,
      };
      m.x = Math.max(m.x, prev.x);
      m.w = w;
      this.score += 50;
    }
    this.stack.push({ ...m, fall: 55 });
    if (this.stack.length > 120) {
      this.over = true;
      return;
    }
    this.burst(m.x + m.w / 2, 440 - Math.min(10, this.stack.length) * 24);
    this.moving = { x: this.direction > 0 ? 460 - m.w : 20, w: m.w };
    this.direction *= -1;
    this.cool = 0.2;
  }
  update(dt) {
    super.update(dt);
    this.cool -= dt;
    for (const floor of this.stack)
      floor.fall = Math.max(0, (floor.fall || 0) - dt * 320);
    this.moving.x +=
      this.direction * (90 + Math.min(170, this.stack.length * 4)) * dt;
    if (this.moving.x < 15 || this.moving.x + this.moving.w > 465) {
      this.moving.x = clamp(this.moving.x, 15, 465 - this.moving.w);
      this.direction *= -1;
    }
    if (this.slice) {
      this.slice.vy += 650 * dt;
      this.slice.y += this.slice.vy * dt;
      if (this.slice.y > 620) this.slice = null;
    }
  }
  controls() {
    return [{ id: "drop", label: "Drop floor · Space" }];
  }
  hud() {
    return `${this.stack.length - 1} floors · ${Math.round(this.moving.w)} width · Perfect ×${this.combo}`;
  }
  draw(c) {
    backdrop(c, "#1c1837", "#594465");
    stars(c);
    city(c, this.reducedMotion ? 0 : this.time * 2);
    const visible = this.stack.slice(-11);
    visible.forEach((b, i) => {
      const y = 470 - i * 24 - (b.fall || 0);
      tile(
        c,
        b.x,
        y,
        b.w,
        23,
        COLORS[(this.stack.length - visible.length + i) % 6],
        4,
      );
      for (let x = b.x + 8; x < b.x + b.w - 5; x += 16)
        rect(c, x, y + 7, 5, 9, "#ffffff55", 1);
    });
    const y = 415 - visible.length * 24;
    if (this.cool <= 0)
      tile(c, this.moving.x, y, this.moving.w, 23, "#e6c4ff", 4);
    line(
      c,
      [
        [this.moving.x, y + 24],
        [this.moving.x, 490],
      ],
      "#ffffff25",
      1,
    );
    if (this.slice)
      rect(c, this.slice.x, this.slice.y, this.slice.w, 23, "#d891a9");
    text(
      c,
      "SKYLINE / " + String(this.stack.length - 1).padStart(3, "0"),
      240,
      565,
      16,
    );
  }
}

export class OrbitEngine extends Engine {
  constructor(rng) {
    super(rng);
    this.angle = -Math.PI / 2;
    this.ring = 0;
    this.radius = 105;
    this.objects = [];
    this.spawn = 0;
    this.cool = 0;
  }
  action(k) {
    if (
      ["tap", " ", "switch"].includes(k) &&
      this.cool <= 0 &&
      Math.abs(this.radius - (105 + this.ring * 65)) < 2
    ) {
      this.ring = 1 - this.ring;
      // Finish each transfer before accepting another. Otherwise rapid tapping
      // can park the player between both collision rings indefinitely.
      this.cool = 0.35;
    }
  }
  update(dt) {
    super.update(dt);
    this.cool -= dt;
    const velocity = 0.8 + Math.min(0.7, this.time * 0.007);
    this.angle += dt * velocity;
    this.radius += (105 + this.ring * 65 - this.radius) * Math.min(1, dt * 18);
    this.spawn -= dt;
    if (this.spawn <= 0) {
      const ring = pick(2, this.rng),
        at = this.angle + 2.4;
      this.objects.push(
        { at, ring, bad: true },
        { at: at + 0.55, ring: 1 - ring, bad: false },
      );
      if (
        this.time > 45 &&
        this.rng() < Math.min(0.6, (this.time - 45) / 120)
      ) {
        // A staggered second hazard asks for a second transfer, never blocks
        // both rings at the same angle, and leaves at least 0.6s to react.
        this.objects.push({ at: at + 1.0, ring: 1 - ring, bad: true });
      }
      this.spawn = Math.max(1.3, 2.3 - this.time * 0.005);
    }
    this.objects = this.objects.filter((o) => {
      const d = o.at - this.angle;
      if (
        Math.abs(d) < 0.13 &&
        Math.abs(this.radius - (105 + o.ring * 65)) < 19
      ) {
        if (o.bad) this.over = true;
        else {
          this.score += 50;
          this.burst(
            240 + Math.cos(o.at) * this.radius,
            300 + Math.sin(o.at) * this.radius,
            "#a3c4ff",
          );
        }
        return false;
      }
      if (d < -0.3) {
        if (o.bad) this.score += 10;
        return false;
      }
      return true;
    });
  }
  controls() {
    return [{ id: "switch", label: "Switch orbit · Space" }];
  }
  hud() {
    return `Orbit ${this.ring + 1} · Avoid triangles · Catch diamonds`;
  }
  draw(c) {
    backdrop(c);
    stars(c, this.reducedMotion ? 0 : this.time);
    for (const r of [105, 170]) {
      c.strokeStyle = "#a8bbff50";
      c.lineWidth = 2;
      c.beginPath();
      c.arc(240, 300, r, 0, Math.PI * 2);
      c.stroke();
    }
    circle(c, 240, 300, 47, "#54418b");
    circle(c, 228, 286, 27, "#7661ab");
    c.save();
    c.translate(240, 300);
    c.rotate(-0.35);
    c.strokeStyle = "#d5acff55";
    c.lineWidth = 8;
    c.beginPath();
    c.ellipse(0, 0, 66, 16, 0, 0, Math.PI * 2);
    c.stroke();
    c.restore();
    circle(c, 251, 317, 9, "#322b6644");
    circle(c, 222, 274, 6, "#ddd1ff33");
    this.objects.forEach((o) => {
      const r = 105 + o.ring * 65,
        x = 240 + Math.cos(o.at) * r,
        y = 300 + Math.sin(o.at) * r;
      if (o.bad) {
        line(
          c,
          [
            [x, y - 17],
            [x + 16, y + 13],
            [x - 16, y + 13],
            [x, y - 17],
          ],
          "#ff7992",
          5,
        );
        text(c, "!", x, y + 7, 15);
      } else diamond(c, x, y, 13, "#9affdc");
    });
    bubble(
      c,
      240 + Math.cos(this.angle) * this.radius,
      300 + Math.sin(this.angle) * this.radius,
      12,
      "#aed7ff",
    );
    text(c, "ONE TOUCH / TWO WORLDS", 240, 555, 15, "#c7bcdf");
  }
}

export const moviePoints = (combo) => (combo >= 10 ? 3 : combo >= 5 ? 2 : 1);
export const movieDifficulty = (score) => ({
  speed: 115 + 90 * (1 - Math.exp(-score / 160)),
  interval: 0.8 - 0.4 * (1 - Math.exp(-score / 170)),
  palette: clamp((score - 450) / 100, 0, 1),
});
export class MovieEngine extends Engine {
  constructor(rng) {
    super(rng);
    this.x = 240;
    this.items = [];
    this.spawn = 0.4;
    this.lives = 3;
    this.combo = 0;
  }
  pointer(t, x) {
    if (["down", "move"].includes(t)) this.x = clamp(x, 34, 446);
  }
  action(k) {
    if (k === "left") this.x = clamp(this.x - 38, 34, 446);
    if (k === "right") this.x = clamp(this.x + 38, 34, 446);
  }
  catchItem(item) {
    if (item.bomb) {
      this.combo = 0;
      this.lives--;
      this.say("Bomb · shield lost");
      if (this.lives <= 0) this.over = true;
    } else {
      this.combo++;
      this.score += moviePoints(this.combo);
      this.burst(item.x, item.y, "#ffd66b", 8);
    }
  }
  update(dt) {
    super.update(dt);
    if (this.held.has("ArrowLeft") || this.held.has("a"))
      this.x = clamp(this.x - dt * 310, 34, 446);
    if (this.held.has("ArrowRight") || this.held.has("d"))
      this.x = clamp(this.x + dt * 310, 34, 446);
    const d = movieDifficulty(this.score);
    this.spawn -= dt;
    if (this.spawn <= 0) {
      this.items.push({
        x: 30 + this.rng() * 420,
        y: 40,
        bomb: this.rng() < 0.23,
        reel: this.rng() < 0.4,
      });
      this.spawn = d.interval;
    }
    this.items = this.items.filter((o) => {
      o.y += dt * d.speed;
      if (o.y > 500 && o.y < 544 && Math.abs(o.x - this.x) < 40) {
        this.catchItem(o);
        return false;
      }
      if (o.y > 590) {
        if (!o.bomb) this.combo = 0;
        return false;
      }
      return true;
    });
  }
  controls() {
    return [
      { id: "left", label: "← Move left" },
      { id: "right", label: "Move right →" },
    ];
  }
  hud() {
    return `Lives ${this.lives}/3 · Combo ${this.combo} · Catch +${moviePoints(this.combo + 1)}`;
  }
  draw(c) {
    const expert = movieDifficulty(this.score).palette,
      hue =
        42 +
        expert *
          (65 + Math.sin(this.reducedMotion ? 0 : this.time * 0.13) * 80);
    backdrop(c, "#201b30", "#34202d");
    stars(c);
    for (let i = 0; i < 6; i++) {
      line(
        c,
        [
          [240, 60],
          [i * 105 - 20, 590],
        ],
        "#ffcc5509",
        30,
      );
    }
    rect(c, 20, 60, 440, 7, "#edbe6d");
    text(c, "OTT / PICTURE HOUSE", 240, 98, 19, "#f7d99d");
    this.items.forEach((o) => {
      c.save();
      c.translate(o.x, o.y);
      if (o.bomb) {
        for (let i = 0; i < 8; i++) {
          const a = (i * Math.PI) / 4;
          line(
            c,
            [
              [Math.cos(a) * 12, Math.sin(a) * 12],
              [Math.cos(a) * 23, Math.sin(a) * 23],
            ],
            "#ff8294",
            4,
          );
        }
        circle(c, 0, 0, 16, "#302b43");
        line(
          c,
          [
            [-6, -6],
            [6, 6],
          ],
          "#ff9dab",
          3,
        );
        line(
          c,
          [
            [6, -6],
            [-6, 6],
          ],
          "#ff9dab",
          3,
        );
      } else if (o.reel) {
        circle(c, 0, 0, 18, `hsl(${hue + 40} 65% 75%)`);
        for (let i = 0; i < 4; i++)
          circle(
            c,
            Math.cos((i * Math.PI) / 2) * 10,
            Math.sin((i * Math.PI) / 2) * 10,
            4,
            "#332441",
          );
        circle(c, 0, 0, 3, "#332441");
      } else {
        rect(c, -14, -4, 28, 27, "#ed8190", 3);
        for (let j = -1; j <= 1; j++)
          rect(c, j * 8 - 2, 0, 4, 20, "#ffe4c0", 0);
        for (let j = -1; j <= 1; j++)
          bubble(c, j * 9, -9 + (j === 0 ? -5 : 0), 8, `hsl(${hue} 80% 75%)`);
      }
      c.restore();
    });
    tile(c, this.x - 35, 516, 70, 24, "#e5b55a", 6);
    rect(c, this.x - 29, 505, 58, 15, "#422b46", 4);
    line(
      c,
      [
        [this.x - 31, 532],
        [this.x + 31, 532],
      ],
      "#ffe6b0",
      2,
    );
    for (let i = 0; i < 3; i++) {
      c.fillStyle = i < this.lives ? "#ffbcb7" : "#563344";
      c.beginPath();
      c.moveTo(39 + i * 24, 118);
      c.bezierCurveTo(23 + i * 24, 108, 30 + i * 24, 99, 39 + i * 24, 106);
      c.bezierCurveTo(48 + i * 24, 99, 55 + i * 24, 108, 39 + i * 24, 118);
      c.fill();
    }
    rect(c, 323, 105, 113, 7, "#ffffff19", 4);
    rect(c, 323, 105, 113 * Math.min(1, this.combo / 10), 7, "#ffd67a", 4);
    text(c, `STREAK ${this.combo}`, 380, 130, 11, "#f7d99d");
    text(
      c,
      expert > 0 ? "EXPERT REEL · FOLLOW THE SHAPES" : "CATCH THE CINEMA",
      240,
      575,
      14,
      "#e4c69d",
    );
  }
}

export class MeteorEngine extends Engine {
  constructor(rng) {
    super(rng);
    this.meteors = [];
    this.shots = [];
    this.aim = { x: 240, y: 100 };
    this.spawn = 0.5;
    this.fire = 0;
    this.lives = 3;
    this.firing = false;
  }
  pointer(t, x, y) {
    this.aim = { x, y: Math.min(480, y) };
    if (t === "down") this.firing = true;
    if (t === "up" || t === "cancel") this.firing = false;
  }
  action(k) {
    if (k === "fire") this.shoot();
    if (k === "left") this.aim.x = clamp(this.aim.x - 30, 0, 480);
    if (k === "right") this.aim.x = clamp(this.aim.x + 30, 0, 480);
  }
  shoot() {
    if (this.fire > 0) return;
    const dx = this.aim.x - 240,
      dy = this.aim.y - 550,
      n = Math.hypot(dx, dy);
    this.shots.push({ x: 240, y: 540, vx: (dx / n) * 590, vy: (dy / n) * 590 });
    this.fire = 0.18;
  }
  update(dt) {
    super.update(dt);
    this.fire -= dt;
    if (this.held.has("ArrowLeft"))
      this.aim.x = clamp(this.aim.x - dt * 300, 0, 480);
    if (this.held.has("ArrowRight"))
      this.aim.x = clamp(this.aim.x + dt * 300, 0, 480);
    if (this.firing || this.held.has(" ")) this.shoot();
    this.spawn -= dt;
    if (this.spawn <= 0) {
      const armored = this.time > 15 && this.rng() < 0.35;
      this.meteors.push({
        x: 30 + this.rng() * 420,
        y: -30,
        r: armored ? 23 : 15,
        hp: armored ? 2 : 1,
        speed: (armored ? 45 : 65) + Math.min(80, this.time * 0.8),
        spin: this.rng() * 6,
      });
      this.spawn = Math.max(0.38, 1.2 - this.time * 0.009);
    }
    this.shots = this.shots.filter((s) => {
      s.x += s.vx * dt;
      s.y += s.vy * dt;
      const hit = this.meteors.find(
        (m) => distance(s, m) < m.r + 4 && m.hp > 0,
      );
      if (hit) {
        hit.hp--;
        this.burst(s.x, s.y, "#ffc67c", 6);
        if (!hit.hp) this.score += 50;
        return false;
      }
      return s.y > -15 && s.x > -15 && s.x < 495;
    });
    this.meteors = this.meteors.filter((m) => {
      m.y += m.speed * dt;
      if (m.y > 525) {
        this.lives--;
        this.burst(m.x, 530, "#ff7992", 20);
        if (this.lives <= 0) this.over = true;
        return false;
      }
      return m.hp > 0;
    });
  }
  controls() {
    return [{id:"left",label:"Aim left"}, { id: "fire", label: "Hold to fire" }, {id:"right",label:"Aim right"}];
  }
  hud() {
    return `Base shields ${this.lives}/3 · Destroyed ${this.score / 50}`;
  }
  draw(c) {
    backdrop(c, "#141c35", "#202736");
    stars(c, this.reducedMotion ? 0 : this.time);
    circle(c, 410, 95, 42, "#596476");
    circle(c, 400, 87, 11, "#414c60");
    this.meteors.forEach((m) => {
      line(
        c,
        [
          [m.x, m.y - 50],
          [m.x, m.y],
        ],
        "#ffa25f55",
        10,
      );
      c.save();
      c.translate(m.x, m.y);
      c.rotate(m.spin + (this.reducedMotion ? 0 : this.time * 0.3));
      const points = Array.from({ length: 9 }, (_, i) => [
        Math.cos((i * Math.PI) / 4) * m.r * (i % 2 ? 0.85 : 1),
        Math.sin((i * Math.PI) / 4) * m.r * (i % 2 ? 0.85 : 1),
      ]);
      line(c, points, m.hp > 1 ? "#ffeeaf" : "#dd967c", 6);
      circle(c, 0, 0, m.r * 0.7, "#8a6b68");
      circle(c, 5, -4, 4, "#b9a092");
      c.restore();
    });
    this.shots.forEach((s) =>
      line(
        c,
        [
          [s.x, s.y],
          [s.x - s.vx * 0.02, s.y - s.vy * 0.02],
        ],
        "#91f5ec",
        4,
      ),
    );
    rect(c, 0, 557, 480, 43, "#526277", 0);
    rect(c, 204, 540, 72, 22, "#97bac7");
    const a = Math.atan2(this.aim.y - 550, this.aim.x - 240);
    line(
      c,
      [
        [240, 550],
        [240 + Math.cos(a) * 36, 550 + Math.sin(a) * 36],
      ],
      "#b6efee",
      13,
    );
    for (let i = 0; i < this.lives; i++)
      diamond(c, 30 + i * 25, 580, 7, "#9fe0c6");
  }
}

export function bridgeLanding(start, length, target) {
  return start + length >= target.x && start + length <= target.x + target.w;
}
export class BridgeEngine extends Engine {
  constructor(rng) {
    super(rng);
    this.platform = { x: 38, w: 70 };
    this.target = { x: 210, w: 90 };
    this.length = 0;
    this.phase = "grow";
    this.holding = false;
    this.rotation = 0;
    this.walker = 80;
    this.cool = 0;
  }
  pointer(t) {
    if (t === "cancel") {this.holding = false; return;}
    if (t === "down" && this.phase === "grow") this.holding = true;
    if ((t === "up" || t === "cancel") && this.holding) this.release();
  }
  key(k, down) {
    if (k === "Enter" && down && this.phase === "grow") {
      if (this.holding) this.release();
      else this.holding = true;
      return;
    }
    if (k === " ") {
      if (down && this.phase === "grow") this.holding = true;
      else if (!down) this.release();
    } else super.key(k, down);
  }
  release() {
    if (!this.holding) return;
    this.holding = false;
    this.phase = "drop";
  }
  update(dt) {
    super.update(dt);
    if (this.holding)
      this.length = Math.min(
        355,
        this.length + dt * (95 + Math.min(60, this.score / 50)),
      );
    if (this.phase === "drop") {
      this.rotation = Math.min(Math.PI / 2, this.rotation + dt * 2.8);
      if (this.rotation === Math.PI / 2) this.phase = "walk";
    }
    if (this.phase === "walk") {
      this.walker += dt * 150;
      const end = this.platform.x + this.platform.w + this.length;
      if (this.walker >= end) {
        if (
          bridgeLanding(
            this.platform.x + this.platform.w,
            this.length,
            this.target,
          )
        ) {
          const perfect =
            Math.abs(end - (this.target.x + this.target.w / 2)) < 9;
          this.score += perfect ? 150 : 75;
          this.say(perfect ? "Perfect bridge!" : "Safe crossing");
          this.phase = "settle";
          this.cool = 0.5;
          this.burst(end, 430, "#96dfc9");
        } else this.phase = "fall";
      }
    }
    if (this.phase === "fall") {
      this.cool += dt;
      if (this.cool > 0.65) this.over = true;
    }
    if (this.phase === "settle") {
      this.cool -= dt;
      if (this.cool <= 0) {
        this.platform = { x: 38, w: Math.max(34, this.target.w - 3) };
        this.target = {
          x: 170 + this.rng() * 130,
          w: Math.max(30, 90 - this.score * 0.025),
        };
        this.walker = this.platform.x + this.platform.w - 22;
        this.length = 0;
        this.rotation = 0;
        this.phase = "grow";
      }
    }
  }
  hud() {
    return `${this.phase === "grow" ? "Hold to grow · release to cross" : this.phase.toUpperCase()} · ${Math.round(this.length)} length`;
  }
  draw(c) {
    backdrop(c, "#27464e", "#b4c6a6");
    circle(c, 370, 95, 42, "#f4d9ac");
    for (let i = 0; i < 6; i++) {
      const x = i * 105;
      line(
        c,
        [
          [x - 60, 440],
          [x + 40, 190 + (i % 3) * 35],
          [x + 180, 440],
        ],
        "#42696b",
        90,
      );
    }
    for (const p of [this.platform, this.target]) {
      rect(c, p.x, 450, p.w, 150, "#233f44", 3);
      rect(c, p.x, 446, p.w, 12, "#9ae1b9", 2);
      for (let j = 0; j < 3; j++)
        line(
          c,
          [
            [p.x + 5, 480 + j * 40],
            [p.x + p.w - 5, 472 + j * 40],
          ],
          "#476569",
          2,
        );
    }
    rect(c, this.target.x + this.target.w / 2 - 8, 444, 16, 7, "#ffd67a", 1);
    const start = this.platform.x + this.platform.w;
    line(
      c,
      [
        [start, 445],
        [
          start + Math.sin(this.rotation) * this.length,
          445 - Math.cos(this.rotation) * this.length,
        ],
      ],
      "#efc278",
      8,
    );
    const wy = 425 + (this.phase === "fall" ? this.cool ** 2 * 400 : 0);
    circle(c, this.walker, wy - 12, 9, "#f5e5c9");
    rect(c, this.walker - 7, wy - 4, 14, 22, "#e48378", 4);
    text(c, "THE QUIET CROSSING", 240, 555, 16, "#e3eedb");
  }
}

export class GravityEngine extends Engine {
  constructor(rng) {
    super(rng);
    this.y = 475;
    this.target = 475;
    this.hazards = [];
    this.spawn = 1.4;
    this.cool = 0;
  }
  action(k) {
    if (["tap", " ", "flip"].includes(k) && this.cool <= 0) {
      this.target = this.target === 475 ? 125 : 475;
      this.cool = 0.18;
    }
  }
  update(dt) {
    super.update(dt);
    this.cool -= dt;
    this.y += (this.target - this.y) * Math.min(1, dt * 8);
    const speed = 130 + Math.min(110, this.time * 0.65);
    this.spawn -= dt;
    if (this.spawn <= 0) {
      this.hazards.push({
        x: 520,
        top: this.rng() > 0.5,
        gap: this.time > 15 && this.rng() > 0.5,
        moving: this.time > 40 && this.rng() > 0.75,
        passed: false,
      });
      this.spawn = Math.max(1.15, 2.4 - this.time * 0.008);
    }
    this.hazards = this.hazards.filter((o) => {
      o.x -= speed * dt;
      const y = o.moving
        ? 300 + Math.sin(this.time * 2) * 130
        : o.top
          ? 125
          : 475;
      if (
        Math.abs(o.x - 105) < 32 &&
        (o.gap ? Math.abs(this.y - y) < 24 : Math.abs(this.y - y) < 47)
      )
        this.over = true;
      if (o.x < 65 && !o.passed) {
        o.passed = true;
        this.score += 50;
        this.burst(105, this.y, "#99e8e3", 5);
      }
      return o.x > -60;
    });
  }
  controls() {
    return [{ id: "flip", label: "Flip gravity · Space" }];
  }
  hud() {
    return `${this.target === 125 ? "CEILING" : "FLOOR"} · ${this.score / 50} hazards cleared`;
  }
  draw(c) {
    backdrop(c, "#123338", "#162634");
    for (let i = 0; i < 16; i++) {
      const x = (i * 42 - (this.reducedMotion ? 0 : this.time * 35)) % 530;
      line(
        c,
        [
          [x, 100],
          [x - 110, 500],
        ],
        "#68c3ba14",
        1,
      );
    }
    line(
      c,
      [
        [0, 100],
        [480, 100],
      ],
      "#8af1e5",
      5,
    );
    line(
      c,
      [
        [0, 500],
        [480, 500],
      ],
      "#8af1e5",
      5,
    );
    this.hazards.forEach((o) => {
      const y = o.moving
        ? 300 + Math.sin(this.time * 2) * 130
        : o.top
          ? 125
          : 475;
      if (o.gap) {
        rect(c, o.x - 27, o.top ? 95 : 490, 54, 15, "#172b35", 0);
        line(
          c,
          [
            [o.x - 25, y],
            [o.x + 25, y],
          ],
          "#f091ae",
          2,
        );
      } else
        for (let i = -1; i <= 1; i++)
          line(
            c,
            [
              [o.x + i * 18 - 9, y + (o.top ? -20 : 20)],
              [o.x + i * 18, y + (o.top ? 22 : -22)],
              [o.x + i * 18 + 9, y + (o.top ? -20 : 20)],
            ],
            "#ff96b1",
            5,
          );
    });
    bubble(c, 105, this.y, 15, "#a7f5df");
    line(
      c,
      [
        [76, this.y],
        [40, this.y],
      ],
      "#a7f5df50",
      5,
    );
    text(c, "FLIP / NEVER JUMP", 240, 560, 15, "#a4d5d4");
  }
}
