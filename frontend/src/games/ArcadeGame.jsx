import React, { lazy, Suspense, useCallback, useEffect, useRef, useState } from "react";
import { GAME_BY_KEY, SCORE_LIMITS } from "./catalogue";
import { GameLayout, Result, useGameRun } from "./GameLayout";
import { REMIX, enableRemix, useAbility, remixProgress } from "./remix";
import { paintRemix } from "./scenery";
import { playCue } from "./audio";
import { FEATURED_ENGINES } from "./featuredEngines";
import { seeded } from "./engine";
import { dailySeed, utcDay, useArcadeProfile } from "./progress";
import {canvasPoint, canvasResolution, DIRECT_GESTURE_GAMES, heldControl, MOBILE_HINTS} from "./mobileInput";
import {
  enableMastery,
  drawMastery,
  masteryStatus,
  MASTER_RULES,
} from "./mastery";
import {
  SnakeEngine,
  NeonEngine,
  TowerEngine,
  OrbitEngine,
  MovieEngine,
  MeteorEngine,
  BridgeEngine,
  GravityEngine,
} from "./arcadeEngines";
import { BubbleEngine, FruitEngine } from "./physicsEngines";
import PixelStudio from './PixelStudio';
import {enhanceSnakePresentation} from './snakePresentation';
import {enhanceNeonPresentation} from './neonPresentation';
import {enhanceTowerPresentation,towerSnapshot} from './towerPresentation';
import './neon-tour.css';
import './tower-tour.css';
import {enhancePixelEngine,PixelCollectionEngine,pixelStudioSnapshot} from './pixelStudioEngine';
import {
  FarmEngine,
  SortEngine,
  PixelEngine,
  BlockEngine,
} from "./puzzleEngines";
import {
  ColorRushEngine,
  MemoryEngine,
  NumberEngine,
  LaserEngine,
  CineGuessEngine,
} from "./challengeEngines";

export const ENGINES = {
  "farm-build": FarmEngine,
  "bubble-shooter": BubbleEngine,
  "fruit-merge": FruitEngine,
  "color-sort": SortEngine,
  "pixel-art": PixelEngine,
  "block-key": BlockEngine,
  snake: SnakeEngine,
  "neon-lane": NeonEngine,
  "tower-drop": TowerEngine,
  "orbit-escape": OrbitEngine,
  "movie-rush": MovieEngine,
  "meteor-defender": MeteorEngine,
  "bridge-runner": BridgeEngine,
  "gravity-flip": GravityEngine,
  "color-rush": ColorRushEngine,
  "memory-blitz": MemoryEngine,
  "number-merge-rush": NumberEngine,
  "laser-maze": LaserEngine,
  "cine-guess": CineGuessEngine,
};
const GAME_KEYS = new Set([
  "ArrowLeft",
  "ArrowRight",
  "ArrowUp",
  "ArrowDown",
  "a",
  "s",
  "d",
  "w",
  "e",
  " ",
  "Enter",
  "1",
  "2",
  "3",
  "4",
  "5",
  "6",
  "7",
  "8",
  "9",
]);

export function createGameEngine(key, variant = "classic", day = utcDay()) {
  const EngineType =
    (variant !== "classic" && FEATURED_ENGINES[key]) || ENGINES[key];
  const m = new EngineType(
    variant === "daily" ? seeded(dailySeed(key, day)) : undefined,
  );
  m.edition = variant;
  m.runSeconds = 0;
  m.dailyDay = day;
  if (variant === "daily") m.dailySeed = dailySeed(key, day);
  if (variant !== "classic" && !m.featured) {
    enableRemix(m, key);
    enableMastery(m, key);
  }
  return key === 'pixel-art' ? enhancePixelEngine(m) : key === 'snake' ? enhanceSnakePresentation(m) : key==='neon-lane'?enhanceNeonPresentation(m):key==='tower-drop'?enhanceTowerPresentation(m):m;
}
const runStats = (m) => ({
  medals: remixProgress(m)?.medals || 0,
  seconds: m.runSeconds || 0,
});

