import {
  Engine,
  COLORS,
  clamp,
  pick,
  rect,
  circle,
  line,
  text,
  bubble,
  backdrop,
  distance,
} from "./engine";

export function connectedHex(board, index) {
  const first = board[index];
  if (!first) return [];
  const seen = new Set([index]),
    todo = [index];
  while (todo.length) {
    const n = todo.pop();
    board.forEach((b, i) => {
      if (
        b &&
        b.color === first.color &&
        !seen.has(i) &&
        distance(board[n], b) < 43
      ) {
        seen.add(i);
        todo.push(i);
      }
    });
  }
  return [...seen];
}
export function anchoredHex(board) {
  const seen = new Set(),
    todo = [];
  board.forEach((b, i) => {
    if (b.row === 0) {
      seen.add(i);
      todo.push(i);
    }
  });
  while (todo.length) {
    const n = todo.pop();
    board.forEach((b, i) => {
      if (!seen.has(i) && distance(board[n], b) < 43) {
        seen.add(i);
        todo.push(i);
      }
    });
  }
  return seen;
}
const hexPoint = (row, col, ceiling = 70) => ({
  row,
  col,
  x: 30 + col * 42 + (row % 2) * 21,
  y: ceiling + row * 36.37,
});
export class BubbleEngine extends Engine {
  constructor(rng) {
    super(rng);
    this.angle = -Math.PI / 2;
    this.shots = 0;
    this.combo = 0;
    this.falling = [];
    this.load();
  }
  load() {
    this.ceiling = 70;
    this.projectile = null;
    this.board = [];
    const colors = Math.min(6, 3 + Math.floor((this.level - 1) / 2));
    for (let row = 0; row < 4 + Math.min(3, this.level); row++)
      for (let col = 0; col < (row % 2 ? 10 : 11); col++)
        this.board.push({
          ...hexPoint(row, col),
          color: pick(colors, this.rng),
        });
    this.next = pick(colors, this.rng);
  }
  action(k) {
    if (["ArrowLeft", "a", "left"].includes(k))
      this.angle = clamp(this.angle - 0.08, -Math.PI + 0.2, -0.2);
    if (["ArrowRight", "d", "right"].includes(k))
      this.angle = clamp(this.angle + 0.08, -Math.PI + 0.2, -0.2);
    if (["tap", " ", "shoot"].includes(k) && !this.projectile) {
      this.projectile = {
        x: 240,
        y: 540,
        vx: Math.cos(this.angle) * 470,
        vy: Math.sin(this.angle) * 470,
        color: this.next,
      };
      const available = [...new Set(this.board.map((b) => b.color))];
      this.next = available[pick(available.length, this.rng)] ?? 0;
      this.shots++;
    }
  }
  pointer(t, x, y) {
    if (y < 520)
      this.angle = clamp(Math.atan2(y - 540, x - 240), -Math.PI + 0.2, -0.2);
    if (t === "down") this.action("shoot");
  }
  attach() {
    const p = this.projectile;
    const slots = [];
    for (let row = 0; row < 13; row++)
      for (let col = 0; col < (row % 2 ? 10 : 11); col++) {
        const slot = hexPoint(row, col, this.ceiling);
        if (
          !this.board.some((b) => b.row === row && b.col === col) &&
          (row === 0 || this.board.some((b) => distance(b, slot) < 43))
        )
          slots.push(slot);
      }
    slots.sort((a, b) => distance(a, p) - distance(b, p));
    const chosen = slots[0];
    if (!chosen) {
      this.over = true;
      return;
    }
    this.board.push({ ...chosen, color: p.color });
    this.projectile = null;
    const group = connectedHex(this.board, this.board.length - 1);
    if (group.length >= 3) {
      this.combo++;
      this.score += group.length * 20 * this.combo;
      const ids = new Set(group);
      this.board = this.board.filter((b, i) => {
        if (ids.has(i)) this.burst(b.x, b.y, COLORS[b.color], 6);
        return !ids.has(i);
      });
      const fixed = anchoredHex(this.board);
      this.board = this.board.filter((b, i) => {
        if (!fixed.has(i)) {
          this.falling.push({ ...b, vy: 30 });
          this.score += 30;
        }
        return fixed.has(i);
      });
      this.say(`${group.length} pop · combo ${this.combo}`);
    } else this.combo = 0;
    if (this.shots % 5 === 0) {
      this.ceiling += 16;
      this.board.forEach((b) => (b.y += 16));
      this.say("Ceiling descending");
    }
    if (this.board.some((b) => b.y + 20 > 490)) this.over = true;
    if (!this.board.length) {
      this.score += 500;
      this.complete = true;
    }
  }
  nextLevel() {
    this.level++;
    this.complete = false;
    this.load();
  }
  update(dt) {
    super.update(dt);
    if (this.projectile) {
      const p = this.projectile;
      p.x += p.vx * dt;
      p.y += p.vy * dt;
      if (p.x < 20 || p.x > 460) {
        p.x = clamp(p.x, 20, 460);
        p.vx *= -1;
      }
      if (p.y <= this.ceiling || this.board.some((b) => distance(p, b) < 39))
        this.attach();
    }
    this.falling = this.falling.filter((b) => {
      b.vy += 400 * dt;
      b.y += b.vy * dt;
      return b.y < 630;
    });
  }
  controls() {
    return [
      { id: "left", label: "Aim left" },
      { id: "shoot", label: "Shoot · Space" },
      { id: "right", label: "Aim right" },
    ];
  }
  hud() {
    return `Level ${this.level} · Ceiling in ${5 - (this.shots % 5)} shots · Combo ×${this.combo} · ${this.board.length} bubbles`;
  }
  draw(c) {
    backdrop(c, "#182c47", "#183b4c");
    rect(c, 8, 55, 464, 495, "#0b182c55", 18);
    line(
      c,
      [
        [15, 490],
        [465, 490],
      ],
      "#ff9bba77",
      2,
    );
    this.board.forEach((b) =>
      bubble(c, b.x, b.y, 19, COLORS[b.color], b.color + 1),
    );
    this.falling.forEach((b) => bubble(c, b.x, b.y, 19, COLORS[b.color]));
    if (this.projectile)
      bubble(
        c,
        this.projectile.x,
        this.projectile.y,
        19,
        COLORS[this.projectile.color],
      );
    else {
      let x = 240,
        y = 540,
        vx = Math.cos(this.angle),
        vy = Math.sin(this.angle);
      for (let i = 0; i < 65; i++) {
        x += vx * 8;
        y += vy * 8;
        if (x < 20 || x > 460) {
          vx *= -1;
          x = clamp(x, 20, 460);
        }
        if (
          y < this.ceiling ||
          this.board.some((b) => Math.hypot(x - b.x, y - b.y) < 40)
        )
          break;
        if (i % 2 === 0) circle(c, x, y, 2, "#c8eafb70");
      }
    }
    circle(c, 240, 555, 35, "#8bc3d950");
    bubble(c, 240, 540, 20, COLORS[this.next], this.next + 1);
    text(c, "BANK SHOTS WELCOME", 240, 592, 13, "#b0c9dd");
  }
}

