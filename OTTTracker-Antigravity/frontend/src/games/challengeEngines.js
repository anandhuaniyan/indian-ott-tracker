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
  backdrop,
  seeded,
} from "./engine";
import { directionKey, DIRECTIONS } from "./arcadeEngines";
import { CINE_MOVIES } from "./cineGuessData";

export const COLOR_NAMES = ["ROSE", "BLUE", "GOLD", "VIOLET", "MINT", "PEACH"];
export class ColorRushEngine extends Engine {
  constructor(rng) {
    super(rng);
    this.round = 0;
    this.combo = 0;
    this.nextQuestion();
  }
  nextQuestion() {
    this.count = Math.min(6, 3 + Math.floor(this.round / 8));
    this.ink = pick(this.count, this.rng);
    this.word = this.round < 5 ? this.ink : pick(this.count, this.rng);
    this.rule = this.round >= 5 && this.rng() < 0.5 ? "WORD" : "COLOR";
    this.answer = this.rule === "WORD" ? this.word : this.ink;
    this.limit = Math.max(1.5, 5 - this.round * 0.07);
    this.left = this.limit;
  }
  action(k) {
    const i = k.startsWith("answer:")
      ? +k.split(":")[1]
      : /^[1-6]$/.test(k)
        ? +k - 1
        : -1;
    if (i < 0 || i >= this.count) return;
    if (i !== this.answer) {
      this.over = true;
      this.say("The answer was " + COLOR_NAMES[this.answer]);
      return;
    }
    this.combo++;
    this.round++;
    this.score += 50 + Math.min(50, this.combo * 5);
    this.burst(240, 275, COLORS[this.ink], 8);
    this.nextQuestion();
  }
  update(dt) {
    super.update(dt);
    this.left -= dt;
    if (this.left <= 0) this.over = true;
  }
  controls() {
    return COLOR_NAMES.slice(0, this.count).map((name, i) => ({
      id: "answer:" + i,
      label: `${i + 1} · ${name}`,
      color: COLORS[i],
    }));
  }
  hud() {
    return `Round ${this.round + 1} · Combo ${this.combo} · ${Math.max(0, this.left).toFixed(1)}s`;
  }
  describe() {
    return `Rule ${this.rule}. Word ${COLOR_NAMES[this.word]}. Ink ${COLOR_NAMES[this.ink]}.`;
  }
  draw(c) {
    backdrop(c, "#382439", "#211c39");
    rect(c, 45, 95, 390, 65, "#ffffff0d", 16);
    text(c, "MATCH THE " + this.rule, 240, 136, 24, "#e6d5f3");
    c.strokeStyle = "#ffffff0c";
    c.lineWidth = 7;
    c.beginPath();
    c.arc(240, 280, 116, 0, Math.PI * 2);
    c.stroke();
    c.strokeStyle = COLORS[this.ink];
    c.lineWidth = 4;
    c.beginPath();
    c.arc(
      240,
      280,
      116,
      -Math.PI / 2,
      -Math.PI / 2 + Math.PI * 2 * Math.max(0, this.left / this.limit),
    );
    c.stroke();
    text(c, COLOR_NAMES[this.word], 240, 300, 55, COLORS[this.ink]);
    text(
      c,
      this.rule === "WORD"
        ? "The word, not the ink."
        : "The ink, not the word.",
      240,
      348,
      17,
      "#e2cadd",
    );
    rect(c, 60, 425, 360, 9, "#ffffff19", 5);
    rect(
      c,
      60,
      425,
      360 * Math.max(0, this.left / this.limit),
      9,
      "#f6b1d3",
      5,
    );
    text(c, "A CLEAR RULE / A QUICK MIND", 240, 540, 14, "#c9b5d2");
    for (let i = 0; i < this.count; i++) {
      bubble(
        c,
        240 + (i - (this.count - 1) / 2) * 38,
        486,
        12,
        COLORS[i],
        i + 1,
      );
    }
  }
}

