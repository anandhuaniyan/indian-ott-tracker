import React, {createContext, useContext, useEffect, useLayoutEffect, useRef, useState} from "react";
import {SeatToken, TableIcon} from "./GameVisuals";
import {DeckArt} from "./TableArtwork";
import "./table-motion.css";
import {cardEvents, MOTION} from "./cardEvents";

const EMPTY={tokens:[],chips:[],lines:[],deltas:{},assets:[],flights:[],notices:[],discardTrail:[]};
const EFFECTS=["play","roll","draw","reverse","special","moment","activity","auction","detention"];
const Motion=createContext(EMPTY);
export const useTableMotion=()=>useContext(Motion);
export const sequenceKey=path=>JSON.stringify([path.team,path.cells]);

// Snapshots can combine human and computer actions. Animate only observed public
// changes, never invent intermediate card faces or expose another player's hand.
export function newActivity(before=[],after=[]) {
  for(let n=Math.min(before.length,after.length);n>0;n--) {
    if(before.slice(-n).every((text,i)=>text===after[i])) return after.slice(n);
  }
  return after;
}
export function cityRoute(from,to,jailed=false) {
  const distance=(to-from+40)%40;
  return jailed || distance>12 ? [from,to] : Array.from({length:distance+1},(_,i)=>(from+i)%40);
}
export function describeMoves(before,after) {
  if(!before || !after || before.room_code!==after.room_code || before.you!==after.you || before.state!=="PLAYING" || !["PLAYING","FINISHED"].includes(after.state) || !(after.action_sequence>before.action_sequence) || after.turns<before.turns) return EMPTY;
  const notes=newActivity(before.history,after.history), result={tokens:[],chips:[],lines:[],deltas:{},assets:[]};
  for(const [index,asset] of Object.entries(after.properties || {})) {
    const old=before.properties?.[index];
    const kind=!old?"purchase":old.owner!==asset.owner?"trade":old.buildings!==asset.buildings?(asset.buildings>old.buildings?"develop":"reduce"):old.mortgaged!==asset.mortgaged?(asset.mortgaged?"mortgage":"redeem"):null;
    if(kind) result.assets.push({index:Number(index),kind,signature:JSON.stringify(asset)});
  }
  for(const player of after.players || []) {
    const id=player.id, from=before.positions?.[id], to=after.positions?.[id];
    if(Number.isInteger(from)&&Number.isInteger(to)&&from!==to&&!after.bankrupt?.includes(id)) {
      const jailed=after.jail_turns?.[id]>0,distance=(30-from+40)%40;
      // Batched AI turns can replace last_dice. Use this seat's public roll note.
      const landedOnJail=jailed&&distance>=2&&distance<=12&&(after.players || []).filter(p=>p.name===player.name).length===1&&notes.includes(`${player.name} rolled ${distance}: Go To Jail.`);
      result.tokens.push({id,route:landedOnJail?[...cityRoute(from,30),to]:cityRoute(from,to,jailed)});
    }
    const old=before.balances?.[id] ?? before.hand_sizes?.[id], next=after.balances?.[id] ?? after.hand_sizes?.[id];
    if(Number.isFinite(old)&&Number.isFinite(next)&&old!==next) result.deltas[id]={value:next-old,cash:!!after.balances};
  }
  if(Array.isArray(after.board?.[0])) after.board.forEach((row,y)=>row.forEach((cell,x)=>{
    const old=before.board?.[y]?.[x];
    if(cell!=="FREE"&&old&&old!=="FREE"&&old.chip!==cell.chip) result.chips.push({x,y,from:old.chip,to:cell.chip});
  }));
  const oldPaths=new Set((before.sequence_paths || []).map(sequenceKey));
  result.lines=(after.sequence_paths || []).filter(path=>!oldPaths.has(sequenceKey(path))).map(sequenceKey);
  const top=after.top_card;
  result.play=!!top&&(JSON.stringify(before.top_card)!==JSON.stringify(top)||notes.some(note=>note.endsWith(` played ${top.color} ${top.value}.`)));
  result.draw=after.deck_count<before.deck_count&&Object.values(result.deltas).some(delta=>!delta.cash&&delta.value>0);
  result.reverse=before.direction!==after.direction&&after.direction!==undefined;
  result.special=notes.some(note=>note.endsWith(" blocked the penalty."))?"shield":notes.some(note=>note.endsWith(" reflected the penalty."))?"mirror":notes.some(note=>note.includes(" swapped hands with "))?"swap":null;
  result.roll=!!after.last_dice&&(result.tokens.length>0||JSON.stringify(before.last_dice)!==JSON.stringify(after.last_dice)||notes.some(note=>note.includes(" rolled ")||note.endsWith(" remains in detention.")));
  result.turn=before.current_turn!==after.current_turn?after.current_turn:null;
  result.activity=notes.length?notes:null;
  result.auction=after.auction_state&&JSON.stringify(before.auction_state)!==JSON.stringify(after.auction_state)?{bid:after.auction_state.current_bid,bidder:after.auction_state.highest_bidder}:null;
  result.detention=(after.players || []).flatMap(p=>{
    const old=before.jail_turns?.[p.id] || 0,next=after.jail_turns?.[p.id] || 0;
    return !old&&next?[{id:p.id,label:"SENT TO DETENTION"}]:old&&!next?[{id:p.id,label:"RELEASED FROM DETENTION"}]:[];
  });
  if(!result.detention.length) result.detention=null;
  const asset=result.assets.at(-1);
  result.moment=after.state==="FINISHED"?{icon:"trophy",label:"Match complete"}:asset?{icon:asset.kind==="develop"?"hammer":"city",label:({purchase:"District acquired",trade:"Ownership transferred",develop:"Construction complete",reduce:"Buildings sold",mortgage:"Deed mortgaged",redeem:"Deed restored"})[asset.kind]}:result.lines.length?{icon:"trophy",label:"Sequence complete"}:result.special?{icon:result.special,label:({shield:"Penalty blocked",mirror:"Penalty reflected",swap:"Hands exchanged"})[result.special]}:result.reverse?{icon:"reverse",label:"Direction reversed"}:result.play?{icon:"cards",label:"Card played"}:result.draw?{icon:"cards",label:"Cards drawn"}:result.chips.length?{icon:"spark",label:result.chips.at(-1).to===null?"Chip removed":"Chip placed"}:result.roll?{icon:"city",label:"Dice rolled"}:before.state_subphase!==after.state_subphase&&after.state_subphase==="AUCTION"?{icon:"coin",label:"Auction opened"}:null;
  return result;
}

