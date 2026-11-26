import {backdrop,city,stars,rect,line,text,clamp} from './engine';
import {TOWER_ENVIRONMENTS} from './towerTourData';

export function advanceTowerEffects(m,dt){m.camera+=(m.cameraTarget-m.camera)*(1-Math.exp(-dt*10));m.impact=Math.max(0,m.impact-dt*5);m.pieces=(m.pieces||[]).filter(p=>{p.life-=dt;p.vy+=700*dt;p.y+=p.vy*dt;p.angle+=(p.x<240?-1:1)*dt*.7;return p.life>0;});}
function material(c,b,y,zone,compression=0){const h=23-compression,x=b.x,w=b.w;if(w<=0)return;c.save();const g=c.createLinearGradient(x,y,x+w,y+h);g.addColorStop(0,zone.accent);g.addColorStop(.5,'#d8e2ee');g.addColorStop(1,zone.material==='energy'?'#367d78':'#596779');
 rect(c,x+3,y+5,w,h,'#08132677',2);rect(c,x,y,w,h,g,2);line(c,[[x,y],[x+w,y],[x+w,y+h]],'#ffffffbb',1);rect(c,x,y+h-4,w,4,'#18233866',0);
 if(zone.material==='glass'){for(let i=8;i<w-4;i+=22){line(c,[[x+i,y+3],[x+i-4,y+h-3]],'#20435c88',2);}}
 else if(zone.material==='steel'){for(let i=6;i<w-3;i+=26){rect(c,x+i,y+4,2,2,'#192a3c',0);line(c,[[x+i,y+h-6],[x+Math.min(w,i+14),y+6]],'#34414c',1);}}
 else if(zone.material==='frost'){for(let i=10;i<w-5;i+=30)line(c,[[x+i-4,y+5],[x+i+5,y+14],[x+i,y+19]],'#ffffff9c',1);}
 else if(zone.material==='energy'){for(let i=8;i<w-4;i+=20){rect(c,x+i,y+8,7,2,'#185c66',0);line(c,[[x+i+3,y+3],[x+i+3,y+8]],'#effff0',1);}}
 else{for(let i=7;i<w-4;i+=19)rect(c,x+i,y+5,4,7,'#39495955',1);}
 if(b.type&&b.type!=='standard'){const mark={heavy:'H',light:'L',narrow:'N',wide:'W',lock:'='}[b.type];if(w>28)text(c,mark,x+w/2,y+16,12,'#0d2239');}c.restore();}