export class MemoryEngine extends Engine {
  constructor(rng) {
    super(rng);
    this.sequence = [];
    this.round = 0;
    this.nextRound();
  }
  nextRound() {
    this.round++;
    this.size = this.round >= 6 ? 3 : 2;
    this.sequence.push(pick(this.size * this.size, this.rng));
    this.phase = "watch";
    this.timer = 0.7;
    this.show = -1;
    this.index = 0;
    this.input = 0;
    this.flash = -1;
    this.flashTime = 0;
  }
  action(k) {
    const i = k.startsWith("cell:")
      ? +k.split(":")[1]
      : /^[1-9]$/.test(k)
        ? +k - 1
        : -1;
    if (this.phase !== "repeat" || i < 0 || i >= this.size ** 2) return;
    this.flash = i;
    this.flashTime = 0.2;
    const expected = this.mastery?.reverse
      ? this.sequence[this.sequence.length - 1 - this.input]
      : this.sequence[this.input];
    if (i !== expected) {
      this.over = true;
      this.say("Sequence broken");
      return;
    }
    this.input++;
    if (this.input === this.sequence.length) {
      this.score += 100 * this.sequence.length;
      this.complete = true;
      this.say("Sequence complete");
    }
  }
  pointer(t, x, y) {
    if (t === "down") {
      const cell = 360 / this.size,
        col = Math.floor((x - 60) / cell),
        row = Math.floor((y - 150) / cell);
      if (col >= 0 && col < this.size && row >= 0 && row < this.size)
        this.action("cell:" + (row * this.size + col));
    }
  }
  nextLevel() {
    this.complete = false;
    this.level++;
    this.nextRound();
  }
  update(dt) {
    super.update(dt);
    this.flashTime -= dt;
    if (this.phase === "watch") {
      this.timer -= dt;
      if (this.timer <= 0) {
        if (this.show === -1) {
          if (this.index >= this.sequence.length) {
            this.phase = "repeat";
            return;
          }
          this.show = this.sequence[this.index++];
          this.timer = Math.max(0.25, 0.7 - this.round * 0.025);
        } else {
          this.show = -1;
          this.timer = 0.22;
        }
      }
    }
  }
  controls() {
    return Array.from({ length: this.size ** 2 }, (_, i) => ({
      id: "cell:" + i,
      label: "Cell " + (i + 1),
      disabled: this.phase !== "repeat",
      active: this.show === i,
    }));
  }
  hud() {
    return `Round ${this.round} · ${this.phase === "watch" ? "WATCH the sequence" : "YOUR TURN · " + this.input + "/" + this.sequence.length}`;
  }
  draw(c) {
    backdrop(c, "#252440", "#1e2941");
    text(
      c,
      this.phase === "watch"
        ? "WATCH & REMEMBER"
        : this.mastery?.reverse
          ? "REPEAT BACKWARDS"
          : "REPEAT THE SEQUENCE",
      240,
      101,
      24,
      "#dbd6f8",
    );
    const size = 360 / this.size;
    for (let i = 0; i < this.size ** 2; i++) {
      const x = 60 + (i % this.size) * size,
        y = 150 + Math.floor(i / this.size) * size,
        on = this.show === i || (this.flash === i && this.flashTime > 0);
      tile(
        c,
        x + 5,
        y + 5,
        size - 10,
        size - 10,
        on ? "#d5c8ff" : "#514d78",
        16,
      );
      rect(c, x + 13, y + 13, size - 26, 5, on ? "#fff1ff" : "#716b94", 2);
      text(
        c,
        i + 1,
        x + size / 2,
        y + size / 2 + 9,
        28,
        on ? "#382a62" : "#c9c1e6",
      );
    }
    text(c, "LET THE PATTERN FINISH BEFORE YOU TAP", 240, 562, 12, "#c0bddb");
    const count = Math.min(20, this.sequence.length);
    for (let i = 0; i < count; i++)
      circle(
        c,
        240 + (i - (count - 1) / 2) * 14,
        127,
        4,
        i < this.input ? "#d4cbff" : "#73628e",
      );
  }
}

