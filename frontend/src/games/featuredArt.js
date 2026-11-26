import { rect, circle, line, text, diamond, clamp } from "./engine";

function wash(c, top, bottom) {
  const g = c.createLinearGradient(0, 0, 0, 600);
  g.addColorStop(0, top);
  g.addColorStop(1, bottom);
  rect(c, 0, 0, 480, 600, g, 0);
}
function glow(c, x, y, r, color) {
  const g = c.createRadialGradient(x, y, 0, x, y, r);
  g.addColorStop(0, color);
  g.addColorStop(1, "#00000000");
  circle(c, x, y, r, g);
}
function polygon(c, points, fill, stroke, width = 2) {
  c.beginPath();
  points.forEach(([x, y], i) => (i ? c.lineTo(x, y) : c.moveTo(x, y)));
  c.closePath();
  c.fillStyle = fill;
  c.fill();
  if (stroke) {
    c.strokeStyle = stroke;
    c.lineWidth = width;
    c.stroke();
  }
}
function ring(c, x, y, r, color, width = 2) {
  c.strokeStyle = color;
  c.lineWidth = width;
  c.beginPath();
  c.arc(x, y, r, 0, Math.PI * 2);
  c.stroke();
}
function bar(c, x, y, w, value, color) {
  rect(c, x, y, w, 5, "#ffffff20", 3);
  rect(c, x, y, Math.max(0, w * clamp(value, 0, 1)), 5, color, 3);
}
function feedback(c, m) {
  for (const f of m.floats) {
    c.globalAlpha = Math.min(1, f.life * 3);
    text(c, f.label, clamp(f.x, 75, 405), f.y, 15, f.color);
  }
  c.globalAlpha = 1;
  if (m.hitFlash > 0) {
    c.strokeStyle = "#ff829a";
    c.lineWidth = 6;
    c.strokeRect(3, 3, 474, 594);
  }
}
function stars(c, t) {
  for (let i = 0; i < 55; i++) {
    const x = (i * 137.51) % 480,
      y = (i * 67.19 + t * (3 + (i % 3))) % 530;
    circle(c, x, y, i % 7 === 0 ? 1.6 : 0.75, i % 4 ? "#b7d9f86b" : "#fff3cd");
  }
}

function treat(c, o, t) {
  c.save();
  c.translate(o.x, o.y);
  c.rotate(Math.sin(t * 2 + o.spin) * 0.12);
  if (o.kind === "bomb") {
    glow(c, 0, 0, 28, "#ff577c40");
    for (let i = 0; i < 8; i++) {
      const a = (i * Math.PI) / 4;
      line(
        c,
        [
          [Math.cos(a) * 14, Math.sin(a) * 14],
          [Math.cos(a) * 23, Math.sin(a) * 23],
        ],
        "#ff9aae",
        3,
      );
    }
    circle(c, 0, 0, 17, "#382c49");
    ring(c, 0, 0, 17, "#ff8da4", 2);
    line(
      c,
      [
        [-6, -6],
        [6, 6],
      ],
      "#ffd5dd",
      3,
    );
    line(
      c,
      [
        [6, -6],
        [-6, 6],
      ],
      "#ffd5dd",
      3,
    );
  } else if (o.kind === "shield") {
    glow(c, 0, 0, 32, "#57dfff50");
    polygon(
      c,
      [
        [0, -22],
        [17, -14],
        [14, 8],
        [0, 23],
        [-14, 8],
        [-17, -14],
      ],
      "#164559",
      "#a7f4ff",
    );
    text(c, "+", 0, 7, 23, "#d8fbff");
  } else if (o.kind === "gold") {
    glow(c, 0, 0, 36, "#ffd56c50");
    rect(c, -24, -14, 48, 28, "#eab95f", 5);
    c.strokeStyle = "#fff0bf";
    c.lineWidth = 1.5;
    c.strokeRect(-18, -9, 36, 18);
    diamond(c, 0, 0, 8, "#73493c");
    circle(c, -24, 0, 5, "#242135");
    circle(c, 24, 0, 5, "#242135");
  } else if (o.kind === "reel") {
    circle(c, 0, 3, 20, "#516c92");
    circle(c, 0, 0, 19, "#c6e1ed");
    ring(c, 0, 0, 17, "#f0faff", 1);
    for (let i = 0; i < 5; i++) {
      const a = (i * Math.PI * 2) / 5 + t;
      circle(c, Math.cos(a) * 11, Math.sin(a) * 11, 4.5, "#2e415c");
    }
    circle(c, 0, 0, 3, "#3e5b78");
  } else {
    polygon(
      c,
      [
        [-18, -4],
        [18, -4],
        [14, 24],
        [-14, 24],
      ],
      "#e37587",
      "#ffb3bd",
      1,
    );
    for (const x of [-9, 0, 9]) rect(c, x - 2, -2, 4, 24, "#fff2d4", 0);
    for (let i = 0; i < 7; i++) {
      const x = (i % 4) * 9 - 13,
        y = -6 - Math.floor(i / 4) * 9;
      circle(c, x, y, 7, "#edc77b");
      circle(c, x - 2, y - 2, 5.5, "#fff0bc");
    }
    text(c, "★", 0, 14, 12, "#714055");
  }
  c.restore();
}

