import {SnakeEngine,DIRECTIONS,nextSnake} from './arcadeEngines';
import {Engine,seeded,rect,circle,line,text,diamond} from './engine';
import {enhanceSnakePresentation} from './snakePresentation';
import {SNAKE_ARENAS,routeCells} from './snakeChallengeData';

export function snakeNeighbours(cell){const x=cell%16,y=Math.floor(cell/16);return [x>0?cell-1:null,x<15?cell+1:null,y>0?cell-16:null,y<17?cell+16:null].filter(n=>n!==null);}
export function reachableSnakeFood(m){
 const blocked=new Set([...m.body.slice(1),...m.walls,...(m.arena.portals||[]),...m.hazardCells()]);
 const seen=new Set([m.body[0]]),queue=[m.body[0]];
 for(let i=0;i<queue.length;i++)for(const n of snakeNeighbours(queue[i]))if(!blocked.has(n)&&!seen.has(n)){seen.add(n);queue.push(n);}
 return queue.filter(n=>!m.body.includes(n)&&!blocked.has(n));
}
export class SnakeChallengeEngine extends SnakeEngine {
 constructor(challenge){
  super(seeded(901));this.challenge=challenge;this.arena=SNAKE_ARENAS.find(a=>a.id===challenge.arena);this.walls=new Set(this.arena.walls);
  this.foods=0;this.gold=0;this.combo=0;this.maxCombo=0;this.comboUntil=0;this.shield=challenge.shield||0;this.shieldUsed=0;this.slow=0;this.slowPickups=0;this.portalUses=0;this.moves=0;this.paused=false;this.reason='';this.teleportUntil=0;
  this.hazardIndex=0;this.hazardClock=0;this.route=routeCells(challenge);this.food=null;this.spawn();
  this.paintArena=c=>paintSnakeArena(c,this);this.paintFood=c=>paintChallengeFood(c,this);
  enhanceSnakePresentation(this);
 }
 speed(){return Math.max(.085,this.challenge.speed-this.foods*.002)*(this.slow>0?1.45:1);}
 hazardCells(){return this.arena.patrol?[this.arena.patrol[this.hazardIndex]]:[];}
 hazardTarget(){return this.arena.patrol?.[(this.hazardIndex+1)%this.arena.patrol.length];}
 spawn(){
  const free=reachableSnakeFood(this),script=this.route[this.challenge.foodSteps[this.foods]-1];
  if(!free.length){this.food=null;const occupied=new Set([...this.body,...this.walls,...(this.arena.portals||[]),...this.hazardCells()]);if(occupied.size===288){this.boardWon=true;this.complete=true;this.over=true;this.reason='BOARD COMPLETE';}return;}
  this.food=free.includes(script)?script:free[Math.floor(this.rng()*free.length)];
  this.foodType=this.challenge.foodTypes[this.foods%this.challenge.foodTypes.length];this.foodUntil=this.time+(this.foodType==='gold'?8:Infinity);
 }
 fail(reason){this.over=true;this.reason=reason;this.say(reason);this.burst(57+this.body[0]%16*24,87+Math.floor(this.body[0]/16)*24,'#ff9e8b',24);}
 update(dt){
  if(this.paused||this.over)return;
  Engine.prototype.update.call(this,dt);this.shield=Math.max(0,this.shield-dt);this.slow=Math.max(0,this.slow-dt);
  if(this.time>this.comboUntil)this.combo=0;
  if(this.time>this.challenge.limit){this.fail('Time limit reached');return;}
  if(this.foodType==='gold'&&this.time>this.foodUntil){this.fail('Golden food expired');return;}
  if(this.arena.patrol){
   this.hazardClock+=dt;
   if(this.hazardClock>=2.4){this.hazardClock-=2.4;const target=this.hazardTarget(),head=this.body[0],near=Math.abs(target%16-head%16)+Math.abs(Math.floor(target/16)-Math.floor(head/16));
    if(!this.body.includes(target)&&target!==this.food&&near>2&&!this.walls.has(target))this.hazardIndex=(this.hazardIndex+1)%this.arena.patrol.length;
   }
  }
  this.tick+=dt;const speed=this.speed();
  if(this.tick>=speed){
   this.tick-=speed;this.dir=this.queue.shift()||this.dir;const [dx,dy]=DIRECTIONS[this.dir],head=this.body[0];
   const x=head%16+dx,y=Math.floor(head/16)+dy;
   let n=y*16+x;this.moves++;
   if(x<0||x>=16||y<0||y>=18){this.fail('Wall collision');return;}
   const portal=this.arena.portals?.includes(n);if(portal){const exit=this.arena.portals.find(p=>p!==n),nextX=exit%16+dx,nextY=Math.floor(exit/16)+dy;
    if(this.body.includes(exit)||this.walls.has(exit)||this.hazardCells().includes(exit)||nextX<0||nextX>=16||nextY<0||nextY>=18||this.walls.has(nextY*16+nextX)||this.hazardCells().includes(nextY*16+nextX)||this.body.slice(0,-1).includes(nextY*16+nextX)){this.say('A gate blocked · turn to a clear lane');return;}n=exit;
   }
   if(this.hazardCells().includes(n)){
    if(this.shield>0){this.shield=0;this.shieldUsed++;this.say('Shield absorbed patrol · turn away');return;}
    this.fail('Patrol collision');return;
   }
   const ate=n===this.food;
   if(this.walls.has(n)||this.body.slice(0,ate?undefined:-1).includes(n)){this.fail(this.walls.has(n)?'Barrier collision':'Self collision');return;}
   this.body=[n,...(ate?this.body:this.body.slice(0,-1))];
   if(portal){this.portalUses++;this.teleportUntil=this.time+.4;this.say('A gate · heading preserved');}
   if(ate){
    this.foods++;this.score+=this.foodType==='gold'?150:50;
    if(this.foodType==='gold')this.gold++;
    if(this.foodType==='combo'){this.combo=this.time<=this.comboUntil?this.combo+1:1;this.comboUntil=this.time+3;this.maxCombo=Math.max(this.maxCombo,this.combo);}
    if(this.foodType==='slow'){this.slow=6;this.slowPickups++;this.say('Slow time · 6 seconds');}
    if(this.foodType==='shield'){this.shield=10;this.say('Shield · patrol only · 10 seconds');}
    this.burst(57+n%16*24,87+Math.floor(n/16)*24,this.arena.accent);this.spawn();
   }
  }
  const g=this.challenge.goal;
  const met=(!g.foods||this.foods>=g.foods)&&(!g.length||this.body.length>=g.length)&&(!g.score||this.score>=g.score)&&(!g.gold||this.gold>=g.gold)&&(!g.combo||this.maxCombo>=g.combo)&&(!g.portals||this.portalUses>=g.portals)&&(!g.slowPickups||this.slowPickups>=g.slowPickups)&&(!g.survive||this.time>=g.survive)&&(!g.retainShield||(this.shield>0&&!this.shieldUsed));
  if(g.maxMoves&&this.moves>g.maxMoves){this.fail('Route efficiency exceeded');return;}
  if(met&&!this.over){this.complete=true;this.over=true;this.reason='CHALLENGE COMPLETE';this.say('CHALLENGE COMPLETE');}
 }
 pointer(type,x,y){if(this.paused||this.over){this.swipe=null;return;}super.pointer(type,x,y);}
 hud(){return `${this.arena.name} · ${this.foods} foods · length ${this.body.length}`;}
}
export function paintSnakeArena(c,m){
 const a=m.arena;
 // Every expedition gets its own readable footer, including Classic Grid.
 // The ranked renderer and its original caption remain untouched.
 rect(c,0,522,480,78,'#111d29',0);
 if(a.id!=='classic'){
  // Preserve the original snake renderer; extend only expedition environments.
  rect(c,0,0,480,58,'#111d29',0);
  rect(c,0,58,30,464,'#111d29',0);rect(c,450,58,30,464,'#111d29',0);
  if(a.motif==='circuit')for(let i=0;i<8;i++){line(c,[[20+i*60,0],[20+i*60,20],[40+i*60,40]],'#6ee7ed45',2);circle(c,40+i*60,40,3,a.accent);}
  if(a.motif==='steel')for(let i=0;i<12;i++){rect(c,8+i*40,15,24,18,'#506075',3);line(c,[[10+i*40,17],[28+i*40,31]],'#e8b474',3);}
  if(a.motif==='hedge')for(let i=0;i<18;i++){circle(c,i*28,18,16,'#254d37');circle(c,i*28+10,30,11,'#47734a');}
  if(a.motif==='ice')for(let i=0;i<10;i++)line(c,[[i*50,40],[i*50+20,8],[i*50+40,40]],'#8ac6e267',2);
  if(a.motif==='void')for(let i=0;i<22;i++)circle(c,(i*73)%480,(i*19)%48,1+(i%2),i%3?'#dbccff80':'#ffffff');
 }
 rect(c,44,74,386,434,a.floor,3);
 for(let i=0;i<288;i++){const x=46+i%16*24,y=76+Math.floor(i/16)*24;
  if(a.motif==='circuit'){line(c,[[x+2,y+12],[x+12,y+12],[x+12,y+3]],'#6ee7ed25',1);if(i%17===0)circle(c,x+12,y+12,2,'#6ee7ed60');}
  else if(a.motif==='ice'){line(c,[[x,y+22],[x+22,y]],'#a6dfff20',1);}
  else if(a.motif==='void'){if(i%7===0)circle(c,x+8,y+8,1,'#d7bdff70');}
  else rect(c,x,y,22,22,a.motif==='hedge'?'#4d715640':a.motif==='steel'?'#8293a020':'#24372812',2);
 }
 for(const n of m.walls){const x=46+n%16*24,y=76+Math.floor(n/16)*24;
  rect(c,x,y+2,22,22,'#08171c',4);rect(c,x,y,22,20,a.motif==='hedge'?'#558250':a.motif==='ice'?'#9fcbdc':'#536579',4);
  if(a.motif==='hedge'){circle(c,x+7,y+7,5,'#83ac62');circle(c,x+15,y+12,5,'#698c49');}
  else if(a.motif==='ice'){line(c,[[x+2,y+17],[x+10,y+2],[x+20,y+15]],'#e1f7ff',2);}
  else if(a.motif==='steel'){line(c,[[x+2,y+16],[x+16,y+2]],'#f8be65',4);circle(c,x+3,y+3,1.5,'#ffffff');circle(c,x+18,y+17,1.5,'#ffffff');}
  else line(c,[[x+3,y+16],[x+3,y+4],[x+18,y+4]],a.accent,2);
 }
 for(const n of m.arena.portals||[]){const x=57+n%16*24,y=87+Math.floor(n/16)*24;circle(c,x,y,11,'#080f27');circle(c,x,y,8,a.accent);circle(c,x,y,5,'#282244');text(c,'A',x,y+3,10,'#ffffff');if(m.teleportUntil>m.time&&!m.reducedMotion)circle(c,x,y,14,'#d7bdff50');}
 for(const n of m.hazardCells()){const x=46+n%16*24,y=76+Math.floor(n/16)*24;rect(c,x,y,22,22,'#f29b68',3);line(c,[[x+5,y+5],[x+17,y+17]],'#291f24',3);line(c,[[x+17,y+5],[x+5,y+17]],'#291f24',3);}
 const target=m.hazardTarget();if(target!==undefined){const x=46+target%16*24,y=76+Math.floor(target/16)*24;c.strokeStyle='#ffce83';c.lineWidth=2;c.setLineDash([3,3]);c.strokeRect(x+1,y+1,20,20);c.setLineDash([]);text(c,'!',x+11,y+16,15,'#ffce83');}
 text(c,a.name.toUpperCase(),240,548,16,a.accent);text(c,'UNRANKED · DEVICE COLLECTION',240,570,12,'#edf3f7');
}
function paintChallengeFood(c,m){if(m.food===null)return;const x=57+m.food%16*24,y=87+Math.floor(m.food/16)*24;const p=m.reducedMotion?0:Math.sin(m.time*4)*.6;
 circle(c,x,y,12+p,'#f6e8ad25');
 if(m.foodType==='gold'){c.beginPath();for(let i=0;i<10;i++){const r=i%2?4:10,angle=i*Math.PI/5-Math.PI/2;i?c.lineTo(x+Math.cos(angle)*r,y+Math.sin(angle)*r):c.moveTo(x+Math.cos(angle)*r,y+Math.sin(angle)*r);}c.closePath();c.fillStyle='#ffe08c';c.fill();}
 else if(m.foodType==='slow'){circle(c,x,y,9,'#b6e5ff');line(c,[[x,y-5],[x,y],[x+5,y]],'#183142',2);}
 else if(m.foodType==='shield'){c.beginPath();c.moveTo(x-8,y-8);c.lineTo(x+8,y-8);c.lineTo(x+6,y+5);c.lineTo(x,y+11);c.lineTo(x-6,y+5);c.closePath();c.fillStyle='#bad9ff';c.fill();}
 else {diamond(c,x,y,9+p,m.foodType==='combo'?'#e1baff':'#ffd0a5');if(m.foodType==='combo')text(c,'×',x,y+4,13,'#30243e');else circle(c,x-2,y-3,2,'#713d31');}
}