export function mergeNumbers(columns, col, value) {
  const board = columns.map((c) => [...c]);
  board[col].push(value);
  let row = board[col].length - 1,
    points = 0,
    chain = 0;
  while (true) {
    const v = board[col][row];
    let matched = false;
    if (row > 0 && board[col][row - 1] === v) {
      board[col].splice(row, 1);
      row--;
      board[col][row] *= 2;
      matched = true;
    } else {
      const other = [col - 1, col + 1].find(
        (i) =>
          i >= 0 &&
          i < board.length &&
          board[i].length === row + 1 &&
          board[i][row] === v,
      );
      if (other !== undefined) {
        board[other].pop();
        board[col][row] *= 2;
        matched = true;
      }
    }
    if (!matched) break;
    chain++;
    points += board[col][row] * chain;
    if (chain > 20) break;
  }
  return { columns: board, points, chain };
}
export class NumberEngine extends Engine {
  constructor(rng) {
    super(rng);
    this.columns = Array.from({ length: 5 }, () => []);
    this.col = 2;
    this.next = 2;
    this.timer = 4;
    this.pending = null;
    this.drops = 0;
    this.chain = 0;
  }
  drop() {
    if (this.pending) return;
    if (this.columns[this.col].length >= 7) {
      this.over = true;
      return;
    }
    this.pending = { col: this.col, value: this.next, y: 95 };
    this.next =
      2 ** (1 + pick(Math.min(3, 2 + Math.floor(this.drops / 30)), this.rng));
  }
  action(k) {
    if (k.startsWith("col:") || /^[1-5]$/.test(k)) {
      this.col = k.startsWith("col:") ? +k.split(":")[1] : +k - 1;
      this.drop();
    }
    if (["ArrowLeft", "a"].includes(k)) this.col = clamp(this.col - 1, 0, 4);
    if (["ArrowRight", "d"].includes(k)) this.col = clamp(this.col + 1, 0, 4);
    if ([" ", "drop"].includes(k)) this.drop();
  }
  pointer(t, x) {
    if (t === "down") {
      this.col = clamp(Math.floor((x - 40) / 80), 0, 4);
      this.drop();
    }
  }
  update(dt) {
    super.update(dt);
    if (this.pending) {
      const p = this.pending,
        target = 513 - this.columns[p.col].length * 56;
      p.y += dt * 520;
      if (p.y >= target) {
        const result = mergeNumbers(this.columns, p.col, p.value);
        this.columns = result.columns;
        this.score += result.points;
        this.chain = result.chain;
        this.drops++;
        if (result.chain) {
          this.burst(80 + p.col * 80, target, "#f7d58f");
          this.say(`Chain ×${result.chain} · +${result.points}`);
        }
        this.pending = null;
        this.timer = Math.max(1.05, 4 - this.drops * 0.025);
      }
    } else {
      this.timer -= dt;
      if (this.timer <= 0) this.drop();
    }
  }
  controls() {
    return this.columns.map((_, i) => ({
      id: "col:" + i,
      label: "Column " + (i + 1),
      active: this.col === i,
    }));
  }
  hud() {
    return `Next ${this.next} · ${Math.max(0, this.timer).toFixed(1)}s · ${this.drops} drops · Chain ×${this.chain}`;
  }
  draw(c) {
    backdrop(c, "#353345", "#262d3f");
    for (let i = 0; i < 5; i++) {
      rect(
        c,
        42 + i * 80,
        128,
        76,
        413,
        i === this.col ? "#ffffff15" : "#ffffff06",
        8,
      );
      for (let j = 0; j < 7; j++)
        rect(c, 47 + i * 80, 147 + j * 56, 66, 49, "#ffffff06", 5);
      this.columns[i].forEach((v, j) => {
        const y = 513 - j * 56;
        tile(c, 47 + i * 80, y - 23, 66, 49, COLORS[Math.log2(v) % 6], 8);
        text(c, v, 80 + i * 80, y + 9, v > 999 ? 18 : 24, "#283046");
      });
    }
    line(
      c,
      [
        [40, 141],
        [440, 141],
      ],
      "#ff8a9c",
      2,
    );
    if (this.pending) {
      rect(
        c,
        47 + this.pending.col * 80,
        this.pending.y - 23,
        66,
        49,
        "#f8dfa5",
        8,
      );
      text(
        c,
        this.pending.value,
        80 + this.pending.col * 80,
        this.pending.y + 9,
        24,
        "#283046",
      );
    } else bubble(c, 80 + this.col * 80, 90, 25, "#f8dfa5", this.next);
    text(c, "EQUAL TILES / EXPONENTIAL POSSIBILITIES", 240, 580, 12, "#d5d0dd");
  }
}

