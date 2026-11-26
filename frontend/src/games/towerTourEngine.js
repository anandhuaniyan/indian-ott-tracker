import {Engine,clamp} from './engine';
import {overlap} from './arcadeEngines';
import {TOWER_PATTERNS,towerWave,validateTowerPattern} from './towerTourData';
import {drawTowerScene,advanceTowerEffects} from './towerPresentation';
export const TOWER_BLOCK_TYPES={standard:{name:'Standard',fall:.42,sensitivity:1},heavy:{name:'Heavy',fall:.3,sensitivity:.55},light:{name:'Light',fall:.54,sensitivity:1.35},narrow:{name:'Narrow',fall:.42,sensitivity:1},wide:{name:'Wide',fall:.42,sensitivity:1},lock:{name:'Lock',fall:.42,sensitivity:.65}};
export class TowerTourEngine extends Engine{
 constructor(task){super();this.task=task;this.stack=[{x:240-task.initialWidth/2,w:task.initialWidth,type:'standard'}];this.phase='moving';this.phaseTime=0;this.paused=false;this.camera=0;this.cameraTarget=0;this.impact=0;this.pieces=[];this.pending=null;this.perfect=0;this.combo=0;this.maxCombo=0;this.risky=0;this.heavy=0;this.windDrops=0;this.locked=0;this.quality='READY';this.reason='';this.fallbacks=0;this.releaseCount=0;this.spawn();}
 spawn(){const i=this.stack.length-1,raw=TOWER_PATTERNS.find(p=>p.id===this.task.patterns[i%this.task.patterns.length]);this.pattern=raw&&validateTowerPattern(raw).valid?raw:TOWER_PATTERNS[0];if(this.pattern!==raw)this.fallbacks++;const prev=this.stack.at(-1),type=this.task.types[i%this.task.types.length]||'standard',spec=TOWER_BLOCK_TYPES[type]||TOWER_BLOCK_TYPES.standard;
  this.blockType=type;this.wind=this.task.wind*(i%2===0?1:-1);this.fallDuration=spec.fall;this.drift=this.wind*spec.fall*spec.sensitivity;const w=type==='narrow'?Math.max(60,prev.w*.9):type==='wide'?Math.min(230,prev.w+30):prev.w;
  this.centre=clamp(prev.x+(prev.w-w)/2-this.drift,15,465-w);this.amplitude=Math.max(0,Math.min(this.pattern.amplitude,this.centre-15,465-w-this.centre));this.moving={x:this.centre+this.amplitude*towerWave(this.pattern,0),w,type};this.phase='moving';this.phaseTime=0;this.notice=`${spec.name} · ${this.pattern.name}`;
 }
 action(key){if(this.paused||this.over||this.phase!=='moving'||!['drop','tap',' ','Enter'].includes(key))return false;this.releaseCount++;this.phase='falling';this.phaseTime=0;const startY=480-(this.stack.length-1)*24-85;this.pending={...this.moving,startX:this.moving.x,startY,worldY:startY};this.notice='RELEASED · forecast landing shown';return true;}
 land(){const prev=this.stack.at(-1),b=this.pending,w=overlap(b,prev),delta=b.x+(b.w-prev.w)/2-prev.x;this.pending=null;if(w<=1e-7){this.phase='miss';this.over=true;this.quality='MISS';this.reason='No supported overlap. Watch the landing outline.';this.pieces.push({...b,y:480-this.stack.length*24,vy:60,life:.7,angle:0});return;}
  const perfect=Math.abs(delta)<=9,ratio=w/Math.min(prev.w,b.w);this.quality=perfect?'PERFECT':ratio>=.7?'GOOD':'RISKY';this.combo=perfect?this.combo+1:0;this.maxCombo=Math.max(this.maxCombo,this.combo);if(perfect)this.perfect++;if(this.quality==='RISKY')this.risky++;if(b.type==='heavy')this.heavy++;if(this.wind)this.windDrops++;
  const placed=perfect?{x:prev.x+(prev.w-Math.min(prev.w,b.w))/2,w:Math.min(prev.w,b.w),type:b.type}:{x:Math.max(prev.x,b.x),w,type:b.type};
  for(const part of [{x:b.x,w:placed.x-b.x},{x:placed.x+placed.w,w:b.x+b.w-placed.x-placed.w}])if(part.w>.001)this.pieces.push({...part,y:480-this.stack.length*24,vy:15,life:.7,angle:0,type:b.type});this.pieces=this.pieces.slice(-6);
  this.stack.push(placed);this.cameraTarget=Math.max(0,(this.stack.length-11)*24);this.impact=1;if(b.type==='lock')this.locked=this.stack.length;this.score+=perfect?100+this.combo*10:50;this.burst(placed.x+placed.w/2,480-(this.stack.length-1)*24+this.camera,'#fff1c4',10);this.notice=`${this.quality}${perfect?' ×'+this.combo:''} · ${this.stack.length-1} floors`;this.phase='settling';this.phaseTime=0;
  if(placed.w<12||(this.task.minWidth&&placed.w<this.task.minWidth)||(this.task.noRisk&&this.risky)||(this.task.onlyPerfect&&!perfect)){this.over=true;this.reason='Placement objective missed. Retry a cleaner line.';return;}
  if(this.stack.length-1>=this.task.floors){this.over=true;this.complete=this.perfect>=(this.task.perfect||0)&&this.maxCombo>=(this.task.streak||0)&&this.heavy>=(this.task.heavy||0)&&this.windDrops>=(this.task.windDrops||0);this.reason=this.complete?'TARGET HEIGHT · objective complete':'Height reached; precision objective not met.';}
 }
 update(dt){if(this.paused||this.over)return;super.update(dt);this.phaseTime+=dt;advanceTowerEffects(this,dt);if(this.time>this.task.limit){this.over=true;this.reason='Time limit reached. Plan the next pass.';return;}
  if(this.phase==='moving')this.moving.x=this.centre+this.amplitude*towerWave(this.pattern,this.phaseTime);
  else if(this.phase==='falling'){const t=Math.min(1,this.phaseTime/this.fallDuration);this.pending.x=this.pending.startX+this.drift*t;this.pending.worldY=this.pending.startY+61*t*t;if(t>=1)this.land();}
  else if(this.phase==='settling'&&this.phaseTime>=.2)this.spawn();
 }
 animateFinish(dt){advanceTowerEffects(this,dt);this.particles=this.particles.filter(p=>{p.life-=dt;p.x+=p.vx*dt;p.y+=p.vy*dt;return p.life>0;});}
 draw(c){drawTowerScene(c,this,this.task.zone);}
 hud(){return `${this.stack.length-1}/${this.task.floors} floors · ${this.quality}`;}
}
