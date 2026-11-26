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

export const CROPS = [
  { name: "Wheat", seconds: 8, value: 8, color: "#e7c779" },
  { name: "Carrot", seconds: 14, value: 17, color: "#f7a870" },
  { name: "Corn", seconds: 23, value: 32, color: "#ffe182" },
  { name: "Strawberry", seconds: 34, value: 52, color: "#f18c9c" },
];
export class FarmEngine extends Engine {
  constructor(rng) {
    super(rng);
    this.plots = Array.from({ length: 9 }, () => null);
    this.unlocked = 6;
    this.crop = 0;
    this.coins = 0;
    this.speed = 0;
    this.value = 0;
    this.order = 0;
    this.delivered = 0;
    this.harvests = 0;
    this.orderCrop = 0;
    this.focus = 0;
  }
  action(k) {
    if (k.startsWith("crop:")) {
      this.crop = +k.split(":")[1];
      return;
    }
    if (k === "speed" || k === "value" || k === "plot") {
      const cost = k === "plot" ? 70 : (this[k] + 1) * 55;
      if (this.coins < cost) {
        this.say("Harvest more coins first");
        return;
      }
      if (k === "plot" && this.unlocked < 9) {
        this.unlocked++;
        this.coins -= cost;
      } else if (k !== "plot" && this[k] < 4) {
        this[k]++;
        this.coins -= cost;
      }
      return;
    }
    if (k.startsWith("plot:")) this.work(+k.split(":")[1]);
    const dir = directionKey(k);
    if (dir) {
      const [dx, dy] = DIRECTIONS[dir];
      this.focus = clamp(this.focus + dx + dy * 3, 0, this.unlocked - 1);
    }
    if (k === " ") this.work(this.focus);
  }
  work(i) {
    if (i >= this.unlocked || i < 0) return;
    const p = this.plots[i];
    if (!p) {
      this.plots[i] = { crop: this.crop, growth: 0 };
      this.say(`Planted ${CROPS[this.crop].name}`);
    } else if (p.growth >= 1) {
      const value = Math.round(CROPS[p.crop].value * (1 + this.value * 0.25));
      this.coins += value;
      this.score += value * 10;
      this.say(`Harvest +${value} coins`);
      this.harvests++;
      if (p.crop === this.orderCrop) {
        this.delivered++;
        if (this.delivered === 3) {
          this.coins += 35;
          this.score += 300;
          this.order++;
          this.orderCrop = this.order % 4;
          this.delivered = 0;
          this.say("Order delivered! +35 coins");
        }
      }
      this.burst(
        112 + (i % 3) * 125,
        268 + Math.floor(i / 3) * 89,
        CROPS[p.crop].color,
      );
      this.plots[i] = null;
    } else this.say("Still growing · try another plot");
  }
  pointer(t, x, y) {
    if (t === "down") {
      const col = Math.floor((x - 48) / 125),
        row = Math.floor((y - 219) / 89);
      if (col >= 0 && col < 3 && row >= 0 && row < 3) this.work(row * 3 + col);
    }
  }
  update(dt) {
    super.update(dt);
    this.plots.forEach((p) => {
      if (p)
        p.growth = Math.min(
          1,
          p.growth +
            (dt *
              (1 + this.speed * 0.2) *
              (this.time > 120 && Math.floor(this.time / 30) % 2 ? 1.18 : 1)) /
              CROPS[p.crop].seconds,
        );
    });
    if (this.time >= 240) this.over = true;
  }
  controls() {
    return [
      ...CROPS.map((c, i) => ({
        id: "crop:" + i,
        label: c.name + " · " + c.seconds + "s",
        active: this.crop === i,
      })),
      {
        id: "speed",
        label:
          "Growth " + this.speed + "/4 · " + (this.speed + 1) * 55 + " coins",
        disabled: this.speed >= 4,
      },
      {
        id: "value",
        label:
          "Value " + this.value + "/4 · " + (this.value + 1) * 55 + " coins",
        disabled: this.value >= 4,
      },
      {
        id: "plot",
        label: "Extra plot · 70 coins",
        disabled: this.unlocked >= 9,
      },
    ];
  }
  hud() {
    return `${Math.ceil(240 - this.time)}s to sunset · ${this.coins} coins · Order: ${CROPS[this.orderCrop].name} ${this.delivered}/3`;
  }
  draw(c) {
    backdrop(c, "#658f6c", "#8cac76");
    for (let i = 0; i < 100; i++) {
      const x = (i * 71) % 480,
        y = (i * 59) % 600;
      line(
        c,
        [
          [x, y],
          [x + 2, y - 4],
        ],
        "#315f3730",
        1,
      );
    }
    rect(c, 32, 193, 410, 328, "#d9c499", 20);
    rect(c, 300, 96, 112, 88, "#af6460");
    c.fillStyle = "#6f4550";
    c.beginPath();
    c.moveTo(286, 98);
    c.lineTo(356, 46);
    c.lineTo(426, 98);
    c.fill();
    rect(c, 342, 132, 31, 52, "#684948");
    line(
      c,
      [
        [342, 132],
        [373, 184],
        [373, 132],
        [342, 184],
      ],
      "#f2d5b4",
      3,
    );
    rect(c, 95, 81, 54, 75, "#806d54");
    circle(c, 120, 82, 46, "#466b50");
    circle(c, 100, 71, 27, "#658656");
    for (let i = 0; i < 10; i++) {
      rect(c, 15 + i * 48, 531, 8, 34, "#eedbb4", 2);
    }
    line(
      c,
      [
        [16, 541],
        [460, 541],
      ],
      "#eedbb4",
      5,
    );
    this.plots.forEach((p, i) => {
      const x = 48 + (i % 3) * 125,
        y = 219 + Math.floor(i / 3) * 89;
      tile(c, x, y, 110, 72, i < this.unlocked ? "#755343" : "#8d9576", 10);
      for (let j = 0; j < 4; j++)
        line(
          c,
          [
            [x + 8, y + 16 + j * 14],
            [x + 102, y + 16 + j * 14],
          ],
          "#a67c5155",
          2,
        );
      if (i >= this.unlocked) {
        text(c, "LOCKED", x + 55, y + 42, 12, "#e4e5cd");
        return;
      }
      if (p) {
        const plant = CROPS[p.crop];
        for (let n = 0; n < 6; n++) {
          const px = x + 20 + (n % 3) * 35,
            py = y + 28 + Math.floor(n / 3) * 28,
            h = 5 + p.growth * 20;
          line(
            c,
            [
              [px, py],
              [px, py - h],
            ],
            "#a1c889",
            3,
          );
          circle(c, px - 4, py - h / 2, 3, "#a7c981");
          if (p.growth > 0.6)
            bubble(c, px, py - h, 3 + p.growth * 4, plant.color);
        }
        rect(
          c,
          x + 6,
          y + 64,
          98 * p.growth,
          3,
          p.growth >= 1 ? "#f9d978" : "#add39b",
          2,
        );
      } else text(c, "+ PLANT", x + 55, y + 42, 12, "#d5bca3");
      if (this.focus === i)
        line(
          c,
          [
            [x + 2, y + 4],
            [x + 2, y + 68],
            [x + 108, y + 68],
            [x + 108, y + 4],
            [x + 2, y + 4],
          ],
          "#f7e5b0",
          2,
        );
    });
    text(
      c,
      this.time > 120 && Math.floor(this.time / 30) % 2
        ? "SOFT RAIN · GROWTH +18%"
        : "LITTLE MEADOW FARM",
      240,
      582,
      14,
      "#203e2a",
    );
  }
}

