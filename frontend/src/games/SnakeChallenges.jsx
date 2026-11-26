import React,{useEffect,useRef,useState} from 'react';
import {Link} from 'react-router-dom';
import {GameLayout,useGameRun} from './GameLayout';
import {GAME_BY_KEY} from './catalogue';
import {canvasPoint,canvasResolution} from './mobileInput';
import {SnakeChallengeEngine} from './snakeChallengeEngine';
import {SNAKE_ARENAS,SNAKE_CHALLENGES,readSnakeProgress,saveSnakeProgress,recordSnakeCompletion,snakeUnlocked} from './snakeChallengeData';
import './snake-challenges.css';

function useTouchButtons(){const press=useRef(null),last=useRef(-Infinity);return {
 onPointerDownCapture:e=>{if(e.pointerType!=='touch')return;const b=e.target.closest?.('button');press.current=b&&!b.disabled?{b,id:e.pointerId,x:e.clientX,y:e.clientY}:null;},
 onPointerCancelCapture:()=>{press.current=null;},
 onPointerUpCapture:e=>{const p=press.current;press.current=null;if(!p||p.id!==e.pointerId||p.b!==e.target.closest?.('button')||p.b.disabled||Math.hypot(p.x-e.clientX,p.y-e.clientY)>12)return;last.current=performance.now();p.b.click();},
 onClickCapture:e=>{if(e.nativeEvent.isTrusted&&e.detail>0&&performance.now()-last.current<600){e.preventDefault();e.stopPropagation();}},
};}
function ArenaPreview({arena}){return <svg viewBox="0 0 160 110" aria-hidden="true"><rect width="160" height="110" rx="12" fill={arena.floor}/>{Array.from({length:16},(_,x)=><path key={x} d={`M${x*10} 0V110`} stroke={arena.accent} opacity=".13"/>)}{arena.walls.map(n=><rect key={n} x={n%16*10} y={Math.floor(n/16)*6} width="9" height="5" rx={arena.motif==='hedge'?3:1} fill={arena.accent}/>)}<path d="M35 84H20V18H130V84H85" fill="none" stroke={arena.accent} strokeWidth="7" strokeLinejoin="round"/>{arena.portals?.map(n=><g key={n}><circle cx={n%16*10+5} cy={Math.floor(n/16)*6+3} r="8" fill="#19132f" stroke={arena.accent}/><text x={n%16*10+5} y={Math.floor(n/16)*6+6} textAnchor="middle" fontSize="8" fill="white">A</text></g>)}{arena.patrol&&<path d="M63 31L75 43M75 31L63 43" stroke="#ffb982" strokeWidth="4"/>}<circle cx="130" cy="84" r="6" fill="#f3f5db"/><circle cx="132" cy="85" r="2" fill="#182521"/></svg>;}
const snapshot=m=>({score:m.score,length:m.body.length,time:m.time,foods:m.foods,gold:m.gold,combo:m.combo,maxCombo:m.maxCombo,shield:m.shield,slow:m.slow,portals:m.portalUses,moves:m.moves,head:m.body[0],dir:m.dir,queue:m.queue.join(','),food:m.food,paused:m.paused,over:m.over,complete:m.complete,reason:m.reason,boardWon:m.boardWon,foodType:m.foodType,foodRemaining:m.foodUntil-m.time});
export default function SnakeChallenges({onClassic}){
 const run=useGameRun('snake'),model=useRef(null),canvas=useRef(null),active=useRef(null),results=useRef(null),recorded=useRef(false),touchButtons=useTouchButtons();
 const [progress,setProgress]=useState(readSnakeProgress),[saved,setSaved]=useState(true),[arena,setArena]=useState('classic'),[session,setSession]=useState(0),[view,setView]=useState(null);
 const challenge=model.current?.challenge;
 const sync=()=>{if(model.current)setView(snapshot(model.current));};
 const begin=c=>{model.current=new SnakeChallengeEngine(c);recorded.current=false;active.current=null;setArena(c.arena);setSession(s=>s+1);setView(snapshot(model.current));};
 const select=()=>{model.current=null;active.current=null;setView(null);setSession(s=>s+1);};
 const pause=()=>{const m=model.current;if(!m||m.over)return;m.paused=!m.paused;m.swipe=null;active.current=null;sync();};
 const action=d=>{const m=model.current;if(!m||m.paused||m.over)return;m.action(d);sync();canvas.current?.focus({preventScroll:true});};
 useEffect(()=>{
  const m=model.current,element=canvas.current;if(!m||!element)return;
  const c=element.getContext('2d');let raf,previous=null,accumulator=0,ui=0,disposed=false;
  const reduced=window.matchMedia?.('(prefers-reduced-motion: reduce)');
  const draw=()=>{m.reducedMotion=!!reduced?.matches;c.save();c.setTransform(element.width/480,0,0,element.height/600,0,0);c.gameTheme='snake';c.sceneTime=m.reducedMotion?0:m.time;m.draw(c);m.effects(c,m.reducedMotion);c.restore();};
  const resize=()=>{const box=element.getBoundingClientRect(),size=canvasResolution(box.width,window.devicePixelRatio||1);element.width=size.width;element.height=size.height;m.swipeThreshold=18*480/box.width;m.pointer('cancel',0,0);active.current=null;previous=null;draw();};
  const observer=new ResizeObserver(resize);observer.observe(element);resize();element.focus({preventScroll:true});element.scrollIntoView?.({block:'start',behavior:'instant'});
  const freeze=()=>{if(m.over)return;m.paused=true;m.swipe=null;active.current=null;previous=null;setView(snapshot(m));};
  const visibility=()=>{if(document.hidden)freeze();};window.addEventListener('blur',freeze);document.addEventListener('visibilitychange',visibility);
  const frame=now=>{
   if(disposed)return;const dt=previous===null?0:Math.min(.08,(now-previous)/1000);previous=now;
   if(!m.paused&&!m.over){accumulator+=dt;while(accumulator>=1/60&&!m.over){m.update(1/60);accumulator-=1/60;}}else accumulator=0;
   draw();ui+=dt;if(ui>=.08||m.over){ui=0;setView(snapshot(m));}
   if(m.over&&!recorded.current){recorded.current=true;if(m.complete)setProgress(old=>recordSnakeCompletion(old,m));}
   if(!m.over)raf=requestAnimationFrame(frame);
  };raf=requestAnimationFrame(frame);
  return()=>{disposed=true;cancelAnimationFrame(raf);observer.disconnect();window.removeEventListener('blur',freeze);document.removeEventListener('visibilitychange',visibility);m.pointer('cancel',0,0);active.current=null;};
 },[session]);
 useEffect(()=>{if(Object.keys(progress.completed).length)setSaved(saveSnakeProgress(progress));},[progress]);
 useEffect(()=>{if(view?.over)results.current?.focus({preventScroll:true});},[view?.over]);
 const keyboard=e=>{if(e.ctrlKey||e.metaKey||e.altKey||e.repeat)return;const k=e.key.length===1?e.key.toLowerCase():e.key;if(!model.current)return;if(k==='p'||k==='Escape'){e.preventDefault();pause();return;}if(k==='r'||(view?.over&&(k==='Enter'||k===' '))){e.preventDefault();begin(challenge);return;}if(['ArrowUp','ArrowDown','ArrowLeft','ArrowRight','w','a','s','d'].includes(k)){e.preventDefault();action(k);}};
 const pointer=e=>{const m=model.current;if(!m||m.paused||m.over)return;const p=canvasPoint(e.currentTarget.getBoundingClientRect(),e.clientX,e.clientY);if(!p)return;const type={pointerdown:'down',pointermove:'move',pointerup:'up',pointercancel:'cancel',lostpointercapture:'cancel'}[e.type];
  if(type==='down'){if(active.current!==null)return;active.current=e.pointerId;e.currentTarget.setPointerCapture?.(e.pointerId);e.currentTarget.focus({preventScroll:true});}
  if(e.pointerId!==active.current)return;m.pointer(type,p.x,p.y);if(type==='up'||type==='cancel')active.current=null;sync();};
 return <GameLayout game={GAME_BY_KEY.snake} run={run}><section className="snake-campaign" {...touchButtons} onKeyDown={keyboard}>
  <div className="snake-top"><div><p className="game-kicker">SIX WORLDS · FIFTEEN MISSIONS</p><h2>Serpent expedition</h2><p>Unranked adventures. Classic leaderboard rules stay untouched.</p></div><button onClick={onClassic}>Classic / Remix / Daily</button></div>
  {!view?<>
   <div className="snake-arenas" role="group" aria-label="Arena select">{SNAKE_ARENAS.map(a=>{const missions=SNAKE_CHALLENGES.filter(c=>c.arena===a.id),done=missions.filter(c=>progress.completed[c.id]).length;return <button key={a.id} aria-pressed={arena===a.id} onClick={()=>setArena(a.id)} style={{'--snake-accent':a.accent}}><ArenaPreview arena={a}/><strong>{a.name}</strong><span>{a.difficulty} · {done}/{missions.length} complete</span><span>{missions.some(c=>snakeUnlocked(SNAKE_CHALLENGES.indexOf(c),progress))?'Missions unlocked':'Preview open · missions locked'}</span></button>;})}</div>
   <p>{SNAKE_ARENAS.find(a=>a.id===arena).description}</p>
   <div className="snake-missions">{SNAKE_CHALLENGES.map((c,i)=>c.arena===arena&&<button key={c.id} disabled={!snakeUnlocked(i,progress)} onClick={()=>begin(c)} aria-label={`Challenge ${i+1}: ${c.title}`}><span className="snake-number">{String(i+1).padStart(2,'0')}</span><strong>{c.title}</strong><span>{c.difficulty} · {c.description}</span><small>{progress.completed[c.id]?`${progress.completed[c.id].medal} stars · best ${progress.completed[c.id].seconds.toFixed(1)}s`:snakeUnlocked(i,progress)?`Ready · par ${c.par}s`:'Complete the previous mission to unlock'}</small></button>)}</div>
  </>:<>
   <div className="snake-play" data-state={view.over?'RESULT':view.paused?'PAUSED':'PLAYING'}>
    <div className={'snake-board-wrap'+(view.over&&!view.complete?' snake-death':view.complete?' snake-victory':'')}><canvas ref={canvas} width="480" height="600" tabIndex="0" aria-label="Snake challenge board. Swipe, arrow keys or WASD to turn." onPointerDown={pointer} onPointerMove={pointer} onPointerUp={pointer} onPointerCancel={pointer} onLostPointerCapture={pointer} style={{touchAction:!view.paused&&!view.over?'none':'pan-y pinch-zoom'}}/></div>
    <aside className="snake-panel"><p className="game-kicker">{challenge.difficulty} / {model.current.arena.name}</p><h3>{challenge.title}</h3><p>{challenge.objective}</p>
     <div className="snake-hud" data-testid="snake-state" data-head={view.head} data-dir={view.dir} data-queue={view.queue} data-moves={view.moves} data-time={view.time} data-food={view.food} data-length={view.length}><span>Score <b>{view.score}</b></span><span>Length <b>{view.length}</b></span><span>Time <b>{view.time.toFixed(1)}s</b></span><span>Foods <b>{view.foods}</b></span><span>Best <b>{progress.completed[challenge.id]?.score??'—'}</b></span><span>Gates <b>{view.portals}</b></span></div>
     <p className="snake-power">◇ Combo ×{view.combo} · best ×{view.maxCombo}<br/>⬡ Shield {view.shield>0?`${view.shield.toFixed(1)}s · patrol only`:'inactive'}<br/>◷ Slow time {view.slow>0?`${view.slow.toFixed(1)}s`:'inactive'}{view.foodType==='gold'&&<><br/>★ Star expires in {Math.max(0,view.foodRemaining).toFixed(1)}s</>}</p>
     {!view.over&&<div className="snake-actions"><button onClick={pause}>{view.paused?'Resume':'Pause'}</button><button onClick={()=>begin(challenge)}>Restart challenge</button></div>}
     {view.paused&&<p role="status">Paused. All mission clocks and effects are frozen.</p>}
     <div className="snake-dpad" role="group" aria-label="Direction controls">{['up','left','down','right'].map(d=><button key={d} aria-label={`Move ${d}`} disabled={view.paused||view.over} onClick={()=>action(d)}>{({up:'↑',left:'←',down:'↓',right:'→'})[d]}</button>)}</div>
     <button onClick={select}>Challenge select</button>
    </aside>
   </div>
   {view.over&&<section ref={results} tabIndex="-1" className="snake-results" aria-label="Challenge results"><h2>{view.boardWon?'BOARD COMPLETE':view.complete?'CHALLENGE COMPLETE':'GAME OVER'}</h2><p>{challenge.objective}</p><p>{view.complete?'Completed':'Failed'} · {view.reason} · Score {view.score} · Length {view.length} · {view.time.toFixed(1)}s · {view.foods} foods</p><p>Best: {progress.completed[challenge.id]?.seconds.toFixed(1)??'—'}s · {progress.completed[challenge.id]?.medal??0} stars. {view.complete?'Next mission unlocked.':''}</p><div className="snake-actions"><button onClick={()=>begin(challenge)}>Retry / Replay</button>{view.complete&&SNAKE_CHALLENGES.indexOf(challenge)<14&&<button onClick={()=>begin(SNAKE_CHALLENGES[SNAKE_CHALLENGES.indexOf(challenge)+1])}>Next challenge</button>}<button onClick={select}>Challenge select</button><button onClick={onClassic}>Classic / Mode select</button><Link to="/games">Games</Link></div></section>}
  </>}
  <details><summary>Controls & mission rules</summary><p>Arrow keys / WASD, swipe inside the board, or use the D-pad. Two valid turns are buffered; direct reversal is blocked. P / Escape pauses or resumes. R restarts. Enter / Space retries a finished mission. Modifier shortcuts remain available.</p><p>★ Stars expire after 8 seconds. ◇ Combo diamonds chain within 3 seconds. ◷ Slow time lasts 6 seconds. ⬡ Shield absorbs one patrol collision only: you stay in place and must turn away; walls, hedges and your body remain lethal. A gates preserve your heading and refuse blocked exits. Patrols move every 2.4 seconds; dashed ! tiles warn of their next position, which is deferred near your head or occupied cells. Mission food is collected in order. Stars: at/below par 3; within 40% over par 2; any completion 1.</p></details>
  <p role="status">{saved?'Challenge completions are saved on this device only.':'Device storage unavailable; progress remains in this session only.'} Clearing browser data removes collection progress. No challenge scores are sent to the leaderboard.</p>
 </section></GameLayout>;
}
