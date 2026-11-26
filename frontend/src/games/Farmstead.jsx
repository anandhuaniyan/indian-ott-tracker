import React,{useEffect,useRef,useState} from 'react';
import {GameLayout,useGameRun} from './GameLayout';
import {GAME_BY_KEY} from './catalogue';
import {FARM_CROPS,FARM_CONTRACTS,freshFarm,farmAction,loadFarmProgress,saveFarmProgress} from './farmstead.js';
import {CropArt,FarmIcon,FarmScenery} from './FarmArt.jsx';
import './farmstead.css';
import FarmWorld from './FarmWorld.jsx';
const stageOf=p=>p?Math.min(3,Math.floor(p.age/FARM_CROPS[p.crop].days*3)):0;
const daysLabel=n=>`${n} ${n===1?'day':'days'}`;
export default function Farmstead({onClassic,initialView='walk'}){
 const run=useGameRun('farm-build'); // Read-only leaderboard: no begin/finish calls.
 const [completed,setCompleted]=useState(()=>{try{return loadFarmProgress(window.localStorage);}catch{return [];}});
 const [saved,setSaved]=useState(true),[state,setState]=useState(null),[crop,setCrop]=useState(0),[effect,setEffect]=useState(null),[announcement,setAnnouncement]=useState('');
 const sequence=useRef(0),heading=useRef(null),result=useRef(null),focusFrame=useRef(null);
 const task=state&&FARM_CONTRACTS[state.index];
 const [view,setView]=useState(initialView),[worldSession,setWorldSession]=useState(0);
 useEffect(()=>{if(!effect)return;const timer=setTimeout(()=>setEffect(null),1200);return()=>clearTimeout(timer);},[effect]);
 useEffect(()=>()=>cancelAnimationFrame(focusFrame.current),[]);
 useEffect(()=>{if(state?.over)result.current?.focus();},[state?.over]);
 function act(action,seed=crop){
  const next=farmAction(state,action,seed);if(next===state)return;
  let type='inspect',oldCrop=null;
  if(action==='day'||action==='irrigation')type='water';
  else if(Number.isInteger(action)){oldCrop=state.plots[action]?.crop;if(state.plots[action]&&!next.plots[action])type='harvest';else if(!state.plots[action]&&next.plots[action])type='plant';}
  setEffect({id:++sequence.current,type,plot:action,crop:oldCrop,reward:next.coins-state.coins});setState(next);
  const location=Number.isInteger(action)?`Plot ${action+1}. `:`Day ${next.day}. `;
  const basket=type==='harvest'?` Market basket: ${task.goal.reduce((sum,n,i)=>sum+Math.min(n,next.harvest[i]),0)} of ${task.goal.reduce((a,b)=>a+b,0)} delivered.`:'';
  setAnnouncement(`${location}${next.notice}${basket}`);
  if(next.won&&!state.won){const ids=[...new Set([...completed,task.id])];setCompleted(ids);try{setSaved(saveFarmProgress(window.localStorage,ids));}catch{setSaved(false);}}
 }
 function focusHeading(){cancelAnimationFrame(focusFrame.current);focusFrame.current=requestAnimationFrame(()=>heading.current?.focus());}
 function start(i){setEffect(null);setAnnouncement('');setState(freshFarm(i));setCrop(0);setWorldSession(n=>n+1);focusHeading();}
 function gallery(){setState(null);setEffect(null);setAnnouncement('');focusHeading();}
 const ready=state?.plots.filter(p=>p&&p.age>=FARM_CROPS[p.crop].days).length||0,planted=state?.plots.filter(Boolean).length||0;
 const delivered=task?task.goal.reduce((sum,n,i)=>sum+Math.min(n,state.harvest[i]),0):0,total=task?.goal.reduce((a,b)=>a+b,0)||0;
 const hint=state?.over?state.notice:ready?`${ready} ripe ${ready===1?'plot is':'plots are'} ready. Tap Harvest to collect coins and deliver crops.`:state?.water<2?'Water basket empty. Advance day to refill it and grow your crops.':planted===9?'Every plot is planted. Advance day to grow the field.':`Selected: ${FARM_CROPS[crop].name}. Plant for ${FARM_CROPS[crop].cost} coins + 2 water. ${FARM_CROPS[crop].days} mornings to harvest.`;
 return <GameLayout game={GAME_BY_KEY['farm-build']} run={run}><section className="farmstead" data-farm-day={state?.day} data-farm-state={state?'playing':'gallery'}>
  <header className="farm-header"><div><p className="game-kicker">FARMSTEAD · COMMUNITY CONTRACTS</p><h2 ref={heading} tabIndex={-1}>{task?task.title:'Grow something worth sharing.'}</h2><p>{task?`${task.tier} · no real-time clock. Make every morning count.`:'Eight small stories. A seed basket, a little planning, and a harvest for everyone.'}</p></div><button onClick={onClassic}>Classic / Remix / Daily</button></header>
  <p className="farm-device-note">Unranked · Completed contracts saved on this device only. {!saved&&<strong>Storage unavailable: progress lasts for this visit.</strong>}</p>
  {!state?<>
   <div className="farm-gallery-hero"><FarmScenery irrigation/><div><p className="game-kicker">YOUR NEXT GOOD MORNING</p><h3>From first seed to festival harvest</h3><p>Rotate crops for faster growth. Build irrigation. Plan a profitable planting rhythm.</p><span className="farm-badge"><FarmIcon kind="check"/>{completed.length}/8 contracts delivered</span></div></div>
   <div className="farm-contracts">{FARM_CONTRACTS.map((t,i)=><article key={t.id}><div className="farm-contract-art" aria-hidden="true">{t.goal.map((n,c)=>n>0&&<CropArt key={c} crop={c}/>)}</div><small>{String(i+1).padStart(2,'0')} · {t.tier} · {t.deadline} days</small><h3 id={`farm-title-${t.id}`}>{t.title}</h3><p>{t.goal.map((n,c)=>n?`${n} ${FARM_CROPS[c].name}`:null).filter(Boolean).join(' · ')}</p><strong>{completed.includes(t.id)?'✓ Delivered':'New contract'}</strong><button aria-describedby={`farm-title-${t.id}`} onClick={()=>start(i)}>{completed.includes(t.id)?'Replay':'Start contract'}</button></article>)}</div>
  </>:<>
   <div className="farm-resources"><strong><FarmIcon kind="sun"/>Day {state.day}/{task.deadline}</strong><span><FarmIcon kind="coin"/>{state.coins} coins</span><span><FarmIcon kind="water"/>{state.water} water</span><span><FarmIcon kind="leaf"/>{state.rotations} rotations</span></div>
   <section className="farm-delivery" aria-label="Contract deliveries"><div className="farm-delivery-heading"><strong>Market basket</strong><span>{delivered}/{total} delivered</span></div><div className="farm-goals">{task.goal.map((n,i)=>n>0&&<div key={i} className={state.harvest[i]>=n?'delivered':''}><span>{state.harvest[i]>=n?'✓ ':''}{FARM_CROPS[i].name}: {Math.min(n,state.harvest[i])}/{n}</span><progress aria-label={`${FARM_CROPS[i].name} delivery`} max={n} value={state.harvest[i]}/></div>)}</div></section>
   <label className="farm-quick-seed">Planting seed<select value={crop} disabled={state.over} onChange={e=>setCrop(Number(e.target.value))}>{FARM_CROPS.map((c,i)=><option key={c.name} value={i}>{c.name} · {c.cost} coins · {c.days} days</option>)}</select></label>
   <div className="farm-world-mode" role="group" aria-label="Farm view"><button aria-pressed={view==='walk'} onClick={()=>setView('walk')}>Walkable farm</button><button aria-pressed={view==='overview'} onClick={()=>setView('overview')}>Bed overview</button></div>
   <div className="farm-workspace">{view==='walk'?<FarmWorld key={worldSession} state={state} crop={crop} onWork={act} effect={effect}/>:<div className="farm-field" data-effect={effect?.type}>
    <FarmScenery irrigation={state.irrigation}/><div className="farm-field-label"><span>Your nine growing beds</span><span>{ready} ready</span></div>
    <div className="farm-plots">{state.plots.map((p,i)=>{
     const ripe=p&&p.age>=FARM_CROPS[p.crop].days,localEffect=effect?.plot===i?effect:null,watered=effect?.type==='water';
     return <button key={i} className={`farm-plot ${ripe?'ripe':''}`} disabled={state.over} data-plot={i} data-crop={p?.crop??''} data-age={p?.age??''} aria-label={`Plot ${i+1}: ${p?`${FARM_CROPS[p.crop].name}, ${ripe?'ready to harvest':`${daysLabel(FARM_CROPS[p.crop].days-p.age)} remaining`}`:'empty, plant selected seed'}`} onClick={()=>act(i)}>
      <span className="farm-plot-number" aria-hidden="true">{String(i+1).padStart(2,'0')}</span><span className="farm-plot-art">
       {p?<span key={`${stageOf(p)}-${localEffect?.type==='plant'?localEffect.id:watered?effect.id:0}`} className={`farm-art-enter ${localEffect?.type==='plant'?'farm-plant':watered?'farm-grow':''}`}><CropArt crop={p.crop} stage={stageOf(p)}/></span>:<span className="farm-furrows" aria-hidden="true"/>}
       {localEffect?.type==='harvest'&&<span key={localEffect.id} className="farm-harvest-ghost" aria-hidden="true"><CropArt crop={localEffect.crop}/></span>}
       {(watered||localEffect?.type==='plant')&&<span key={`water-${effect.id}`} className="farm-water-effect" aria-hidden="true"><i/><i/><i/></span>}
       {localEffect?.type==='harvest'&&<span key={`reward-${effect.id}`} className="farm-reward" aria-hidden="true"><FarmIcon kind="coin"/>+{localEffect.reward}</span>}
      </span>
      <span className="farm-plot-name">{p?FARM_CROPS[p.crop].name:state.last[i]!==null?'Rotate here':'Empty bed'}</span>
      {p&&<progress aria-label={`Plot ${i+1} growth`} max={FARM_CROPS[p.crop].days} value={p.age}/>}
      <span className="farm-plot-action">{p?ripe?'✓ Harvest':daysLabel(FARM_CROPS[p.crop].days-p.age):`Plant ${i+1}`}</span>
     </button>;
    })}</div><div className="farm-field-footer"><FarmIcon kind="leaf"/>Change crop after harvest for +1 morning of growth.</div><button className="farm-inline-day farm-primary" disabled={state.over} onClick={()=>act('day')}><FarmIcon kind="sun"/>Grow field →</button>
   </div>}
    <div className="farm-tools"><div><p className="game-kicker">PLAN YOUR PLANTING</p><h3>Seed basket</h3></div><div className="farm-seeds">{FARM_CROPS.map((c,i)=><button key={c.name} disabled={state.over} aria-pressed={crop===i} onClick={()=>setCrop(i)}><CropArt crop={i}/><strong>{crop===i?'✓ ':''}{c.name}</strong><small>{c.cost} coins · {c.days} days</small><span className="farm-seed-value">Harvest +{c.value}</span></button>)}</div><p className="farm-context">{hint}</p><button className="farm-irrigation" disabled={state.over||state.irrigation||state.coins<15} onClick={()=>act('irrigation')}><FarmIcon kind="water"/>{state.irrigation?'Irrigation installed':'Build irrigation · 15 coins'}</button><small className="farm-tool-help">{state.irrigation?'12 water each morning.':'Adds 3 water each morning. Need 15 coins.'}</small><button className="farm-primary" disabled={state.over} onClick={()=>act('day')}><FarmIcon kind="sun"/>Advance day →</button></div>
   </div><p className="farm-notice" role="status" aria-live="polite" aria-atomic="true">{announcement||state.notice}</p>
   {state.over&&<section className={`farm-results ${state.won?'farm-celebration':''}`} ref={result} tabIndex={-1} aria-labelledby="farm-result-title" aria-describedby="farm-result-summary"><FarmIcon kind={state.won?'check':'leaf'}/><h3 id="farm-result-title">{state.won?'Harvest worth celebrating':'A new plan for tomorrow'}</h3><p id="farm-result-summary">{state.won?`Delivered in ${state.day} days with ${state.coins} coins remaining. ${state.rotations} smart crop rotations.`:'Your crops and purchases had no effect on ranked scores. Try shorter crops early to fund your later harvests.'}</p>{state.won&&state.index<FARM_CONTRACTS.length-1&&<button onClick={()=>start(state.index+1)}>Next contract →</button>}</section>}
   <div className="farm-footer"><button onClick={()=>start(state.index)}>Replay contract</button><button onClick={gallery}>Contract gallery</button></div>
  </>}
  <details className="farm-guide"><summary>Planting guide & keyboard controls</summary><p>Select a seed and tap an empty plot. Each planting uses two water and its seed cost. Advance day to grow crops and replenish water: this also shows the watering animation. Tap ripe crops to harvest. Change the crop in a harvested plot for one morning of bonus growth. Irrigation adds three water daily. There is no real-time clock: take your time. Use Tab and Enter to operate every control. Page scrolling and browser zoom remain available.</p></details>
 </section></GameLayout>;
}
