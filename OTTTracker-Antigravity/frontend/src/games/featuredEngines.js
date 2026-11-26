import { Engine, clamp } from "./engine";
import { drawPremiere, drawSiege } from "./featuredArt";

export const PREMIERE_ACTS = [
  {
    name: "Opening night",
    setting: "The grand picture house",
    kind: "popcorn",
    goal: 8,
    duration: 40,
    color: "#ffd183",
  },
  {
    name: "Midnight screening",
    setting: "The rooftop cinema",
    kind: "reel",
    goal: 8,
    duration: 40,
    color: "#a6d8ff",
  },
  {
    name: "Golden finale",
    setting: "The festival of lights",
    kind: "gold",
    goal: 3,
    duration: 40,
    color: "#e1b8ff",
  },
];
export const BOSS_NAMES = ["Iron Crown", "Prism Warden", "Event Horizon"];

class FeaturedEngine extends Engine {
  constructor(rng, key) {
    super(rng);
    this.featured = true;
    this.keyName = key;
    this.won = false;
    this.floats = [];
    this.hitFlash = 0;
    this.selectedUpgrade = null;
    this.remix = {
      key,
      uses: 3,
      active: 0,
      total: 0,
      peak: 0,
      reserve: null,
      held: false,
      highlight: [],
    };
  }
  tick(dt) {
    super.update(dt);
    this.remix.active = Math.max(0, this.remix.active - dt);
    this.hitFlash = Math.max(0, this.hitFlash - dt);
    this.floats = this.floats.filter((f) => {
      f.life -= dt;
      f.y -= dt * 24;
      return f.life > 0;
    });
  }
  float(label, x, y, color = "#ffe1a0") {
    this.floats.push({ label, x, y, color, life: 1 });
    if (this.floats.length > 12) this.floats.shift();
  }
  chooseUpgrade(id) {
    if (!this.complete || !this.upgrades().some((u) => u.id === id))
      return false;
    this.selectedUpgrade = id;
    return true;
  }
  describe() {
    return this.status();
  }
}