export function drawPremiere(c, m) {
  const t = m.reducedMotion ? 0 : m.time,
    act = m.act;
  wash(c, ["#25172c", "#101b37", "#291b40"][m.level - 1], "#151727");
  glow(c, 240, 230, 280, m.level === 2 ? "#698dff22" : "#f6b2641e");
  if (m.level === 2) {
    stars(c, t * 0.3);
    circle(c, 387, 173, 32, "#b9d4ee");
    circle(c, 398, 165, 30, "#17243b");
    for (let i = 0; i < 12; i++) {
      const h = 30 + ((i * 53) % 110),
        x = i * 43;
      rect(c, x, 410 - h, 37, h, "#24304a", 0);
      for (let j = 0; j < 6; j++)
        rect(
          c,
          x + 6 + (j % 3) * 10,
          420 - h + Math.floor(j / 3) * 15,
          3,
          6,
          "#ffd88e65",
          0,
        );
    }
  }
  // Perspective stage and architectural proscenium frame.
  for (let i = 0; i < 7; i++)
    line(
      c,
      [
        [240, 150],
        [i * 100 - 60, 548],
      ],
      "#efc7780c",
      18,
    );
  for (let i = 0; i < 5; i++)
    line(
      c,
      [
        [24, 420 + i * i * 8],
        [456, 420 + i * i * 8],
      ],
      "#b7a0ca12",
      1,
    );
  const curtain =
    m.level === 2 ? "#283b64" : m.level === 3 ? "#593061" : "#733248";
  for (const side of [0, 1]) {
    const x = side ? 450 : 0;
    rect(c, x, 75, 30, 445, curtain, 0);
    for (let j = 0; j < 4; j++) rect(c, x + j * 8, 75, 3, 445, "#080b182a", 1);
    polygon(
      c,
      side
        ? [
            [480, 65],
            [340, 65],
            [450, 126],
            [480, 135],
          ]
        : [
            [0, 65],
            [140, 65],
            [30, 126],
            [0, 135],
          ],
      curtain,
      "#e6b97855",
      1,
    );
    rect(c, x + 3, 393, 24, 7, "#d6ad6c", 2);
  }
  rect(c, 30, 64, 420, 66, "#101420", 9);
  c.strokeStyle = "#d6b17c70";
  c.lineWidth = 1;
  c.strokeRect(35, 69, 410, 56);
  for (let i = 0; i < 17; i++) {
    circle(c, 42 + i * 25, 65, 2, "#ffde98");
    circle(c, 42 + i * 25, 129, 2, "#ffde98");
  }
  text(c, act.name.toUpperCase(), 240, 94, 21, act.color);
  text(c, act.setting.toUpperCase(), 240, 114, 10, "#d8baca");
  // A narrow performance rail keeps task information out of the falling-item area.
  text(
    c,
    `${Math.ceil(Math.max(0, act.duration - m.elapsed))}s`,
    55,
    153,
    14,
    "#fff0d5",
  );
  text(c, `STREAK ${m.combo}`, 385, 153, 12, "#ffe0ac");
  bar(c, 330, 160, 110, (m.combo % 10) / 10, "#ffd787");
  for (let i = 0; i < 3; i++) {
    diamond(c, 190 + i * 22, 150, 7, i < m.lives ? "#f5a6b9" : "#544256");
  }
  if (m.spotlight > 0) {
    polygon(
      c,
      [
        [240, 129],
        [m.x - 105, 535],
        [m.x + 105, 535],
      ],
      "#ffe5a417",
    );
    glow(c, m.x, 504, 100, "#ffe09128");
    text(c, "SPOTLIGHT ×2", 240, 191, 18, "#ffe6a6");
  }
  for (const o of m.items) treat(c, o, t);
  if (m.remix.active > 0) {
    ring(c, m.x, 510, 65 + Math.sin(t * 3) * 5, "#a6f4e977", 2);
    text(c, "MAGNET", m.x, 464, 11, "#b6f8e9");
  }
  if (m.shield > 0) ring(c, m.x, 516, 48, "#95e6ffb0", 3);
  c.save();
  if (m.invulnerable > 0 && !m.reducedMotion) c.globalAlpha = 0.65;
  const bw = m.basket * 2;
  rect(c, m.x - m.basket, 503, bw, 36, "#352c48", 9);
  rect(c, m.x - m.basket + 3, 514, bw - 6, 23, "#d8a850", 6);
  rect(c, m.x - m.basket + 7, 518, bw - 14, 3, "#ffe4a2", 1);
  rect(c, m.x - 16, 525, 32, 7, "#796044", 3);
  c.restore();
  for (let row = 0; row < 2; row++)
    for (let col = 0; col < 9; col++) {
      const x = col * 57 - 15 + row * 18,
        y = 552 + row * 25;
      rect(c, x, y, 48, 28, row ? "#251d32" : "#42283c", 9);
      rect(c, x + 5, y + 3, 38, 18, row ? "#312138" : "#593347", 6);
    }
  rect(c, 74, 557, 332, 32, "#111725ee", 12);
  text(c, `AUDIENCE ${Math.round(m.audience)}%`, 155, 578, 11, "#d9cce0");
  bar(c, 231, 570, 154, m.audience / 100, act.color);
  feedback(c, m);
}

