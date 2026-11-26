import { clamp, distance, rect, text, diamond, line } from "./engine";
import { CROPS } from "./puzzleEngines";
import { mergeNumbers } from "./challengeEngines";

export const MASTER_RULES = {
  "farm-build":
    "Crop rotation: replant a harvested plot with a different crop for a 25% coin bonus.",
  "bubble-shooter":
    "Every sixth shot is a prism that matches the nearest bubble. Successful bank shots earn a bonus.",
  "fruit-merge":
    "Merge cascades within two seconds build a bonus multiplier, up to +75%.",
  "color-sort":
    "Seal each color once per level for a 100-point bonus. Undo never duplicates this reward.",
  "pixel-art":
    "Paint ten correct cells in a row for a precision bonus. A miniature reference guides your painting.",
  "block-key":
    "Clear the highlighted rune color for a bonus, then plan around the next rune.",
  snake:
    "Garden rocks are solid. Route around them; food never appears inside a rock.",
  "neon-lane":
    "Consecutive energy pickups build a collection bonus. Missing an energy pickup breaks the streak.",
  "tower-drop":
    "Every third perfect drop restores a stabilizer charge. Build accurately to keep your tools available.",
  "orbit-escape":
    "Every third crystal charges a one-hit shield. A shield saves one collision, then breaks.",
  "movie-rush":
    "Finish three 40-second acts. Complete each director goal for +200 and a magnet charge. Ten catches activate double points; precise catches add a bonus. Misses drain audience energy. Choose an upgrade between acts.",
  "meteor-defender":
    "Nine waves across three sectors. Each sector ends with a different boss. Focus fire deals more damage; spread covers more space. Shoot missiles after their amber warnings. Choose a permanent run upgrade after each wave.",
  "bridge-runner":
    "Platforms drift while you grow the bridge. Releasing locks their position for the crossing.",
  "gravity-flip":
    "Every fifth clean pass charges a one-hit phase shield. Survive to earn your next recovery.",
  "color-rush":
    "Answer in under one second for a quick-thinking bonus. Track your average response time.",
  "memory-blitz":
    "Even rounds ask you to repeat the watched pattern backwards. Odd rounds use the original order.",
  "number-merge-rush":
    "Forecasts reveal the merge points available in each column. Plan before the timer drops your tile.",
  "laser-maze":
    "An optional amber relic lasts 15 seconds. Decide whether its 250 points are worth the detour.",
  "cine-guess":
    "Eliminated film choices cannot be selected. Build a streak with the remaining clues.",
};