export function legalMove(from, to) {
  return (
    !!from.length && to.length < 4 && (!to.length || from.at(-1) === to.at(-1))
  );
}
export function pour(tubes, from, to) {
  if (from === to || !legalMove(tubes[from], tubes[to])) return null;
  const copy = tubes.map((t) => [...t]),
    color = copy[from].at(-1);
  let count = 0;
  while (
    copy[from].length &&
    copy[from].at(-1) === color &&
    copy[to].length < 4
  ) {
    copy[to].push(copy[from].pop());
    count++;
  }
  return { tubes: copy, count, color };
}
export const sortedTubes = (tubes) =>
  tubes.every(
    (t) => !t.length || (t.length === 4 && t.every((v) => v === t[0])),
  );
export function scrambleSort(colors, seed) {
  const rng = seeded(seed),
    tubes = Array.from({ length: colors + 2 }, (_, i) =>
      i < colors ? Array(4).fill(i) : [],
    ),
    solution = [];
  // Reverse legal SINGLE-unit pours; their inverse is always legal (the UI pours a run).
  for (let step = 0; step < 120; step++) {
    const moves = [];
    tubes.forEach((a, i) => {
      if (a.length && (a.length === 1 || a.at(-1) === a.at(-2)))
        tubes.forEach((b, j) => {
          if (i !== j && b.length < 4 && b.at(-1) !== a.at(-1))
            moves.push([i, j]);
        });
    });
    if (!moves.length) break;
    const [a, b] = moves[pick(moves.length, rng)];
    tubes[b].push(tubes[a].pop());
    solution.unshift([b, a]);
  }
  return { tubes, solution };
}
export class SortEngine extends Engine {
  constructor(rng) {
    super(rng);
    this.load();
  }
  load() {
    this.tubes = scrambleSort(
      Math.min(6, this.level + 2),
      (this.dailySeed || 70) + this.level,
    ).tubes;
    this.selected = null;
    this.moves = 0;
    this.history = [];
    this.pourAnim = null;
    this.focus = 0;
  }
  choose(i) {
    if (
      this.pourAnim ||
      !Number.isInteger(i) ||
      i < 0 ||
      i >= this.tubes.length
    )
      return;
    if (this.selected === null) {
      if (this.tubes[i].length) this.selected = i;
      return;
    }
    if (i === this.selected) {
      this.selected = null;
      return;
    }
    const from = this.selected,
      result = pour(this.tubes, from, i);
    if (!result) {
      this.say("Match the top number · leave enough room");
      return;
    }
    this.history.push({
      tubes: this.tubes.map((t) => [...t]),
      moves: this.moves,
    });
    this.tubes = result.tubes;
    this.moves++;
    this.selected = null;
    this.pourAnim = { from, to: i, color: result.color, t: 0.45 };
    if (sortedTubes(this.tubes)) {
      this.score += Math.max(300, 2500 + this.level * 200 - this.moves * 25);
      this.complete = true;
    }
  }
  action(k) {
    if (k === "undo" && this.history.length) {
      const old = this.history.pop();
      this.tubes = old.tubes;
      this.moves = old.moves;
      this.selected = null;
      this.pourAnim = null;
    }
    if (k === "retry") this.load();
    if (k.startsWith("tube:")) this.choose(+k.split(":")[1]);
    if (/^[1-8]$/.test(k)) this.choose(+k - 1);
  }
  pointer(t, x, y) {
    if (t !== "down") return;
    const i = this.tubes.findIndex((_, i) => {
      const p = this.position(i);
      return x >= p.x && x < p.x + 72 && y >= p.y && y < p.y + 173;
    });
    if (i >= 0) this.choose(i);
  }
  position(i) {
    return { x: 34 + (i % 4) * 108, y: 90 + Math.floor(i / 4) * 236 };
  }
  update(dt) {
    super.update(dt);
    if (this.pourAnim) {
      this.pourAnim.t -= dt;
      if (this.pourAnim.t <= 0) this.pourAnim = null;
    }
  }
  nextLevel() {
    this.level++;
    this.complete = false;
    this.load();
  }
  controls() {
    return [
      ...this.tubes.map((t, i) => ({
        id: "tube:" + i,
        label: `Tube ${i + 1} · ${t.length ? t.at(-1) + 1 : "empty"}`,
        active: this.selected === i,
      })),
      { id: "undo", label: "Undo", disabled: !this.history.length },
      { id: "retry", label: "Restart level" },
    ];
  }
  hud() {
    return `Level ${this.level} · ${this.moves} pours · Match numbered layers`;
  }
  draw(c) {
    backdrop(c, "#25253d", "#36354f");
    this.tubes.forEach((tube, i) => {
      const { x, y } = this.position(i);
      rect(c, x - 7, y + 176, 86, 9, "#aaa4c440", 3);
      rect(c, x, y, 72, 174, "#ffffff10", 17);
      tube.forEach((v, j) => {
        const py = y + 132 - j * 36;
        rect(c, x + 6, py, 60, 35, COLORS[v], j === 0 ? 8 : 1);
        text(c, v + 1, x + 36, py + 24, 18, "#243047");
        line(
          c,
          [
            [x + 9, py + 3],
            [x + 62, py + 3],
          ],
          "#ffffff66",
          2,
        );
      });
      line(
        c,
        [
          [x + 4, y],
          [x + 4, y + 155],
          [x + 12, y + 170],
          [x + 60, y + 170],
          [x + 68, y + 155],
          [x + 68, y],
        ],
        this.selected === i ? "#f5d4ff" : "#d6defa90",
        3,
      );
      line(
        c,
        [
          [x + 13, y + 10],
          [x + 13, y + 151],
        ],
        "#ffffff30",
        3,
      );
      text(c, i + 1, x + 36, y + 205, 16, "#dfd6ef");
    });
    if (this.pourAnim) {
      const a = this.position(this.pourAnim.from),
        b = this.position(this.pourAnim.to);
      line(
        c,
        [
          [a.x + 36, a.y - 7],
          [(a.x + b.x) / 2 + 36, 60],
          [b.x + 36, b.y],
        ],
        COLORS[this.pourAnim.color],
        5,
      );
    }
    text(c, "SORT / SLOW DOWN / SOLVE", 240, 580, 14, "#c6c2da");
  }
}

