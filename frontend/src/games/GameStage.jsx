import React, {useId, useState} from "react";
import {CardFace, ChipArt, DistrictScene, TokenSculpture} from "./TableArtwork";
import {TableIcon} from "./GameVisuals";
import {useTableMotion} from "./TableMotion";

export function seatingOrder(state) {
  const players=state.players.filter(p=>!state.bankrupt?.includes(p.id));
  const index=players.findIndex(p=>p.id===state.current_turn);
  if(index<0) return players;
  return Array.from({length:players.length},(_,i)=>players[(index+i*(state.direction===-1?-1:1)+players.length)%players.length]);
}

export function TurnTrack({state}) {
  const motion=useTableMotion(), ordered=seatingOrder(state), next=ordered[1]?.id;
  return <section className="mp-stage-track" aria-label="Turn order"><details><summary className="mp-track-title"><span><TableIcon kind="reverse"/>Turn flow</span><span className={`mp-stage-moment${motion.assets?.length?" is-asset-moment":""}`} key={motion.momentRevision || "quiet"}><TableIcon kind={motion.moment?.icon || "spark"}/>{motion.moment?.label || (state.state==="FINISHED"?"Final table":"Live table")}</span><TableIcon kind="chevron"/></summary><ol>{state.players.map((p,i)=><li key={p.id} className={`mp-track-seat mp-seat-${i}${p.id===state.current_turn&&state.state!=="FINISHED"?" is-current":""}${state.bankrupt?.includes(p.id)?" is-out":""}`}><span className="mp-track-piece" aria-hidden="true"><TokenSculpture seat={i}/></span><div><strong>{p.name}</strong><small>{state.state==="FINISHED"?(p.id===state.winner_id?"Champion":"Match complete"):state.bankrupt?.includes(p.id)?"Bankrupt":p.id===state.current_turn?"Playing now":p.id===next?"Next in seating order":"At the table"}</small></div>{p.id===state.current_turn&&state.state!=="FINISHED"&&<TableIcon kind="flag"/>}</li>)}</ol><p>Actions, skips and auctions can change who plays next.</p></details></section>;
}

export function OpponentFan({count,chaos=false}) {
  const visible=Math.min(5,Math.max(0,Number(count)||0));
  return <span className={`mp-opponent-fan${chaos?" is-chaos":""}`} aria-hidden="true">{Array.from({length:visible},(_,i)=><svg key={i} className={`mp-fan-card mp-fan-card-${i}`} viewBox="0 0 30 44"><rect x="1" y="1" width="28" height="42" rx="4" fill="currentColor" stroke="#e4d1a8"/><path d="m15 9 9 13-9 13-9-13Z" fill="none" stroke="#e4d1a8"/><path d="m15 15 2 5 5 2-5 2-2 5-2-5-5-2 5-2Z" fill="#e4d1a8"/></svg>)}</span>;
}

export function EntryScene({gameKey}) {
  if(gameKey==="property-empire") return <div className="mp-entry-scene mp-entry-city" aria-hidden="true"><img src="/games/multiplayer/property-city-v2.png" width="1254" height="1254" alt=""/><div className="mp-entry-districts">{["property","transport","utility"].map(type=><DistrictScene key={type} type={type}/>)}</div><span>YOUR CITY. YOUR STRATEGY.</span></div>;
  if(gameKey==="five-lines") return <div className="mp-entry-scene mp-entry-sequence" aria-hidden="true"><div className="mp-demo-board">{Array.from({length:16},(_,i)=><span key={i} className={i%5===0?"is-demo-line":""}>{i%5===0?<ChipArt team={0}/>:<TableIcon kind={i%3===0?"spark":"cards"}/>}</span>)}</div><div className="mp-demo-line"/><span>FIND THE LINE. OWN THE BOARD.</span></div>;
  return <div className={`mp-entry-scene mp-entry-cards${gameKey==="reverse-chaos"?" is-chaos":""}`} aria-hidden="true">{[{color:"Blue",value:"9"},{color:"Red",value:gameKey==="reverse-chaos"?"Reverse Draw Two":"Reverse"},{color:"Wild",value:"Wild"}].map((card,i)=><div key={i} className={`mp-demo-card mp-card-${card.color.toLowerCase()}`}><CardFace card={card}/></div>)}<span>{gameKey==="reverse-chaos"?"TURN THE TABLES.":"EVERY CARD COUNTS."}</span></div>;
}

export function DevelopmentMeter({level}) {
  const built=Math.max(0,Math.min(5,Number(level)||0));
  return <div className="mp-development" aria-label={`Development: ${built} of 5 buildings`}><div><span>Development</span><strong>{built===5?"Landmark":`${built} / 5 buildings`}</strong></div><div className="mp-development-track" aria-hidden="true">{Array.from({length:5},(_,i)=><span key={i} className={i<built?"is-built":""}><svg viewBox="0 0 32 32"><path d={i===4?"M7 28V10l9-7 9 7v18ZM12 10v5m8-5v5m-8 5v4m8-4v4":"M5 28V14l11-9 11 9v14ZM12 28v-9h8v9"} fill="none" stroke="currentColor" strokeWidth="2"/></svg></span>)}</div></div>;
}