// Optional rules wrap only local Remix engines. Classic construction is unchanged.
export function enableMastery(m, key) {
  const s = (m.mastery = {
    elapsed: 0,
    chain: 0,
    best: 0,
    ttl: 0,
    shield: 0,
    earned: new Set(),
    lastCrops: {},
    nextBoss: 25,
    rune: 0,
    correct: 0,
    responseTotal: 0,
    reverse: false,
  });
  if (key === "snake") {
    s.rocks = new Set([52, 53, 68, 69, 218, 219, 234, 235]);
    safeFood(m);
  }
  if (key === "block-key") s.rune = m.board.find((v) => v !== null);
  if (key === "bridge-runner") s.targetBase = m.target.x;
  if (key === "laser-maze") placeRelic(m);
  if (key === "memory-blitz") s.reverse = m.round % 2 === 0;
  if (key === "farm-build") {
    const work = m.work.bind(m);
    m.work = (i) => {
      const plot = m.plots[i];
      const harvest = plot?.growth >= 1;
      work(i);
      if (harvest) {
        if (s.lastCrops[i] !== undefined && s.lastCrops[i] !== plot.crop) {
          const bonus = Math.round(
            CROPS[plot.crop].value * (1 + m.value * 0.25) * 0.25,
          );
          m.coins += bonus;
          m.score += bonus * 10;
          m.say(`Crop rotation · +${bonus} coins`);
        }
        s.lastCrops[i] = plot.crop;
      }
    };
  }
  if (key === "bubble-shooter") {
    const action = m.action.bind(m),
      attach = m.attach.bind(m);
    m.action = (k) => {
      const shots = m.shots;
      action(k);
      if (m.shots !== shots) {
        m.projectile.prism = m.shots % 6 === 0;
        m.projectile.banks = 0;
      }
    };
    m.attach = () => {
      const p = m.projectile,
        score = m.score;
      if (p.prism && m.board.length) {
        const nearest = m.board.reduce((a, b) =>
          distance(a, p) < distance(b, p) ? a : b,
        );
        p.color = nearest.color;
      }
      attach();
      if (m.score > score && p.banks) {
        m.score += p.banks * 60;
        m.say(`Bank shot · +${p.banks * 60}`);
      }
    };
  }
  if (key === "color-sort") {
    const choose = m.choose.bind(m);
    m.choose = (i) => {
      const moves = m.moves;
      choose(i);
      if (m.moves === moves) return;
      m.tubes.forEach((t) => {
        const id = `${m.level}:${t[0]}`;
        if (t.length === 4 && t.every((v) => v === t[0]) && !s.earned.has(id)) {
          s.earned.add(id);
          m.score += 100;
          m.say("Color sealed · +100");
        }
      });
    };
  }
  if (key === "pixel-art") {
    const paint = m.paintCell.bind(m);
    m.paintCell = (i) => {
      const filled = m.filled.size,
        wrong = m.mistakes;
      paint(i);
      if (m.mistakes > wrong) s.chain = 0;
      if (m.filled.size > filled) {
        s.chain++;
        s.best = Math.max(s.best, s.chain);
        if (s.chain % 10 === 0) {
          m.score += 50;
          m.say("Precision streak · +50");
        }
      }
    };
  }
  if (key === "block-key") {
    const choose = m.choose.bind(m);
    m.choose = (i) => {
      const color = m.board[i],
        moves = m.moves;
      choose(i);
      if (m.moves > moves && color === s.rune) {
        m.score += 100;
        m.say("Rune unlocked · +100");
        const candidates = m.board.filter(
          (v, n) => v !== null && (m.open || n % 8 < 3),
        );
        s.rune = candidates.length
          ? candidates[(m.moves * 7) % candidates.length]
          : null;
      }
    };
  }
  if (key === "movie-rush") {
    const catchItem = m.catchItem.bind(m);
    m.catchItem = (item) => {
      const score = m.score;
      catchItem(item);
      if (item.bomb) s.ttl = 0;
      else {
        if (s.ttl > 0) m.score += m.score - score;
        if (m.combo > 0 && m.combo % 10 === 0) {
          s.ttl = 6;
          m.say("SPOTLIGHT · double points");
        }
      }
    };
  }
  if (key === "color-rush") {
    const action = m.action.bind(m);
    m.action = (k) => {
      const round = m.round,
        response = m.limit - m.left;
      action(k);
      if (m.round > round) {
        s.correct++;
        s.responseTotal += response;
        if (response < 1) {
          m.score += 25;
          m.say("Quick thinking · +25");
        }
      }
    };
  }
  if (key === "tower-drop") {
    const action = m.action.bind(m);
    m.action = (k) => {
      const combo = m.combo;
      action(k);
      if (m.combo > combo && m.combo % 3 === 0) {
        m.remix.uses = Math.min(3, m.remix.uses + 1);
        m.say("Blueprint complete · stabilizer restored");
      }
    };
  }
  const update = m.update.bind(m);
  m.update = (dt) => {
    const score = m.score,
      prism = m.projectile,
      velocity = prism?.vx,
      combo = m.combo,
      phase = m.phase;
    const unchecked = m.items?.filter((o) => o.gem && !o.checked) || [];
    const boss = m.meteors?.find((o) => o.boss);
    s.elapsed += dt;
    s.ttl = Math.max(0, s.ttl - dt);
    if (key === "bridge-runner" && m.phase === "grow")
      m.target.x = clamp(
        s.targetBase + Math.sin(s.elapsed * 1.2) * 18,
        150,
        430 - m.target.w,
      );
    update(dt);
    if (
      key === "bubble-shooter" &&
      prism &&
      m.projectile === prism &&
      prism.vx !== velocity
    )
      prism.banks++;
    if (key === "fruit-merge" && m.score > score) {
      s.chain = s.ttl > 0 ? s.chain + 1 : 1;
      s.best = Math.max(s.best, s.chain);
      s.ttl = 2;
      const bonus = Math.round(
        (m.score - score) * Math.min(3, s.chain - 1) * 0.25,
      );
      m.score += bonus;
      if (bonus) m.say(`Cascade ×${s.chain} · +${bonus}`);
    }
    if (key === "snake") {
      if (s.rocks.has(m.body[0])) {
        m.over = true;
        m.say("Garden rock · plan your next turn");
      }
      safeFood(m);
    }
    if (key === "neon-lane")
      for (const o of unchecked)
        if (o.checked) {
          if (o.lane === m.lane) {
            s.chain++;
            s.best = Math.max(s.best, s.chain);
            m.score += Math.min(5, s.chain) * 5;
          } else s.chain = 0;
        }
    if (key === "orbit-escape" && m.remix.total > s.correct) {
      s.correct = m.remix.total;
      if (s.correct % 3 === 0) {
        s.shield = 1;
        m.say("Orbital shield charged");
      }
    }
    if (
      key === "gravity-flip" &&
      m.score > score &&
      Math.floor(m.score / 50) % 5 === 0
    ) {
      s.shield = 1;
      m.say("Phase shield charged");
    }
    if (["orbit-escape", "gravity-flip"].includes(key) && m.over && s.shield) {
      s.shield = 0;
      m.over = false;
      if (m.hazards)
        m.hazards = m.hazards.filter((o) => Math.abs(o.x - 105) > 45);
      m.say("Shield absorbed the impact");
    }
    if (key === "meteor-defender") {
      if (s.elapsed >= s.nextBoss && !m.over) {
        s.nextBoss += 25;
        m.meteors.push({
          x: 240,
          y: -40,
          r: 36,
          hp: 8,
          speed: 27,
          spin: 0,
          boss: true,
        });
        m.say("BOSS INCOMING · 8 armor");
      }
      if (boss && boss.hp <= 0) {
        m.score += 450;
        m.say("Boss defeated · +500");
        m.burst(boss.x, boss.y, "#ffc865", 50);
      }
    }
    if (key === "bridge-runner" && phase === "settle" && m.phase === "grow")
      s.targetBase = m.target.x;
    if (key === "memory-blitz") s.reverse = m.round % 2 === 0;
    if (key === "laser-maze" && s.relic !== null && s.relicTime > 0) {
      s.relicTime -= dt;
      if (m.player === s.relic) {
        m.score += 250;
        s.relic = null;
        m.say("Relic recovered · +250");
      }
    }
  };
  if (m.nextLevel) {
    const next = m.nextLevel.bind(m);
    m.nextLevel = () => {
      next();
      if (key === "laser-maze") placeRelic(m);
      if (key === "memory-blitz") s.reverse = m.round % 2 === 0;
      if (key === "block-key") s.rune = m.board.find((v) => v !== null);
    };
  }
  return m;
}
function safeFood(m) {
  if (m.mastery.rocks.has(m.food)) {
    const free = Array.from({ length: 288 }, (_, i) => i).filter(
      (i) => !m.mastery.rocks.has(i) && !m.body.includes(i),
    );
    m.food = free.length ? free[Math.floor(m.rng() * free.length)] : null;
    if (m.food === null) m.over = true;
  }
}
function placeRelic(m) {
  const floors = m.grid
    .map((v, i) =>
      v === 0 && i !== m.player && i !== m.exit && !m.cores.has(i) ? i : -1,
    )
    .filter((i) => i >= 0);
  m.mastery.relic = floors.at(-1) ?? null;
  m.mastery.relicTime = 15;
}
export function masteryStatus(m, key) {
  if (m.featured) return m.status();
  const s = m.mastery;
  if (!s) return "";
  if (key === "farm-build") return "Rotate crops for +25%";
  if (key === "bubble-shooter") return `Prism shot in ${6 - (m.shots % 6)}`;
  if (key === "fruit-merge") return `Cascade ×${s.chain} · Best ×${s.best}`;
  if (key === "pixel-art") return `Precision streak ${s.chain}`;
  if (key === "block-key")
    return `Rune ${s.rune === null ? "complete" : s.rune + 1} · +100`;
  if (key === "neon-lane") return `Pickup streak ${s.chain}`;
  if (key === "orbit-escape" || key === "gravity-flip")
    return s.shield ? "Shield ready" : "Earn a shield through clean play";
  if (key === "movie-rush")
    return s.ttl > 0
      ? `Spotlight · ${s.ttl.toFixed(1)}s`
      : "10 catches activate Spotlight";
  if (key === "meteor-defender")
    return `Boss in ${Math.max(0, Math.ceil(s.nextBoss - s.elapsed))}s`;
  if (key === "memory-blitz")
    return s.reverse ? "REPEAT BACKWARDS" : "REPEAT FORWARDS";
  if (key === "color-rush")
    return s.correct
      ? `Average ${(s.responseTotal / s.correct).toFixed(2)}s`
      : "Under 1 second earns +25";
  if (key === "number-merge-rush")
    return `Forecast: +${m.columns[m.col].length < 7 ? mergeNumbers(m.columns, m.col, m.next).points : 0}`;
  if (key === "laser-maze")
    return s.relic !== null && s.relicTime > 0
      ? `Relic · ${Math.ceil(s.relicTime)}s left`
      : "Relic opportunity ended";
  return key === "bridge-runner"
    ? "Target drifts until release"
    : key === "tower-drop"
      ? "3 perfect drops restore a charge"
      : "Local mastery rules";
}
export function drawMastery(c, m, key) {
  const s = m.mastery;
  if (!s) return;
  c.save();
  if (key === "block-key")
    m.board.forEach((v, i) => {
      if (v === s.rune && (m.open || i % 8 < 3)) {
        const x = 38 + (i % 8) * 51,
          y = 114 + Math.floor(i / 8) * m.cellHeight;
        c.strokeStyle = "#fff0ad";
        c.lineWidth = 2;
        c.strokeRect(x + 3, y + 3, 40, m.cellHeight - 11);
        diamond(c, x + 38, y + 10, 4, "#fff0ad");
      }
    });
  if (key === "movie-rush" && s.ttl > 0) {
    const glow = c.createRadialGradient(m.x, 485, 10, m.x, 485, 170);
    glow.addColorStop(0, "#ffeaba28");
    glow.addColorStop(1, "#ffeaba00");
    rect(c, 0, 100, 480, 440, glow, 0);
    text(c, "SPOTLIGHT ×2", 240, 117, 18, "#ffe8a7");
  }
  if (key === "fruit-merge" && s.chain > 1 && s.ttl > 0) {
    rect(c, 155, 64, 170, 32, "#38283a", 16);
    text(c, `CASCADE ×${s.chain}`, 240, 86, 16, "#ffdda4");
  }
  if (key === "orbit-escape") {
    for (let i = 1; i <= 8; i++) {
      const a = m.angle - i * 0.055;
      c.globalAlpha = (9 - i) / 20;
      diamond(
        c,
        240 + Math.cos(a) * m.radius,
        300 + Math.sin(a) * m.radius,
        Math.max(2, 7 - i * 0.6),
        "#b6eaff",
      );
    }
    c.globalAlpha = 1;
  }
  if (key === "snake")
    for (const n of s.rocks) {
      const x = 46 + (n % 16) * 24,
        y = 76 + Math.floor(n / 16) * 24;
      rect(c, x + 1, y + 2, 21, 20, "#4d5041", 5);
      line(
        c,
        [
          [x + 4, y + 15],
          [x + 11, y + 4],
          [x + 18, y + 10],
        ],
        "#b2ac80",
        2,
      );
    }
  if (key === "bubble-shooter" && m.projectile?.prism) {
    c.strokeStyle = "#ffffff";
    c.lineWidth = 3;
    c.beginPath();
    c.arc(m.projectile.x, m.projectile.y, 23, 0, Math.PI * 2);
    c.stroke();
  }
  if (key === "pixel-art") {
    const size = 2.6;
    m.pattern.cells.forEach((v, i) =>
      rect(
        c,
        384 + (i % m.pattern.width) * size,
        22 + Math.floor(i / m.pattern.width) * size,
        size,
        size,
        ["#292b47", "#ff7992", "#62d5f0", "#ffc865", "#a498ff"][v],
        0,
      ),
    );
  }
  if (key === "meteor-defender")
    for (const b of m.meteors.filter((o) => o.boss)) {
      rect(c, b.x - 38, b.y - 48, 76, 5, "#592636", 2);
      rect(c, b.x - 38, b.y - 48, (76 * b.hp) / 8, 5, "#ffc865", 2);
      text(c, "BOSS", b.x, b.y + 5, 12, "#fff0c1");
    }
  if ((key === "orbit-escape" || key === "gravity-flip") && s.shield) {
    const x = key === "gravity-flip" ? 105 : 240 + Math.cos(m.angle) * m.radius,
      y = key === "gravity-flip" ? m.y : 300 + Math.sin(m.angle) * m.radius;
    c.strokeStyle = "#fff1b5";
    c.lineWidth = 2;
    c.beginPath();
    c.arc(x, y, 23, 0, Math.PI * 2);
    c.stroke();
  }
  if (key === "number-merge-rush" && !m.pending)
    m.columns.forEach((col, i) => {
      text(
        c,
        col.length < 7
          ? "+" + mergeNumbers(m.columns, i, m.next).points
          : "FULL",
        80 + i * 80,
        567,
        12,
        col.length < 7 ? "#e9d2a1" : "#ff9cac",
      );
    });
  if (key === "laser-maze" && s.relic !== null && s.relicTime > 0) {
    const size = 400 / m.n;
    diamond(
      c,
      40 + ((s.relic % m.n) + 0.5) * size,
      100 + (Math.floor(s.relic / m.n) + 0.5) * size,
      8,
      "#ffd36c",
    );
  }
  c.restore();
}
