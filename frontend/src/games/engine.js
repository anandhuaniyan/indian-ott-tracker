import { paintScenery } from "./scenery";
export const W = 480,
  H = 600;
export const COLORS = [
  "#ff7992",
  "#62d5f0",
  "#ffc865",
  "#a498ff",
  "#83dfab",
  "#ffad75",
];
export const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
export const distance = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
export const pick = (n, rng = Math.random) => Math.floor(rng() * n);
export function seeded(seed = 17) {
  return () => {
    seed = (seed * 1664525 + 1013904223) >>> 0;
    return seed / 4294967296;
  };
}
export function rect(c, x, y, w, h, color, r = 8) {
  c.fillStyle = color;
  c.beginPath();
  c.roundRect(x, y, w, h, r);
  c.fill();
}
export function circle(c, x, y, r, color) {
  c.fillStyle = color;
  c.beginPath();
  c.arc(x, y, r, 0, Math.PI * 2);
  c.fill();
}
export function line(c, points, color, width = 2) {
  c.strokeStyle = color;
  c.lineWidth = width;
  c.beginPath();
  points.forEach(([x, y], i) => (i ? c.lineTo(x, y) : c.moveTo(x, y)));
  c.stroke();
}
export function text(
  c,
  value,
  x,
  y,
  size = 18,
  color = "#eef3ff",
  align = "center",
) {
  c.fillStyle = color;
  c.font = `600 ${size}px system-ui`;
  c.textAlign = align;
  c.fillText(String(value), x, y);
}
export function diamond(c, x, y, r, color) {
  c.fillStyle = color;
  c.beginPath();
  c.moveTo(x, y - r);
  c.lineTo(x + r, y);
  c.lineTo(x, y + r);
  c.lineTo(x - r, y);
  c.closePath();
  c.fill();
  c.fillStyle = "#ffffff70";
  c.beginPath();
  c.moveTo(x, y - r);
  c.lineTo(x, y);
  c.lineTo(x - r, y);
  c.closePath();
  c.fill();
  c.fillStyle = "#06142a40";
  c.beginPath();
  c.moveTo(x, y + r);
  c.lineTo(x, y);
  c.lineTo(x + r, y);
  c.closePath();
  c.fill();
}
export function tile(c, x, y, w, h, color, r = 8) {
  rect(c, x, y + 3, w, h, "#080f2940", r);
  rect(c, x, y, w, h, color, r);
  const g = c.createLinearGradient(x, y, x, y + h);
  g.addColorStop(0, "#ffffff38");
  g.addColorStop(0.45, "#ffffff00");
  g.addColorStop(1, "#08152c38");
  rect(c, x, y, w, h, g, r);
  rect(c, x + 4, y + 3, Math.max(1, w - 8), 2, "#ffffff65", 1);
}
export function bubble(c, x, y, r, color, label) {
  const g = c.createRadialGradient(x - r * 0.3, y - r * 0.4, 1, x, y, r);
  g.addColorStop(0, "#ffffff");
  g.addColorStop(0.2, color);
  g.addColorStop(1, /^#[0-9a-f]{6}$/i.test(color) ? color + "99" : color);
  circle(c, x, y, r, g);
  circle(c, x - r * 0.3, y - r * 0.4, r * 0.16, "#ffffffad");
  if (label !== undefined) text(c, label, x, y + 5, 13, "#172335");
}
export function stars(c, time = 0) {
  for (let i = 0; i < 42; i++)
    circle(
      c,
      (i * 137) % 480,
      (i * 79 + time * 4) % 550,
      i % 3 === 0 ? 1.5 : 0.7,
      "#ffffff50",
    );
}
export function backdrop(c, top = "#101b34", bottom = "#1d1833") {
  const g = c.createLinearGradient(0, 0, 0, H);
  g.addColorStop(0, top);
  g.addColorStop(1, bottom);
  c.fillStyle = g;
  c.fillRect(0, 0, W, H);
  if (c.gameTheme) paintScenery(c, c.gameTheme, c.sceneTime || 0);
}
export function city(c, offset = 0) {
  for (let i = 0; i < 13; i++) {
    const h = 45 + ((i * 31) % 120),
      x = i * 43 - (offset % 43);
    rect(c, x, 520 - h, 35, h, "#26324c", 2);
    for (let j = 0; j < 4; j++)
      rect(
        c,
        x + 8 + (j % 2) * 14,
        535 - h + Math.floor(j / 2) * 22,
        5,
        8,
        "#ffd78655",
        0,
      );
  }
}
export class Engine {
  constructor(rng = Math.random) {
    this.rng = rng;
    this.visualRng = seeded(8917);
    this.score = 0;
    this.time = 0;
    this.over = false;
    this.complete = false;
    this.level = 1;
    this.particles = [];
    this.notice = "";
    this.noticeTime = 0;
    this.held = new Set();
    this.focus = 0;
  }
  update(dt) {
    this.time += dt;
    this.noticeTime = Math.max(0, this.noticeTime - dt);
    this.particles = this.particles.filter((p) => {
      p.life -= dt;
      p.x += p.vx * dt;
      p.y += p.vy * dt;
      p.vy += 110 * dt;
      return p.life > 0;
    });
  }
  burst(x, y, color = COLORS[2], n = 14) {
    for (let i = 0; i < n && this.particles.length < 100; i++) {
      const a = this.visualRng() * Math.PI * 2,
        s = 30 + this.visualRng() * 110;
      this.particles.push({
        x,
        y,
        vx: Math.cos(a) * s,
        vy: Math.sin(a) * s,
        life: 0.3 + this.visualRng() * 0.5,
        color,
      });
    }
  }
  say(message) {
    this.notice = message;
    this.noticeTime = 1.7;
  }
  effects(c, reduced) {
    if (!reduced)
      this.particles.forEach((p) => {
        c.globalAlpha = Math.min(1, p.life * 2);
        line(
          c,
          [
            [p.x - p.vx * 0.025, p.y - p.vy * 0.025],
            [p.x, p.y],
          ],
          p.color,
          2,
        );
        circle(c, p.x, p.y, 2, "#ffffff");
      });
    c.globalAlpha = 1;
    if (this.noticeTime) {
      rect(c, 45, 17, 390, 36, "#08101edb", 12);
      text(c, this.notice, 240, 41, 16);
    }
  }
  action() {}
  pointer(type, x, y) {
    if (type === "down") this.action("tap", x, y);
  }
  key(key, down) {
    if (down) {
      this.held.add(key);
      this.action(key);
    } else this.held.delete(key);
  }
  controls() {
    return [];
  }
  hud() {
    return `Level ${this.level}`;
  }
}
