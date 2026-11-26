import { clamp } from "./engine";
import { legalMove, clearGroup, CROPS } from "./puzzleEngines";

// Remix is deliberately local-only: abilities and harder starting boards must
// never compete with the existing Classic leaderboards.
import { REMIX } from "./remixCatalogue";
export { REMIX } from "./remixCatalogue";

export function enableRemix(m, key) {
  const spec = REMIX[key];
  m.remix = {
    key,
    uses: spec.uses,
    active: 0,
    total: 0,
    peak: 0,
    reserve: null,
    held: false,
    highlight: [],
  };
  if (["bubble-shooter", "color-sort", "block-key"].includes(key)) {
    m.level = 3;
    m.load();
  }
  if (key === "pixel-art") {
    m.level = 7;
    m.load();
  }
  if (key === "laser-maze") {
    m.level = 5;
    m.load();
  }
  if (key === "farm-build") m.unlocked = 9;
  if (key === "tower-drop") {
    m.stack[0] = { x: 160, w: 160 };
    m.moving.w = 160;
  }
  if (key === "bridge-runner") m.target.w = 55;
  if (key === "color-rush") {
    m.round = 8;
    m.nextQuestion();
  }
  if (key === "memory-blitz") {
    m.round = 5;
    m.sequence = [];
    m.nextRound();
  }
  if (key === "neon-lane") m.time = 35;
  if (key === "orbit-escape" || key === "gravity-flip") m.time = 50;
  if (key === "meteor-defender") m.time = 20;
  if (key === "fruit-merge") {
    const action = m.action.bind(m);
    m.action = (k) => {
      const id = m.id;
      action(k);
      if (m.id !== id) m.remix.held = false;
    };
  }

  const update = m.update.bind(m);
  m.update = (dt) => {
    const r = m.remix;
    const before = {
      score: m.score,
      board: m.board?.length,
      projectile: m.projectile,
      phase: m.phase,
      drops: m.drops,
    };
    let simulationDt = dt;
    if (r.active > 0 && (key === "snake" || key === "tower-drop"))
      simulationDt *= 0.45;
    if (r.active > 0 && key === "movie-rush") {
      m.items.forEach((o) => {
        if (!o.bomb) o.x += (m.x - o.x) * Math.min(1, dt * 1.8);
      });
    }
    if (r.active > 0 && key === "farm-build") {
      m.plots.forEach((p) => {
        if (p)
          p.growth = Math.min(
            1,
            p.growth + (dt * (1 + m.speed * 0.2)) / CROPS[p.crop].seconds,
          );
      });
    }
    // Keep collision and rendering on the same paused laser clock.
    if (key === "laser-maze") {
      m.empActive = r.active > 0;
      if (m.empActive && m.preview <= 0) m.clock -= simulationDt;
    }
    update(simulationDt);
    if (key === "bubble-shooter" && before.projectile && !m.projectile)
      r.total += Math.max(0, before.board + 1 - m.board.length);
    if (key === "bridge-runner") m.target.w = Math.min(55, m.target.w);
    if (
      key === "bridge-runner" &&
      before.phase === "walk" &&
      m.phase === "settle"
    ) {
      r.total++;
      r.active = 0;
    }
    if (key === "neon-lane") {
      // Avoided barriers add five; a collected gem is the 25-point component.
      r.total += Math.floor((m.score - before.score) / 25);
    }
    if (key === "orbit-escape")
      r.total += Math.floor((m.score - before.score) / 50);
    if (key === "number-merge-rush" && m.drops !== before.drops) r.held = false;
    if (key !== "bridge-runner") r.active = Math.max(0, r.active - dt);
    r.peak = Math.max(r.peak, spec.metric(m));
  };
  if (m.nextLevel) {
    const next = m.nextLevel.bind(m);
    m.nextLevel = () => {
      if (key === "pixel-art") m.remix.total += m.filled.size;
      if (key === "block-key") m.remix.total += m.keys;
      if (key === "laser-maze") m.remix.total += 3 - m.cores.size;
      m.remix.active = 0;
      m.remix.highlight = [];
      next();
    };
  }
  return m;
}

