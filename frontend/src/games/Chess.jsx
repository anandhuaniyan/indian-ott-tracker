import React, {useEffect, useLayoutEffect, useRef, useState} from "react";
import {createPortal} from "react-dom";
import RoomGame, {Dialog} from "./RoomGame";
import {ChessPiece} from "./ChessArt";
import {START_FEN, replayPieces, ReviewControls, CaptureSummary, ChessGuide} from "./ChessReview";
import {API} from "../services/api";
import {resultTitle} from "./chessPresentation";
import ChessMotion from "./ChessMotion";
import {MoveList,PlayerPanel} from "./ChessPremium";
import "./chess.css";

const names={p:"pawn",n:"knight",b:"bishop",r:"rook",q:"queen",k:"king"};
// Keep dismissible dialogs outside RoomGame's disabled gameplay fieldset.
function ChessDialog(props) {return createPortal(<Dialog {...props}/>,document.body);}
export function fenPieces(fen) {
  const result={};
  (fen||"").split(" ")[0].split("/").forEach((row,y)=>{
    let x=0;for(const char of row){if(/\d/.test(char))x+=Number(char);else{result[`${"abcdefgh"[x]}${8-y}`]=char;x++;}}
  });return result;
}
function Clock({state,id}) {
  const [elapsed,setElapsed]=useState(0);
  useEffect(()=>{setElapsed(0);const start=performance.now(),timer=setInterval(()=>setElapsed((performance.now()-start)/1000),250);return()=>clearInterval(timer);},[state.action_sequence,state.server_now]);
  const initial=state.clocks[id],seconds=initial===null?null:Math.max(0,initial-(state.state==="PLAYING"&&state.current_turn===id?elapsed:0));
  const whole=seconds===null?null:Math.ceil(seconds);
  return <span className="chess-clock" data-running={state.state==="PLAYING"&&state.current_turn===id} data-low={whole!==null&&whole<=30} aria-label={`${state.colors[id]} clock`}>{whole===null?"No timer":`${Math.floor(whole/60)}:${String(whole%60).padStart(2,"0")}`}</span>;
}
export function ChessBoard({state,mp}) {
  const [selected,setSelected]=useState(null),[promotion,setPromotion]=useState(null),[confirm,setConfirm]=useState(null),[flipped,setFlipped]=useState(false),[cursor,setCursor]=useState(0);
  const [reviewPly,setReviewPly]=useState(null),reviewSeenTotal=useRef(0);
  const [theme,setTheme]=useState("classic"),[dragging,setDragging]=useState(null);
  const gesture=useRef(null),suppressClick=useRef(0);
  const pending=useRef(null),grid=useRef(null);
  const [cell,setCell]=useState({width:0,height:0});
  useLayoutEffect(()=>{
    const layer=grid.current.querySelector(".chess-pieces");
    const measure=()=>{const r=layer.getBoundingClientRect();setCell(previous=>previous.width===r.width/8&&previous.height===r.height/8?previous:{width:r.width/8,height:r.height/8});};
    measure();const observer=typeof ResizeObserver!=="undefined"?new ResizeObserver(measure):null;observer?.observe(layer);
    window.addEventListener("resize",measure);window.visualViewport?.addEventListener("resize",measure);
    return()=>{observer?.disconnect();window.removeEventListener("resize",measure);window.visualViewport?.removeEventListener("resize",measure);};
  },[]);
  const totalMoves=state.moves?.length||0,viewedPly=Math.min(reviewPly??totalMoves,totalMoves),reviewing=reviewPly!==null&&viewedPly<totalMoves;
  const visibleMoves=reviewing?(state.moves||[]).slice(0,viewedPly):state.moves;
  const initial=fenPieces(state.root_fen||START_FEN),pieces=reviewing?replayPieces(initial,state.moves||[],viewedPly):fenPieces(state.fen);
  // A new match/root resets the local viewer, not a clock tick, reconnect or result.
  useEffect(()=>{setReviewPly(null);},[state.match_token,state.root_fen]);
  const black=(state.colors[state.you]==="black")!==flipped,mine=!reviewing&&state.you===state.current_turn&&state.state==="PLAYING";
  const frame={connected:mp.connected,match:state.match_token,root:state.root_fen||START_FEN,black,reviewing,geometry:`${cell.width}:${cell.height}`,moves:visibleMoves||[]};
  useEffect(()=>{pending.current=null;setSelected(null);setPromotion(null);},[state.action_sequence,state.match_token]);
  useEffect(()=>{if(mp.error||!mp.connected)pending.current=null;},[mp.error,mp.connected]);
  const legal=reviewing?[]:(state.legal_moves||[]).filter(move=>move.slice(0,2)===(dragging?.from||selected));
  const last=visibleMoves?.at(-1);
  function submit(from,to,piece="") {
    if(!mine||!mp.connected||!(state.legal_moves||[]).includes(from+to+piece))return;
    if(pending.current===state.action_sequence)return;
    if(mp.sendAction("MOVE",{from,to,promotion:piece})!==false)pending.current=state.action_sequence;
    setPromotion(null);
  }
  function select(square) {
    if(!mine||!mp.connected||pending.current===state.action_sequence)return;
    const candidates=legal.filter(move=>move.slice(2,4)===square);
    if(candidates.length){if(candidates.some(move=>move.length===5))setPromotion({from:selected,to:square});else submit(selected,square);return;}
    const piece=pieces[square],own=piece&&(piece===piece.toUpperCase())===(state.colors[state.you]==="white");
    if(own)setSelected(square===selected?null:square);
  }
  function viewMove(ply) {
    if(!reviewing)reviewSeenTotal.current=totalMoves;
    // Viewer transitions cancel UI-only gestures/dialogs, never server actions.
    gesture.current=null;setDragging(null);setSelected(null);setPromotion(null);setConfirm(null);
    setReviewPly(ply===null||ply>=totalMoves?null:Math.max(0,ply));
  }
  function dragStart(event,square) {
    const piece=pieces[square];
    if(!mine||!mp.connected||pending.current===state.action_sequence||event.button!==0||!piece||
       (piece===piece.toUpperCase())!==(state.colors[state.you]==="white"))return;
    const bounds=grid.current.querySelector(".chess-pieces").getBoundingClientRect(),cell=event.currentTarget.getBoundingClientRect();
    gesture.current={id:event.pointerId,from:square,x:event.clientX,y:event.clientY,moved:false,minX:bounds.left-cell.left,maxX:bounds.right-cell.right,minY:bounds.top-cell.top,maxY:bounds.bottom-cell.bottom};
    event.currentTarget.setPointerCapture?.(event.pointerId);
  }
  function dragMove(event) {
    const g=gesture.current;if(!g||g.id!==event.pointerId)return;
    if(Math.hypot(event.clientX-g.x,event.clientY-g.y)>8){g.moved=true;setDragging({from:g.from,dx:Math.max(g.minX,Math.min(g.maxX,event.clientX-g.x)),dy:Math.max(g.minY,Math.min(g.maxY,event.clientY-g.y))});}
  }
  function dragEnd(event,cancel=false) {
    const g=gesture.current;if(!g||g.id!==event.pointerId)return;
    gesture.current=null;setDragging(null);
    if(!g.moved&&!cancel)return;
    suppressClick.current=performance.now()+500;
    if(cancel)return;
    const target=document.elementFromPoint(event.clientX,event.clientY)?.closest("[data-chess-square]");
    if(!target||!grid.current.contains(target))return;
    const to=target.dataset.chessSquare;
    const choices=(state.legal_moves||[]).filter(m=>m.slice(0,4)===g.from+to);
    if(!choices.length)return;
    if(choices.some(m=>m.length===5))setPromotion({from:g.from,to});else submit(g.from,to);
  }
  useEffect(()=>{gesture.current=null;setDragging(null);},[state.action_sequence,mp.connected]);
  useEffect(()=>{
    const cancel=()=>{if(gesture.current){gesture.current=null;suppressClick.current=performance.now()+500;setDragging(null);}};
    window.addEventListener("resize",cancel);window.visualViewport?.addEventListener("resize",cancel);
    return()=>{window.removeEventListener("resize",cancel);window.visualViewport?.removeEventListener("resize",cancel);};
  },[]);
  const turn=state.players.find(p=>p.id===state.current_turn),winner=state.players.find(p=>p.id===state.winner_id);
  const localPlayer=state.players.find(p=>p.id===state.you),opponent=state.players.find(p=>p.id!==state.you);
  const statusTitle=state.state==="FINISHED"?resultTitle(state.result_reason,state.winner_id):!mp.connected?"Reconnecting":state.check?"Check":mine?"Your move":`${turn?.name||"Opponent"}'s move`;
  const squares=Array.from({length:64},(_,i)=>`${"abcdefgh"[black?7-i%8:i%8]}${black?1+Math.floor(i/8):8-Math.floor(i/8)}`);
  return <>
    <section className="chess-match-status" data-check={state.check&&state.state==="PLAYING"} data-finished={state.state==="FINISHED"} role="status" aria-live="polite" aria-atomic="true"><ChessPiece piece={state.colors[state.current_turn]==="black"?"k":"K"}/><div><strong>{statusTitle}</strong><span>{state.state==="FINISHED"?winner?`${winner.name} wins · ${state.result_reason}`:state.result_reason:!mp.connected?"Waiting for the server. Moves are paused here; the server clock keeps running.":state.check?`${turn?.name||"Current player"} must answer the check.`:state.rated?"Rated human match · server-validated moves":"Computer match · unrated"}</span></div></section>
    <CaptureSummary moves={visibleMoves||[]}/>
    <ChessGuide/>
    <div className="chess-control-row"><label htmlFor="chess-board-theme">Board finish</label><select id="chess-board-theme" value={theme} onChange={e=>setTheme(e.target.value)}><option value="classic">Classic jade</option><option value="walnut">Warm walnut</option><option value="slate">Midnight slate</option></select><span>Tap to move · drag a piece · arrow keys + Enter</span></div>
    <div className="chess-layout"><section className="chess-board-panel"><ReviewControls moves={state.moves||[]} ply={reviewing?viewedPly:null} onChange={viewMove} finished={state.state==="FINISHED"} newMoves={totalMoves>reviewSeenTotal.current} rootFen={state.root_fen||START_FEN}/><PlayerPanel player={opponent} state={state} mp={mp} pieces={pieces} moves={visibleMoves||[]}>{opponent&&<Clock state={state} id={opponent.id}/>}</PlayerPanel><div className="chess-board" data-orientation={black?"black":"white"} data-history={reviewing} ref={grid} role="group" aria-label={reviewing?`Chess board, viewing history move ${viewedPly} of ${totalMoves}`:"Chess board"}>{squares.map((square,i)=>{
    const historicalCheck=reviewing&&/[+#]$/.test(last?.san||""),whiteToMove=reviewing?((state.root_fen||START_FEN).split(" ")[1]==="w")!==(viewedPly%2===1):state.fen.split(" ")[1]==="w";
    const piece=pieces[square],target=legal.some(move=>move.slice(2,4)===square),check=(reviewing?historicalCheck:state.check)&&piece?.toLowerCase()==="k"&&((piece===piece.toUpperCase())===whiteToMove);
    return <button key={square} type="button" data-chess-square={square} data-theme={theme} data-dragging={dragging?.from===square} style={{touchAction:mine&&mp.connected&&piece&&(piece===piece.toUpperCase())===(state.colors[state.you]==="white")?"none":"manipulation"}} onPointerDown={e=>dragStart(e,square)} onPointerMove={dragMove} onPointerUp={dragEnd} onPointerCancel={e=>dragEnd(e,true)} onLostPointerCapture={e=>dragEnd(e,true)} tabIndex={cursor===i?0:-1} aria-label={`${square}, ${piece?(piece===piece.toUpperCase()?"white":"black")+" "+names[piece.toLowerCase()]:"empty"}${target?", legal target":""}${check?", in check":""}`} aria-pressed={selected===square} className={`chess-square ${(i+Math.floor(i/8))%2?"dark":"light"}${target?" legal":""}${selected===square?" selected":""}${last&&(last.from===square||last.to===square)?" last-move":""}${check?" in-check":""}`} onFocus={()=>setCursor(i)} onKeyDown={event=>{
      const next={ArrowRight:Math.min(63,i+1),ArrowLeft:Math.max(0,i-1),ArrowDown:Math.min(63,i+8),ArrowUp:Math.max(0,i-8)}[event.key];
      if(next!==undefined){event.preventDefault();setCursor(next);grid.current.querySelectorAll("button")[next].focus();}
      if(event.key==="Escape")setSelected(null);
    }} onClick={event=>{if(event.detail===0||performance.now()>suppressClick.current)select(square);}}>{i%8===0&&<span className="chess-coordinate chess-rank" aria-hidden="true">{square[1]}</span>}{i>=56&&<span className="chess-coordinate chess-file" aria-hidden="true">{square[0]}</span>}{target&&<span className={`chess-target${piece?" capture-target":""}`} aria-hidden="true"/>}</button>;
  })}<ChessMotion pieces={pieces} initial={initial} frame={frame} cell={cell} dragging={dragging} selected={selected}/></div>
    <PlayerPanel player={localPlayer} state={state} mp={mp} pieces={pieces} moves={visibleMoves||[]}>{localPlayer&&<Clock state={state} id={localPlayer.id}/>}</PlayerPanel>
    <p role="status">{reviewing?`History position ${viewedPly} of ${totalMoves} · board is read-only.`:state.state==="FINISHED"?"Match complete · review the moves above.":!mp.connected?"Reconnect to resume your match.":selected?`${selected} selected · ${legal.length} legal choices.`:mine?"Select your piece, then a marked square.":"Waiting for the opponent."}</p>
    <div className="chess-board-tools"><button className="mp-btn" aria-pressed={flipped} onClick={()=>{gesture.current=null;setDragging(null);setSelected(null);setPromotion(null);suppressClick.current=0;setFlipped(value=>!value);}}>Flip board</button>{state.state==="FINISHED"&&<button className="mp-btn mp-primary" disabled={!totalMoves} onClick={()=>viewMove(0)}>Review game</button>}<span>Material only · not engine analysis</span></div></section>
    <aside className="mp-panel chess-actions"><h3>{state.rated?"Rated human match":"Unrated computer match"}</h3><details className="chess-rating-info"><summary>Rating rules</summary><p>Human Chess ratings start at 1000: win +10, loss −5, draw 0. Computer games never change ratings.</p></details>
    {state.state==="PLAYING"&&<>
      <button className="mp-btn" disabled={!mp.connected||!!state.draw_offer} onClick={()=>mp.sendAction("OFFER_DRAW")}>Offer draw</button>
      {state.draw_offer&&state.draw_offer!==state.you&&<><p>Opponent offered a draw.</p><button className="mp-btn" disabled={!mp.connected} onClick={()=>mp.sendAction("ACCEPT_DRAW")}>Accept draw</button><button className="mp-btn" disabled={!mp.connected} onClick={()=>mp.sendAction("DECLINE_DRAW")}>Decline draw</button></>}
      {state.can_claim_draw&&mine&&<button className="mp-btn" disabled={!mp.connected} onClick={()=>mp.sendAction("CLAIM_DRAW")}>Claim rule draw</button>}
      <button className="mp-btn" disabled={!mp.connected} onClick={()=>setConfirm("resign")}>Resign</button>
    </>}
    <MoveList moves={state.moves||[]} rootFen={state.root_fen||START_FEN} ply={viewedPly} onChange={viewMove} finished={state.state==="FINISHED"}/></aside></div>
    {promotion&&<ChessDialog title="Choose promotion" onClose={()=>setPromotion(null)}><p>Choose the piece for {promotion.to}.</p><div className="chess-promotion">{["q","r","b","n"].map(piece=><button key={piece} className="mp-btn" aria-label={`Promote to ${names[piece]}`} disabled={!mp.connected} onClick={()=>submit(promotion.from,promotion.to,piece)}><ChessPiece piece={state.colors[state.you]==="white"?piece.toUpperCase():piece}/>{names[piece]}</button>)}</div></ChessDialog>}
    {confirm&&<ChessDialog title="Resign this match?" onClose={()=>setConfirm(null)}><p>Your opponent wins. A rated human match records a loss.</p><button className="mp-btn" disabled={!mp.connected} onClick={()=>{mp.sendAction("RESIGN");setConfirm(null);}}>Confirm resignation</button></ChessDialog>}</>;
}
export function ChessLobby({state,mp}) {
  const host=state.host_id===state.you,[difficulty,setDifficulty]=useState("Normal");
  return <section className="mp-panel"><h3>Chess · two seats</h3><p>Choose color and a per-player clock before starting. Clocks keep running during disconnects; there is no increment.</p>{host?<><label className="mp-label" htmlFor="chess-color">Your color</label><select id="chess-color" value={state.options.host_color} onChange={e=>mp.sendAction("CHANGE_OPTIONS",{host_color:e.target.value})}>{["White","Black","Random"].map(value=><option key={value}>{value}</option>)}</select><label className="mp-label" htmlFor="chess-timer">Time per player</label><select id="chess-timer" value={state.options.timer} onChange={e=>mp.sendAction("CHANGE_OPTIONS",{timer:e.target.value})}>{["No Timer","5 min","10 min","30 min","60 min"].map(value=><option key={value}>{value}</option>)}</select><label className="mp-label" htmlFor="chess-difficulty">Computer difficulty</label><select id="chess-difficulty" value={difficulty} onChange={e=>setDifficulty(e.target.value)}>{["Easy","Normal","Hard"].map(value=><option key={value}>{value}</option>)}</select><button className="mp-btn" disabled={state.players.length>=2} onClick={()=>mp.sendAction("ADD_BOT",{name:`${difficulty} computer`,difficulty})}>Add computer (unrated)</button>{state.players.filter(p=>p.id!==state.host_id).map(player=><button key={player.id} className="mp-btn" onClick={()=>mp.sendAction("REMOVE_PLAYER",{target_id:player.id})}>Remove {player.name}</button>)}<button className="mp-btn mp-primary" disabled={state.players.length!==2} onClick={()=>mp.sendAction("START_GAME")}>Start Chess</button></>:<p role="status">Host chose {state.options.host_color}, {state.options.timer}. Waiting for host.</p>}</section>;
}
export function ChessResults({state}) {
  useEffect(()=>{if(state.rating_record)window.dispatchEvent(new Event("chess-result-saved"));},[state.rating_record?.match_token]);
  return <><h3>{state.winner_id?`${state.players.find(p=>p.id===state.winner_id)?.name} wins`:"Draw"}</h3><p>{state.result_reason}</p>{!state.rating_record?<p role="status">Saving authoritative match result…</p>:state.rated?<ul>{state.rating_record.ratings.map(row=><li key={row.user_id}>{state.players.find(p=>p.id===String(row.user_id))?.name}: {row.before} → {row.after} ({row.delta>=0?"+":""}{row.delta})</li>)}</ul>:<p>Unrated computer game · ratings unchanged.</p>}</>;
}
function ChessProfile() {
  const [revision,setRevision]=useState(0);
  useEffect(()=>{const refresh=()=>setRevision(value=>value+1);window.addEventListener("chess-result-saved",refresh);return()=>window.removeEventListener("chess-result-saved",refresh);},[]);
  const [profile,setProfile]=useState(null),[leaders,setLeaders]=useState([]),[history,setHistory]=useState([]),[error,setError]=useState("");
  useEffect(()=>{
    const controller=new AbortController();
    (async()=>{try{
      setError("");
      const response=await fetch(`${API}/api/v1/multiplayer/chess/leaderboard`,{signal:controller.signal});
      if(controller.signal.aborted)return;
      if(!response.ok)throw new Error("Chess leaderboard unavailable.");
      const leaderboard=await response.json();if(controller.signal.aborted)return;setLeaders(leaderboard.items);
      const own=await fetch(`${API}/api/v1/multiplayer/chess/profile`,{credentials:"include",signal:controller.signal});
      if(controller.signal.aborted)return;
      if(own.status===401)return;
      if(!own.ok)throw new Error("Chess profile unavailable.");const profile=await own.json();if(controller.signal.aborted)return;setProfile(profile);
      const past=await fetch(`${API}/api/v1/multiplayer/chess/history`,{credentials:"include",signal:controller.signal});
      if(controller.signal.aborted)return;
      if(!past.ok)throw new Error("Chess history unavailable.");const history=await past.json();if(controller.signal.aborted)return;setHistory(history.items);
    }catch(error){if(!controller.signal.aborted&&error.name!=="AbortError")setError(error.message);}})();
    return()=>controller.abort();
  },[revision]);
  return <section className="mp-panel"><h2>Chess ratings</h2>{profile?<p>Your rating: {profile.rating} · {profile.games} rated games · {profile.wins} wins / {profile.losses} losses / {profile.draws} draws</p>:<p>Sign in to play. New human players start at 1000. Computer matches are unrated.</p>}{error&&<p role="status">{error}</p>}<ol>{leaders.map((row,i)=><li key={i}>{row.name} · {row.rating} · {row.games} rated games</li>)}</ol>{!!history.length&&<details><summary>Your recent Chess matches</summary><ul>{history.map(row=><li key={row.match_token}>{row.reason} · {row.rated?"rated":"unrated"} · {row.moves.length} moves</li>)}</ul></details>}</section>;
}
export default function Chess(){return <><RoomGame gameKey="chess" lobby={ChessLobby} results={ChessResults} rules={<><p>Click or tap a piece, then a marked legal square. Arrows move focus, Enter selects, Escape clears selection. Pawns may promote to queen, rook, bishop or knight.</p><p>Checkmate, stalemate, insufficient material, fivefold repetition and the 75-move rule finish automatically. Use Claim rule draw for eligible threefold/fifty-move positions. Agreement and resignation are also available. On timeout, an opponent without mating material cannot win.</p><p>The host chooses White, Black or securely random color. Select No Timer or 5/10/30/60 minutes per player, without increment. A dropped connection does not pause the server clock.</p></>}>{(state,mp)=><ChessBoard state={state} mp={mp}/>}</RoomGame><ChessProfile/></>;}