export function TableMotionProvider({state,connected,effects,children}) {
  const previous=useRef(null), active=useRef(null), [cue,setCue]=useState(null), [discardTrail,setDiscardTrail]=useState([]);
  const [reduced,setReduced]=useState(()=>window.matchMedia?.("(prefers-reduced-motion: reduce)").matches ?? false);
  useEffect(()=>{
    const query=window.matchMedia?.("(prefers-reduced-motion: reduce)");
    if(!query) return;
    const changed=()=>setReduced(query.matches);
    changed();query.addEventListener?.("change",changed);
    return ()=>query.removeEventListener?.("change",changed);
  },[]);
  const enabled=effects&&!reduced&&connected;
  useLayoutEffect(()=>{
    const before=previous.current;
    previous.current=connected?state:null;
    const cards=cardEvents(before,state);
    setDiscardTrail(old=>{
      if(!connected||!before||before.room_code!==state?.room_code||before.you!==state?.you||state?.state==="LOBBY") return old.length?[]:old;
      if(!cards.played.length) return state.deck_count>before.deck_count&&old.length?[]:old;
      const trail=state.deck_count>before.deck_count?[]:[...old,...(before.top_card?[before.top_card]:[])];
      trail.push(...cards.played);if(JSON.stringify(trail.at(-1))===JSON.stringify(state.top_card)) trail.pop();
      return trail.slice(-3);
    });
    if(!enabled) {active.current=null;setCue(null);return;}
    let moves=describeMoves(before,state);
    if(moves===EMPTY&&cards.flights.length) moves={...EMPTY};
    if(moves===EMPTY&&before&&state&&before.room_code===state.room_code&&before.you===state.you&&before.state==="PLAYING"&&["PLAYING","FINISHED"].includes(state.state)&&state.action_sequence===before.action_sequence) moves={tokens:[],chips:[],lines:[],deltas:{},assets:[]};
    if(moves===EMPTY) {active.current=null;setCue(null);return;}
    const now=Date.now(), old=active.current?.moves;
    // Each effect owns its deadline and identity. A rapid bot purchase must not
    // restart or erase the roll that just happened. New moves replace old ones.
    const tag=event=>({...event,revision:state.action_sequence,until:now+1400});
    moves.flights=cards.flights.slice(-48).map((event,i)=>({...event,id:`${state.action_sequence}:${i}`,revision:state.action_sequence,until:now+MOTION.lifetime}));
    moves.notices=cards.notices.slice(-3).map((event,i)=>({...event,id:`${state.action_sequence}:notice:${i}`,until:now+2200}));
    moves.flights=[...(old?.flights || []).filter(flight=>flight.until>now),...moves.flights].slice(-48);
    if(!moves.notices.length) moves.notices=(old?.notices || []).filter(n=>n.until>now);
    moves.tokens=moves.tokens.map(tag);
    moves.chips=moves.chips.map(tag);
    moves.assets=moves.assets.map(tag);
    for(const asset of old?.assets || []) if(asset.until>now&&JSON.stringify(state.properties?.[asset.index])===asset.signature&&!moves.assets.some(next=>next.index===asset.index)) moves.assets.push(asset);
    for(const move of old?.tokens || []) if(move.until>now&&!state.bankrupt?.includes(move.id)&&state.positions?.[move.id]===move.route.at(-1)&&!moves.tokens.some(next=>next.id===move.id)) moves.tokens.push(move);
    for(const chip of old?.chips || []) if(chip.until>now&&state.board?.[chip.y]?.[chip.x]?.chip===chip.to&&!moves.chips.some(next=>next.x===chip.x&&next.y===chip.y)) moves.chips.push(chip);
    for(const kind of EFFECTS) {
      if(moves[kind]) {moves[`${kind}Revision`]=state.action_sequence;moves[`${kind}Until`]=now+1400;}
      else if(old?.[kind]&&old[`${kind}Until`]>now) {moves[kind]=old[kind];moves[`${kind}Revision`]=old[`${kind}Revision`];moves[`${kind}Until`]=old[`${kind}Until`];}
    }
    moves.deltas=Object.fromEntries(Object.entries(moves.deltas).map(([id,delta])=>[id,tag(delta)]));
    active.current={snapshot:state,moves,revision:state.action_sequence};setCue(active.current);
    let timeout;
    const expire=()=>{
      const time=Date.now(), remaining={...active.current.moves};
      remaining.tokens=remaining.tokens.filter(move=>move.until>time);
      remaining.chips=remaining.chips.filter(chip=>chip.until>time);
      remaining.assets=remaining.assets.filter(asset=>asset.until>time);
      remaining.flights=remaining.flights.filter(event=>event.until>time);
      remaining.notices=remaining.notices.filter(event=>event.until>time);
      remaining.deltas=Object.fromEntries(Object.entries(remaining.deltas).filter(([,delta])=>delta.until>time));
      for(const kind of EFFECTS) if(remaining[`${kind}Until`]<=time) remaining[kind]=false;
      if(time>=now+1400) {remaining.lines=[];remaining.turn=null;}
      if(!remaining.tokens.length&&!remaining.chips.length&&!remaining.assets.length&&!remaining.flights.length&&!remaining.notices.length&&!remaining.lines.length&&!Object.keys(remaining.deltas).length&&!remaining.turn&&!EFFECTS.some(kind=>remaining[kind])) {active.current=null;setCue(null);return;}
      active.current={...active.current,moves:remaining};setCue(active.current);
      schedule();
    };
    const schedule=()=>{
      const live=active.current.moves;
      const deadlines=[...live.tokens,...live.chips,...live.assets,...live.flights,...live.notices,...Object.values(live.deltas)].map(event=>event.until);
      for(const kind of EFFECTS) if(live[kind]) deadlines.push(live[`${kind}Until`]);
      if(live.lines.length||live.turn) deadlines.push(now+1400);
      if(deadlines.length) timeout=setTimeout(expire,Math.max(1,Math.min(...deadlines)-Date.now()));
    };
    schedule();
    return ()=>clearTimeout(timeout);
  },[state,connected,enabled]);
  // A newer snapshot immediately invalidates the old decoration, even before effects run.
  const value=enabled&&cue?.snapshot===state?{...cue.moves,revision:cue.revision,enabled,discardTrail}:{...EMPTY,enabled,discardTrail};
  return <Motion.Provider value={value}>{children}</Motion.Provider>;
}

