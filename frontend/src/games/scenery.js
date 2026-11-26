// Original, resolution-independent scenery. All decoration is deterministic;
// rendering never consumes gameplay randomness or changes collision geometry.
const box = (c, x, y, w, h, color, r = 0) => {
  c.fillStyle = color;
  c.beginPath();
  c.roundRect(x, y, w, h, r);
  c.fill();
};
const orb = (c, x, y, r, color) => {
  c.fillStyle = color;
  c.beginPath();
  c.arc(x, y, r, 0, Math.PI * 2);
  c.fill();
};
const path = (c, points, color) => {
  c.fillStyle = color;
  c.beginPath();
  points.forEach(([x, y], i) => (i ? c.lineTo(x, y) : c.moveTo(x, y)));
  c.closePath();
  c.fill();
};
const glow = (c, x, y, r, color) => {
  const g = c.createRadialGradient(x, y, 0, x, y, r);
  g.addColorStop(0, color);
  g.addColorStop(1, "transparent");
  orb(c, x, y, r, g);
};
function mountains(c, base, color, shift = 0) {
  path(
    c,
    [
      [0, 600],
      [0, base],
      ...Array.from({ length: 11 }, (_, i) => [
        i * 50,
        base - 25 - ((i * 73 + shift) % 120),
      ]),
      [480, 600],
    ],
    color,
  );
}
function circuit(c, color) {
  c.strokeStyle = color;
  c.lineWidth = 1;
  for (let i = 0; i < 12; i++) {
    const x = 14 + i * 41;
    c.beginPath();
    c.moveTo(x, 0);
    c.lineTo(x, 32 + (i % 4) * 11);
    c.lineTo(x + 14, 46 + (i % 4) * 11);
    c.lineTo(x + 14, 80);
    c.stroke();
    orb(c, x + 14, 80, 2, color);
    c.beginPath();
    c.moveTo(x, 600);
    c.lineTo(x, 555);
    c.lineTo(x - 12, 543);
    c.lineTo(x - 12, 525);
    c.stroke();
  }
}
function leaves(c, x, y, size) {
  box(c, x - 3, y, 6, size, "#614c44", 2);
  orb(c, x, y - 8, size * 0.7, "#295b4c");
  orb(c, x - 9, y - 14, size * 0.48, "#40836a");
  orb(c, x + 9, y - 20, size * 0.5, "#6aab7c");
}
export function paintScenery(c, key, time = 0) {
  c.save();
  if (key === "movie-rush") {
    glow(c, 240, 80, 360, "#d9852633");
    for (const x of [0, 450]) {
      const g = c.createLinearGradient(x, 0, x + 30, 0);
      g.addColorStop(0, "#401526");
      g.addColorStop(0.5, "#a34150");
      g.addColorStop(1, "#461528");
      box(c, x, 0, 30, 550, g);
      for (let j = 0; j < 4; j++) box(c, x + j * 8, 0, 2, 550, "#ef9a8c22");
      box(c, x, 190, 30, 8, "#dbb16b", 3);
    }
    path(
      c,
      [
        [0, 0],
        [480, 0],
        [480, 32],
        [400, 48],
        [320, 29],
        [240, 49],
        [160, 29],
        [80, 48],
        [0, 32],
      ],
      "#843447",
    );
    for (let i = 0; i < 16; i++) {
      orb(c, 15 + i * 30, 53, 2.2, "#ffd896");
    }
    for (let row = 0; row < 2; row++)
      for (let i = 0; i < 10; i++) {
        box(c, i * 53 - 15 + row * 10, 546 + row * 27, 44, 38, "#512432", 10);
        box(c, i * 53 - 11 + row * 10, 550 + row * 27, 36, 22, "#7d3743", 7);
      }
  } else if (key === "farm-build") {
    glow(c, 370, 75, 190, "#f7e7a76b");
    path(
      c,
      [
        [0, 116],
        [130, 85],
        [285, 128],
        [480, 75],
        [480, 200],
        [0, 200],
      ],
      "#507b5c",
    );
    for (let i = 0; i < 9; i++) leaves(c, 18 + i * 57, 95 + (i % 3) * 13, 23);
    c.fillStyle = "#6bafa2";
    c.beginPath();
    c.ellipse(390, 164, 65, 22, -0.1, 0, Math.PI * 2);
    c.fill();
    for (let i = 0; i < 4; i++)
      box(c, 350 + i * 15, 154 + (i % 2) * 10, 27, 2, "#b8e2c577", 1);
    for (let i = 0; i < 27; i++) {
      const x = (i * 71) % 480,
        y = 525 + ((i * 19) % 65);
      orb(c, x, y, 2, "#edd994");
    }
  } else if (key === "bridge-runner") {
    mountains(c, 380, "#243f4b", 22);
    mountains(c, 460, "#365e63", 55);
    for (let i = 0; i < 5; i++) {
      const x = ((i * 130 + time * 3) % 600) - 80;
      orb(c, x, 130 + (i % 2) * 34, 18, "#e8ead520");
      orb(c, x + 21, 132 + (i % 2) * 34, 26, "#e8ead520");
    }
  } else if (["neon-lane", "tower-drop"].includes(key)) {
    glow(c, 240, 155, 220, key === "neon-lane" ? "#ce4aad50" : "#e2946540");
    for (let layer = 0; layer < 2; layer++)
      for (let i = 0; i < 17; i++) {
        const x = i * 33 - 30,
          h = 50 + ((i * 37 + layer * 43) % 170),
          base = layer ? 510 : 430;
        box(c, x, base - h, 27, h, layer ? "#242e48" : "#172139", 2);
        box(c, x + 3, base - h, 21, 2, layer ? "#ac8fe544" : "#61d8e433");
        for (let row = 0; row < Math.floor(h / 16) - 1; row++)
          for (let col = 0; col < 3; col++)
            if ((row * 7 + col + i) % 3)
              box(
                c,
                x + 4 + col * 7,
                base - h + 9 + row * 16,
                3,
                5,
                (i + row) % 2 ? "#ffc97e55" : "#68c4f05a",
                1,
              );
      }
  } else if (["orbit-escape", "meteor-defender"].includes(key)) {
    glow(c, 100, 150, 260, "#7049b432");
    glow(c, 400, 350, 250, "#237ba038");
    for (let i = 0; i < 80; i++) {
      const x = (i * 137) % 480,
        y = (i * 73) % 600;
      orb(c, x, y, i % 7 === 0 ? 1.5 : 0.6, i % 3 ? "#c6d6fc50" : "#ffe8bc80");
    }
    if (key === "meteor-defender") {
      mountains(c, 580, "#202c43", 39);
      for (let i = 0; i < 5; i++) {
        box(c, i * 115 + 10, 534, 45, 24, "#354e68", 4);
        box(c, i * 115 + 16, 539, 32, 4, "#93dfdb66", 1);
      }
    }
  } else if (key === "bubble-shooter") {
    glow(c, 240, 30, 350, "#66e8ed25");
    for (let i = 0; i < 7; i++) {
      path(
        c,
        [
          [30 + i * 80, 0],
          [70 + i * 80, 0],
          [i * 100 - 100, 600],
          [i * 100 - 180, 600],
        ],
        "#a2f4f407",
      );
      const x = 12 + i * 76;
      c.strokeStyle = i % 2 ? "#d388c04a" : "#66d5be48";
      c.lineWidth = 6;
      c.beginPath();
      c.moveTo(x, 600);
      c.bezierCurveTo(x - 20, 570, x + 24, 555, x, 515 + (i % 3) * 15);
      c.stroke();
    }
    for (let i = 0; i < 15; i++) {
      c.strokeStyle = "#a3e9ed24";
      c.lineWidth = 1;
      c.beginPath();
      c.arc(
        (i * 137) % 480,
        600 - ((i * 71 + time * 12) % 610),
        3 + (i % 6),
        0,
        Math.PI * 2,
      );
      c.stroke();
    }
  } else if (key === "fruit-merge") {
    glow(c, 130, 90, 310, "#ffc98e24");
    for (let i = 0; i < 12; i++) {
      box(c, i * 43, 0, 2, 600, "#ffc19509");
    }
    box(c, 0, 567, 480, 33, "#382824");
    box(c, 0, 567, 480, 4, "#d89b6c");
    for (let i = 0; i < 18; i++)
      box(c, i * 31, 579 + (i % 3) * 6, 24, 1, "#b87e5044");
    leaves(c, 15, 60, 32);
    leaves(c, 466, 48, 35);
  } else if (key === "snake") {
    for (let i = 0; i < 8; i++) leaves(c, i % 2 ? 465 : 15, 45 + i * 70, 16);
    for (let i = 0; i < 16; i++) {
      orb(c, 35 + i * 27, 551 + (i % 3) * 9, 2, "#daca7466");
    }
  } else if (key === "color-sort") {
    glow(c, 100, 220, 200, "#6e87ff25");
    glow(c, 400, 400, 210, "#db73bd24");
    for (let y = 80; y < 600; y += 236) {
      box(c, 12, y + 190, 456, 9, "#7b668657", 4);
      box(c, 18, y + 199, 444, 5, "#111b3366", 2);
    }
    for (let i = 0; i < 10; i++) {
      const x = 17 + i * 50;
      box(c, x, 16, 1, 30 + (i % 3) * 12, "#bca1d926");
      orb(c, x, 46 + (i % 3) * 12, 3, "#cbb5eb55");
    }
  } else if (key === "pixel-art") {
    for (let i = 0; i < 16; i++) box(c, i * 36 - 20, 0, 2, 600, "#c0a0b90b");
    for (let i = 0; i < 5; i++) {
      box(
        c,
        77 + i * 68,
        25,
        50,
        19,
        ["#292b47", "#ff7992", "#62d5f0", "#ffc865", "#a498ff"][i],
        8,
      );
      orb(c, 89 + i * 68, 31, 3, "#ffffff77");
    }
    path(
      c,
      [
        [25, 510],
        [455, 510],
        [440, 530],
        [40, 530],
      ],
      "#181d2d",
    );
  } else if (key === "block-key") {
    for (let row = 0; row < 9; row++)
      for (let col = 0; col < 7; col++)
        box(
          c,
          col * 76 - (row % 2) * 38,
          row * 70,
          73,
          67,
          row % 2 ? "#72607a13" : "#a5898c12",
          3,
        );
    for (const x of [17, 463]) {
      glow(c, x, 70, 70, "#ffa96044");
      box(c, x - 3, 64, 6, 22, "#a97d63", 2);
      orb(c, x, 60, 6, "#ffe8ae");
    }
  } else {
    circuit(c, key === "gravity-flip" ? "#80e5d926" : "#b5a2f02b");
    glow(c, 240, 280, 290, key === "color-rush" ? "#d566ad22" : "#628ccc1d");
    if (key === "memory-blitz")
      for (let i = 0; i < 9; i++) orb(c, 80 + i * 40, 550, 3, "#bcb0fa50");
    if (key === "number-merge-rush")
      for (let i = 0; i < 5; i++)
        box(c, 57 + i * 80, 561, 46, 5, "#f7cd9566", 3);
    if (key === "laser-maze")
      for (let i = 0; i < 4; i++) {
        box(c, 15 + i * 147, 86, 12, 5, "#e787b876", 2);
        box(c, 15 + i * 147, 506, 12, 5, "#75dad576", 2);
      }
  }
  c.restore();
}