export class PremiereEngine extends FeaturedEngine {
  constructor(rng) {
    super(rng, "movie-rush");
    this.x = 240;
    this.targetX = 240;
    this.basket = 38;
    this.lives = 3;
    this.combo = 0;
    this.bestCombo = 0;
    this.shield = 0;
    this.invulnerable = 0;
    this.spotlight = 0;
    this.caught = 0;
    this.missed = 0;
    this.perfect = 0;
    this.contracts = 0;
    this.audience = 80;
    this.setupAct();
  }
  setupAct() {
    this.items = [];
    this.elapsed = 0;
    this.spawn = 0.6;
    this.spawned = 0;
    this.contract = 0;
    this.contractDone = false;
    this.complete = false;
    this.selectedUpgrade = null;
    this.drag = false;
  }
  get act() {
    return PREMIERE_ACTS[this.level - 1];
  }
  pointer(type, x) {
    if (type === "down") this.drag = true;
    if (type === "down" || (type === "move" && this.drag))
      this.targetX = clamp(x, this.basket, 480 - this.basket);
    if (type === "up" || type === "cancel") this.drag = false;
  }
  action(key) {
    if (this.over || this.complete) return;
    if (key === "left")
      this.targetX = clamp(this.targetX - 64, this.basket, 480 - this.basket);
    if (key === "right")
      this.targetX = clamp(this.targetX + 64, this.basket, 480 - this.basket);
  }
  usePower() {
    this.remix.active = 6;
    this.say("Ticket magnet · 6 seconds");
  }
  damage() {
    this.combo = 0;
    this.spotlight = 0;
    if (this.invulnerable > 0) return;
    this.invulnerable = 1.2;
    this.hitFlash = 0.28;
    if (this.shield) {
      this.shield--;
      this.say("Guard absorbed the impact");
      return;
    }
    this.lives--;
    this.say("Seat lost · rebuild your streak");
    if (this.lives <= 0) this.over = true;
  }
  catchItem(o) {
    if (this.over) return;
    if (o.kind === "bomb") {
      this.damage();
      return;
    }
    if (o.kind === "shield") {
      this.shield = Math.min(2, this.shield + 1);
      this.float("GUARD", o.x, o.y, "#a6efff");
      return;
    }
    this.caught++;
    this.combo++;
    this.bestCombo = Math.max(this.bestCombo, this.combo);
    this.remix.peak = this.bestCombo;
    this.audience = Math.min(100, this.audience + 4);
    const precise = Math.abs(o.x - this.x) <= 12;
    if (precise) this.perfect++;
    const points =
      ((o.kind === "gold"
        ? 50
        : 10 * Math.min(3, 1 + Math.floor(this.combo / 5))) +
        (precise ? 5 : 0)) *
      (this.spotlight > 0 ? 2 : 1);
    this.score += points;
    this.float(
      `${precise ? "PERFECT " : ""}+${points}`,
      o.x,
      o.y,
      precise ? "#b9f9f0" : "#ffe1a0",
    );
    this.burst(o.x, o.y, this.act.color, 10);
    if (this.combo % 10 === 0) {
      this.spotlight = 6;
      this.say("SPOTLIGHT · double points");
    }
    if (!this.contractDone && o.kind === this.act.kind) {
      this.contract++;
      if (this.contract >= this.act.goal) {
        this.contractDone = true;
        this.contracts++;
        this.score += 200;
        this.remix.uses = Math.min(5, this.remix.uses + 1);
        this.say("Director goal complete · +200 · magnet restored");
      }
    }
  }
  spawnItem() {
    this.spawned++;
    const n = this.spawned;
    // Readable six-lane motifs, with a seeded starting lane. No overlapping bomb/food spawns.
    const lane = (Math.floor(this.rng() * 6) + Math.floor(n / 6)) % 6;
    let kind =
      n % 13 === 0
        ? "shield"
        : n % 7 === 0
          ? "gold"
          : n > 6 && n % 4 === 0
            ? "bomb"
            : n % 2
              ? "popcorn"
              : "reel";
    this.items.push({
      x: 65 + lane * 70,
      y: 126,
      kind,
      bomb: kind === "bomb",
      reel: kind === "reel",
      speed: 140 + this.level * 20,
      spin: this.rng() * 6,
    });
  }
  update(dt) {
    if (this.over || this.complete) return;
    this.tick(dt);
    this.elapsed += dt;
    this.spotlight = Math.max(0, this.spotlight - dt);
    this.invulnerable = Math.max(0, this.invulnerable - dt);
    const direction =
      Number(this.held.has("ArrowRight") || this.held.has("d")) -
      Number(this.held.has("ArrowLeft") || this.held.has("a"));
    if (direction)
      this.targetX = clamp(
        this.x + direction * dt * 380,
        this.basket,
        480 - this.basket,
      );
    this.x += clamp(this.targetX - this.x, -dt * 520, dt * 520);
    this.spawn -= dt;
    if (this.spawn <= 0 && this.elapsed < this.act.duration - 2.6) {
      this.spawnItem();
      this.spawn += 0.78 - this.level * 0.07;
    }
    this.items = this.items.filter((o) => {
      if (this.remix.active > 0 && !o.bomb)
        o.x += (this.x - o.x) * Math.min(1, dt * 1.6);
      const previousY = o.y;
      o.y += o.speed * dt;
      if (
        o.y >= 502 &&
        previousY < 544 &&
        Math.abs(o.x - this.x) < this.basket + 8
      ) {
        this.catchItem(o);
        return false;
      }
      if (o.y > 575) {
        if (!["bomb", "shield"].includes(o.kind)) {
          this.missed++;
          this.combo = 0;
          this.audience = Math.max(0, this.audience - 12);
          if (this.audience === 0) {
            this.damage();
            this.audience = 50;
          }
        }
        return false;
      }
      return true;
    });
    if (!this.over && this.elapsed >= this.act.duration) {
      this.items = [];
      if (this.level === 3) {
        this.won = true;
        this.over = true;
        this.score += this.lives * 100;
        this.say("THAT’S A WRAP · premiere complete");
      } else {
        this.complete = true;
        this.say("Intermission · choose your upgrade");
      }
    }
  }
  upgrades() {
    return [
      {
        id: "basket",
        name: "Wide-screen tray",
        detail: "+8 catch width for the remaining acts.",
      },
      {
        id: "magnet",
        name: "Magnet recharge",
        detail: "Restore two magnet charges (maximum five).",
      },
      {
        id: "repair",
        name: "Second take",
        detail: "Recover one life and refill audience energy.",
      },
    ];
  }
  nextLevel() {
    if (!this.complete || !this.selectedUpgrade) return;
    const choice = this.selectedUpgrade;
    if (choice === "basket") this.basket = Math.min(62, this.basket + 8);
    if (choice === "magnet") this.remix.uses = Math.min(5, this.remix.uses + 2);
    if (choice === "repair") {
      this.lives = Math.min(3, this.lives + 1);
      this.audience = 100;
    }
    this.level++;
    this.setupAct();
  }
  controls() {
    return [
      { id: "left", label: "← Move left" },
      { id: "right", label: "Move right →" },
    ];
  }
  hud() {
    return `Lives ${this.lives}/3 · Guard ${this.shield}/2 · Streak ${this.combo} · ${Math.max(0, Math.ceil(this.act.duration - this.elapsed))}s`;
  }
  status() {
    return this.spotlight > 0
      ? `Spotlight ×2 · ${this.spotlight.toFixed(1)}s`
      : `${this.act.kind === "gold" ? "Golden tickets" : this.act.kind === "reel" ? "Film reels" : "Popcorn"} ${this.contract}/${this.act.goal} · ${this.perfect} perfect catches`;
  }
  feature() {
    return {
      eyebrow: `DIRECTOR’S CUT / ACT ${this.level} OF 3`,
      title: this.act.name,
      brief:
        "Drag the tray or use A/D. Catch treats, dodge bombs. Golden tickets score more; cyan guards absorb a hit. Misses drain audience energy.",
      progress: this.elapsed / this.act.duration,
      progressLabel: "Act time elapsed",
      stats: [this.status(), `${Math.round(this.audience)}% audience`],
      recap: `${this.perfect} perfect · ${this.bestCombo} best streak · ${this.contracts}/3 director goals`,
      upgrades: this.complete ? this.upgrades() : [],
      selected: this.selectedUpgrade,
      won: this.won,
    };
  }
  draw(c) {
    drawPremiere(c, this);
  }
}

