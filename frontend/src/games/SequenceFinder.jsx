import React,{useEffect,useLayoutEffect,useRef,useState} from "react";
import {Link} from "react-router-dom";
import GameLayout from "./GameLayout";
import RoomGame from "./RoomGame";
import SequenceFinderArt from "./SequenceFinderArt";
import {newSequence,tickSequence,tapSequence,soloPublicState,sequenceScore,SEQUENCE_DIFFICULTIES} from "./sequenceFinderEngine";
import {playCue} from "./audio";
import "./sequence-finder.css";

export function SequenceBoard({state,onTap,connected=true,requestError=""}){
  const [clock,setClock]=useState(()=>Date.now()/1000),grid=useRef(null),pending=useRef(false),cancelled=useRef(false);
  const sync=useRef({local:Date.now()/1000,server:state.server_now});
  useEffect(()=>{sync.current={local:Date.now()/1000,server:state.server_now};pending.current=false;},[state.server_now,state.action_sequence,state.phase,state.expected]);
  useEffect(()=>{pending.current=false;},[connected,requestError]);
  useEffect(()=>{const t=setInterval(()=>setClock(Date.now()/1000),150);return()=>clearInterval(t);},[]);
  useLayoutEffect(()=>{
    const move=state.movement;
    if(state.phase!=="MOVING"||!move)return;
    const node=grid.current?.querySelector(`[data-card-id="${move.card_id}"]`),media=window.matchMedia?.("(prefers-reduced-motion: reduce)");
    if(!node?.animate||media?.matches||node.closest('.mp-root')?.dataset.effects==='off')return;
    const transform=slot=>`translate(${(slot%state.columns)*100}%,${Math.floor(slot/state.columns)*100}%)`;
    const duration=Math.max(1,(move.ends_at-move.started_at)*1000);
    const animation=node.animate([{transform:transform(move.from)},{transform:transform(move.to)}],{duration,easing:"cubic-bezier(.4,0,.2,1)"});
    // Absolute server timestamps let delayed clients/reconnect join the same slide.
    animation.currentTime=Math.max(0,Math.min(duration,(state.server_now-move.started_at)*1000));
    const stop=e=>{if(e.matches)animation.cancel();};media?.addEventListener('change',stop);
    return()=>{animation.cancel();media?.removeEventListener('change',stop);};
  },[state.phase,state.movement?.id]);
  const now=sync.current.server+clock-sync.current.local;
  const mine=state.current_turn===state.you,active=state.phase==="ACTIVE"&&mine&&connected;
  const countdown=Math.max(1,Math.min(3,Math.ceil(state.deadline-now)));
  const status={PREVIEW:"Memorize the values",COUNTDOWN:`Ready · ${countdown}`,REVEAL:"Miss · study the board again",MOVING:"Cards sliding · track the pattern",COMPLETE:"Sequence complete"}[state.phase]||(mine?`GO · find ${state.expected}`:"Watch the active player");
  function tap(id,event){if(!active||pending.current||(cancelled.current&&event.detail!==0))return;pending.current=true;if(onTap(id)===false)pending.current=false;}
  const rows=Math.ceil(state.slots/state.columns),percent=100/state.columns;
  return <section className="sf-table" aria-label="Sequence Finder board"><div className={`sf-phase sf-phase-${state.phase.toLowerCase()}`} role="status" aria-atomic="true"><span className="sf-pulse" aria-hidden="true"/><div><small>{state.options.difficulty} · {state.cards.length} cards · unranked</small><strong>{status}</strong></div><span className="sf-next" aria-label={`Next value ${state.expected}`}>{state.expected>state.cards.length?"✓":state.expected}</span></div>
    <div className="sf-progress"><progress value={Math.min(state.expected-1,state.cards.length)} max={state.cards.length}/><span>{Math.min(state.expected-1,state.cards.length)} / {state.cards.length} found</span></div>
    <div ref={grid} className="sf-board" role="group" aria-label="Memory cards" style={{"--sf-columns":state.columns,aspectRatio:`${state.columns} / ${rows}`}}>
      {Array.from({length:state.slots},(_,i)=><span key={i} className="sf-slot" aria-hidden="true" style={{width:`${percent}%`,height:`${100/rows}%`,transform:`translate(${(i%state.columns)*100}%,${Math.floor(i/state.columns)*100}%)`}}/>)}
      {state.cards.map(card=>{const visible=card.value!==undefined,found=visible&&card.value<state.expected,wrong=state.phase==="REVEAL"&&state.last?.card_id===card.id,selected=state.last?.correct&&state.last?.card_id===card.id;
        return <div key={card.id} className="sf-position" data-card-id={card.id} data-slot={card.slot} style={{width:`${percent}%`,height:`${100/rows}%`,transform:`translate(${(card.slot%state.columns)*100}%,${Math.floor(card.slot/state.columns)*100}%)`}}>
          <button className={`sf-card${visible?" sf-visible":""}${found?" sf-found":""}${wrong?" sf-wrong":""}${selected?" sf-correct":""}`} disabled={!active||found} aria-label={`Card at row ${Math.floor(card.slot/state.columns)+1}, column ${card.slot%state.columns+1}${visible?`, value ${card.value}`:", face down"}${found?", found":""}${wrong?", incorrect":""}`} onPointerDown={()=>{cancelled.current=false;}} onPointerCancel={()=>{cancelled.current=true;}} onClick={e=>tap(card.id,e)} onKeyDown={e=>{const delta={ArrowLeft:-1,ArrowRight:1,ArrowUp:-state.columns,ArrowDown:state.columns}[e.key];if(delta!==undefined){e.preventDefault();const target=state.cards.filter(c=>active&&!(c.value!==undefined&&c.value<state.expected)).sort((a,b)=>Math.abs(a.slot-(card.slot+delta))-Math.abs(b.slot-(card.slot+delta)))[0];if(target)grid.current.querySelector(`[data-card-id="${target.id}"] button`)?.focus();}}} tabIndex={active?0:-1}>
            <span className="sf-flipper"><span className="sf-back" aria-hidden="true"><svg viewBox="0 0 40 50"><path d="m20 6 14 19-14 19L6 25Z"/><path d="M13 25h14M20 18v14"/></svg></span><span className="sf-face" aria-hidden="true">{visible?card.value:null}<small>{wrong?"✕":found?"✓":""}</small></span></span>
          </button></div>;
      })}
    </div><div className="sf-stats"><span>Mistakes <strong>{Object.values(state.mistakes).reduce((a,b)=>a+b,0)}</strong></span><span>Best streak <strong>{Math.max(0,...Object.values(state.longest_streak))}</strong></span><span>Time <strong>{Math.floor(state.state==="FINISHED"?state.duration:state.started_at?Math.max(0,now-state.started_at):0)}s</strong></span></div>
    <p className="sf-help">{state.phase==="PREVIEW"?"Remember each card. The board hides before 3 · 2 · 1 · GO.":state.phase==="MOVING"?"An adjacent card fills an empty slot. Taps resume when it settles.":"Tap a card, or use arrows and Enter. Correct cards stay face-up."}</p>
  </section>;
}