const ART = [
  [
    "Woodland fox",
    [
      "00000000",
      "01000010",
      "01100110",
      "01222210",
      "02222220",
      "02322320",
      "00244200",
      "00044000",
    ],
  ],
  [
    "Moon mission",
    [
      "00033000",
      "00322300",
      "00222200",
      "00244200",
      "00244200",
      "03222230",
      "03322330",
      "00011000",
    ],
  ],
  [
    "Strawberry cake",
    [
      "00001000",
      "00012100",
      "00001000",
      "00333300",
      "03222230",
      "03333330",
      "03111130",
      "00333300",
    ],
  ],
  [
    "Valley sunrise",
    [
      "00011000",
      "00111100",
      "00011000",
      "00000000",
      "00200200",
      "02222220",
      "22233222",
      "33333333",
    ],
  ],
  [
    "Picture house",
    [
      "00000000",
      "01122330",
      "03322110",
      "01122330",
      "04444440",
      "04100140",
      "04011040",
      "04444440",
    ],
  ],
  [
    "Kaleidoscope",
    [
      "00011000",
      "00233200",
      "02344320",
      "13400431",
      "13400431",
      "02344320",
      "00233200",
      "00011000",
    ],
  ],
];
const STUDIO_ART = [
  [
    "Lantern harbour",
    [
      "0000000000000000",
      "0000000000033000",
      "0000000000333300",
      "0000000000033000",
      "0000000000000000",
      "0000000000000000",
      "0000001100000000",
      "0000012210000000",
      "0000122221000000",
      "0000111111000000",
      "0000121121000000",
      "2222222222222222",
      "4442444424444444",
      "4444244442444444",
      "4444422244444444",
      "4444444444444444",
    ],
  ],
  [
    "Midnight observatory",
    [
      "0000000000000000",
      "0030000000003000",
      "0000000000000000",
      "0000000330000000",
      "0000033443300000",
      "0000344444430000",
      "0003444444443000",
      "0003333333333000",
      "0001111111111000",
      "0001221122111000",
      "0001221122111000",
      "0001111111111000",
      "0001112221111000",
      "0001112221111000",
      "3333333333333333",
      "1111111111111111",
    ],
  ],
  [
    "Garden koi",
    [
      "4444444444444444",
      "4444444441144444",
      "4444444412214444",
      "4444444122221444",
      "4444444123321444",
      "4444444123321444",
      "4444444122221444",
      "4444444412214444",
      "4444444441144444",
      "4444114441144444",
      "4441221441144444",
      "4412332144444444",
      "4412332144444444",
      "4441221444444444",
      "4444114444444444",
      "4444444444444444",
    ],
  ],
];
export const pixelPattern = (level) => {
  if (level > 6) {
    const [name, rows] = STUDIO_ART[(level - 7) % STUDIO_ART.length];
    return {
      name,
      width: 16,
      cells: rows.flatMap((row) => [...row].map(Number)),
    };
  }
  const [name, rows] = ART[(level - 1) % ART.length];
  const scale = level > 6 ? 2 : 1;
  return {
    name,
    width: 8 * scale,
    cells: rows
      .flatMap((row) =>
        Array.from({ length: scale }, () =>
          [...row].flatMap((v) => Array(scale).fill(+v)),
        ),
      )
      .flat(),
  };
};
export const puzzleComplete = (target, filled) =>
  target.length === filled.size && target.every((i) => filled.has(i));