export function buildMaze(level, seed = level * 997) {
  const n = level >= 5 ? 9 : 7,
    rng = seeded(seed),
    grid = Array(n * n).fill(1),
    stack = [n + 1];
  grid[n + 1] = 0;
  while (stack.length) {
    const i = stack.at(-1),
      x = i % n,
      y = Math.floor(i / n),
      choices = [
        [2, 0],
        [-2, 0],
        [0, 2],
        [0, -2],
      ].filter(
        ([dx, dy]) =>
          x + dx > 0 &&
          x + dx < n - 1 &&
          y + dy > 0 &&
          y + dy < n - 1 &&
          grid[(y + dy) * n + x + dx],
      );
    if (!choices.length) {
      stack.pop();
      continue;
    }
    const [dx, dy] = choices[pick(choices.length, rng)],
      next = (y + dy) * n + x + dx;
    grid[(y + dy / 2) * n + x + dx / 2] = 0;
    grid[next] = 0;
    stack.push(next);
  }
  return { grid, n };
}
export const laserPhase = (time, index, level) => {
  const period = Math.max(2.8, 4.5 - level * 0.08),
    phase = (time + index * 0.71) % period;
  return phase > period - 1 ? "on" : phase > period - 1.65 ? "warn" : "off";
};
export class LaserEngine extends Engine {
  constructor(rng) {
    super(rng);
    this.load();
  }
  load() {
    Object.assign(
      this,
      buildMaze(
        this.level,
        this.dailySeed ? this.dailySeed + this.level : undefined,
      ),
    );
    this.player = this.n + 1;
    this.exit = this.n * (this.n - 1) - 2;
    const floor = this.grid
      .map((v, i) => (v === 0 ? i : -1))
      .filter((i) => i >= 0 && i !== this.player && i !== this.exit);
    this.cores = new Set([
      floor[Math.floor(floor.length * 0.25)],
      floor[Math.floor(floor.length * 0.55)],
      floor[Math.floor(floor.length * 0.8)],
    ]);
    this.lasers = floor.filter((i, j) => j % 5 === 2 && !this.cores.has(i));
    this.moves = 0;
    this.preview = 2;
    this.clock = 0;
    this.cool = 0;
  }
  action(k) {
    const d = directionKey(k) || k;
    if (!DIRECTIONS[d] || this.preview > 0 || this.cool > 0) return;
    const [dx, dy] = DIRECTIONS[d],
      i = this.player + dx + dy * this.n;
    if (i < 0 || i >= this.grid.length || this.grid[i]) return;
    this.player = i;
    this.moves++;
    this.cool = 0.1;
    if (this.cores.delete(i)) {
      this.score += 100;
      this.burst(
        40 + (((i % this.n) + 0.5) * 400) / this.n,
        100 + ((Math.floor(i / this.n) + 0.5) * 400) / this.n,
        "#85efe9",
      );
    }
    if (i === this.exit && !this.cores.size) {
      this.score += Math.max(100, 1000 - this.moves * 10);
      this.complete = true;
    }
  }
  pointer(t, x, y) {
    if (t === "down") {
      const px = 40 + (((this.player % this.n) + 0.5) * 400) / this.n,
        py = 100 + ((Math.floor(this.player / this.n) + 0.5) * 400) / this.n,
        dx = x - px,
        dy = y - py;
      this.action(
        Math.abs(dx) > Math.abs(dy)
          ? dx > 0
            ? "right"
            : "left"
          : dy > 0
            ? "down"
            : "up",
      );
    }
  }
  update(dt) {
    super.update(dt);
    this.cool -= dt;
    if (this.preview > 0) {
      this.preview -= dt;
      return;
    }
    this.clock += dt;
    const index = this.lasers.indexOf(this.player);
    if (
      !this.empActive &&
      index >= 0 &&
      laserPhase(this.clock, index, this.level) === "on"
    )
      this.over = true;
  }
  nextLevel() {
    this.level++;
    this.complete = false;
    this.load();
  }
  controls() {
    return ["up", "left", "down", "right"].map((id) => ({
      id,
      label: id.toUpperCase(),
    }));
  }
  hud() {
    return this.preview > 0
      ? `Pattern preview · ${Math.ceil(this.preview)}s`
      : `Maze ${this.level} · ${this.cores.size} cores left · ${this.moves} moves`;
  }
  draw(c) {
    backdrop(c, "#221d36", "#242c43");
    const size = 400 / this.n;
    this.grid.forEach((wall, i) => {
      const x = 40 + (i % this.n) * size,
        y = 100 + Math.floor(i / this.n) * size;
      rect(
        c,
        x + 1,
        y + 1,
        size - 2,
        size - 2,
        wall ? "#4d4866" : "#151e32",
        4,
      );
      if (wall) rect(c, x + 4, y + 4, size - 8, 3, "#79718b", 1);
      if (this.cores.has(i))
        diamond(c, x + size / 2, y + size / 2, 9, "#a2f2de");
      if (i === this.exit)
        text(
          c,
          this.cores.size ? "LOCK" : "EXIT",
          x + size / 2,
          y + size / 2 + 4,
          10,
          "#f7d592",
        );
    });
    this.lasers.forEach((cell, i) => {
      const x = 40 + (cell % this.n) * size,
        y = 100 + Math.floor(cell / this.n) * size,
        phase = this.empActive
          ? "off"
          : this.preview > 0
            ? "warn"
            : laserPhase(this.clock, i, this.level);
      c.setLineDash(phase === "warn" ? [4, 5] : []);
      line(
        c,
        [
          [x + 5, y + size / 2],
          [x + size - 5, y + size / 2],
        ],
        phase === "on" ? "#ff81b0" : phase === "warn" ? "#e6adcd" : "#593953",
        phase === "on" ? 5 : 2,
      );
      c.setLineDash([]);
    });
    bubble(
      c,
      40 + ((this.player % this.n) + 0.5) * size,
      100 + (Math.floor(this.player / this.n) + 0.5) * size,
      12,
      "#d8c1ff",
    );
    text(c, "DASHED: WARNING / SOLID: DANGER", 240, 550, 14, "#d7c2df");
  }
}

