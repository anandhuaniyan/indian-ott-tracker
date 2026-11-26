import React,{useEffect,useLayoutEffect,useRef,useState} from "react";
import {CardFace,DeckArt} from "./TableArtwork";
import {TableIcon} from "./GameVisuals";
import {useTableMotion} from "./TableMotion";
import {identifyCards} from "./cardIdentity";
import {MOTION} from "./cardEvents";

const centre=element=>{if(!element)return null;const r=element.getBoundingClientRect();return {x:r.left+r.width/2,y:r.top+r.height/2};};
function anchors(root) {
  return {deck:centre(root.querySelector("[data-motion-deck]")),discard:centre(root.querySelector("[data-motion-discard]")),hand:centre(root.querySelector("[data-motion-hand]")),
    seats:new Map([...root.querySelectorAll("[data-player-id]")].map(n=>[n.dataset.playerId,centre(n)])),cards:new Map([...root.querySelectorAll("[data-motion-hand] [data-card-key]")].map(n=>[n.dataset.cardKey,centre(n)]))};
}
export function flightPath(from,to,width,height,kind="play") {
  if(!from||!to)return null;
  const bound=p=>({x:Math.max(42,Math.min(width-42,p.x)),y:Math.max(62,Math.min(height-62,p.y))});
  const a=bound(from),b=bound(to),edge=Math.abs(b.x-to.x)>1||Math.abs(b.y-to.y)>1;
  return {edge,frames:[{transform:`translate(${a.x-36}px,${a.y-54}px) rotate(${kind==="play"?-6:3}deg) scale(.94)`,opacity:.25},
    {transform:`translate(${(a.x+b.x)/2-36}px,${(a.y+b.y)/2-72}px) rotate(2deg) scale(1)`,opacity:1,offset:.48},
    {transform:`translate(${b.x-36}px,${b.y-54}px) rotate(0deg) scale(${kind==="play"?1:.8})`,opacity:0.95}]};
}
function Travel({plan,chaos}) {
  const ref=useRef(null);
  useLayoutEffect(()=>{
    const element=ref.current,flight=element.animate?.(plan.path.frames,{duration:plan.duration,delay:plan.delay,easing:MOTION.easing,fill:"both"});
    if(!flight){element.hidden=true;return;}
    flight.onfinish=()=>{element.hidden=true;};
    const body=element.querySelector(".mp-flight-body"),flip=plan.card&&body?.animate?.([{transform:`rotateY(${plan.startFace?180:0}deg)`},{transform:"rotateY(180deg)"}],{duration:plan.duration,delay:plan.delay,easing:MOTION.easing,fill:"both"});
    return ()=>{flight.onfinish=null;flight.cancel();flip?.cancel();};
  },[plan]);
  const penalty=["reflect","penalty"].includes(plan.kind);
  return <span ref={ref} className={`mp-travelling-card${penalty?" mp-penalty-flight":""} mp-card-${plan.card?.color?.toLowerCase() || "wild"}`} data-flight-kind={plan.kind} data-flight-player={plan.playerId || plan.fromPlayer} aria-hidden="true">
    {penalty?<><TableIcon kind="reverse"/><strong>+{plan.amount}</strong><small>{plan.kind==="reflect"?"REFLECTED":"PENALTY"}</small></>:<span className="mp-flight-body"><span className="mp-flight-back"><DeckArt chaos={chaos}/></span>{plan.card&&<span className="mp-flight-front"><CardFace card={plan.card}/></span>}</span>}
    {plan.path.edge&&<small className="mp-flight-edge">{penalty?"TO SEAT":plan.kind==="play"?"TO DISCARD":"TO HAND"}</small>}
  </span>;
}
export function CardJourney({state,chaos}) {
  const motion=useTableMotion(),ref=useRef(null),geometry=useRef(null),identityRef=useRef(""),prior=useRef(null),captured=useRef(null),seen=useRef(new Set()),cache=useRef(new Map()),[plans,setPlans]=useState([]);
  useEffect(()=>{
    const root=ref.current.closest(".mp-root");
    const capture=()=>{captured.current={revision:state.action_sequence,geometry:anchors(root)};};
    root.addEventListener("click",capture,true);
    return ()=>root.removeEventListener("click",capture,true);
  },[state.action_sequence]);
  useEffect(()=>{
    const cancel=()=>{geometry.current=null;prior.current=null;captured.current=null;setPlans([]);cache.current.clear();};
    window.addEventListener("resize",cancel);window.addEventListener("scroll",cancel,true);
    return ()=>{window.removeEventListener("resize",cancel);window.removeEventListener("scroll",cancel,true);};
  },[]);
  useLayoutEffect(()=>{
    const root=ref.current.closest(".mp-root"),now=anchors(root),identity=`${state.room_code}:${state.you}`;
    if(identityRef.current!==identity){identityRef.current=identity;prior.current=null;cache.current.clear();seen.current.clear();}
    else if(geometry.current&&geometry.current.revision!==state.action_sequence) prior.current=geometry.current.points;
    geometry.current={identity,revision:state.action_sequence,points:now};
    if(!motion.enabled){setPlans([]);cache.current.clear();for(const event of motion.flights)seen.current.add(event.id);return;}
    const ownCards=identifyCards(state.hand || []),fresh=motion.flights.filter(f=>!seen.current.has(f.id)).sort((a,b)=>a.revision-b.revision);
    let dealt=0,action=0;
    const dealing=fresh.some(f=>f.kind==="deal"),dealCount=fresh.filter(f=>f.kind==="deal").length;
    for(const event of fresh) {
      seen.current.add(event.id);
      const own=event.playerId===state.you,old=captured.current&&captured.current.revision<event.revision?captured.current.geometry:prior.current || now;
      const ownCard=ownCards.find(c=>c.key===event.cardKey) || (event.kind==="deal"?ownCards[event.round]:null);
      const destination=own?(now.cards.get(ownCard?.key)||now.hand):now.seats.get(event.playerId);
      const penalty=["reflect","penalty"].includes(event.kind);
      const from=penalty?now.seats.get(event.fromPlayer):event.kind==="play"?(own?old.cards.get(event.cardKey)||old.hand:old.seats.get(event.playerId)):now.deck;
      const to=penalty?now.seats.get(event.toPlayer):event.kind==="play"?now.discard:destination;
      const path=flightPath(from,to,window.innerWidth,window.innerHeight,event.kind);
      if(!path)continue;
      cache.current.set(event.id,{...event,path,card:event.card || (!penalty&&own?ownCard?.card:null),startFace:event.kind==="play"&&own,duration:event.kind==="deal"?MOTION.deal:event.kind==="draw"?MOTION.draw:MOTION.travel,delay:event.kind==="deal"?dealt++*18:(dealing?dealCount*18+MOTION.deal:0)+Math.min(action++*MOTION.stagger,1400)});
    }
    const live=new Set(motion.flights.map(f=>f.id));for(const id of cache.current.keys())if(!live.has(id))cache.current.delete(id);
    // Dedup state is bounded too; don't grow a Set for a whole 200-turn game.
    if(seen.current.size>96) seen.current=new Set(motion.flights.map(f=>f.id));
    setPlans([...cache.current.values()]);
  },[state,motion.flights,motion.enabled]);
  return <div ref={ref} className="mp-flight-layer" aria-hidden="true">{plans.map(plan=><Travel key={plan.id} plan={plan} chaos={chaos}/>)}</div>;
}
export function CardCues() {
  const motion=useTableMotion(),priority={challenge:5,reflect:5,last:4,shield:4,reverse:3,wild:2,skip:2,special:2,draw:1};
  const notice=motion.notices.reduce((best,next)=>!best||(priority[next.kind] || 0)>=(priority[best.kind] || 0)?next:best,null);
  return notice?<div key={notice.id} className={`mp-kinetic-cue mp-cue-${notice.kind}`} aria-hidden="true"><TableIcon kind={notice.kind==="draw"?"cards":notice.kind==="reflect"?"reverse":notice.kind}/><strong>{notice.label}</strong></div>:null;
}
export function DiscardTrail() {
  const motion=useTableMotion();
  return <div className="mp-observed-discard" aria-hidden="true">{motion.discardTrail.map((card,i)=><span key={`${i}:${card.color}:${card.value}`} className={`mp-discard-memory mp-memory-${i} mp-card-${card.color.toLowerCase()}`}><CardFace card={card}/></span>)}</div>;
}