export class PixelEngine extends Engine {
  constructor(rng) {
    super(rng);
    this.load();
  }
  load() {
    this.pattern = pixelPattern(this.level);
    this.filled = new Set();
    this.paint = 1;
    this.mistakes = 0;
    this.focus = 0;
    this.drag = false;
    this.lastCell = -1;
    this.zoom = false;
  }
  paintCell(i) {
    if (
      i < 0 ||
      i >= this.pattern.cells.length ||
      this.filled.has(i) ||
      this.lastCell === i
    )
      return;
    this.lastCell = i;
    if (this.pattern.cells[i] !== this.paint) {
      this.mistakes++;
      this.say("Choose paint " + (this.pattern.cells[i] + 1));
      return;
    }
    this.filled.add(i);
    if (this.filled.size === this.pattern.cells.length) {
      this.score += Math.max(300, 1500 - this.mistakes * 15);
      this.complete = true;
      this.burst(240, 280, "#ed9cb7", 60);
    }
  }
  action(k) {
    if (k.startsWith("paint:")) this.paint = +k.split(":")[1];
    if (/^[1-5]$/.test(k)) this.paint = +k - 1;
    if (k === "zoom") this.zoom = !this.zoom;
    const d = directionKey(k);
    if (d) {
      const [dx, dy] = DIRECTIONS[d];
      this.focus = clamp(
        this.focus + dx + dy * this.pattern.width,
        0,
        this.pattern.cells.length - 1,
      );
    }
    if (k === " ") {
      this.lastCell = -1;
      this.paintCell(this.focus);
    }
  }
  pointer(t, x, y) {
    if (t === "down") {
      this.drag = true;
      this.lastCell = -1;
    }
    if (t === "up" || t === "cancel") {
      this.drag = false;
      this.lastCell = -1;
    }
    if (this.drag) {
      const cell = 400 / this.pattern.width,
        cx = Math.floor((x - 40) / cell),
        cy = Math.floor((y - 100) / cell);
      if (
        cx >= 0 &&
        cx < this.pattern.width &&
        cy >= 0 &&
        cy < this.pattern.width
      )
        this.paintCell(cy * this.pattern.width + cx);
    }
  }
  nextLevel() {
    this.level++;
    this.complete = false;
    this.load();
  }
  controls() {
    return [0, 1, 2, 3, 4]
      .map((v) => ({
        id: "paint:" + v,
        label: `Paint ${v + 1} · ${this.pattern.cells.filter((p, i) => p === v && !this.filled.has(i)).length} left`,
        active: this.paint === v,
      }))
      .concat({
        id: "zoom",
        label: this.zoom ? "Fit artwork" : "Zoom artwork",
      }, ...["Up", "Left", "Down", "Right"].map(direction => ({id:`Arrow${direction}`, label:`Move ${direction.toLowerCase()}`})), {id:" ",label:"Paint selected cell"});
  }
  hud() {
    return `${this.pattern.name} · ${this.filled.size}/${this.pattern.cells.length} cells · ${this.mistakes} corrections`;
  }
  draw(c) {
    backdrop(c, "#3b2a40", "#332d48");
    rect(c, 25, 85, 430, 430, "#c9b9bd", 8);
    const size = 400 / this.pattern.width;
    this.pattern.cells.forEach((v, i) => {
      const x = 40 + (i % this.pattern.width) * size,
        y = 100 + Math.floor(i / this.pattern.width) * size;
      rect(
        c,
        x,
        y,
        size - 1,
        size - 1,
        this.filled.has(i) ? ["#292b47", ...COLORS][v] : "#f0e5df",
        1,
      );
      if (!this.filled.has(i))
        text(
          c,
          v + 1,
          x + size / 2,
          y + size * 0.65,
          Math.min(18, size * 0.45),
          "#665361",
        );
      if (this.focus === i)
        line(
          c,
          [
            [x + 2, y + 2],
            [x + size - 3, y + 2],
            [x + size - 3, y + size - 3],
            [x + 2, y + size - 3],
            [x + 2, y + 2],
          ],
          "#db6296",
          2,
        );
    });
    text(c, this.pattern.name.toUpperCase(), 240, 554, 19, "#f0ccdd");
    text(
      c,
      "ORIGINAL PIXEL COLLECTION / " + this.level,
      240,
      582,
      12,
      "#bdb3ce",
    );
  }
}

