import {circle, diamond, rect, clamp} from './engine';
import {DIRECTIONS} from './arcadeEngines';

// Rendering-only decoration: never consume gameplay RNG or change grid state.
export function snakeVisualSegments(m) {
  const alpha = m.reducedMotion || m.over ? 1 : clamp(m.visualElapsed / m.visualDuration, 0, 1);
  return m.body.map((cell, i) => {
    const previous = m.visualPrevious[i] ?? m.visualPrevious.at(-1) ?? cell;
    const jump=Math.abs(previous%16-cell%16)+Math.abs(Math.floor(previous/16)-Math.floor(cell/16))>1;
    return jump ? {x:cell%16,y:Math.floor(cell/16)} : {
      x: (previous % 16) + ((cell % 16) - (previous % 16)) * alpha,
      y: Math.floor(previous / 16) + (Math.floor(cell / 16) - Math.floor(previous / 16)) * alpha,
    };
  });
}

export function enhanceSnakePresentation(m) {
  m.visualPrevious = [...m.body];
  m.visualElapsed = 1;
  m.visualDuration = .22;
  const update = m.update.bind(m), draw = m.draw.bind(m);
  const pointer=m.pointer.bind(m);
  m.pointer=(type,x,y)=>{if(type==='up'&&m.swipe&&Math.hypot(x-m.swipe.x,y-m.swipe.y)<=(m.swipeThreshold??15))pointer('cancel',x,y);else pointer(type,x,y);};
  m.update = dt => {
    if(m.paused)return;
    const previous = [...m.body], score = m.score;
    const duration = m.challenge ? m.speed() : Math.max(.085, .22 - score * .00009);
    update(dt);
    if (previous[0] !== m.body[0]) {
      m.visualPrevious = previous;
      m.visualElapsed = 0;
      m.visualDuration = duration;
    } else m.visualElapsed += dt;
    if(!m.challenge)m.boardWon = m.food === null && m.body.length === 288;
    if (m.score !== score && Math.floor(m.score / 250) > Math.floor(score / 250)) {
      m.say(`${m.score} POINTS · ${m.score >= 1000 ? 'EXPERT PACE' : 'KEEP GROWING'}`);
    }
  };
  m.draw = c => {
    draw(c); // Preserve existing scenery, frame, footer and edition identity.
    rect(c, 44, 74, 386, 434, '#b8ca91', 3);
    for (let cell = 0; cell < 288; cell++) {
      rect(c, 46 + cell % 16 * 24, 76 + Math.floor(cell / 16) * 24, 22, 22, '#24372812', 2);
    }
    m.paintArena?.(c);
    const intensity = clamp((m.score - 500) / 1500, 0, 1);
    if(intensity>0&&!m.challenge){
      const energy=m.reducedMotion?.5:.5+Math.sin(m.time*1.5)*.1;
      rect(c,44,74,386,2,`rgba(243,235,169,${intensity*energy})`,1);
      rect(c,44,506,386,2,`rgba(243,235,169,${intensity*energy})`,1);
    }
    const segments = snakeVisualSegments(m);
    // Tail first keeps the head silhouette readable on tight turns.
    for (let i = segments.length - 1; i >= 0; i--) {
      const {x, y} = segments[i], px = 46 + x * 24, py = 76 + y * 24;
      if(m.arena&&m.arena.id!=='classic')rect(c,px-1,py-1,24,24,m.arena.accent,7);
      rect(c, px, py + 2, 22, 22, '#172b24', 6);
      rect(c, px, py, 22, 20, i ? '#405a35' : '#233d24', 6);
      rect(c, px + 4, py + 3, 13, 4, i ? '#759656' : '#678951', 2);
      if (!i) {
        const [dx, dy] = DIRECTIONS[m.dir];
        const ex = px + 11 + dx * 5, ey = py + 10 + dy * 5;
        for (const side of [-1, 1]) {
          circle(c, ex - dy * side * 4, ey + dx * side * 4, 3, '#f4f5d8');
          circle(c, ex - dy * side * 4 + dx, ey + dx * side * 4 + dy, 1.4, '#172b24');
        }
      }
    }
    if (m.paintFood) m.paintFood(c);
    else if (m.food !== null) {
      const x = 57 + m.food % 16 * 24, y = 87 + Math.floor(m.food / 16) * 24;
      const pulse = m.reducedMotion ? 0 : Math.sin(m.time * 4) * .7;
      circle(c, x, y, 11 + intensity * 2 + pulse, '#f0ce8540');
      diamond(c, x, y, 8 + pulse, '#864c37');
      diamond(c, x - 1, y - 2, 4, '#efb96b');
      rect(c, x + 1, y - 11, 3, 5, '#324d32', 1);
    }
  };
  return m;
}
