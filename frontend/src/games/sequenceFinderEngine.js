// Solo-only state. Multiplayer never uses this engine or its private values.
export const SEQUENCE_DIFFICULTIES = {
  Easy: {count:6, columns:3, preview:6, reset:false},
  Normal: {count:10, columns:4, preview:4, reset:false},
  Hard: {count:16, columns:4, preview:3, reset:true},
  Expert: {count:20, columns:4, preview:2, reset:true},
};
export function newSequence(difficulty="Normal",now=Date.now()/1000,rng=Math.random) {
  const config=SEQUENCE_DIFFICULTIES[difficulty];
  const values=Array.from({length:config.count},(_,i)=>i+1);
  for(let i=values.length-1;i>0;i--){const j=Math.floor(rng()*(i+1));[values[i],values[j]]=[values[j],values[i]];}
  return {difficulty,cards:values.map((value,i)=>({id:`solo-${i}`,slot:i,value})),phase:"PREVIEW",deadline:now+config.preview,expected:1,started_at:0,completed_at:0,mistakes:0,streak:0,longest:0,last:null,movement:null,movement_id:0,next_motion:0,moves_left:0,last_blank:-1};
}
function activate(s,now){s.phase="ACTIVE";s.deadline=0;s.next_motion=now+5;}
function slide(s,now,rng){
  const {columns}=SEQUENCE_DIFFICULTIES[s.difficulty],slots=Math.ceil((s.cards.length+1)/columns)*columns,occupied=new Set(s.cards.map(c=>c.slot));
  const choices=[];
  for(let blank=0;blank<slots;blank++)if(!occupied.has(blank))for(const c of s.cards)if(Math.abs(Math.floor(c.slot/columns)-Math.floor(blank/columns))+Math.abs(c.slot%columns-blank%columns)===1)choices.push([c,blank]);
  const preferred=choices.filter(([,b])=>b!==s.last_blank),pool=preferred.length?preferred:choices;
  const [c,to]=pool[Math.floor(rng()*pool.length)],from=c.slot;c.slot=to;s.last_blank=from;
  s.movement={id:++s.movement_id,card_id:c.id,from,to,started_at:now,ends_at:now+.65};s.phase="MOVING";s.deadline=now+.65;
}
export function tickSequence(state,now,rng=Math.random){
  if(!state||state.phase==="COMPLETE")return state;
  const s={...state,cards:state.cards.map(c=>({...c}))};
  if(s.phase==="PREVIEW"&&now>=s.deadline){s.phase="COUNTDOWN";s.deadline=now+3;}
  else if(s.phase==="COUNTDOWN"&&now>=s.deadline){s.started_at=now;activate(s,now);}
  else if(s.phase==="REVEAL"&&now>=s.deadline){if(SEQUENCE_DIFFICULTIES[s.difficulty].reset)s.expected=1;s.moves_left=["Hard","Expert"].includes(s.difficulty)?4:0;if(s.moves_left){s.moves_left--;slide(s,now,rng);}else activate(s,now);}
  else if(s.phase==="MOVING"&&now>=s.deadline){if(s.moves_left){s.moves_left--;slide(s,now,rng);}else activate(s,now);}
  else if(s.phase==="ACTIVE"&&s.difficulty==="Expert"&&now>=s.next_motion)slide(s,now,rng);
  else return state;
  return s;
}
export function tapSequence(state,id,now){
  if(state.phase!=="ACTIVE"||(state.difficulty==="Expert"&&now>=state.next_motion))return state;
  const card=state.cards.find(c=>c.id===id);if(!card||card.value<state.expected)return state;
  const correct=card.value===state.expected,s={...state,last:{card_id:id,correct}};
  if(correct){s.expected++;s.streak++;s.longest=Math.max(s.longest,s.streak);if(s.expected>state.cards.length){s.phase="COMPLETE";s.completed_at=now;}}
  else{s.mistakes++;s.streak=0;s.phase="REVEAL";s.deadline=now+2.5;}
  return s;
}
export function soloPublicState(s,now){
  const config=SEQUENCE_DIFFICULTIES[s.difficulty],reveal=["PREVIEW","REVEAL","COMPLETE"].includes(s.phase);
  return {...s,options:{difficulty:s.difficulty},columns:config.columns,slots:Math.ceil((s.cards.length+1)/config.columns)*config.columns,
    cards:s.cards.map(({id,slot,value})=>({id,slot,...(reveal||value<s.expected?{value}:{})})),
    state:s.phase==="COMPLETE"?"FINISHED":"PLAYING",you:"solo",current_turn:"solo",server_now:now,
    players:[{id:"solo",name:"You"}],mistakes:{solo:s.mistakes},longest_streak:{solo:s.longest},duration:s.started_at?Math.max(0,(s.completed_at||now)-s.started_at):0};
}
export function sequenceScore(s){
  if(s.phase!=="COMPLETE")return 0;
  const tier={Easy:1000,Normal:3000,Hard:6000,Expert:10000}[s.difficulty];
  return tier+Math.round(500/(1+s.mistakes)+500/(1+(s.completed_at-s.started_at)/30));
}