export function clearGroup(board, start, width) {
  const color = board[start];
  if (color === null || color === undefined) return [];
  const seen = new Set([start]),
    todo = [start];
  while (todo.length) {
    const i = todo.pop(),
      x = i % width;
    for (const n of [
      x > 0 ? i - 1 : -1,
      x < width - 1 ? i + 1 : -1,
      i - width,
      i + width,
    ])
      if (n >= 0 && n < board.length && !seen.has(n) && board[n] === color) {
        seen.add(n);
        todo.push(n);
      }
  }
  return [...seen];
}
export class BlockEngine extends Engine {
  constructor(rng) {
    super(rng);
    this.load();
  }
  load() {
    this.rows = 6 + 2 * Math.min(2, Math.floor((this.level - 1) / 2));
    this.cellHeight = 348 / this.rows;
    const colors = Math.min(6, 3 + this.level);
    // Every colour starts in at least a vertical pair. Later chambers add
    // rows and split wide groups without introducing isolated, unsolvable tiles.
    this.board = Array.from({ length: this.rows * 8 }, (_, i) =>
      i % 8 === 3
        ? null
        : (Math.floor(i / 16) +
            Math.floor((i % 8) / (this.level > 1 ? 1 : 2)) +
            this.level) %
          colors,
    );
    this.open = false;
    this.keys = 0;
    this.moves = 0;
    this.focus = 0;
  }
  choose(i) {
    if (i % 8 === 3) return;
    if (i % 8 > 3 && !this.open) {
      this.say("Find the brass key in the left chamber");
      return;
    }
    const group = clearGroup(this.board, i, 8);
    if (group.length < 2) {
      this.say("Choose a connected pair or larger group");
      return;
    }
    this.moves++;
    group.forEach((n) => {
      this.board[n] = null;
      this.burst(
        63 + (n % 8) * 51,
        114 + (Math.floor(n / 8) + 0.5) * this.cellHeight,
        COLORS[(this.level + n) % 4],
        3,
      );
    });
    this.score += group.length * 25;
    if (!this.open && this.board.every((v, n) => n % 8 >= 3 || v === null)) {
      this.open = true;
      this.keys++;
      this.score += 200;
      this.say("Brass key collected · gate unlocked");
    }
    if (this.board.every((v) => v === null)) {
      this.keys++;
      this.score += Math.max(100, 800 - this.moves * 20);
      this.complete = true;
    }
  }
  action(k) {
    const d = directionKey(k);
    if (d) {
      const [dx, dy] = DIRECTIONS[d];
      this.focus = clamp(this.focus + dx + dy * 8, 0, this.board.length - 1);
    }
    if (k === " ") this.choose(this.focus);
    if (k.startsWith("block:")) this.choose(+k.split(":")[1]);
  }
  pointer(t, x, y) {
    if (t === "down") {
      const col = Math.floor((x - 38) / 51),
        row = Math.floor((y - 114) / this.cellHeight);
      if (col >= 0 && col < 8 && row >= 0 && row < this.rows)
        this.choose(row * 8 + col);
    }
  }
  nextLevel() {
    this.level++;
    this.complete = false;
    this.load();
  }
  controls() {
    const visited = new Set(),
      options = [];
    this.board.forEach((v, i) => {
      if (v === null || visited.has(i) || (!this.open && i % 8 > 3)) return;
      const group = clearGroup(this.board, i, 8);
      group.forEach((n) => visited.add(n));
      if (group.length >= 2)
        options.push({
          id: "block:" + i,
          label: `Clear group ${options.length + 1} · ${group.length} blocks`,
        });
    });
    return options;
  }
  hud() {
    return `Chamber ${this.level} · Keys ${this.keys}/2 · ${this.moves} clears · ${this.open ? "Gate open" : "Gate locked"}`;
  }
  draw(c) {
    backdrop(c, "#3d3147", "#2c293e");
    rect(c, 27, 99, 426, 377, "#1d2133", 12);
    this.board.forEach((v, i) => {
      const x = 38 + (i % 8) * 51,
        y = 114 + Math.floor(i / 8) * this.cellHeight,
        height = this.cellHeight - 5;
      if (i % 8 === 3) {
        rect(
          c,
          x,
          y,
          46,
          height,
          this.open && Math.floor(i / 8) === 3 ? "#343044" : "#736873",
          3,
        );
        if (Math.floor(i / 8) === 3 && !this.open) {
          circle(c, x + 23, y + 20, 10, "#e7c172");
          rect(c, x + 19, y + 25, 8, 14, "#e7c172");
        }
        return;
      }
      if (v !== null) {
        tile(c, x, y, 46, height, COLORS[v], 6);
        rect(c, x + 4, y + 4, 38, 5, "#ffffff44", 2);
        text(c, v + 1, x + 23, y + height / 2 + 6, 16, "#303246");
        if (!this.open && i % 8 > 3) rect(c, x, y, 46, height, "#12172688", 6);
      } else {
        rect(c, x, y, 46, height, "#384055", 3);
        if (i === this.board.length - 6 || i === this.board.length - 1) {
          circle(c, x + 16, y + 25, 7, "#e8c77b");
          line(
            c,
            [
              [x + 22, y + 25],
              [x + 38, y + 25],
              [x + 38, y + 32],
            ],
            "#e8c77b",
            4,
          );
        }
      }
      if (i === this.focus)
        line(
          c,
          [
            [x, y],
            [x + 46, y],
            [x + 46, y + height],
            [x, y + height],
            [x, y],
          ],
          "#ffffff",
          2,
        );
    });
    text(c, "CLEAR → COLLECT KEY → OPEN GATE", 240, 520, 14, "#ddc4a0");
    text(c, "THE TWO CHAMBERS", 240, 561, 19, "#e9ce9e");
  }
}