export function SequenceLobby({state,mp}){
  const [ai,setAi]=useState("Normal"),host=state.host_id===state.you;
  const ready=state.players.find(p=>p.id===state.you)?.ready;
  return <section className="mp-panel sf-lobby"><h2>Your memory table</h2><p>2–4 seats · unranked. Everyone must be ready. The player who finishes the sequence wins.</p><label htmlFor="sf-room-difficulty">Board difficulty</label><select id="sf-room-difficulty" disabled={!host} value={state.options.difficulty} onChange={e=>mp.sendAction("CHANGE_OPTIONS",{difficulty:e.target.value})}>{Object.keys(SEQUENCE_DIFFICULTIES).map(d=><option key={d}>{d}</option>)}</select><p>{SEQUENCE_DIFFICULTIES[state.options.difficulty].count} cards. {SEQUENCE_DIFFICULTIES[state.options.difficulty].reset?"A miss restarts from 1 and slides four cards.":"A miss keeps successful cards; the next player continues."}</p><ul>{state.players.map(p=><li key={p.id}>{p.name} · {p.is_bot?`${p.bot_difficulty} memory AI`:p.ready?"Ready":"Not ready"}</li>)}</ul><button className="mp-btn" aria-pressed={!!ready} onClick={()=>mp.sendAction("TOGGLE_READY")}>{ready?"Not ready":"Ready to play"}</button>{host&&<><label htmlFor="sf-ai">Memory AI difficulty</label><select id="sf-ai" value={ai} onChange={e=>setAi(e.target.value)}>{["Easy","Normal","Hard"].map(d=><option key={d}>{d}</option>)}</select><button className="mp-btn" disabled={state.players.length>=4} onClick={()=>mp.sendAction("ADD_BOT",{difficulty:ai,name:`${ai} memory AI`})}>Add memory AI</button>{state.players.filter(p=>p.id!==state.host_id).map(p=><button className="mp-btn" key={p.id} onClick={()=>mp.sendAction("REMOVE_PLAYER",{target_id:p.id})}>Remove {p.name}</button>)}<button className="mp-btn mp-primary" disabled={state.players.length<2||state.players.some(p=>!p.ready&&!p.is_bot)} onClick={()=>mp.sendAction("START_GAME")}>Start sequence</button></>}</section>;
}
export function SequenceResults({state}){return <div className="sf-completion"><h3>{state.players.find(p=>p.id===state.winner_id)?.name||"You"} completed the sequence</h3><p>{state.options.difficulty} · 1 → {state.cards.length} · {state.turns||1} turns · {Math.floor(state.duration)} seconds</p><p>{Object.values(state.mistakes).reduce((a,b)=>a+b,0)} mistakes · unranked, no rating changes.</p><Link className="mp-btn" to="/games">Return to Games</Link></div>;}
const rules=<><p>Memorize, then wait for 3 · 2 · 1 · GO. Find 1, 2, 3… A correct card stays revealed and you continue. A miss shows all values for 2.5 seconds and passes the turn in multiplayer.</p><p>Easy (6 cards, 6-second preview) and Normal (10, 4 seconds) keep successful progress. Hard (16, 3 seconds) and Expert (20, 2 seconds) restart at 1 after a miss and slide four cards. Expert also slides one card after each five seconds of active play. Input pauses only during reveal/countdown/movement. Reduced motion removes animation, not rules.</p><p>AI learns only during authorized reveals, remembers imperfectly, and may lose track of moving cards. Solo points are practice only; neither mode submits ranked scores.</p></>;
function SoloSequence(){
  const [difficulty,setDifficulty]=useState("Normal"),[run,setRun]=useState(null),[sound,setSound]=useState(false),audio=useRef(null);
  useEffect(()=>{const t=setInterval(()=>setRun(s=>tickSequence(s,Date.now()/1000)),100);return()=>{clearInterval(t);audio.current?.close().catch(()=>{});};},[]);
  const now=Date.now()/1000,state=run?soloPublicState(run,now):null;
  function paint(id){setRun(s=>{const next=tapSequence(s,id,Date.now()/1000);if(next!==s&&sound)playCue(audio.current,next.phase==="COMPLETE"?"complete":next.last.correct?"score":"over");return next;});return true;}
  return <GameLayout title="Sequence Finder" instructions="Remember the order. Follow the motion."><section className="sf-solo sf-scope"><div className="sf-setup"><div><p className="game-kicker">SINGLE PLAYER · MEMORY STUDIO</p><h2>A pattern worth remembering.</h2><p>Study the board. Find the numbers in order. Watch where the cards slide.</p></div><SequenceFinderArt/><label htmlFor="sf-solo-difficulty">Difficulty</label><select id="sf-solo-difficulty" value={difficulty} onChange={e=>setDifficulty(e.target.value)}>{Object.keys(SEQUENCE_DIFFICULTIES).map(d=><option key={d}>{d}</option>)}</select><button className="mp-btn mp-primary" onClick={()=>setRun(newSequence(difficulty))}>{run?"Restart sequence":"Start solo"}</button><button className="mp-btn" aria-pressed={sound} onClick={async()=>{if(!sound){try{const Audio=window.AudioContext||window.webkitAudioContext;if(!Audio)return;audio.current||=new Audio();await audio.current.resume();}catch{return;}}setSound(v=>!v);}}>Sound {sound?"on":"off"}</button></div>{state&&<SequenceBoard state={state} onTap={paint}/>} {state?.state==="FINISHED"&&<div className="sf-completion" role="status"><SequenceResults state={state}/><p>Practice score: {sequenceScore(run)} · {run.mistakes} mistakes · longest streak {run.longest}</p><button className="mp-btn mp-primary" onClick={()=>setRun(newSequence(difficulty))}>Play again</button></div>}<details className="sf-rules"><summary>How to play</summary>{rules}</details></section></GameLayout>;
}
function MultiplayerSequence(){return <div className="sf-scope"><RoomGame gameKey="sequence-finder" lobby={SequenceLobby} results={SequenceResults} rules={rules}>{(state,mp)=><SequenceBoard state={state} connected={mp.connected} requestError={mp.error} onTap={id=>mp.sendAction("TAP_CARD",{card_id:id,sequence:state.action_sequence,round_id:state.round_id})}/>}</RoomGame></div>;}
export default function SequenceFinder(){const [mode,setMode]=useState(()=>{if(new URLSearchParams(location.search).has("room"))return "multiplayer";try{return sessionStorage.getItem("ott.games.room.sequence-finder")?"multiplayer":"solo";}catch{return "solo";}});return <><nav className="sf-mode sf-scope" aria-label="Sequence Finder mode"><button className="mp-btn" aria-pressed={mode==="solo"} onClick={()=>setMode("solo")}>Single player</button><button className="mp-btn" aria-pressed={mode==="multiplayer"} onClick={()=>setMode("multiplayer")}>Multiplayer</button></nav>{mode==="solo"?<SoloSequence/>:<MultiplayerSequence/>}</>;}