function asteroid(c, m, t) {
  c.save();
  c.translate(m.x, m.y);
  c.rotate(m.spin + t * 0.22);
  if (m.type === "missile") {
    polygon(
      c,
      [
        [0, -20],
        [9, 0],
        [6, 13],
        [-6, 13],
        [-9, 0],
      ],
      "#da785d",
      "#ffd9aa",
    );
    line(
      c,
      [
        [0, -24],
        [0, -38],
      ],
      "#ffb55590",
      5,
    );
  } else {
    const points = Array.from({ length: 9 }, (_, i) => {
      const a = (i * Math.PI * 2) / 9;
      return [
        Math.cos(a) * m.r * (i % 2 ? 0.86 : 1),
        Math.sin(a) * m.r * (i % 2 ? 0.86 : 1),
      ];
    });
    const armored = m.type === "armored",
      split = m.type === "splitter";
    polygon(
      c,
      points,
      m.flash ? "#ecfaff" : armored ? "#536078" : split ? "#6c547d" : "#716170",
      armored ? "#b8daed" : split ? "#dfb7ff" : "#d8aa92",
      2,
    );
    circle(c, -m.r * 0.25, -m.r * 0.15, m.r * 0.25, "#141c303f");
    circle(c, m.r * 0.25, m.r * 0.35, m.r * 0.13, "#24273b65");
    if (split)
      line(
        c,
        [
          [-m.r * 0.5, -m.r * 0.5],
          [2, 0],
          [-3, m.r * 0.4],
          [m.r * 0.4, m.r * 0.65],
        ],
        "#f3d0ff",
        2,
      );
    if (armored) {
      ring(c, 0, 0, m.r * 0.65, "#b5e0ff60", 2);
      diamond(c, 0, 0, 5, "#d3f0ff");
    }
  }
  c.restore();
  if (m.hp < m.maxHp)
    bar(c, m.x - m.r, m.y - m.r - 8, m.r * 2, m.hp / m.maxHp, "#ffe1ac");
}

function boss(c, m, sector, t) {
  glow(c, m.x, m.y, 85, sector === 3 ? "#bd74ff40" : "#5accff30");
  c.save();
  c.translate(m.x, m.y);
  c.rotate(Math.sin(t * 0.5) * 0.1);
  for (let i = 0; i < 6; i++) {
    const a = (i * Math.PI) / 3;
    polygon(
      c,
      [
        [Math.cos(a) * 27, Math.sin(a) * 27],
        [Math.cos(a - 0.18) * 59, Math.sin(a - 0.18) * 59],
        [Math.cos(a + 0.18) * 59, Math.sin(a + 0.18) * 59],
      ],
      m.flash ? "#f5ffff" : "#3b4b67",
      "#9fcce4",
    );
  }
  circle(c, 0, 0, 36, "#172c48");
  ring(c, 0, 0, 34, "#bedfff", 3);
  ring(c, 0, 0, 25, sector === 3 ? "#dda5ff" : "#ffd795", 2);
  polygon(
    c,
    [
      [0, -21],
      [19, 0],
      [0, 21],
      [-19, 0],
    ],
    m.flash
      ? "#fff8ec"
      : sector === 2
        ? "#a9e5ee"
        : sector === 3
          ? "#ce9cf0"
          : "#ebbf76",
    "#ffffffaa",
    1,
  );
  c.restore();
  rect(c, 91, 81, 298, 36, "#101c30ed", 9);
  text(c, m.name.toUpperCase(), 240, 95, 11, "#f5e1c5");
  bar(c, 110, 104, 260, m.hp / m.maxHp, "#eeb782");
}

