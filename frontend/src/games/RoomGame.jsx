import React, { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import GameLayout from "./GameLayout";
import { useMultiplayer } from "./useMultiplayer";
import { GAME_BY_KEY } from "./catalogue";
import RoomShare from "./RoomShare";
import RoomVoice from "./RoomVoice";
import "./room-controls.css";
import ChessArt from "./ChessArt";
import SequenceFinderArt from "./SequenceFinderArt";
import "./multiplayer.css";
import "./multiplayer-premium.css";
import { playCue } from "./audio";
import {CHESS_SOUND_KEY,chessCue,playChessCue,resumeChessAudio} from "./chessAudio";
import {MoveDelta, TableMotionProvider, useTableMotion} from "./TableMotion";
import "./table-polish.css";
import "./game-stage.css";
import "./kinetic-table.css";
import "./classic-table.css";
import "./mobile-games.css";
import {ChampionshipCrest, EntryScene, OpponentFan, TurnTrack} from "./GameStage";
import {ActionEcho, MatchBrief, SeatToken, TableIcon, VictoryArt} from "./GameVisuals";

export const SUITS = { Hearts: "♥", Diamonds: "♦", Clubs: "♣", Spades: "♠" };
export const money = n => new Intl.NumberFormat("en-US", {maximumFractionDigits:0}).format(n || 0);
export function Dialog({ title, children, onClose, closeLabel = "Cancel" }) {
  const ref = useRef(null);
  useEffect(() => { const d = ref.current; d.showModal(); return () => { if (d.open) d.close(); }; }, []);
  return <dialog ref={ref} className="mp-dialog" onCancel={e => { if (!onClose) e.preventDefault(); else onClose(); }} aria-labelledby="mp-dialog-title"><h2 id="mp-dialog-title">{title}</h2>{children}{onClose && <button className="mp-btn" onClick={onClose}>{closeLabel}</button>}</dialog>;
}

function Emblem({gameKey}) { return gameKey==="sequence-finder"?<SequenceFinderArt/>:gameKey==="chess"?<ChessArt/>:<EntryScene gameKey={gameKey}/>; }

export function PersonalResult({state}) {
  const won=state.winner_id===state.you || (state.teams?.[state.you]!==undefined&&state.teams?.[state.winner_id]===state.teams[state.you]);
  return <p className={`mp-personal-result${won?" is-winner":""}`}><TableIcon kind={won?"trophy":"flag"}/>{won?"Victory · well played!":state.winner_id?"Round lost · ready for a rematch?":"Round complete"}</p>;
}
function TableActivity({state}) {
  const motion=useTableMotion(),rows=(state.history || []).slice(-6),counts=new Map();
  return <details className="mp-history" open><summary>Table activity</summary><ol>{rows.map((text,i)=>{
    const occurrence=counts.get(text)||0;counts.set(text,occurrence+1);
    return <li key={`${text}:${occurrence}`} className={motion.activity&&i>=rows.length-motion.activity.length?"mp-new-activity":""}>{text}</li>;
  })}</ol></details>;
}

export function PlayerStrip({ state, amounts, chaos=false }) {
  const motion=useTableMotion();
  return <div className="mp-players" aria-label="Players">{state.players.map((p,i)=><div key={p.id} data-player-id={p.id} className={`mp-player mp-seat-${i}${p.id===state.current_turn?" is-turn":""}${p.id===state.you?" is-you":""}${motion.turn===p.id?" mp-turn-arrival":""}`}><span className="mp-avatar" aria-hidden="true"><SeatToken seat={i}/><span>{i+1}</span></span><div><strong>{p.name}{p.id===state.you?" · You":""}</strong><small>{p.is_bot?`${p.bot_difficulty} computer`:"Player"}{state.bankrupt?.includes(p.id)?" · Bankrupt":""}</small></div>{p.id!==state.you&&state.hand_sizes&&<OpponentFan count={state.hand_sizes[p.id]} chaos={chaos}/>}<span className="mp-player-stat">{amounts?.[p.id] ?? `${state.hand_sizes?.[p.id] ?? 0} cards`}</span><MoveDelta id={p.id}/></div>)}</div>;
}

function RoomLobby({ state, mp, gameTitle }) {
  const [difficulty,setDifficulty] = useState("Normal");
  const host = state.host_id === state.you;
  return <section className="mp-lobby"><div className="mp-panel"><p className="mp-eyebrow">YOUR PRIVATE TABLE</p><h2>Bring your people.<br/>Or challenge a computer.</h2><p>Share this room code with a signed-in friend.</p><RoomShare code={state.room_code} gameTitle={gameTitle}/><PlayerStrip state={state}/></div><div className="mp-panel"><h3>Table setup</h3><p>2–6 seats. Five Lines supports 2, 3, 4 or 6 players.</p>{host?<><label className="mp-label" htmlFor="mp-difficulty">Computer difficulty</label><select id="mp-difficulty" value={difficulty} onChange={e=>setDifficulty(e.target.value)}><option>Easy</option><option>Normal</option><option>Hard</option></select><button className="mp-btn" disabled={state.players.length>=6} onClick={()=>mp.sendAction("ADD_BOT",{name:`Computer ${state.players.filter(p=>p.is_bot).length+1}`,difficulty})}>Add computer</button><div className="mp-lobby-seats">{state.players.filter(p=>p.id!==state.host_id).map(p=><div key={p.id}><span>{p.name}</span><button className="mp-btn mp-small" onClick={()=>mp.sendAction("REMOVE_PLAYER",{target_id:p.id})}>Remove</button></div>)}</div><button className="mp-btn mp-primary" disabled={state.players.length<2 || (state.board && state.players.length===5)} onClick={()=>mp.sendAction("START_GAME")}>Start match</button></>:<p role="status">Your host will start the match when everyone is here.</p>}</div></section>;
}

export default function RoomGame({ gameKey, rules, children, lobby:CustomLobby, results:CustomResults }) {
  const game = GAME_BY_KEY[gameKey], mp = useMultiplayer(gameKey), state = mp.gameState;
  const gameTitle=game.title;
  const [code,setCode] = useState(()=>new URLSearchParams(location.search).get("room") || ""), [confirmLeave,setConfirmLeave] = useState(false);
  const [sound,setSound] = useState(()=>{try{return gameKey==="chess"&&localStorage.getItem(CHESS_SOUND_KEY)==="on";}catch{return false;}});
  const [soundPending,setSoundPending]=useState(false);
  const [effects,setEffects] = useState(()=>{try{return localStorage.getItem("ott.games.table.effects")!=="off";}catch{return true;}});
  const [fullscreen,setFullscreen] = useState(false), [displayError,setDisplayError]=useState("");
  const root=useRef(null), quick=useRef(null);
  const audio = useRef(null), revision = useRef(null);
  const sequenceFeedback = useRef(null);
  const chessFeedback=useRef(null);
  useEffect(()=>{if(gameKey==="chess")try{localStorage.setItem(CHESS_SOUND_KEY,sound?"on":"off");}catch{}},[gameKey,sound]);
  // A saved preference never starts audio until a fresh user gesture.
  useEffect(()=>{
    if(gameKey!=="chess"||!sound)return;
    let alive=true;
    const unavailable=()=>{if(alive){setSound(false);setDisplayError("Sound is unavailable in this browser. Your match remains fully playable.");}};
    const activate=()=>{try{const Audio=window.AudioContext||window.webkitAudioContext;if(Audio){audio.current||=new Audio();resumeChessAudio(audio.current).catch(unavailable);}else unavailable();}catch{unavailable();}};
    document.addEventListener("pointerdown",activate,{once:true});document.addEventListener("keydown",activate,{once:true});
    return()=>{alive=false;document.removeEventListener("pointerdown",activate);document.removeEventListener("keydown",activate);};
  },[gameKey,sound]);
  useEffect(()=>{try{localStorage.setItem("ott.games.table.effects",effects?"on":"off");}catch{}},[effects]);
  useEffect(()=>{
    const changed=()=>setFullscreen(document.fullscreenElement===root.current);
    document.addEventListener("fullscreenchange",changed);
    const element=root.current;
    return ()=>{document.removeEventListener("fullscreenchange",changed);if(document.fullscreenElement===element) document.exitFullscreen?.().catch(()=>{});};
  },[]);
  useEffect(()=>{
    if(!quick.current || !state || state.state!=="LOBBY" || state.you!==state.host_id) return;
    if(gameKey==="sequence-finder") {quick.current=null;if(state.players.length===1)mp.sendAction("ADD_BOT",{name:"Normal memory AI",difficulty:"Normal"});return;}
    if(quick.current==="add" && state.players.length===1) {quick.current="start";mp.sendAction("ADD_BOT",{name:"Computer 1",difficulty:"Normal"});}
    else if(quick.current==="start" && state.players.length===2) {quick.current=null;mp.sendAction("START_GAME");}
  },[state,mp]);
  useEffect(()=>{if(mp.error)quick.current=null;},[mp.error]);
  async function focusTable() {
    try {if(document.fullscreenElement) await document.exitFullscreen();else if(root.current.requestFullscreen) await root.current.requestFullscreen();else throw new Error();setDisplayError("");}
    catch {setDisplayError("Full screen is unavailable here. Your match remains playable below.");}
  }
  useEffect(() => () => { if (audio.current) audio.current.close().catch(()=>{}); }, []);
  useEffect(() => {
    if(gameKey==="chess") {
      if(sound&&mp.connected&&chessFeedback.current?.connected)playChessCue(audio.current,chessCue(chessFeedback.current.state,state));
      chessFeedback.current={state,connected:mp.connected};
    } else if(gameKey==="sequence-finder") {
      const key=state?.last?JSON.stringify([state.last,state.expected,state.mistakes]):null;
      if(sound&&key&&key!==sequenceFeedback.current)playCue(audio.current,state?.state==="FINISHED"?"complete":state.last.correct?"score":"over");
      sequenceFeedback.current=key;
    } else if (sound && revision.current !== null && revision.current !== state?.action_sequence) playCue(audio.current, state?.state === "FINISHED" ? "complete" : "score");
    revision.current = state?.action_sequence ?? null;
  }, [state?.action_sequence, state?.state, sound,mp.connected]);
  async function toggleSound() {
    if (!sound) {
      if(gameKey==="chess")setSoundPending(true);
      try { const Audio = window.AudioContext || window.webkitAudioContext; if (!Audio) throw new Error(); audio.current ||= new Audio(); if(gameKey==="chess")await resumeChessAudio(audio.current);else await audio.current.resume(); setSound(true);if(gameKey==="chess")setDisplayError(""); } catch { setSound(false);if(gameKey==="chess")setDisplayError("Sound is unavailable in this browser. Your match remains fully playable."); }
      finally{setSoundPending(false);}
    } else setSound(false);
  }
  const busy = mp.status==="connecting";
  const turnName = state?.players.find(p=>p.id===state.current_turn)?.name;
  return <GameLayout title={game.title} instructions={game.tagline}><TableMotionProvider state={state} connected={mp.connected} effects={effects}><div ref={root} className={`mp-root mp-${gameKey}`} data-effects={effects?"on":"off"}>
    <div className="mp-toolbar"><span className="mp-status" data-online={mp.connected}>{state?`Room ${state.room_code}`:"PRIVATE MULTIPLAYER"} · {mp.status}</span><div className="mp-toolbar-actions"><button className="mp-btn mp-small" aria-pressed={sound} disabled={soundPending} onClick={toggleSound}>Sound {sound?"on":"off"}</button><button className="mp-btn mp-small" aria-pressed={fullscreen} onClick={focusTable}><TableIcon kind="focus"/>{fullscreen?"Exit full screen":"Focus table"}</button>{state && <button className="mp-btn mp-small" onClick={()=>state.state==="PLAYING"?setConfirmLeave(true):mp.leave()}>Leave room</button>}</div></div>
    <details className="mp-display"><summary>Display options</summary><label className="mp-check"><input type="checkbox" checked={effects} onChange={e=>setEffects(e.target.checked)}/> Motion effects</label><p>System reduced-motion preferences always take priority. {gameKey==="chess"?"Your sound preference stays on this device; audio requires a fresh user gesture.":"Sound starts off and only plays after you enable it."}</p></details>
    {displayError && <p className="mp-display-error" role="status">{displayError}</p>}
    <RoomVoice mp={mp}/>
    {state&&state.state!=="LOBBY"&&<details className="mp-display"><summary>Room invite</summary><RoomShare code={state.room_code} gameTitle={gameTitle}/></details>}
    {mp.error && <div className="mp-error" role="alert">{mp.error} {mp.roomCode && <button className="mp-btn mp-small" onClick={mp.reconnect}>Reconnect</button>} <Link to={`/login?returnTo=${encodeURIComponent(mp.roomCode ? `/games/join?code=${mp.roomCode}` : `/games/${gameKey}`)}`}>Sign in</Link></div>}
    {!state?<section className="mp-entry"><div><p className="mp-eyebrow">A NEW NIGHT AT THE TABLE</p><h2>{game.title}</h2><p className="mp-entry-description">{game.instructions}</p><div className="mp-entry-actions"><button className="mp-btn mp-primary" disabled={busy} onClick={()=>{quick.current=null;mp.createRoom();}}>{busy?"Connecting…":"Create private room"}</button><button className="mp-btn" disabled={busy} onClick={()=>{quick.current=gameKey==="chess"?null:"add";mp.createRoom();}}><TableIcon kind="cards"/>Play vs computer</button><form onSubmit={e=>{e.preventDefault();quick.current=null;mp.connect(code);}}><label className="mp-label" htmlFor="mp-room-code">Have an invite?</label><div className="mp-join"><input id="mp-room-code" value={code} maxLength={6} autoComplete="off" placeholder="ABC234" onChange={e=>setCode(e.target.value.toUpperCase())}/><button className="mp-btn" disabled={busy}>Join room</button></div></form></div><p className="mp-muted">Sign in to play. No stakes, no purchases. {gameKey==="chess"?"Choose your Chess color, clock and computer difficulty in the room setup.":"Quick matches use a Normal computer; private rooms let you choose the difficulty."}</p></div><Emblem gameKey={gameKey}/></section>:state.state==="LOBBY"?(CustomLobby?<div className="mp-lobby"><section className="mp-panel"><RoomShare code={state.room_code} gameTitle={gameTitle}/><PlayerStrip state={state}/></section><CustomLobby state={state} mp={mp}/></div>:<RoomLobby state={state} mp={mp} gameTitle={gameTitle}/>):<>
      <div className={`mp-turn${state.current_turn===state.you&&state.state!=="FINISHED"?" is-your-turn":""}`} role="status"><TableIcon kind={state.state==="FINISHED"?"trophy":"flag"}/>{state.state==="FINISHED"?"Match complete":state.current_turn===state.you?"Your turn — make your move.":`${turnName}'s turn`}</div>
      {gameKey!=="chess"&&gameKey!=="sequence-finder"&&<MatchBrief state={state} gameKey={gameKey}/>}
      {gameKey!=="chess"&&gameKey!=="sequence-finder"&&<TurnTrack state={state}/>}
      {/* Finished Chess exposes read-only replay; ChessBoard never sends moves
          outside PLAYING. Other games retain the existing finished-state guard. */}
      <fieldset className="mp-play-area" disabled={gameKey!=="chess"&&(!mp.connected||state.state==="FINISHED")}>{children(state,mp)}</fieldset>
      <ActionEcho state={state}/>
      {state.state==="FINISHED" && <section className="mp-results"><VictoryArt><ChampionshipCrest/></VictoryArt><p className="mp-eyebrow">TABLE CHAMPION</p><h2>{state.players.find(p=>p.id===state.winner_id)?.name || "Match ended"}</h2>{CustomResults?<CustomResults state={state}/>:<PersonalResult state={state}/>}<p>{state.turns} turns played. Ready for another round?</p>{state.host_id===state.you && <button className="mp-btn mp-primary" onClick={()=>mp.sendAction("REMATCH")}>Play again</button>}<button className="mp-btn" onClick={mp.leave}>Leave table</button></section>}
      <TableActivity state={state}/>
    </>}
    <details className="mp-rules"><summary>How to play</summary>{rules}</details>
    {confirmLeave && <Dialog title="Leave this match?" onClose={()=>setConfirmLeave(false)}><p>{gameKey==="chess"?"Leaving resigns this match. Disconnecting temporarily does not pause the clock.":"A computer will take your seat so the others can finish."}</p><button className="mp-btn mp-primary" onClick={()=>{mp.leave();setConfirmLeave(false);}}>Leave match</button></Dialog>}
  </div></TableMotionProvider></GameLayout>;
}
