import React, { useEffect, useState } from "react";
import RoomGame, { Dialog, PlayerStrip } from "./RoomGame";
import {CardImpact, useTableMotion} from "./TableMotion";
import {CardFace, DeckArt} from "./TableArtwork";
import {identifyCards, useHandMotion} from "./useHandMotion";
import {TableIcon} from "./GameVisuals";
import {CardGuide} from "./GameStage";
import {CardCues,CardJourney,DiscardTrail} from "./CardJourney";

const COLORS=["Red","Blue","Green","Yellow"];
export function PlayingCard({card,onClick,disabled,selected,cardKey}) {
  const props={className:`mp-card mp-card-${card.color.toLowerCase()}${selected?" is-selected":""}`,"data-card-key":cardKey};
  return onClick?<button {...props} disabled={disabled} aria-label={`Play ${card.color} ${card.value}`} onClick={onClick}><CardFace card={card}/></button>:<div {...props} role="img" aria-label={`${card.color} ${card.value}`}><CardFace card={card}/></div>;
}

function Table({ state, mp, chaos }) {
  const motion=useTableMotion();
  const [choice,setChoice]=useState(null), [color,setColor]=useState("Red"), [target,setTarget]=useState("");
  const [sort,setSort]=useState("deal");
  useEffect(()=>setChoice(null),[state.action_sequence]);
  const hand=state.hand || [], mine=state.current_turn===state.you;
  const ordered=identifyCards(hand).sort((a,b)=>sort==="colour"?COLORS.indexOf(a.card.color)-COLORS.indexOf(b.card.color)||a.card.value.localeCompare(b.card.value,undefined,{numeric:true}):sort==="playable"?Number(state.playable_indices?.includes(b.index))-Number(state.playable_indices?.includes(a.index)):0);
  const handMotion=useHandMotion(ordered.map(item=>item.key).join("|"));
  const penalty=state.pending_penalty, challenge=state.challenge_state;
  const canAct=mine && !penalty && !challenge;
  const pending=state.last_card_pending;
  const turnNumber=Math.min(state.turns+(state.state==="FINISHED"?0:1),200);
  function play(card,index) {
    if (card.color==="Wild") {setChoice(index);setColor("Red");setTarget(state.players.find(p=>p.id!==state.you)?.id || "");}
    else mp.sendAction("PLAY_CARD",{card_index:index});
  }
  return <><PlayerStrip state={state} chaos={chaos}/><div className={`mp-card-table mp-kinetic-table${chaos?" mp-chaos-arena":""}`}><CardCues/><div className="mp-table-aura" aria-hidden="true"/><div className="mp-table-corners" aria-hidden="true">{[0,1,2,3].map(i=><i key={i}/>)}</div><div className="mp-table-inscription" aria-hidden="true">{chaos?"REVERSE / CHAOS":"COLOR / CLASH"}</div><div className="mp-deck-side"><button className="mp-deck" data-motion-deck="" aria-label="Draw one card and end turn" disabled={!canAct} onClick={()=>mp.sendAction("DRAW")}><DeckArt chaos={chaos}/><strong>DRAW</strong><small>{state.deck_count} in deck</small></button>{motion.draw&&<div className="mp-deal-origin"><CardImpact draw chaos={chaos}/></div>}<p>Draw one · end turn</p></div><div className="mp-discard"><DiscardTrail/><div className="mp-discard-stack" aria-hidden="true"/>{state.top_card && <div data-motion-discard="" className={`mp-discard-arrival${motion.play?" is-playing":""}`} key={motion.play?motion.playRevision:"still"}><PlayingCard card={state.top_card}/></div>}<div className="mp-impact-origin"><CardImpact/></div><span key={state.current_color} className={`mp-color-badge${motion.notices.some(n=>n.color===state.current_color)?" is-colour-changing":""} mp-color-${state.current_color?.toLowerCase()}`}>{state.current_color}</span></div><div className={`mp-direction${motion.reverse?" is-sweeping":""}`} key={`direction-${motion.reverseRevision || "still"}`}><div className={`mp-direction-wheel${state.direction===-1?" is-reversed":""}${motion.reverse?" is-turning":""}`}><TableIcon kind="reverse"/></div><strong>{state.direction===1?"Clockwise":"Anticlockwise"}</strong><small>Turn {turnNumber} / 200</small></div></div>
    {challenge && <section className="mp-action-notice mp-counter-frame is-counter-arriving"><TableIcon kind="cards"/><div><h3>Wild draw four</h3>{challenge.challenger_player===state.you?<><p>Accept four and skip your turn, or challenge. A failed challenge costs six; a successful challenge lets you play.</p><button className="mp-btn" onClick={()=>mp.sendAction("ACCEPT_WDF")}>Accept +4</button><button className="mp-btn mp-primary" onClick={()=>mp.sendAction("CHALLENGE_WDF")}>Challenge</button></>:<p>Waiting for {state.players.find(p=>p.id===challenge.challenger_player)?.name} to respond.</p>}</div></section>}
    {penalty && <section key={`penalty-${penalty.source}-${penalty.target}-${penalty.amount}`} className="mp-action-notice mp-counter-frame is-counter-arriving"><TableIcon kind="shield"/><div><h3>Counter window · +{penalty.amount}</h3>{penalty.target===state.you?<><p>Use a Shield to block, or a Mirror / NO-U to reflect. Otherwise accept the penalty.</p><button className="mp-btn" onClick={()=>mp.sendAction("ACCEPT_PENALTY")}>Accept +{penalty.amount}</button>{[["Shield","PLAY_SHIELD"],["Mirror","PLAY_MIRROR"],["NO-U","PLAY_NO_U"]].filter(([v])=>hand.some(c=>c.value===v)).map(([v,a])=><button key={v} className="mp-btn mp-primary" onClick={()=>mp.sendAction(a,{declared_color:state.current_color})}>Use {v}</button>)}</>:<p>Waiting for {state.players.find(p=>p.id===penalty.target)?.name} to counter.</p>}</div></section>}
    <section className="mp-hand-area"><div className="mp-section-title"><div><p className="mp-eyebrow">YOUR HAND · {hand.length} CARDS</p><h3>{canAct?"Bright cards are playable.":"Plan your next move."}</h3></div><label className="mp-hand-sort">Hand order<select value={sort} onChange={e=>setSort(e.target.value)}><option value="deal">Deal order</option><option value="colour">Colour & value</option><option value="playable">Playable first</option></select></label>{pending && <button className="mp-btn mp-primary" onClick={()=>mp.sendAction(pending.player_id===state.you?"CALL_LAST_CARD":"CATCH_LAST_CARD")}>{pending.player_id===state.you?"Call last card":"Catch missed call (+2)"}</button>}</div><div className="mp-hand" data-motion-hand="" ref={handMotion}>{ordered.map(({card:c,index:i,key})=><PlayingCard key={key} cardKey={key} card={c} onClick={()=>play(c,i)} disabled={!canAct || !state.playable_indices?.includes(i)} selected={state.playable_indices?.includes(i) && canAct}/>)}</div></section>
    <CardJourney state={state} chaos={chaos}/><CardGuide chaos={chaos}/>
    {choice!==null && <Dialog title="Choose your wild play" onClose={()=>setChoice(null)}>{hand[choice]&&<div className="mp-wild-preview"><PlayingCard card={hand[choice]}/><div><strong>{hand[choice].value}</strong><p>Choose {color.toLowerCase()} for the next play. Your move is sent only when you confirm.</p></div></div>}<fieldset><legend>Next colour</legend><div className="mp-color-options">{COLORS.map(c=><button key={c} className={`mp-btn mp-color-${c.toLowerCase()}`} aria-pressed={color===c} onClick={()=>setColor(c)}>{c}</button>)}</div></fieldset>{hand[choice]?.value==="Swap Hands" && <><label className="mp-label" htmlFor="mp-swap-target">Swap hands with</label><select id="mp-swap-target" value={target} onChange={e=>setTarget(e.target.value)}>{state.players.filter(p=>p.id!==state.you).map(p=><option key={p.id} value={p.id}>{p.name} · {state.hand_sizes[p.id]} cards</option>)}</select></>}<button className="mp-btn mp-primary" onClick={()=>{mp.sendAction("PLAY_CARD",{card_index:choice,declared_color:color,target_id:target});setChoice(null);}}>Play wild card</button></Dialog>}
  </>;
}

export default function CardTable({ chaos=false }) {
  return <RoomGame gameKey={chaos?"reverse-chaos":"color-clash"} rules={<><p>Match the active colour or the top card’s value. Wild cards choose the next colour. Drawing one card ends your turn. Skip and Draw Two skip the next player; a two-player Reverse gives you another turn.</p><p>When you have one card left, call last card before another player catches you (+2). Wild Draw Four can be challenged: if its player held the previous colour, they draw four; otherwise you draw six. Empty your hand to win. At 200 turns the smallest hand wins; ties use seating order.</p>{chaos && <p>Reverse Draw Two opens a counter window. Shield blocks it; Mirror and NO-U reflect it. Swap Hands exchanges your whole hand with a chosen player. Power Reverse changes direction and lets you play again. Shield and Mirror can also be played as ordinary colour-matching cards.</p>}</>}>{(state,mp)=><Table state={state} mp={mp} chaos={chaos}/>}</RoomGame>;
}