export function drawSiege(c, m) {
  const t = m.reducedMotion ? 0 : m.time;
  wash(c, "#0d152c", ["#19324a", "#2c2949", "#322640"][m.sector - 1]);
  stars(c, t);
  glow(c, 395, 280, 250, ["#2b82b81b", "#955cd125", "#ad548d20"][m.sector - 1]);
  circle(c, 419, 295, 120, "#384b6940");
  ring(c, 419, 295, 124, "#7199bd30", 3);
  circle(c, 450, 280, 94, "#23324980");
  for (let i = 0; i < 5; i++)
    line(
      c,
      [
        [0, 170 + i * 79],
        [480, 170 + i * 79],
      ],
      "#9ad5eb08",
      1,
    );
  for (let i = 0; i < 10; i++)
    line(
      c,
      [
        [240, 390],
        [i * 75 - 90, 560],
      ],
      "#a0cfff0e",
      1,
    );
  rect(c, 20, 18, 440, 43, "#101a2ee8", 8);
  text(c, `SECTOR 0${m.sector}`, 89, 44, 14, "#bde7ff");
  text(c, `WAVE ${m.level} / 9`, 240, 44, 13, "#e1e9f7");
  text(
    c,
    `${m.lives} / 5 BASE`,
    389,
    44,
    13,
    m.lives <= 2 ? "#ffb6c2" : "#bde7ff",
  );
  for (const mark of m.telegraphs) {
    rect(c, mark.x - 14, 190, 28, 333, "#ffc17415", 0);
    line(
      c,
      [
        [mark.x, 195],
        [mark.x, 518],
      ],
      "#ffd08a",
      1,
    );
    polygon(
      c,
      [
        [mark.x, 472],
        [mark.x - 10, 490],
        [mark.x + 10, 490],
      ],
      "#ffd293",
    );
    text(c, "!", mark.x, 487, 12, "#283243");
  }
  for (const rock of m.meteors) {
    if (rock.boss) boss(c, rock, m.sector, t);
    else {
      line(
        c,
        [
          [rock.x, rock.y - 42],
          [rock.x, rock.y],
        ],
        rock.type === "splitter" ? "#c9a7ff28" : "#efa06e25",
        rock.r * 0.65,
      );
      asteroid(c, rock, t);
    }
  }
  for (const s of m.shots) {
    line(
      c,
      [
        [s.x, s.y],
        [s.x - s.vx * 0.025, s.y - s.vy * 0.025],
      ],
      m.weapon === "focus" ? "#bcfaff" : "#ffe1a6",
      3,
    );
    circle(c, s.x, s.y, 2, "#ffffff");
  }
  // Station hull, illuminated windows and articulated cannon.
  polygon(
    c,
    [
      [0, 570],
      [80, 540],
      [155, 553],
      [190, 527],
      [290, 527],
      [325, 553],
      [400, 540],
      [480, 570],
      [480, 600],
      [0, 600],
    ],
    "#243e57",
    "#6587a3",
    2,
  );
  for (let i = 0; i < 15; i++)
    rect(c, 10 + i * 33, 574, 18, 5, i % 3 ? "#80d9eb" : "#f2cf8a", 1);
  circle(c, 240, 551, 35, "#182b43");
  ring(c, 240, 551, 29, "#9ebbd1", 3);
  c.save();
  c.translate(240, 548);
  c.rotate(Math.atan2(m.aim.y - 548, m.aim.x - 240) + Math.PI / 2);
  rect(c, -10, -49, 20, 45, "#789aae", 5);
  rect(c, -5, -54, 10, 12, "#cdf4fb", 3);
  rect(c, -18, -10, 36, 24, "#46647f", 6);
  circle(c, 0, 2, 7, "#bce8f5");
  if (m.weapon === "spread") {
    rect(c, -21, -34, 7, 32, "#d2bd8f", 2);
    rect(c, 14, -34, 7, 32, "#d2bd8f", 2);
  }
  c.restore();
  const a = m.aim;
  ring(c, a.x, a.y, 16, "#a7e7ff80", 1);
  line(
    c,
    [
      [a.x - 23, a.y],
      [a.x - 10, a.y],
    ],
    "#b9f1ff",
    1,
  );
  line(
    c,
    [
      [a.x + 10, a.y],
      [a.x + 23, a.y],
    ],
    "#b9f1ff",
    1,
  );
  line(
    c,
    [
      [a.x, a.y - 23],
      [a.x, a.y - 10],
    ],
    "#b9f1ff",
    1,
  );
  circle(c, a.x, a.y, 2, "#fff4d0");
  if (m.remix.active > 0) {
    const radius = (1 - m.remix.active / 0.7) * 520;
    ring(c, 240, 545, Math.max(1, radius), "#a9f4ff99", 3);
  }
  if (m.intro > 0) {
    rect(c, 99, 252, 282, 72, "#101e35eb", 12);
    text(c, `WAVE ${m.level}`, 240, 283, 25, "#e8f6ff");
    text(c, "AIM · DEFEND · UPGRADE", 240, 305, 11, "#a6d6eb");
  }
  feedback(c, m);
}