export class CineGuessEngine extends Engine {
  constructor(rng) {
    super(rng);
    this.round = 0;
    this.combo = 0;
    this.solved = 0;
    this.lives = 3;
    this.maxRounds = 5;
    this.nextRound();
  }
  nextRound() {
    const list = CINE_MOVIES;
    this.movieIdx = pick(list.length, this.rng);
    this.movie = list[this.movieIdx];
    const distractors = [];
    while (distractors.length < 3) {
      const idx = pick(list.length, this.rng);
      if (idx !== this.movieIdx && !distractors.includes(idx)) {
        distractors.push(idx);
      }
    }
    const correctSlot = pick(4, this.rng);
    this.options = [];
    let dIdx = 0;
    for (let i = 0; i < 4; i++) {
      if (i === correctSlot) {
        this.options.push({ title: this.movie.title, correct: true });
      } else {
        this.options.push({
          title: list[distractors[dIdx++]].title,
          correct: false,
        });
      }
    }
  }
  action(k) {
    const slot = k.startsWith("option:")
      ? +k.split(":")[1]
      : /^[1-4]$/.test(k)
        ? +k - 1
        : -1;
    if (slot < 0 || slot >= this.options.length) return;
    if (this.options[slot].eliminated || this.over) return;
    if (this.options[slot].correct) {
      this.combo++;
      this.solved++;
      this.round++;
      this.score += 200 + Math.min(200, this.combo * 25);
      this.burst(240, 320, "#fbbf24", 12);
      if (this.round >= this.maxRounds) {
        this.over = true;
      } else {
        this.nextRound();
      }
    } else {
      this.combo = 0;
      this.lives--;
      this.burst(240, 320, "#ef4444", 8);
      if (this.lives <= 0) {
        this.over = true;
      }
    }
  }
  update(dt) {
    super.update(dt);
  }
  controls() {
    return this.options.map((opt, i) => ({
      id: "option:" + i,
      label: `${i + 1}. ${opt.title}`,
      disabled: !!opt.eliminated,
    }));
  }
  hud() {
    return `FILM ${this.round + 1}/${this.maxRounds} • STREAK ${this.combo} • LIVES ${this.lives}`;
  }
  draw(c) {
    backdrop(c, "#1a162b", "#121829");
    rect(c, 70, 70, 340, 50, "#0f172a", 6);
    for (let i = 0; i < 6; i++) {
      line(
        c,
        [
          [90 + i * 50, 70],
          [120 + i * 50, 120],
        ],
        "#f59e0b",
        6,
      );
    }
    rect(c, 60, 130, 360, 110, "#1e293b", 8);
    text(c, this.movie.emojis, 240, 185, 26, "#ffffff");
    text(
      c,
      `${this.movie.year} • ${this.movie.language}`,
      240,
      222,
      14,
      "#94a3b8",
    );
    this.options.forEach((opt, i) => {
      const y = 265 + i * 65;
      rect(c, 60, y, 360, 52, "#1e293b", 8);
      rect(c, 64, y + 4, 352, 44, "#0f172a", 6);
      text(c, `${i + 1}. ${opt.title}`, 240, y + 31, 15, "#f8fafc");
    });
  }
}
