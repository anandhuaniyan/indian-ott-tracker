import {Engine,clamp} from './engine';
import {NEON_PATTERNS,NEON_ZONES} from './neonTourData';
import {paintNeonTrack} from './neonPresentation';

export const NEON_MAX_SPEED=70,NEON_REACTION=.2,NEON_SWITCH_SECONDS=.12;
const free=mask=>[0,1,2].filter(l=>!(mask&(1<<l)));
export function validateNeonPattern(pattern,{lane=1,gap=48,speed=NEON_MAX_SPEED,lead=72}={}){
 if(!pattern?.rows?.length||![gap,speed,lead].every(Number.isFinite)||gap<=0||speed<=0||lead<=0||!Number.isInteger(lane)||lane<0||lane>2)return {valid:false,reason:'Empty or invalid geometry',route:[]};
 let paths=[{lane,route:[]}];
 for(let i=0;i<pattern.rows.length;i++){
  const row=pattern.rows[i],seconds=(i?gap:lead)/speed;
  if(!Number.isInteger(row.blocked)||row.blocked<0||row.blocked>=7)return {valid:false,reason:'Three-lane closure or invalid mask',route:[]};
  const next=[];for(const p of paths)for(const target of free(row.blocked))if(seconds+1e-7>=NEON_REACTION+Math.abs(target-p.lane)*NEON_SWITCH_SECONDS)next.push({lane:target,route:[...p.route,target]});
  // Keep a bounded best route per lane, preferring fewer switches.
  paths=[0,1,2].map(l=>next.filter(p=>p.lane===l).sort((a,b)=>routeCost(a.route,lane)-routeCost(b.route,lane))[0]).filter(Boolean);
  if(!paths.length)return {valid:false,reason:'Insufficient reaction/travel window',route:[]};
 }
 paths.sort((a,b)=>routeCost(a.route,lane)-routeCost(b.route,lane));return {valid:true,route:paths[0].route};
}
function routeCost(route,start){let cost=0;for(const l of route){cost+=Math.abs(l-start);start=l;}return cost;}
export function makeNeonTrack(task){
 const rows=[];let lane=task.startLane??1,index=0,fallbacks=0;
 while(rows.length<task.rows){const phraseId=task.patterns[index++%task.patterns.length];let phrase=NEON_PATTERNS.find(p=>p.id===phraseId);let check=validateNeonPattern(phrase,{lane,gap:task.gap,speed:NEON_MAX_SPEED,lead:task.gap});
  if(!check.valid){phrase=NEON_PATTERNS[0];check=validateNeonPattern(phrase,{lane,gap:task.gap,speed:NEON_MAX_SPEED,lead:task.gap});fallbacks++;}
  for(let i=0;i<phrase.rows.length&&rows.length<task.rows;i++){
   const authored=phrase.rows[i],n=rows.length,target=task.outerOnly?0:check.route[i];lane=target;
   rows.push({...authored,id:n,at:task.lead+n*task.gap,pickupLane:target,pattern:phrase.id,checked:false,
    pickup:task.shieldPickup&&n===0?'shield':task.slowPickup&&n===3?'slow':authored.pickup});
  }
 }
 return {rows,fallbacks,finish:task.lead+task.rows*task.gap+task.gap};
}
export class NeonTourEngine extends Engine {
 constructor(task){super();this.tour=true;this.task=task;this.zone=NEON_ZONES.find(z=>z.id===task.zone);const track=makeNeonTrack(task);this.rows=track.rows;this.finish=track.finish;this.fallbacks=track.fallbacks;
  this.lane=task.startLane??1;this.visual=this.lane;this.distance=0;this.switches=0;this.shards=0;this.orbs=0;this.crystals=0;this.missed=0;this.streak=0;this.maxStreak=0;this.lastPickup=-Infinity;
  this.shield=0;this.shieldObtained=false;this.shieldUses=0;this.slow=0;this.charge=0;this.pulseUses=0;this.pulseFlash=0;this.movingPassed=0;this.paused=false;this.reason='';this.swipe=null;this.swipeThreshold=18;this.milestone=0;
 }
 speed(){return Math.min(NEON_MAX_SPEED,this.task.speed+Math.min(6,this.distance*.004))*(this.slow>0?.65:1);}
 action(k){if(this.paused||this.over)return;if(['pulse',' ','e'].includes(k)){this.pulse();return;}
  const d=['left','ArrowLeft','a'].includes(k)?-1:['right','ArrowRight','d'].includes(k)?1:0,next=clamp(this.lane+d,0,2);
  if(next!==this.lane){this.lane=next;this.switches++;if(this.task.goal.noCentre&&next===1)this.fail('Centre lane entered');if(this.task.goal.switches!==undefined&&this.switches>this.task.goal.switches)this.fail('Switch budget exceeded');}
 }
 pointer(type,x,y=0){if(type==='cancel'){this.swipe=null;return;}if(this.paused||this.over)return;if(type==='down')this.swipe={x,y};
  if(type==='up'&&this.swipe){const p=this.swipe;this.swipe=null;const dx=x-p.x,dy=y-p.y;if(Math.abs(dx)>=this.swipeThreshold&&Math.abs(dx)>Math.abs(dy)*1.2)this.action(dx<0?'left':'right');}
 }
 pulse(){const near=this.rows.some(r=>!r.checked&&r.blocked&&r.at-this.distance>0&&r.at-this.distance<=50);if(this.charge<3||!this.task.pulse)return false;
  this.charge=0;this.slow=Math.max(this.slow,4);this.pulseFlash=.7;if(near)this.pulseUses++;this.say(near?'SLOW PULSE · timed activation':'SLOW PULSE · activate near a barrier for mission credit');return true;
 }
 fail(reason){this.reason=reason;this.over=true;this.complete=false;this.burst(240+(this.visual-1)*123,520,'#ffb59d',20);}
 animateCrash(dt){if(!this.over)return;this.particles=this.particles.filter(p=>{p.life-=dt;p.x+=p.vx*dt;p.y+=p.vy*dt;return p.life>0;});}
 collect(kind){this.streak=this.time-this.lastPickup<=1.7?this.streak+1:1;this.lastPickup=this.time;this.maxStreak=Math.max(this.maxStreak,this.streak);
  if(kind==='shard'){this.shards++;this.score+=25;}if(kind==='orb'){this.orbs++;this.charge=Math.min(3,this.charge+1);this.score+=40;}
  if(kind==='crystal'){this.crystals++;this.score+=75;}if(kind==='shield'){this.shield=25;this.shieldObtained=true;this.say('SHIELD · absorbs one striped barrier');}
  if(kind==='slow'){this.slow=Math.max(this.slow,3);this.say('SLOW PICKUP · track speed reduced');}
  this.burst(240+(this.lane-1)*123,520,this.zone.accent,8);
 }
 goalMet(){const g=this.task.goal;return (g.distance===undefined||this.distance>=g.distance)&&(g.shards===undefined||this.shards>=g.shards)&&(g.orbs===undefined||this.orbs>=g.orbs)&&(g.crystals===undefined||this.crystals>=g.crystals)&&(g.streak===undefined||this.maxStreak>=g.streak)&&(g.moving===undefined||this.movingPassed>=g.moving)&&(g.shieldUses===undefined||this.shieldUses>=g.shieldUses)&&(!g.shieldIntact||(this.shieldObtained&&this.shieldUses===0&&this.shield>0))&&(g.pulse===undefined||this.pulseUses>=g.pulse)&&(g.seconds===undefined||this.time>=g.seconds)&&(g.missed===undefined||this.missed<=g.missed)&&(g.switches===undefined||this.switches<=g.switches)&&(!g.underPar||this.time<=this.task.par+1e-7);}
 update(dt){if(this.paused||this.over)return;super.update(dt);this.visual+=(this.lane-this.visual)*(1-Math.exp(-18*dt));
  const shieldBefore=this.shield,slowBefore=this.slow;this.shield=Math.max(0,this.shield-dt);this.slow=Math.max(0,this.slow-dt);if(shieldBefore>0&&this.shield===0)this.say('SHIELD EXPIRED · protection offline');if(slowBefore>0&&this.slow===0)this.say('SLOW EXPIRED · track speed restored');this.pulseFlash=Math.max(0,this.pulseFlash-dt);if(this.time-this.lastPickup>1.7)this.streak=0;
  this.distance+=this.speed()*dt;
  for(const row of this.rows)if(!row.checked&&this.distance>=row.at){row.checked=true;
   if(row.blocked&(1<<this.lane)){if(this.shield>0){this.shield=0;this.shieldUses++;this.say('SHIELD ABSORBED · protection spent');}else{this.fail('Striped barrier collision');break;}}
   if(row.move)this.movingPassed++;
   if(this.lane===row.pickupLane)this.collect(row.pickup);else{this.missed++;this.streak=0;}
  }
  const mark=Math.floor(this.distance/250);if(mark>this.milestone){this.milestone=mark;this.say(`${mark*250}m · ${this.zone.name}`);}
  if(!this.over&&this.distance>=this.finish){this.complete=this.goalMet();this.over=true;this.reason=this.complete?'FINISH LINE · objective complete':'Finish line · objective unmet';}
  if(!this.over&&this.time>this.task.limit)this.fail('Time limit');
 }
 draw(c){paintNeonTrack(c,this);}
}