export function OwnershipSeal({owner,seat,mortgaged}) {
  return <div className={`mp-ownership-seal mp-seat-${seat}${mortgaged?" is-mortgage":""}`}><span aria-hidden="true"><TokenSculpture seat={seat}/></span><div><small>{mortgaged?"MORTGAGED DEED":"REGISTERED OWNER"}</small><strong>{owner}</strong></div><TableIcon kind="shield"/></div>;
}

export function TeamProgress({team,completed,required}) {
  return <span className={`mp-team-progress mp-team-${team}`}><span className="mp-team-medallion" aria-hidden="true"><ChipArt team={team}/></span><span><strong>Team {Number(team)+1} · {completed}/{required} lines</strong><span className="mp-line-medals" aria-hidden="true">{Array.from({length:required},(_,i)=><svg key={i} className={i<completed?"is-complete":""} viewBox="0 0 92 20"><path d="M10 10h72" stroke="currentColor" strokeWidth="2"/>{[10,28,46,64,82].map(x=><circle key={x} cx={x} cy="10" r="6" fill={i<completed?"currentColor":"#102436"} stroke="currentColor" strokeWidth="2"/>)}</svg>)}</span></span></span>;
}

const STANDARD=[
  ["Skip","Red","Skip the next player."],
  ["Reverse","Blue","Change direction. With two players, play again."],
  ["Draw Two","Green","The next player draws two and skips their turn."],
  ["Wild","Wild","Choose the next colour."],
  ["Wild Draw Four","Wild","Choose a colour. The next player can accept four or challenge."],
];
const CHAOS=[
  ["Reverse Draw Two","Yellow","Reverse direction and open a two-card counter window."],
  ["Reverse Skip","Red","Reverse direction and skip the next player."],
  ["Shield","Green","Block a pending penalty, or play as a colour match."],
  ["Mirror","Blue","Reflect a pending penalty, or play as a colour match."],
  ["NO-U","Wild","Reflect a pending penalty; an ordinary wild play chooses a colour."],
  ["Swap Hands","Wild","Exchange your hand with a player you choose."],
  ["Wild Power Reverse","Wild","Choose a colour, reverse direction and play again."],
];
export function CardGuide({chaos}) {
  const [open,setOpen]=useState(false);
  return <details className="mp-card-guide" open={open} onToggle={e=>setOpen(e.currentTarget.open)}><summary><TableIcon kind="cards"/>Action card guide</summary>{open&&<><div className="mp-guide-grid">{[...STANDARD,...(chaos?CHAOS:[])].map(([value,color,description])=><article key={value}><div className={`mp-guide-card mp-card-${color.toLowerCase()}`} aria-hidden="true"><CardFace card={{value,color}}/></div><div><h4>{value}</h4><p>{description}</p></div></article>)}</div><p className="mp-muted">Examples, not cards in your hand. Legal actions are always determined by the table.</p></>}</details>;
}

export function ChampionshipCrest() {
  const id=useId();
  return <svg className="mp-championship-crest" viewBox="0 0 240 190" aria-hidden="true" focusable="false"><defs><linearGradient id={`${id}-gold`} x2="1" y2="1"><stop stopColor="#fff2be"/><stop offset=".35" stopColor="#efc77b"/><stop offset=".7" stopColor="#a57639"/><stop offset="1" stopColor="#ffe7ac"/></linearGradient></defs><circle cx="120" cy="86" r="71" fill="#102336" stroke="#e6c18a"/><circle cx="120" cy="86" r="64" fill="none" stroke="#ac8c59" strokeDasharray="1 7"/>{[0,1,2,3,4,5].map(i=><g key={i} fill={`url(#${id}-gold)`}><path d={`M${55-i*2} ${124-i*14}q-22-14-17-27 20 5 17 27Z`}/><path d={`M${185+i*2} ${124-i*14}q22-14 17-27-20 5-17 27Z`}/></g>)}<path d="M84 45h72v40c0 45-72 45-72 0ZM84 57H65v20c0 20 14 25 26 25M156 57h19v20c0 20-14 25-26 25M120 119v23M99 143h42v10H99Z" fill={`url(#${id}-gold)`} stroke="#f9df9f" strokeWidth="2"/><path d="m120 60 6 14 16 2-12 11 3 16-13-8-13 8 3-16-12-11 16-2Z" fill="#263d4c"/><path d="M62 149h116l-9 13 9 13H62l9-13Z" fill="#d8b476" stroke="#fff0b8"/><text x="120" y="166" textAnchor="middle" fill="#132738" fontSize="11" fontWeight="850" letterSpacing="2">CHAMPION</text></svg>;
}