const NeonTour=lazy(()=>import('./NeonTour'));
const TowerTour=lazy(()=>import('./TowerTour'));
export default function ArcadeGame({gameKey}){
 const [tour,setTour]=useState(null);
 return gameKey==='tower-drop'&&tour==='tower-drop'?<Suspense fallback={<p>Loading blueprints…</p>}><TowerTour onClassic={()=>setTour(null)}/></Suspense>:gameKey==='neon-lane'&&tour==='neon-lane'?<Suspense fallback={<p>Loading circuits…</p>}><NeonTour onClassic={()=>setTour(null)}/></Suspense>:<ArcadeGameCore gameKey={gameKey} onNeonTour={()=>setTour('neon-lane')} onTowerTour={()=>setTour('tower-drop')}/>;
}
function ArcadeGameCore({ gameKey,onNeonTour,onTowerTour }) {
  const game = GAME_BY_KEY[gameKey],
    run = useGameRun(gameKey),
    canvas = useRef(null),
    focusFrame = useRef(null),
    pixelResultHost = useRef(null),
    engine = useRef(null),
    activePointer = useRef(null),
    heldButtons = useRef(new Map()),
    [mode, setMode] = useState("READY"),
    modeRef = useRef("READY"),
    [variant, setVariant] = useState("classic"),
    [focusView, setFocusView] = useState(false),
    [panArtwork, setPanArtwork] = useState(false),
    sound = useRef(null),
    [soundOn, setSoundOn] = useState(false),
    lastScore = useRef(0),
    feedback = useRef({ medals: 0, over: false, complete: false }),
    [snapshot, setSnapshot] = useState({ hud: "", controls: [], zoom: false });
  const { profile } = useArcadeProfile();
  const runRef = useRef(run);
  runRef.current = run;
  const draw = useCallback(() => {
    const c = canvas.current?.getContext("2d");
    if (!c || !engine.current) return;
    const reduced = window.matchMedia?.(
      "(prefers-reduced-motion: reduce)",
    ).matches;
    c.save();
    c.setTransform(
      canvas.current.width / 480,
      0,
      0,
      canvas.current.height / 600,
      0,
      0,
    );
    engine.current.reducedMotion = reduced;
    c.gameTheme = gameKey;
    c.sceneTime = reduced ? 0 : engine.current.time;
    engine.current.draw(c);
    if(gameKey==='snake'){
      const m=engine.current;canvas.current.dataset.snakeBody=m.body.join(',');canvas.current.dataset.snakeFood=String(m.food);canvas.current.dataset.snakeDir=m.dir;canvas.current.dataset.snakeQueue=m.queue.join(',');canvas.current.dataset.snakeScore=String(m.score);
    }
    if(gameKey==='tower-drop')canvas.current.dataset.towerState=JSON.stringify(towerSnapshot(engine.current));
    drawMastery(c, engine.current, gameKey);
    paintRemix(c, engine.current);
    engine.current.effects(c, reduced);
    c.restore();
  }, [gameKey]);
  useEffect(() => {if (!snapshot.zoom) setPanArtwork(false);}, [snapshot.zoom]);
  const sync = useCallback(() => {
    const m = engine.current;
    if (!m) return;
    runRef.current.setScore(Math.floor(m.score));
    setSnapshot({
      hud: m.hud(),
      controls: m.controls(),
      zoom: !!m.zoom,
      description: m.describe?.() || "",
      remix: remixProgress(m),
      mastery: masteryStatus(m, gameKey),
      seconds: m.runSeconds || 0,
      feature: m.feature?.() || null,
      pixel: gameKey === 'pixel-art' ? pixelStudioSnapshot(m) : null,
      snake: gameKey === 'snake' ? {length:m.body.length,won:!!m.boardWon} : null,
      neon:gameKey==='neon-lane'?{distance:Math.floor(m.neonDistance||0),lane:m.lane,visual:m.visual,time:m.time,score:m.score,items:m.items.map(o=>({lane:o.lane,z:o.z,gem:o.gem,checked:!!o.checked}))}:null,
      tower:gameKey==='tower-drop'?towerSnapshot(m):null,
    });
    const medals = remixProgress(m)?.medals || 0,
      old = feedback.current;
    const cue =
      m.over && !old.over
        ? "over"
        : m.complete && !old.complete
          ? "complete"
          : medals > old.medals
            ? "medal"
            : m.score > lastScore.current
              ? "score"
              : null;
    if (cue) playCue(sound.current, cue);
    feedback.current = { medals, over: m.over, complete: m.complete };
    lastScore.current = m.score;
    draw();
  }, [draw]);
  const changeMode = useCallback((next) => {
    activePointer.current = null;
    heldButtons.current.clear();
    modeRef.current = next;
    setMode(next);
    if (engine.current) {
      engine.current.held.clear();
      engine.current.firing = false;
      engine.current.holding = false;
      engine.current.drag = false;
    }
  }, []);
  useEffect(() => {
    const initial = FEATURED_ENGINES[gameKey] ? "remix" : "classic";
    engine.current = createGameEngine(gameKey, initial);
    setVariant(initial);
    changeMode("READY");
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.current.width = 480 * dpr;
    canvas.current.height = 600 * dpr;
    sync();
    return () => {
      cancelAnimationFrame(focusFrame.current);
      engine.current = null;
    };
  }, [gameKey, sync, changeMode]);
  useEffect(() => {
    const element = canvas.current;
    const resize = () => {
      const width = element.getBoundingClientRect().width;
      if (!width) return;
      const resolution = canvasResolution(width, window.devicePixelRatio || 1);
      if (element.width !== resolution.width || element.height !== resolution.height) {
        if (activePointer.current) engine.current?.pointer("cancel", activePointer.current.point.x, activePointer.current.point.y);
        activePointer.current = null;
        heldButtons.current.clear();
        engine.current?.held.clear();
        if (engine.current) {engine.current.holding=false;engine.current.firing=false;engine.current.drag=false;}
        element.width = resolution.width;
        element.height = resolution.height;
        draw();
      }
    };
    resize();
    const observer = typeof ResizeObserver === "undefined" ? null : new ResizeObserver(resize);
    observer?.observe(element);
    window.addEventListener("resize", resize);
    return () => {observer?.disconnect(); window.removeEventListener("resize", resize);};
  }, [draw, snapshot.zoom]);
  useEffect(
    () => () => {
      sound.current?.close().catch(() => {});
      sound.current = null;
    },
    [],
  );
  const pause = useCallback(() => {
    if (modeRef.current === "PLAYING") changeMode("PAUSED");
  }, [changeMode]);
  useEffect(() => {
    const hidden = () => {
      if (document.hidden) pause();
    };
    document.addEventListener("visibilitychange", hidden);
    window.addEventListener("blur", pause);
    return () => {
      document.removeEventListener("visibilitychange", hidden);
      window.removeEventListener("blur", pause);
    };
  }, [pause]);
  useEffect(() => {
    if (mode !== "PLAYING") return;
    let raf,
      previous = 0,
      accumulator = 0,
      lastUI = 0;
    const frame = (now) => {
      if (modeRef.current !== "PLAYING" || !engine.current) return;
      const m = engine.current;
      const dt = previous ? Math.min(0.08, (now - previous) / 1000) : 0;
      previous = now;
      accumulator += dt;
      while (accumulator >= 1 / 60 && !m.over && !m.complete) {
        m.update(1 / 60);
        m.runSeconds += 1 / 60;
        accumulator -= 1 / 60;
      }
      // Puzzle actions can complete between frames; enforce their cap too.
      if (m.score >= SCORE_LIMITS[gameKey]) {
        m.score = SCORE_LIMITS[gameKey];
        m.over = true;
        m.complete = false;
      }
      draw();
      if (now - lastUI > 100) {
        sync();
        lastUI = now;
      }
      if (m.over) {
        sync();
        changeMode("GAME OVER");
        runRef.current.finish(m.score, runStats(m));
        return;
      }
      if (m.complete) {
        sync();
        changeMode("LEVEL COMPLETE");
        return;
      }
      raf = requestAnimationFrame(frame);
    };
    raf = requestAnimationFrame(frame);
    return () => cancelAnimationFrame(raf);
  }, [mode, gameKey, draw, sync, changeMode]);
  useEffect(()=>{
    if(gameKey!=='tower-drop'||mode!=='GAME OVER'||!engine.current?.over)return;
    const m=engine.current;let raf=null,last=null,remaining=.75;
    const tick=now=>{const dt=last===null?0:Math.min(.08,(now-last)/1000);last=now;remaining-=dt;m.animateFinish(dt);draw();if(remaining>0&&!m.reducedMotion)raf=requestAnimationFrame(tick);};
    raf=requestAnimationFrame(tick);return()=>cancelAnimationFrame(raf);
  },[gameKey,mode,draw]);
  const focus = () => {
    cancelAnimationFrame(focusFrame.current);
    focusFrame.current = requestAnimationFrame(() =>
      canvas.current?.focus({ preventScroll: true }),
    );
  };
  const start = () => {
    const previous=engine.current;
    engine.current = previous?.practice ? new PixelCollectionEngine(previous.collectionId||previous.pattern) : createGameEngine(gameKey, variant);
    lastScore.current = 0;
    feedback.current = { medals: 0, over: false, complete: false };
    run.begin({
      localOnly: variant !== "classic" || !!engine.current.practice,
      variant,
      day: engine.current.dailyDay,
    });
    sync();
    changeMode("PLAYING");
    focus();
  };
  const resume = () => {
    changeMode("PLAYING");
    focus();
  };
  const next = () => {
    if (engine.current.featured && !engine.current.selectedUpgrade) return;
    engine.current.nextLevel();
    sync();
    resume();
  };
  const finish = () => {
    changeMode("GAME OVER");
    if(engine.current.practice)return; // Collection is not an arcade score/profile run.
    run.finish(
      Math.min(engine.current.score, SCORE_LIMITS[gameKey]),
      runStats(engine.current),
    );
  };
  const action = (id) => {
    if (modeRef.current !== "PLAYING") return;
    engine.current.action(id);
    sync();
    focus();
  };
  const chooseUpgrade = (id) => {
    if (modeRef.current !== "LEVEL COMPLETE") return;
    engine.current.chooseUpgrade?.(id);
    sync();
  };
  const chooseVariant = (value) => {
    setVariant(value);
    engine.current = createGameEngine(gameKey, value);
    sync();
    changeMode("READY");
  };
  const playCollection = (id) => {
    if(gameKey!=='pixel-art')return;
    engine.current=new PixelCollectionEngine(id);
    setVariant('classic');
    feedback.current={medals:0,over:false,complete:false};lastScore.current=0;
    run.begin({localOnly:true,variant:'classic'}); // Clear pending ranked session, never create/submit one.
    setPanArtwork(false);sync();changeMode('PLAYING');focus();
  };
  const replayArtwork = () => {
    if(gameKey==='pixel-art'&&modeRef.current==='LEVEL COMPLETE')playCollection(engine.current.collectionId||engine.current.pattern);
  };
  const ability = () => {
    if (modeRef.current !== "PLAYING") return;
    if (useAbility(engine.current)) playCue(sound.current, "ability");
    else
      engine.current.say("Ability not ready · finish the current move first");
    sync();
    focus();
  };
  const toggleSound = async () => {
    if (sound.current?.state === "running") {
      await sound.current.suspend();
      setSoundOn(false);
      return;
    }
    const Audio = window.AudioContext || window.webkitAudioContext;
    if (!Audio) return;
    try {
      sound.current ||= new Audio();
      await sound.current.resume();
      setSoundOn(true);
    } catch {
      setSoundOn(false);
    }
  };
  const pointer = (e) => {
    if (modeRef.current !== "PLAYING" || (gameKey === "pixel-art" && snapshot.zoom && panArtwork)) return;
    const point = canvasPoint(e.currentTarget.getBoundingClientRect(), e.clientX, e.clientY);
    if (!point) return;
    const {x,y} = point;
    const type = {
      pointerdown: "down",
      pointermove: "move",
      pointerup: "up",
      pointercancel: "cancel",
    }[e.type];
    if (type === "down") {
      if(gameKey==='tower-drop'&&e.button!==0)return;
      if (activePointer.current !== null) return;
      activePointer.current = {id:e.pointerId, x:e.clientX, y:e.clientY, point:{x,y}, deferred:e.pointerType === "touch" && !DIRECT_GESTURE_GAMES.has(gameKey)};
      if(gameKey==='snake')engine.current.swipeThreshold=18*480/e.currentTarget.getBoundingClientRect().width;
      e.currentTarget.setPointerCapture?.(e.pointerId);
      e.currentTarget.focus({ preventScroll: true });
    }
    const active = activePointer.current;
    if (active && active.id !== e.pointerId) return;
    if (!active && e.pointerType === "touch") return;
    if (active) active.point = {x,y};
    if (active?.deferred) {
      if(gameKey==='neon-lane'&&type==='up'&&Math.abs(e.clientX-active.x)>=18&&Math.abs(e.clientX-active.x)>Math.abs(e.clientY-active.y)*1.2)engine.current.action(e.clientX<active.x?'left':'right');
      else if (type === "up" && Math.hypot(e.clientX-active.x,e.clientY-active.y) < 12) engine.current.pointer("down", x, y);
    } else engine.current.pointer(type, x, y);
    if (type === "up" || type === "cancel") activePointer.current = null;
    sync();
  };
  const releasePointer = () => {
    if (!activePointer.current) return;
    engine.current?.pointer("cancel", activePointer.current.point.x, activePointer.current.point.y);
    activePointer.current = null;
    sync();
  };
  const holdControl = (e, key, down) => {
    if (down) {
      if (modeRef.current !== "PLAYING") return;
      e.currentTarget.setPointerCapture?.(e.pointerId);
      heldButtons.current.set(e.pointerId, key);
    } else {
      if (!heldButtons.current.has(e.pointerId)) return;
      heldButtons.current.delete(e.pointerId);
      if ([...heldButtons.current.values()].includes(key)) return;
    }
    engine.current?.key(key, down);
    sync();
  };
  const keyboard = (e, down) => {
    const key = e.key.length === 1 ? e.key.toLowerCase() : e.key;
    if(gameKey==='snake'||gameKey==='neon-lane'||gameKey==='tower-drop'){
      if(e.ctrlKey||e.metaKey||e.altKey||(gameKey==='neon-lane'&&e.shiftKey))return;
      if(down&&!e.repeat){
        if(key==='p'||key==='Escape'){e.preventDefault();if(modeRef.current==='PAUSED')resume();else pause();return;}
        if(key==='r'||((key==='Enter'||key===' ')&&modeRef.current==='GAME OVER')){e.preventDefault();start();return;}
      }
      if(e.repeat&&(key==='p'||key==='Escape'||key==='r'))return;
    }
    if (e.key === "Escape" && down) {
      pause();
      return;
    }
    if (modeRef.current !== "PLAYING" || !GAME_KEYS.has(key)) return;
    e.preventDefault();
    if (down && e.repeat) return;
    if (key === "e") {
      if (down && engine.current.remix) ability();
      return;
    }
    if(gameKey==='tower-drop'&&key==='Enter'){if(down)engine.current.action('drop');sync();return;}
    engine.current.key(key, down);
    sync();
  };
  const snakeKeyboard=useRef(null);
  snakeKeyboard.current=keyboard;
  useEffect(()=>{
    if(gameKey!=='snake'&&gameKey!=='neon-lane'&&gameKey!=='tower-drop')return;
    const forward=(e,down)=>{
      const key=e.key.length===1?e.key.toLowerCase():e.key;
      if(e.ctrlKey||e.metaKey||e.altKey||e.target===canvas.current||!canvas.current?.closest('.game-page')?.contains(e.target)||e.target.closest?.('input,textarea,select,[contenteditable="true"]'))return;
      if(!['p','r','Escape','ArrowUp','ArrowDown','ArrowLeft','ArrowRight','w','a','s','d'].includes(key))return;
      snakeKeyboard.current?.(e,down);
    };
    const down=e=>forward(e,true),up=e=>forward(e,false);
    window.addEventListener('keydown',down);window.addEventListener('keyup',up);
    return()=>{window.removeEventListener('keydown',down);window.removeEventListener('keyup',up);};
  },[gameKey]);
  const bridgeHold = (e, down) => {
    if (modeRef.current !== "PLAYING") return;
    if (e.pointerId !== undefined) {
      if (down) {
        if ([...heldButtons.current.values()].includes("bridge")) return;
        heldButtons.current.set(e.pointerId, "bridge");
      } else {
        if (!heldButtons.current.has(e.pointerId)) return;
        heldButtons.current.delete(e.pointerId);
      }
    }
    if (down && e.pointerId !== undefined)
      e.currentTarget.setPointerCapture(e.pointerId);
    engine.current.pointer(down ? "down" : e.type === "pointercancel" || e.type === "lostpointercapture" ? "cancel" : "up");
    sync();
  };
  return (
    <GameLayout
      game={
        snapshot.feature
          ? { ...game, instructions: snapshot.feature.brief }
          : game
      }
      run={run}
      focusView={focusView}
    >
      {gameKey==='neon-lane'&&<button onClick={onNeonTour}>Tour & Challenges · unranked</button>}
      {gameKey==='tower-drop'&&<button onClick={onTowerTour}>Tower Tour & Challenges · unranked</button>}
      <div className="game-editions" role="group" aria-label="Game edition">
        <button
          aria-pressed={variant === "classic" && !snapshot.pixel?.practice}
          disabled={["PLAYING", "PAUSED", "LEVEL COMPLETE"].includes(mode)}
          onClick={() => chooseVariant("classic")}
        >
          <strong>Classic</strong>
          <span>Original rules · ranked</span>
        </button>
        <button
          aria-pressed={variant === "remix"}
          disabled={["PLAYING", "PAUSED", "LEVEL COMPLETE"].includes(mode)}
          onClick={() => chooseVariant("remix")}
        >
          <strong>Remix</strong>
          <span>{REMIX[gameKey].title} · local</span>
        </button>
        <button
          aria-pressed={variant === "daily"}
          disabled={["PLAYING", "PAUSED", "LEVEL COMPLETE"].includes(mode)}
          onClick={() => chooseVariant("daily")}
        >
          <strong>Daily</strong>
          <span>Seeded challenge · local</span>
        </button>
      </div>
      <div className="game-toolbar">
        <span className="game-mode" role="status" data-state={mode}>
          {mode}
        </span>
        <div>
          <button
            onClick={() => setFocusView((v) => !v)}
            aria-pressed={focusView}
          >
            Focus view
          </button>
          <button
            onClick={toggleSound}
            aria-pressed={soundOn}
            aria-label="Sound effects"
          >
            Sound {soundOn ? "on" : "off"}
          </button>
          <button
            onClick={mode === "PAUSED" ? resume : pause}
            disabled={!["PLAYING", "PAUSED"].includes(mode)}
          >
            {mode === "PAUSED" ? "Resume" : "Pause"}
          </button>
          <button onClick={start}>{snapshot.pixel?.practice?'Restart artwork':'Restart'}</button>
        </div>
      </div>
      <p className="game-hud">{snapshot.hud}</p>
      {snapshot.feature && (
        <section
          className={"game-feature-strip feature-" + gameKey}
          aria-label="Campaign progress"
        >
          <div>
            <span>{snapshot.feature.eyebrow}</span>
            <strong>{snapshot.feature.title}</strong>
          </div>
          <progress
            max="1"
            value={Math.min(1, snapshot.feature.progress)}
            aria-label={snapshot.feature.progressLabel}
          />
          <p>{snapshot.feature.stats.join(" · ")}</p>
        </section>
      )}
      {snapshot.mastery && !snapshot.feature && (
        <p className="game-mastery-status">{snapshot.mastery}</p>
      )}
      {gameKey==='pixel-art'&&<PixelStudio resultHost={pixelResultHost} snapshot={snapshot.pixel} mode={mode} onPlay={playCollection} onReplay={replayArtwork} onNext={next} onFinish={finish}/>}
      <div
        className={
          "game-viewport" +
          (gameKey==='tower-drop'?' tower-ranked-viewport':'') +
          (gameKey==='snake'&&mode==='GAME OVER'&&!snapshot.snake?.won?' snake-classic-death':'') +
          (gameKey==='neon-lane'&&mode==='GAME OVER'?' neon-classic-crash':'') +
          (gameKey==='tower-drop'&&mode==='GAME OVER'?' tower-classic-result':'') +
          (snapshot.zoom ? " game-zoom" : "") +
          (gameKey==='pixel-art' && mode==='LEVEL COMPLETE' ? ' pixel-complete' : '') +
          (mode === "LEVEL COMPLETE" && snapshot.feature
            ? " game-intermission"
            : "")
        }
      >
        <canvas
          ref={canvas}
          className="arcade-canvas"
          data-neon-state={snapshot.neon?JSON.stringify(snapshot.neon):undefined}
          data-tower-state={snapshot.tower?JSON.stringify(snapshot.tower):undefined}
          width="480"
          height="600"
          style={{touchAction: gameKey === "pixel-art" && snapshot.zoom && panArtwork ? "pan-x pan-y pinch-zoom" : mode === "PLAYING" && (DIRECT_GESTURE_GAMES.has(gameKey)||gameKey==='neon-lane'||gameKey==='tower-drop') ? "none" : "pan-y pinch-zoom"}}
          tabIndex={mode === "PLAYING" ? 0 : -1}
          aria-label={
            game.title +
            " playfield. " +
            (snapshot.feature?.brief || game.instructions) +
            " " +
            (snapshot.description || "")
          }
          onKeyDown={(e) => keyboard(e, true)}
          onKeyUp={(e) => keyboard(e, false)}
          onPointerDown={pointer}
          onPointerMove={pointer}
          onPointerUp={pointer}
          onPointerCancel={pointer}
          onLostPointerCapture={releasePointer}
        />
        {mode !== "PLAYING" && (
          <div
            className={
              "game-overlay" + (snapshot.feature ? " game-feature-overlay" : "")
            }
          >
            <p className="game-kicker">
              {game.category} / {game.title}
            </p>
            <h2>
              {mode === "READY"
                ? "Ready when you are."
                : mode === "PAUSED"
                  ? "Take a breather."
                  : mode === "LEVEL COMPLETE"
                    ? "Beautifully done."
                    : snapshot.feature?.won
                      ? "Mission accomplished."
                      : gameKey==='snake' ? snapshot.snake?.won?'BOARD COMPLETE':'GAME OVER' : "One more round?"}
            </h2>
            <p>
              {mode === "READY"
                ? snapshot.feature
                  ? snapshot.feature.brief
                  : variant !== "classic"
                    ? REMIX[gameKey].detail + " " + MASTER_RULES[gameKey]
                    : game.instructions
                : mode === "PAUSED"
                  ? "Your game is paused. Nothing moves until you resume."
                  : `Your score: ${run.score.toLocaleString()}`}
            </p>
            {mode === "READY" ? (
              <button className="game-primary" onClick={start}>
                Play {game.title}
              </button>
            ) : mode === "PAUSED" ? (
              <>
                <button className="game-primary" onClick={resume}>
                  Tap to Resume
                </button>
                <button onClick={finish}>
                  {snapshot.pixel?.practice?'End practice':variant !== "classic" ? "End challenge" : "End run & save"}
                </button>
              </>
            ) : mode === "LEVEL COMPLETE" ? (
              <>
                {snapshot.feature && (
                  <div
                    className="game-upgrade-choices"
                    role="group"
                    aria-label="Choose your upgrade"
                  >
                    <p>Choose one upgrade. It lasts for this run.</p>
                    {snapshot.feature.upgrades.map((u) => (
                      <button
                        key={u.id}
                        aria-pressed={snapshot.feature.selected === u.id}
                        onClick={() => chooseUpgrade(u.id)}
                      >
                        <strong>{u.name}</strong>
                        <span>{u.detail}</span>
                      </button>
                    ))}
                  </div>
                )}
                <button
                  className="game-primary"
                  onClick={next}
                  disabled={!!snapshot.feature && !snapshot.feature.selected}
                >
                  {snapshot.feature ? "Continue campaign" : "Next level"}
                </button>
                <button onClick={finish}>
                  {variant !== "classic"
                    ? "Finish challenge"
                    : "Finish & save score"}
                </button>
              </>
            ) : (
              <>
                <Result result={run.result} />
                {snapshot.snake&&<p>Score {run.score.toLocaleString()} · Best {Math.max(run.best,run.score).toLocaleString()} · Length {snapshot.snake.length}. Enter / Space to retry.</p>}
                {snapshot.neon&&<p>Score {run.score.toLocaleString()} · Best {Math.max(run.best,run.score).toLocaleString()} · Distance {snapshot.neon.distance}m. Enter / Space to retry.</p>}
                {snapshot.tower&&<p>Score {run.score.toLocaleString()} · Best {Math.max(run.best,run.score).toLocaleString()} · Height {snapshot.tower.height}m · Blocks placed {snapshot.tower.floors} · Perfect drops {snapshot.tower.perfect}. Enter / Space to retry.</p>}
                <div className="game-run-recap">
                  <span>
                    {Math.floor(snapshot.seconds / 60)}:
                    {String(Math.floor(snapshot.seconds % 60)).padStart(2, "0")}{" "}
                    played
                  </span>
                  <span>
                    {snapshot.remix
                      ? `${snapshot.remix.medals} / 3 medals`
                      : snapshot.pixel?.practice ? 'Collection practice · unranked' : "Classic rules"}
                  </span>
                  <span>
                    {snapshot.feature?.recap ||
                      snapshot.mastery ||
                      "Every run builds experience."}
                  </span>
                </div>
                <button className="game-primary" onClick={start}>
                  Play again
                </button>
              </>
            )}
          </div>
        )}
      </div>
      {gameKey==='pixel-art'&&<div ref={pixelResultHost}/>}
      {(variant !== "classic" || snapshot.pixel?.practice) && (
        <div className="game-power-bar">
          <button
            className="game-primary"
            aria-keyshortcuts="E"
            onClick={ability}
            disabled={
              mode !== "PLAYING" ||
              !snapshot.remix?.uses ||
              snapshot.remix?.active > 0 ||
              snapshot.remix?.held
            }
          >
            {REMIX[gameKey].power}{" "}
            <span>
              {Number.isFinite(snapshot.remix?.uses)
                ? `${snapshot.remix?.uses ?? REMIX[gameKey].uses} left`
                : snapshot.remix?.held
                  ? "Stored"
                  : "Ready"}
            </span>
          </button>
          <span>
            {snapshot.remix?.active > 0
              ? "Ability active"
              : snapshot.remix?.reserve !== null &&
                  snapshot.remix?.reserve !== undefined
                ? `Reserved: ${gameKey === "fruit-merge" ? ["Blueberry", "Cherry", "Strawberry"][snapshot.remix.reserve] : snapshot.remix.reserve}`
                : "Press E or tap to use your ability."}
          </span>
        </div>
      )}
      <div className={'game-controls'+(gameKey==='pixel-art'?' pixel-controls':'')} aria-label="Game controls">
        {gameKey === "pixel-art" && snapshot.zoom && <button aria-label="Pan zoomed artwork" disabled={mode !== "PLAYING"} aria-pressed={panArtwork} onClick={()=>{releasePointer();setPanArtwork(value=>!value);}}>Pan zoomed artwork</button>}
        {gameKey === "bridge-runner" ? (
          <button
            className="game-primary game-hold"
            disabled={mode !== "PLAYING"}
            onPointerDown={(e) => bridgeHold(e, true)}
            onPointerUp={(e) => bridgeHold(e, false)}
            onPointerCancel={(e) => bridgeHold(e, false)}
            onLostPointerCapture={(e) => bridgeHold(e, false)}
            onKeyDown={(e) => {
              if (e.key === "Enter") {
                e.preventDefault();
                if (!e.repeat) {
                  engine.current.key("Enter", true);
                  sync();
                }
              } else if (e.key === " ") {
                e.preventDefault();
                if (!e.repeat) bridgeHold(e, true);
              }
            }}
            onKeyUp={(e) => {
              if (e.key === " ") {
                e.preventDefault();
                bridgeHold(e, false);
              }
            }}
          >
            Hold to grow · release to cross
          </button>
        ) : (
          snapshot.controls.map((control) => (
            <button
              key={control.id}
              aria-label={gameKey==='pixel-art'?control.label:undefined}
              disabled={mode !== "PLAYING" || control.disabled}
              aria-pressed={
                control.active === undefined ? undefined : control.active
              }
              style={
                gameKey==='pixel-art'&&control.id.startsWith('paint:') ? {'--control-color':snapshot.pixel?.palette[+control.id.split(':')[1]]} : control.color ? { "--control-color": control.color } : undefined
              }
              className={heldControl(gameKey, control.id) ? "game-hold" : undefined}
              onPointerDown={heldControl(gameKey, control.id) ? e => holdControl(e, heldControl(gameKey, control.id), true) : undefined}
              onPointerUp={heldControl(gameKey, control.id) ? e => holdControl(e, heldControl(gameKey, control.id), false) : undefined}
              onPointerCancel={heldControl(gameKey, control.id) ? e => holdControl(e, heldControl(gameKey, control.id), false) : undefined}
              onLostPointerCapture={heldControl(gameKey, control.id) ? e => holdControl(e, heldControl(gameKey, control.id), false) : undefined}
              onClick={(e) => {if (!heldControl(gameKey, control.id) || e.detail === 0) action(control.id);}}
            >
              {control.label}
            </button>
          ))
        )}
      </div>
      {variant !== "classic" && !snapshot.pixel?.practice && (
        <section className="game-mission" aria-label="Remix mission">
          <div>
            <span className="game-kicker">
              {variant === "daily"
                ? `DAILY / ${engine.current?.dailyDay || utcDay()} UTC`
                : REMIX[gameKey].title + " / LOCAL CHALLENGE"}
            </span>
            <strong>{REMIX[gameKey].goal}</strong>
          </div>
          <span
            className="game-medals"
            aria-label={`${snapshot.remix?.medals || 0} of 3 medals`}
          >
            {[0, 1, 2].map((i) => (
              <svg
                key={i}
                viewBox="0 0 24 24"
                aria-hidden="true"
                className={(snapshot.remix?.medals || 0) > i ? "earned" : ""}
              >
                <path d="m12 2 3 6 7 1-5 5 1 7-6-3-6 3 1-7-5-5 7-1Z" />
              </svg>
            ))}
          </span>
          <progress
            max="1"
            value={snapshot.remix?.progress || 0}
            aria-label={REMIX[gameKey].goal}
          />
          <small>
            {Math.floor(snapshot.remix?.value || 0)} /{" "}
            {snapshot.remix?.target || REMIX[gameKey].targets[0]} · Bronze /
            Silver / Gold
          </small>
          <details className="game-rule-details">
            <summary>Rules & mastery mechanics</summary>
            <p>{REMIX[gameKey].detail}</p>
            <p>{MASTER_RULES[gameKey]}</p>
            <p>
              Local challenge. Online rankings are unchanged. Daily uses a fixed
              UTC-day seed; replays are allowed.
            </p>
          </details>
          <small>
            Saved record: {profile.games[gameKey]?.medals || 0} / 3 medals
            {variant === "daily"
              ? ` · Today's best: ${profile.games[gameKey]?.daily?.[engine.current?.dailyDay || utcDay()] || 0}`
              : ""}
          </small>
        </section>
      )}
      <p className="game-input-note">
        {gameKey === "pixel-art" && snapshot.zoom && panArtwork && "Pan mode: drag to move the zoomed artwork. Turn Pan off to paint. "}
        {MOBILE_HINTS[gameKey] || "Tap the playfield or the on-screen controls. Scroll normally outside active gestures."}{" "}
        Keyboard controls work when the playfield is focused. Escape pauses.
        Sound effects are optional and off by default. Finish a run to switch
        editions.
      </p>
    </GameLayout>
  );
}