export function paintRemix(c, m) {
  const r = m.remix;
  if (!r) return;
  c.save();
  if (r.active > 0) {
    if (r.key === "movie-rush") {
      c.strokeStyle = "#9de6ff99";
      c.lineWidth = 2;
      c.setLineDash([5, 6]);
      c.beginPath();
      c.ellipse(m.x, 505, 70, 95, 0, Math.PI, Math.PI * 2);
      c.stroke();
      c.setLineDash([]);
    } else if (r.key === "bridge-runner") {
      const end = m.platform.x + m.platform.w + m.length;
      c.strokeStyle = "#fff0b2";
      c.lineWidth = 2;
      c.setLineDash([4, 4]);
      c.beginPath();
      c.moveTo(end, 365);
      c.lineTo(end, 445);
      c.stroke();
      c.setLineDash([]);
      orb(c, end, 438, 4, "#fff0b2");
    } else if (r.key === "farm-build" && !m.reducedMotion) {
      c.strokeStyle = "#bdeaff80";
      c.lineWidth = 2;
      for (let i = 0; i < 45; i++) {
        const x = (i * 71) % 480,
          y = (i * 37 + m.time * 190) % 520;
        c.beginPath();
        c.moveTo(x, y);
        c.lineTo(x - 3, y + 9);
        c.stroke();
      }
    } else if (r.key === "color-sort") {
      r.highlight.forEach((i, j) => {
        const p = m.position(i);
        box(c, p.x + 16, p.y - 22, 40, 6, j ? "#90f0c7" : "#ffe5a9", 3);
      });
    } else if (r.key === "block-key") {
      r.highlight.forEach((i) => {
        const x = 38 + (i % 8) * 51,
          y = 114 + Math.floor(i / 8) * m.cellHeight;
        c.strokeStyle = "#ffffff";
        c.lineWidth = 3;
        c.strokeRect(x + 3, y + 3, 40, m.cellHeight - 11);
      });
    } else {
      c.strokeStyle = "#b4edff88";
      c.lineWidth = 3;
      c.strokeRect(6, 6, 468, 588);
    }
  }
  c.restore();
}