export function useAbility(m) {
  const r = m.remix;
  if (!r || r.uses <= 0 || m.over || m.complete || r.active > 0) return false;
  const key = r.key;
  if (m.featured) {
    m.usePower();
  } else if (key === "bubble-shooter") {
    if (m.projectile) return false;
    const colors = [...new Set(m.board.map((b) => b.color))].sort();
    if (colors.length < 2) return false;
    m.next = colors[(colors.indexOf(m.next) + 1) % colors.length];
  } else if (key === "fruit-merge" || key === "number-merge-rush") {
    if (r.held || m.pending || m.cool > 0) return false;
    const previous = m.next;
    m.next =
      r.reserve ??
      (key === "fruit-merge"
        ? Math.floor(m.rng() * 3)
        : 2 ** (1 + Math.floor(m.rng() * 2)));
    r.reserve = previous;
    r.held = true;
  } else if (key === "color-sort") {
    if (m.pourAnim) return false;
    let best = null;
    m.tubes.forEach((from, a) =>
      m.tubes.forEach((to, b) => {
        if (
          a === b ||
          !legalMove(from, to) ||
          (from.length === 4 && from.every((v) => v === from[0]))
        )
          return;
        const priority = to.length
          ? 2
          : from.some((v) => v !== from[0])
            ? 1
            : 0;
        if (!best || priority > best.priority) best = { a, b, priority };
      }),
    );
    if (!best) {
      m.say("No useful pour found · try Undo");
      return false;
    }
    r.highlight = [best.a, best.b];
    r.active = 5;
    m.say(`Try tube ${best.a + 1} → tube ${best.b + 1}`);
  } else if (key === "pixel-art") {
    const start = m.pattern.cells.findIndex(
      (v, i) => v === m.paint && !m.filled.has(i),
    );
    if (start < 0) return false;
    const width = m.pattern.width,
      todo = [start],
      seen = new Set();
    while (todo.length) {
      const i = todo.pop();
      if (seen.has(i) || m.filled.has(i) || m.pattern.cells[i] !== m.paint)
        continue;
      seen.add(i);
      m.lastCell = -1;
      m.paintCell(i);
      for (const n of [
        i % width ? i - 1 : -1,
        i % width < width - 1 ? i + 1 : -1,
        i - width,
        i + width,
      ])
        if (n >= 0 && n < m.pattern.cells.length) todo.push(n);
    }
  } else if (key === "block-key") {
    r.highlight = m.board.reduce((best, v, i) => {
      if (v === null || (!m.open && i % 8 > 3)) return best;
      const group = clearGroup(m.board, i, 8);
      return group.length > best.length ? group : best;
    }, []);
    if (!r.highlight.length) return false;
    r.active = 5;
    m.say(`${r.highlight.length} blocks highlighted`);
  } else if (key === "neon-lane") {
    m.items = m.items.filter((o) => o.gem);
    r.active = 0.6;
  } else if (key === "orbit-escape") {
    m.objects = m.objects.filter((o) => !o.bad);
    r.active = 0.6;
  } else if (key === "meteor-defender") {
    m.meteors = [];
    r.active = 0.6;
  } else if (key === "gravity-flip") {
    m.hazards = [];
    r.active = 0.6;
  } else if (key === "color-rush") {
    m.left = m.limit;
    r.active = 0.3;
  } else if (key === "memory-blitz") {
    if (m.phase !== "repeat") return false;
    m.phase = "watch";
    m.timer = 0.7;
    m.show = -1;
    m.index = 0;
    m.input = 0;
  } else if (key === "bridge-runner") {
    if (m.phase !== "grow") return false;
    r.active = 1;
  } else if (key === "laser-maze") {
    if (m.preview > 0) return false;
    r.active = 3;
    m.empActive = true;
  } else if (key === "cine-guess") {
    const wrong = m.options.filter((o) => !o.correct && !o.eliminated);
    if (wrong.length === 0) return false;
    wrong.slice(0, 2).forEach((o) => {
      o.eliminated = true;
    });
    r.active = 0.5;
  } else r.active = key === "farm-build" ? 12 : key === "movie-rush" ? 6 : 4;
  r.uses--;
  r.peak = Math.max(r.peak, REMIX[key].metric(m));
  m.burst(240, 300, "#b4ecff", 24);
  return true;
}

export function remixProgress(m) {
  if (!m.remix) return null;
  const spec = REMIX[m.remix.key],
    value = Math.max(m.remix.peak, spec.metric(m));
  const medals = spec.targets.filter((t) => value >= t).length;
  const target = spec.targets[Math.min(2, medals)];
  return {
    value,
    target,
    medals,
    progress: clamp(value / target, 0, 1),
    uses: m.remix.uses,
    active: m.remix.active,
    reserve: m.remix.reserve,
    held: m.remix.held,
  };
}
