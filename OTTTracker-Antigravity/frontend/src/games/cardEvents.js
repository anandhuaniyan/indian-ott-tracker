// Presentation only. Read public notes/counts and the viewer's own hand; never
// inspect another hand or infer unrevealed card faces. The server batches bots.
import {identifyCards} from "./cardIdentity";
const COLORS=["Red","Blue","Green","Yellow","Wild"];
const VALUES=[...Array.from({length:10},(_,i)=>String(i)),"Skip","Reverse","Draw Two","Wild","Wild Draw Four","Reverse Draw Two","Reverse Skip","Shield","Mirror","NO-U","Swap Hands","Wild Power Reverse"];
export const MOTION={travel:720,draw:560,deal:460,stagger:100,easing:"cubic-bezier(.2,.8,.2,1)",lifetime:3600};
export function activitySince(before=[],after=[]) {
  for(let n=Math.min(before.length,after.length);n>0;n--) if(before.slice(-n).every((text,i)=>text===after[i])) return after.slice(n);
  return after;
}
function named(note,players,suffix) {
  const matches=players.filter(p=>note===`${p.name}${suffix}`);
  return matches.length===1?matches[0].id:null;
}
export function publicCardPlays(notes,players) {
  return notes.flatMap(note=>{
    const matches=players.flatMap(p=>COLORS.flatMap(color=>VALUES.filter(value=>note===`${p.name} played ${color} ${value}.`).map(value=>({playerId:p.id,card:{color,value}}))));
    return matches.length===1?matches:[]; // Duplicate display names are ambiguous.
  });
}
export function cardEvents(before,after) {
  const none={flights:[],notices:[],activity:[],played:[]};
  if(!before||!after||before.room_code!==after.room_code||before.you!==after.you||!(after.action_sequence>before.action_sequence)||!["PLAYING","FINISHED"].includes(after.state)||!["PLAYING","LOBBY"].includes(before.state)) return none;
  const notes=activitySince(before.history,after.history), players=after.players || [], flights=[], notices=[];
  if(!after.hand_sizes) return {...none,activity:notes};
  const deal=before.state==="LOBBY";
  if(!deal&&after.turns<before.turns) return none;
  if(deal) for(let round=0;round<7;round++) for(const p of players) flights.push({kind:"deal",playerId:p.id,round});
  const played=notes.flatMap((note,noteIndex)=>publicCardPlays([note],players).map(p=>({...p,noteIndex})));
  let penalty=before.pending_penalty,direction=before.direction;
  // Counter notes don't reveal a colour; only the final public top face is known.
  for(const [i,note] of notes.entries()) {
    const publicPlay=publicCardPlays([note],players)[0];
    if(publicPlay?.card.value.includes("Reverse")) direction*=-1;
    if(publicPlay?.card.value==="Reverse Draw Two") {
      const seat=players.findIndex(p=>p.id===publicPlay.playerId);
      penalty={source:publicPlay.playerId,target:players[(seat+direction+players.length)%players.length]?.id,amount:2};
      flights.push({kind:"penalty",fromPlayer:penalty.source,toPlayer:penalty.target,amount:penalty.amount,noteIndex:i+.2});
    }
    const blocked=named(note,players," blocked the penalty."), reflected=named(note,players," reflected the penalty.");
    if(blocked||reflected) {
      const later=notes.slice(i+1).some(n=>publicCardPlays([n],players).length||n.endsWith(" blocked the penalty.")||n.endsWith(" reflected the penalty."));
      played.push({playerId:blocked||reflected,card:later?null:after.top_card,counter:reflected?"reflect":"shield",noteIndex:i});
      notices.push({kind:reflected?"reflect":"shield",playerId:blocked||reflected,targetId:penalty?.source,amount:penalty?.amount,label:reflected?(after.top_card?.value==="NO-U"&&!later?"NO-U · REFLECTED":"PENALTY REFLECTED"):"PENALTY BLOCKED"});
      if(reflected&&penalty){flights.push({kind:"reflect",fromPlayer:reflected,toPlayer:penalty.source,amount:penalty.amount,noteIndex:i+.2});penalty={...penalty,source:reflected,target:penalty.source};direction*=-1;}
      if(blocked)penalty=null;
    }
    const caller=named(note,players," called last card.");
    if(caller) notices.push({kind:"last",playerId:caller,label:"LAST CARD CALLED"});
    if(note==="Challenge successful. The previous player draws four.") notices.push({kind:"challenge",playerId:before.current_turn,label:"CHALLENGE WON · +4 TO PREVIOUS PLAYER"});
    if(note==="Challenge failed: +6.") notices.push({kind:"challenge",playerId:before.current_turn,label:"CHALLENGE FAILED · +6"});
  }
  played.sort((a,b)=>a.noteIndex-b.noteIndex);
  for(const [i,play] of played.entries()) {
    const own=play.playerId===after.you?identifyCards(before.hand || []).find(c=>c.card.color===play.card?.color&&c.card.value===play.card?.value):null;
    flights.push({...play,kind:"play",cardKey:own?.key});
    if(play.card && !play.counter && !/^\d$/.test(play.card.value)) notices.push({kind:play.card.value.includes("Reverse")?"reverse":play.card.value.includes("Draw")?"draw":play.card.color==="Wild"?"wild":play.card.value==="Skip"?"skip":"special",playerId:play.playerId,label:play.card.value.toUpperCase(),color:play.card.color==="Wild"&&i===played.length-1?after.current_color:play.card.color});
  }
  // A swap changes counts without drawing. Explicit ordinary draws remain safe.
  const swapped=notes.some(n=>n.includes(" swapped hands with "));
  for(const p of players) {
    const drawNotes=notes.flatMap((n,i)=>named(n,players," drew a card.")===p.id?[i]:[]),explicit=drawNotes.length;
    const count=swapped?explicit:Math.max(explicit,(after.hand_sizes[p.id]??0)-(deal?7:before.hand_sizes?.[p.id]??0)+played.filter(a=>a.playerId===p.id).length);
    if(count>0) {
      const introduced=p.id===after.you?identifyCards(after.hand || []).filter(c=>!identifyCards(before.hand || []).some(old=>old.key===c.key)):[];
      for(let i=0;i<Math.min(6,count);i++) flights.push({kind:"draw",playerId:p.id,cardKey:introduced[i]?.key,round:i,noteIndex:drawNotes[i]??notes.length});
      notices.push({kind:"draw",playerId:p.id,amount:count,label:`+${count} ${count===1?"CARD":"CARDS"}`});
    }
  }
  flights.sort((a,b)=>a.kind==="deal"&&b.kind==="deal"?0:a.kind==="deal"?-1:b.kind==="deal"?1:(a.noteIndex??notes.length)-(b.noteIndex??notes.length));
  return {flights,notices,activity:notes,played:played.filter(p=>p.card).map(p=>p.card)};
}