function environment(c,zone,m){backdrop(c,...zone.sky);const t=m.reducedMotion?0:m.time;stars(c,t*.12);city(c,t*.45);
 c.save();c.globalAlpha=.55;
 if(zone.motif==='sun'){c.fillStyle='#ffd4ab';c.beginPath();c.arc(370,120,48,0,Math.PI*2);c.fill();for(let i=0;i<6;i++)line(c,[[0,190+i*25],[480,190+i*25]],'#f6caae22',1);}
 if(zone.motif==='signs'){for(let i=0;i<6;i++){const x=20+i*82;rect(c,x,120+(i%3)*42,30,50,'#122744',2);line(c,[[x+5,133+(i%3)*42],[x+25,133+(i%3)*42],[x+25,154+(i%3)*42]],zone.accent,2);}}
 if(zone.motif==='clouds'){for(let i=0;i<5;i++){const x=(i*127+t*3)%600-50,y=100+(i%3)*80;c.fillStyle='#e6f3f555';c.beginPath();c.ellipse(x,y,70,13,0,0,Math.PI*2);c.fill();}for(let i=0;i<4;i++)rect(c,40+i*128,340-i*30,32,220,'#52778a55',1);}
 if(zone.motif==='cranes'){for(let i=0;i<3;i++){const x=25+i*180;line(c,[[x,500],[x,140],[x+140,140],[x,185]],'#e5bd76',3);line(c,[[x+110,140],[x+110,230]],'#f4dab7',1);}}
 if(zone.motif==='rain'){for(let i=0;i<55;i++){const x=(i*73)%480,y=(i*109+t*95)%560;line(c,[[x,y],[x-4,y+12]],'#cad2f044',1);}for(let i=0;i<3;i++){c.fillStyle='#18233b66';c.beginPath();c.ellipse(90+i*155,120+i*16,120,28,0,0,Math.PI*2);c.fill();}}
 if(zone.motif==='rings'){for(let i=0;i<4;i++){c.strokeStyle=zone.accent+'44';c.lineWidth=2;c.beginPath();c.ellipse(340,150,55+i*22,30+i*12,-.4,0,Math.PI*2);c.stroke();}line(c,[[22,470],[100,420],[100,460],[380,460],[380,420],[458,470]],zone.accent,2);}
 c.restore();
}
export function drawTowerScene(c,m,id='dawn'){const zone=TOWER_ENVIRONMENTS.find(z=>z.id===id)||TOWER_ENVIRONMENTS[0];environment(c,zone,m);const floor=m.stack.length-1,cam=m.camera||0,topY=480-floor*24+cam;
 // Sway is presentation only; target and landing dimensions never change.
 c.save();const sway=m.reducedMotion?0:Math.sin(m.time*3)*Math.min(1.4,floor*.04)*(m.locked ? .3 : 1);c.translate(sway,0);
 const first=Math.max(0,m.stack.length-24);for(let i=first;i<m.stack.length;i++){const b=m.stack[i],y=480-i*24+cam;if(y>620||y<40)continue;const pending=m.classicPending?.index===i&&m.stack[i].fall>0&&(!m.over||(m.endAge||0)<55/320);if(pending){const q=m.over?Math.min(1,(m.endAge||0)/(55/320)):1-m.stack[i].fall/55,from=m.classicPending.fromY;material(c,m.classicPending.block,from+61*q*q+cam,zone);}else material(c,b,y,zone,i===floor&&!m.reducedMotion?m.impact*3:0);}
 c.restore();
 const moving=m.moving;if(m.phase==='moving'||(!m.task&&!m.over&&m.cool<=0)){const y=topY-85;material(c,moving,y,zone);const landingX=m.task?moving.x+m.drift:moving.x;c.save();c.setLineDash([5,5]);c.strokeStyle=zone.accent+'aa';c.lineWidth=1.5;c.strokeRect(landingX,topY-24,moving.w,23);c.restore();line(c,[[moving.x+moving.w/2,y+26],[landingX+moving.w/2,topY-25]],'#ffffff25',1);}
 if(m.pending)material(c,m.pending,m.pending.worldY+cam,zone);
 for(const part of m.pieces||[]){c.save();c.globalAlpha=clamp(part.life*2,0,1);const y=part.y+cam;if(!m.reducedMotion){c.translate(part.x+part.w/2,y+11);c.rotate(part.angle||0);material(c,{...part,x:-part.w/2},-11,zone);}else material(c,part,y,zone);c.restore();}
 if(m.impact>0){c.save();c.globalAlpha=m.impact;c.strokeStyle=zone.accent;c.lineWidth=m.quality==='PERFECT'?3:1;c.strokeRect(m.stack.at(-1).x,topY, m.stack.at(-1).w,23);c.restore();}
 text(c,zone.name.toUpperCase(),240,80,13,zone.accent);text(c,`${floor} FLOORS · ${floor*3}m`,240,560,17);if(floor&&floor%10===0)text(c,`${floor} FLOOR MILESTONE`,240,105,14,zone.accent);
 if(m.task)text(c,`WIND ${m.wind===0?'CALM':m.wind>0?'→':'←'} ${Math.abs(m.wind)} · ${m.blockType.toUpperCase()}`,240,585,12);
}
export function towerSnapshot(m){return {floors:m.stack.length-1,height:(m.stack.length-1)*3,perfect:m.perfect||0,combo:m.combo,maxCombo:m.maxCombo||0,quality:m.quality||'READY',camera:m.camera,time:m.time,score:m.score,over:m.over,complete:m.complete,phase:m.phase||((m.cool>0)?'settling':'moving'),paused:!!m.paused,moving:{...m.moving},top:{...m.stack.at(-1)},wind:m.wind||0,drift:m.drift||0,fallDuration:m.fallDuration||0,phaseTime:m.phaseTime||0,pattern:m.pattern?.id,heavy:m.heavy||0,windDrops:m.windDrops||0,risky:m.risky||0,reason:m.reason||'',notice:m.notice,releaseCount:m.releaseCount||0,pieces:m.pieces.length};}
// Decorate after the existing Remix/Mastery wrappers. The original simulation
// and inputs still determine all ranked outcomes, including its 0.2s cooldown.
export function enhanceTowerPresentation(m){m.camera=0;m.cameraTarget=0;m.impact=0;m.pieces=[];m.perfect=0;m.maxCombo=0;m.quality='READY';m.releaseCount=0;const action=m.action.bind(m),update=m.update.bind(m);
 m.action=(key,...args)=>{if(m.over)return;const count=m.stack.length,block={...m.moving},prior={...m.stack.at(-1)},wasOver=m.over;action(key,...args);if(m.stack.length>count){m.releaseCount++;m.quality=m.combo?'PERFECT':m.moving.w/prior.w>=.7?'GOOD':'RISKY';if(m.combo)m.perfect++;m.maxCombo=Math.max(m.maxCombo,m.combo);m.cameraTarget=Math.max(0,(m.stack.length-11)*24);m.impact=1;m.classicPending={index:count,block,fromY:480-(count-1)*24-85};if(m.slice&&!m.combo)m.pieces.push({x:m.slice.x,w:m.slice.w,y:480-count*24,vy:0,life:.7,angle:0});m.pieces=m.pieces.slice(-6);}else if(m.over&&!wasOver){m.quality='MISS';m.pieces.push({...block,y:480-count*24-85,vy:110,life:.7,angle:0});}};
 m.update=dt=>{update(dt);advanceTowerEffects(m,dt);};m.animateFinish=dt=>{m.endAge=(m.endAge||0)+dt;advanceTowerEffects(m,dt);};m.draw=c=>drawTowerScene(c,m,'dawn');return m;
}