export function MoveDelta({id}) {
  const motion=useTableMotion(), delta=motion.deltas[id];
  return delta?<span key={delta.revision} className={`mp-move-delta${delta.value>0?" is-positive":""}`} aria-hidden="true">{delta.value>0?"+":"−"}{delta.cash?"$":""}{Math.abs(delta.value)}{delta.cash?"":Math.abs(delta.value)===1?" card":" cards"}</span>:null;
}

export function tokenKeyframes(points) {
  const frames=[{transform:`translate(${points[0][0]}px, ${points[0][1]}px)`,offset:0}];
  for(let i=1;i<points.length;i++) {
    const [x,y]=points[i], [a,b]=points[i-1], steps=points.length-1;
    frames.push({transform:`translate(${(a+x)/2}px, ${(b+y)/2-7}px) rotate(${i%2?4:-4}deg) scale(1.06)`,offset:(i-.5)/steps});
    frames.push({transform:`translate(${x}px, ${y}px)`,offset:i/steps});
  }
  return frames;
}
export function boardRouteGeometry(bounds, width, height, rects) {
  const scaleX=width / (bounds.width || width), scaleY=height / (bounds.height || height);
  return {width,height,points:rects.map(rect=>[(rect.left-bounds.left+rect.width/2)*scaleX,(rect.top-bounds.top+rect.height/2)*scaleY])};
}
function TravellingToken({move,seat}) {
  const ref=useRef(null), [geometry,setGeometry]=useState(null);
  useLayoutEffect(()=>{
    const element=ref.current, board=element.closest(".mp-estate-board"), bounds=element.getBoundingClientRect();
    const width=element.clientWidth || bounds.width || 780, height=element.clientHeight || bounds.height || 780;
    const rects=move.route.map(index=>board.querySelector(`.mp-pos-${index}`).getBoundingClientRect());
    setGeometry(boardRouteGeometry(bounds,width,height,rects));
  },[move]);
  useEffect(()=>{
    if(!geometry) return;
    const frames=tokenKeyframes(geometry.points);
    const animation=ref.current.querySelector(".mp-moving-piece")?.animate?.(frames,{duration:1000,easing:"linear"});
    return ()=>animation?.cancel();
  },[geometry]);
  const last=geometry?.points.at(-1) || [0,0];
  return <svg ref={ref} className={`mp-token-route mp-seat-${seat}`} viewBox={geometry?`0 0 ${geometry.width} ${geometry.height}`:undefined} aria-hidden="true" focusable="false">
    {geometry&&<><polyline className="mp-route-line" points={geometry.points.map(point=>point.join(",")).join(" ")}/><g transform={`translate(${last[0]} ${last[1]})`}><circle className="mp-land-ring" r="17"/><circle className="mp-land-ring" r="23"/></g><g className="mp-moving-piece" transform={`translate(${last[0]} ${last[1]})`}><circle className="mp-travel-halo" r="17"/><svg x="-16" y="-16" width="32" height="32" viewBox="0 0 32 32"><SeatToken seat={seat}/></svg></g></>}
  </svg>;
}
export function CityMovement({players}) {
  const motion=useTableMotion();
  return motion.tokens.map(move=><TravellingToken key={`${move.revision}-${move.id}`} move={move} seat={players.findIndex(player=>player.id===move.id)}/>);
}
export function CardImpact({draw=false,chaos=false}) {
  const motion=useTableMotion();
  if(draw) return motion.draw?<span key={`draw-${motion.drawRevision}`} className="mp-draw-flight" aria-hidden="true"><DeckArt chaos={chaos}/></span>:null;
  return (motion.play||motion.special)?<span key={`impact-${motion.special?motion.specialRevision:motion.playRevision}`} className={`mp-card-impact${motion.special?` mp-impact-${motion.special}`:""}`} aria-hidden="true">{motion.special?<><TableIcon kind={motion.special}/><b>{motion.special==="shield"?"BLOCKED":motion.special==="mirror"?"REFLECTED":"HAND SWAP"}</b></>:<i/>}</span>:null;
}