// Swept collision prevents fast projectiles from tunneling between fixed simulation steps.
export function segmentHit(ax, ay, bx, by, x, y, r) {
  const dx = bx - ax,
    dy = by - ay,
    den = dx * dx + dy * dy,
    t = den ? clamp(((x - ax) * dx + (y - ay) * dy) / den, 0, 1) : 0;
  return Math.hypot(ax + t * dx - x, ay + t * dy - y) <= r;
}

export class SiegeEngine extends FeaturedEngine {
  constructor(rng) {
    super(rng, "meteor-defender");
    this.meteors = [];
    this.shots = [];
    this.telegraphs = [];
    this.aim = { x: 240, y: 180 };
    this.lives = 5;
    this.kills = 0;
    this.bosses = 0;
    this.weapon = "focus";
    this.autoFire = true;
    this.fire = 0;
    this.firing = false;
    this.power = 0;
    this.cooling = 0;
    this.combo = 0;
    this.comboTime = 0;
    this.shotsFired = 0;
    this.hits = 0;
    this.setupWave();
  }
  get sector() {
    return Math.ceil(this.level / 3);
  }
  setupWave() {
    this.spawn = 0.8;
    this.spawned = 0;
    this.quota = 5 + this.level;
    this.waveTime = 0;
    this.bossSpawned = false;
    this.complete = false;
    this.selectedUpgrade = null;
    this.telegraphs = [];
    this.shots = [];
    this.meteors = [];
    this.intro = 2;
  }
  pointer(type, x, y) {
    this.aim = { x: clamp(x, 20, 460), y: clamp(y, 80, 515) };
    if (type === "down") this.firing = true;
    if (type === "up" || type === "cancel") this.firing = false;
  }
  action(k) {
    if (this.over || this.complete) return;
    if (k === "fire") this.shoot();
    if (k === "auto") this.autoFire = !this.autoFire;
    if (k === "weapon:focus" || k === "1") this.weapon = "focus";
    if (k === "weapon:spread" || k === "2") this.weapon = "spread";
    if (k === "left") this.aim.x = clamp(this.aim.x - 45, 20, 460);
    if (k === "right") this.aim.x = clamp(this.aim.x + 45, 20, 460);
  }
  shoot() {
    if (this.fire > 0 || this.intro > 0 || this.over || this.complete) return;
    const angle = Math.atan2(this.aim.y - 548, this.aim.x - 240),
      spread = this.weapon === "spread";
    for (const offset of spread ? [-0.13, 0, 0.13] : [0])
      this.shots.push({
        x: 240 + Math.cos(angle + offset) * 32,
        y: 548 + Math.sin(angle + offset) * 32,
        vx: Math.cos(angle + offset) * 650,
        vy: Math.sin(angle + offset) * 650,
        damage: (spread ? 1 : 2) + this.power,
        life: 1.3,
      });
    this.shotsFired += spread ? 3 : 1;
    this.fire =
      (spread ? 0.36 : 0.23) * Math.max(0.55, 1 - this.cooling * 0.15);
  }
  usePower() {
    this.meteors = this.meteors.filter((m) => m.boss);
    this.telegraphs = [];
    this.remix.active = 0.7;
    for (const boss of this.meteors) {
      boss.attack = 3;
      boss.flash = 0.3;
    }
    this.say("Shockwave · threats cleared · no free points");
  }
  spawnEnemy() {
    const n = this.spawned++,
      type =
        this.level >= 2 && n % 4 === 2
          ? "splitter"
          : n % 3 === 1
            ? "armored"
            : "rock",
      hp = type === "armored" ? 4 + this.sector : type === "splitter" ? 3 : 2;
    this.meteors.push({
      x: 45 + this.rng() * 390,
      y: 92,
      r: type === "armored" ? 25 : 19,
      hp,
      maxHp: hp,
      type,
      speed: 45 + this.level * 5,
      spin: this.rng() * 6,
      vx: (this.rng() - 0.5) * 18,
      flash: 0,
    });
  }
  spawnBoss() {
    const hp = 24 + this.sector * 12;
    this.bossSpawned = true;
    this.meteors.push({
      x: 240,
      y: 90,
      r: 46,
      hp,
      maxHp: hp,
      boss: true,
      type: "boss",
      speed: 0,
      spin: 0,
      age: 0,
      attack: 2.8,
      flash: 0,
      name: BOSS_NAMES[this.sector - 1],
    });
    this.say(`${BOSS_NAMES[this.sector - 1]} · break the core`);
  }
  destroy(m) {
    if (m.destroyed) return;
    m.destroyed = true;
    this.kills++;
    this.remix.peak = this.kills;
    this.combo = this.comboTime > 0 ? this.combo + 1 : 1;
    this.comboTime = 3;
    const points = m.boss
      ? 500 * this.sector
      : 50 + Math.min(5, this.combo - 1) * 10;
    this.score += points;
    this.float("+" + points, m.x, m.y);
    this.burst(m.x, m.y, m.boss ? "#ffe0a1" : "#96e7fb", m.boss ? 45 : 15);
    if (m.boss) {
      this.bosses++;
      this.telegraphs = [];
      this.say("Boss defeated · sector secured");
    }
    if (m.type === "splitter")
      for (const sign of [-1, 1])
        this.meteors.push({
          x: m.x + sign * 16,
          y: m.y,
          r: 11,
          hp: 1,
          maxHp: 1,
          type: "shard",
          speed: 90 + this.level * 3,
          vx: sign * 35,
          spin: sign,
          flash: 0,
        });
  }
  update(dt) {
    if (this.over || this.complete) return;
    this.tick(dt);
    this.waveTime += dt;
    this.intro = Math.max(0, this.intro - dt);
    this.fire = Math.max(0, this.fire - dt);
    this.comboTime = Math.max(0, this.comboTime - dt);
    if (this.held.has("ArrowLeft") || this.held.has("a"))
      this.aim.x = clamp(this.aim.x - dt * 300, 20, 460);
    if (this.held.has("ArrowRight") || this.held.has("d"))
      this.aim.x = clamp(this.aim.x + dt * 300, 20, 460);
    if (this.autoFire || this.firing || this.held.has(" ")) this.shoot();
    if (this.intro <= 0) {
      this.spawn -= dt;
      if (this.spawn <= 0 && this.spawned < this.quota) {
        this.spawnEnemy();
        this.spawn = 1.2 - Math.min(0.45, this.level * 0.045);
      }
    }
    for (const m of this.meteors) {
      m.flash = Math.max(0, (m.flash || 0) - dt);
      if (m.boss) {
        m.age += dt;
        m.x =
          240 +
          Math.sin(m.age * (0.55 + this.sector * 0.12)) *
            (70 + this.sector * 20);
        m.y = 148 + Math.sin(m.age * 0.7) * 15;
        m.attack -= dt;
        if (m.attack <= 0) {
          const count = this.sector;
          for (let i = 0; i < count; i++)
            this.telegraphs.push({
              x: clamp(m.x + (i - (count - 1) / 2) * 95, 30, 450),
              left: 1.4,
            });
          m.attack = Math.max(1.8, 3.8 - this.sector * 0.4);
        }
      } else {
        m.x += m.vx * dt;
        m.y += m.speed * dt;
        if (m.x < 20 || m.x > 460) {
          m.x = clamp(m.x, 20, 460);
          m.vx = -m.vx;
        }
      }
    }
    this.telegraphs = this.telegraphs.filter((t) => {
      t.left -= dt;
      if (t.left <= 0) {
        this.meteors.push({
          x: t.x,
          y: 190,
          r: 12,
          hp: 2,
          maxHp: 2,
          type: "missile",
          speed: 150,
          vx: 0,
          spin: 0,
          flash: 0,
        });
        return false;
      }
      return true;
    });
    this.shots = this.shots.filter((s) => {
      const x = s.x,
        y = s.y;
      s.x += s.vx * dt;
      s.y += s.vy * dt;
      s.life -= dt;
      const hit = this.meteors.find(
        (m) => m.hp > 0 && segmentHit(x, y, s.x, s.y, m.x, m.y, m.r + 3),
      );
      if (hit) {
        this.hits++;
        hit.hp = Math.max(0, hit.hp - s.damage);
        hit.flash = 0.12;
        this.burst(s.x, s.y, "#b6f8ff", 3);
        if (hit.hp === 0) this.destroy(hit);
        return false;
      }
      return s.life > 0 && s.y > 65 && s.x > -10 && s.x < 490;
    });
    this.meteors = this.meteors.filter((m) => {
      if (m.hp <= 0) return false;
      if (m.y > 520) {
        this.lives = Math.max(0, this.lives - 1);
        this.combo = 0;
        this.comboTime = 0;
        this.hitFlash = 0.3;
        this.burst(m.x, 530, "#ff8f9f", 15);
        if (this.lives === 0) this.over = true;
        return false;
      }
      return true;
    });
    if (
      !this.over &&
      this.spawned >= this.quota &&
      !this.meteors.length &&
      !this.telegraphs.length
    ) {
      if (this.level % 3 === 0 && !this.bossSpawned) this.spawnBoss();
      else if (this.level === 9) {
        this.won = true;
        this.over = true;
        this.score += this.lives * 200;
        this.say("ALL SECTORS SECURED");
      } else {
        this.complete = true;
        this.say("Wave clear · choose one upgrade");
      }
    }
  }
  upgrades() {
    return [
      {
        id: "power",
        name: "Amplified core",
        detail: `+1 projectile damage${this.power >= 3 ? " (at maximum)" : ""}.`,
      },
      {
        id: "cooling",
        name: "Rapid cycling",
        detail: `15% shorter firing interval${this.cooling >= 3 ? " (at maximum)" : ""}.`,
      },
      {
        id: "repair",
        name: "Field engineer",
        detail: "Repair two base shields and restore one shockwave.",
      },
    ]
      .filter((u) => u.id !== "power" || this.power < 3)
      .filter((u) => u.id !== "cooling" || this.cooling < 3);
  }
  nextLevel() {
    if (!this.complete || !this.selectedUpgrade) return;
    const choice = this.selectedUpgrade;
    if (choice === "power") this.power = Math.min(3, this.power + 1);
    if (choice === "cooling") this.cooling = Math.min(3, this.cooling + 1);
    if (choice === "repair") {
      this.lives = Math.min(5, this.lives + 2);
      this.remix.uses = Math.min(5, this.remix.uses + 1);
    }
    this.level++;
    this.setupWave();
  }
  controls() {
    return [
      { id: "left", label: "← Aim left" },
      { id: "right", label: "Aim right →" },
      {
        id: "weapon:focus",
        label: "1 · Focus cannon",
        active: this.weapon === "focus",
      },
      {
        id: "weapon:spread",
        label: "2 · Spread cannon",
        active: this.weapon === "spread",
      },
      {
        id: "auto",
        label: `Auto fire ${this.autoFire ? "on" : "off"}`,
        active: this.autoFire,
      },
    ];
  }
  hud() {
    return `Base ${this.lives}/5 · ${this.kills} threats destroyed · Core +${this.power} · Cycling ${this.cooling}`;
  }
  status() {
    const boss = this.meteors.find((m) => m.boss);
    return boss
      ? `${boss.name} · ${Math.ceil(boss.hp)}/${boss.maxHp} armor`
      : `Wave ${this.level}/9 · ${this.spawned}/${this.quota} incoming · ${this.weapon === "focus" ? "Focused damage" : "Triple spread"}`;
  }
  feature() {
    return {
      eyebrow: `ORBITAL SIEGE / SECTOR ${this.sector} OF 3`,
      title: this.bossSpawned
        ? BOSS_NAMES[this.sector - 1]
        : ["Outer perimeter", "Debris corridor", "Core approach"][
            (this.level - 1) % 3
          ],
      brief:
        "Aim with drag or A/D; lead moving targets slightly. Auto fire starts on. Switch focus/spread with 1/2. Splitters break into shards; shoot missiles after the amber warning. Press E for an emergency shockwave.",
      progress: this.spawned / this.quota,
      progressLabel: "Wave enemies dispatched",
      stats: [
        `${this.bosses}/3 bosses`,
        `${this.hits}/${this.shotsFired} shots hit`,
        `${this.remix.uses} shockwaves`,
      ],
      recap: `${this.kills} threats · ${this.bosses}/3 bosses · ${Math.round((this.hits / Math.max(1, this.shotsFired)) * 100)}% accuracy`,
      upgrades: this.complete ? this.upgrades() : [],
      selected: this.selectedUpgrade,
      won: this.won,
    };
  }
  draw(c) {
    drawSiege(c, this);
  }
}

export const FEATURED_ENGINES = {
  "movie-rush": PremiereEngine,
  "meteor-defender": SiegeEngine,
};