export const FRUITS = [
  ["Blueberry", 13, "#949be5"],
  ["Cherry", 17, "#ed6f8a"],
  ["Strawberry", 22, "#ff8293"],
  ["Orange", 27, "#ffb35c"],
  ["Apple", 33, "#c5da7f"],
  ["Peach", 40, "#ffc1a0"],
  ["Coconut", 47, "#c6a58a"],
  ["Melon", 55, "#cae3aa"],
  ["Watermelon", 65, "#81c8a0"],
];
export function fruitArt(c, f) {
  const r = FRUITS[f.level][1],
    color = FRUITS[f.level][2];
  bubble(c, f.x, f.y, r, color);
  if (f.level === 2) {
    for (let j = 0; j < 7; j++)
      circle(
        c,
        f.x + Math.cos(j * 2) * r * 0.55,
        f.y + Math.sin(j * 2) * r * 0.55,
        1.5,
        "#fff1b9",
      );
  }
  if (f.level >= 7) {
    for (let j = -1; j <= 1; j++) {
      c.strokeStyle = "#507d6950";
      c.lineWidth = 3;
      c.beginPath();
      c.ellipse(f.x + j * r * 0.25, f.y, r * 0.25, r * 0.88, 0, 0, Math.PI * 2);
      c.stroke();
    }
  }
  line(
    c,
    [
      [f.x, f.y - r + 3],
      [f.x + 3, f.y - r - 7],
    ],
    "#a5cf86",
    3,
  );
  circle(c, f.x + 7, f.y - r - 4, 4, "#84bc75");
  circle(c, f.x - r * 0.25, f.y + 2, 2, "#473e47");
  circle(c, f.x + r * 0.25, f.y + 2, 2, "#473e47");
  c.strokeStyle = "#473e47";
  c.lineWidth = 1.5;
  c.beginPath();
  c.arc(f.x, f.y + 4, 3, 0, Math.PI);
  c.stroke();
  circle(c, f.x - r * 0.42, f.y + 6, r * 0.1, "#ed83984d");
  circle(c, f.x + r * 0.42, f.y + 6, r * 0.1, "#ed83984d");
}
export class FruitEngine extends Engine {
  constructor(rng) {
    super(rng);
    this.fruits = [];
    this.x = 240;
    this.next = 0;
    this.cool = 0;
    this.danger = 0;
    this.id = 0;
  }
  action(k) {
    if (["ArrowLeft", "a", "left"].includes(k))
      this.x = clamp(this.x - 18, 50, 430);
    if (["ArrowRight", "d", "right"].includes(k))
      this.x = clamp(this.x + 18, 50, 430);
    if (["tap", " ", "drop"].includes(k) && this.cool <= 0) {
      this.fruits.push({
        id: this.id++,
        x: this.x,
        y: 80,
        vx: 0,
        vy: 0,
        level: this.next,
        age: 0,
      });
      this.next = pick(3, this.rng);
      this.cool = 0.48;
    }
  }
  pointer(t, x) {
    this.x = clamp(x, 50, 430);
    if (t === "down") this.action("drop");
  }
  step(dt) {
    for (const f of this.fruits) {
      const r = FRUITS[f.level][1];
      f.age += dt;
      f.vy += 620 * dt;
      f.x += f.vx * dt;
      f.y += f.vy * dt;
      f.vx *= Math.exp(-0.8 * dt);
      if (f.x - r < 25 || f.x + r > 455) {
        f.x = clamp(f.x, 25 + r, 455 - r);
        f.vx *= -0.35;
      }
      if (f.y + r > 560) {
        f.y = 560 - r;
        f.vy = -Math.abs(f.vy) * 0.16;
        f.vx *= 0.92;
      }
    }
    const consumed = new Set(),
      born = [];
    for (let pass = 0; pass < 4; pass++)
      for (let i = 0; i < this.fruits.length; i++)
        for (let j = i + 1; j < this.fruits.length; j++) {
          const a = this.fruits[i],
            b = this.fruits[j];
          if (consumed.has(a.id) || consumed.has(b.id)) continue;
          let dx = b.x - a.x,
            dy = b.y - a.y,
            d = Math.hypot(dx, dy),
            sum = FRUITS[a.level][1] + FRUITS[b.level][1];
          if (d >= sum) continue;
          if (a.level === b.level && a.level < 8) {
            consumed.add(a.id);
            consumed.add(b.id);
            born.push({
              id: this.id++,
              x: (a.x + b.x) / 2,
              y: (a.y + b.y) / 2,
              vx: (a.vx + b.vx) / 2,
              vy: -30,
              level: a.level + 1,
              age: 0,
            });
            this.score += 2 ** (a.level + 1) * 10;
            this.burst(a.x, a.y, FRUITS[a.level][2], 8);
            continue;
          }
          if (d < 0.01) {
            dx = 0.01;
            d = 0.01;
          }
          const nx = dx / d,
            ny = dy / d,
            penetration = sum - d,
            ma = FRUITS[a.level][1] ** 2,
            mb = FRUITS[b.level][1] ** 2;
          a.x -= (nx * penetration * mb) / (ma + mb);
          a.y -= (ny * penetration * mb) / (ma + mb);
          b.x += (nx * penetration * ma) / (ma + mb);
          b.y += (ny * penetration * ma) / (ma + mb);
          const v = (b.vx - a.vx) * nx + (b.vy - a.vy) * ny;
          if (v < 0) {
            const impulse = (-1.15 * v) / (1 / ma + 1 / mb);
            a.vx -= (impulse * nx) / ma;
            a.vy -= (impulse * ny) / ma;
            b.vx += (impulse * nx) / mb;
            b.vy += (impulse * ny) / mb;
          }
        }
    this.fruits = [...this.fruits.filter((f) => !consumed.has(f.id)), ...born];
  }
  update(dt) {
    super.update(dt);
    this.cool -= dt;
    this.step(dt / 2);
    this.step(dt / 2);
    const high = this.fruits.some(
      (f) => f.age > 1.5 && f.y - FRUITS[f.level][1] < 115,
    );
    this.danger = high ? this.danger + dt : 0;
    if (this.danger > 2.5 || this.fruits.length > 100) this.over = true;
  }
  controls() {
    return [
      { id: "left", label: "Aim left" },
      { id: "drop", label: "Drop fruit · Space" },
      { id: "right", label: "Aim right" },
    ];
  }
  hud() {
    return `Next: ${FRUITS[this.next][0]} · ${this.danger > 0 ? "Danger " + Math.max(0, 2.5 - this.danger).toFixed(1) + "s" : "Merge touching twins"}`;
  }
  draw(c) {
    backdrop(c, "#3c303d", "#6d4b49");
    rect(c, 21, 105, 438, 460, "#fff3d312", 15);
    line(
      c,
      [
        [25, 110],
        [25, 560],
        [455, 560],
        [455, 110],
      ],
      "#edd3b390",
      5,
    );
    c.setLineDash([6, 8]);
    line(
      c,
      [
        [25, 115],
        [455, 115],
      ],
      this.danger ? "#ff8398" : "#f5c5a355",
      2,
    );
    c.setLineDash([]);
    line(
      c,
      [
        [this.x, 55],
        [this.x, 545],
      ],
      "#ffffff16",
      1,
    );
    fruitArt(c, { x: this.x, y: 66, level: this.next });
    this.fruits.forEach((f) => fruitArt(c, f));
    for (let i = 0; i < 9; i++) {
      c.save();
      c.translate(45 + i * 49, 586);
      const scale = 10 / FRUITS[i][1];
      c.scale(scale, scale);
      fruitArt(c, { x: 0, y: 0, level: i });
      c.restore();
    }
  }
}
