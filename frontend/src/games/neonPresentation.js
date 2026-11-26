import {backdrop,city,stars,line,rect,circle,diamond,text,clamp} from './engine';

function polygon(c,points,fill,stroke){c.beginPath();points.forEach(([x,y],i)=>i?c.lineTo(x,y):c.moveTo(x,y));c.closePath();c.fillStyle=fill;c.fill();if(stroke){c.strokeStyle=stroke;c.lineWidth=2;c.stroke();}}
export function paintNeonVehicle(c,m){const reduced=m.reducedMotion,x=240+((m.tour?(reduced?m.lane:m.visual):m.visual)-1)*123,tilt=reduced?0:clamp((m.lane-m.visual)*.18,-.22,.22);
 // Extend the existing hovercraft silhouette, rather than simplifying it.
 if(!reduced)for(let i=0;i<3;i++)line(c,[[x-8+i*8,550],[x-8+i*8,567+Math.min(19,(m.time*80+i*9)%20)]],i===1?'#e6b4ff90':'#70e5f05c',3-i*.4);
 line(c,[[240+(m.lane-1)*123-25,565],[240+(m.lane-1)*123+25,565]],'#c1f8fa80',2);
 c.save();c.translate(x,518);c.rotate(tilt);
 polygon(c,[[-27,27],[-16,-13],[0,-34],[16,-13],[27,27],[11,20],[0,10],[-11,20]],'#24395e','#a4f6ff');
 polygon(c,[[-12,9],[0,-29],[12,9],[0,17]],'#6079af','#c1e9ff');
 polygon(c,[[-6,-9],[0,-21],[6,-9],[0,4]],'#d4faff');
 line(c,[[-22,24],[-14,13]],'#d9a3ff',3);line(c,[[22,24],[14,13]],'#d9a3ff',3);
 if(m.shield>0){circle(c,0,0,36,'#9ceaf212');c.strokeStyle='#a6f1f9';c.lineWidth=2;c.stroke();}
 if(m.slow>0){c.setLineDash([5,5]);c.strokeStyle='#e7c8ff';c.lineWidth=2;c.beginPath();c.ellipse(0,12,34,17,0,0,Math.PI*2);c.stroke();c.setLineDash([]);}
 c.restore();
}
export function enhanceNeonPresentation(m){const draw=m.draw.bind(m),update=m.update.bind(m);m.neonMilestone=0;m.neonDistance=0;
 m.update=dt=>{update(dt);m.neonDistance+=(.22+Math.min(.2,m.time*.0015))*dt*100;const milestone=Math.floor(m.score/250);if(milestone>m.neonMilestone){m.neonMilestone=milestone;m.say(`${milestone*250} ENERGY · clean steering`);}};
 m.draw=c=>{draw(c);paintNeonVehicle(c,m);if(m.score>=500)line(c,[[2,180],[2,594]],'#8ce9ff55',2);};return m;
}
function environment(c,m){const z=m.zone,t=m.reducedMotion?0:m.distance*.05;backdrop(c,z.sky,'#131626');stars(c,m.reducedMotion?0:m.time);city(c,t*.25);
 if(z.motif==='skyline')for(let i=0;i<9;i++){const h=25+i*13%60;polygon(c,[[i*61,180],[i*61,180-h],[i*61+17,170-h],[i*61+29,180]],'#29305d',z.secondary+'40');}
 if(z.motif==='arches')for(let i=0;i<7;i++){const k=(i+.3)/7;line(c,[[240-235*k,598],[240-132*k,115+90*(1-k)],[240+132*k,115+90*(1-k)],[240+235*k,598]],z.accent+'38',2);}
 if(z.motif==='billboards')for(let i=0;i<6;i++){const x=i%2?390:15,y=100+i*60;rect(c,x,y,65,30,z.secondary+'18',4);line(c,[[x+6,y+18],[x+17,y+18],[x+22,y+8],[x+28,y+24],[x+34,y+18],[x+58,y+18]],z.accent+'80',2);}
 if(z.motif==='conduits')for(let i=0;i<5;i++){const x=18+i*102;line(c,[[x,0],[x,80],[x+25,110],[x+25,166]],z.accent+'55',4);circle(c,x+25,164,5,z.secondary);}
 if(z.motif==='lattice')for(let i=0;i<8;i++){line(c,[[i*70-80,0],[i*70+80,180]],z.accent+'24',1);line(c,[[i*70+80,0],[i*70-80,180]],z.accent+'24',1);} 
 if(z.motif==='orbits')for(let i=0;i<4;i++){c.strokeStyle=z.secondary+'45';c.lineWidth=2;c.beginPath();c.ellipse(240,108,100+i*26,28+i*12,-.2,0,Math.PI*2);c.stroke();}
}
function hazard(c,x,y,s,zone,moving){polygon(c,[[x-s,y-s*.36],[x+s,y-s*.36],[x+s,y+s*.45],[x-s,y+s*.45]],'#293244',zone.accent);
 for(let j=-1;j<=1;j++)line(c,[[x+j*s*.5,y-s*.22],[x+(j+.4)*s*.5,y+s*.25]],'#ffd494',Math.max(2,s*.13));
 // Zone-specific structure sits outside the shared, unmistakable danger stripes.
 if(zone.motif==='arches')line(c,[[x-s,y],[x-s,y-s*.58],[x+s,y-s*.58],[x+s,y]],zone.secondary,2);
 if(zone.motif==='billboards')line(c,[[x-s,y-s*.5],[x-s*.4,y-s*.5],[x-s*.2,y-s*.7],[x+s*.1,y-s*.4],[x+s*.3,y-s*.5],[x+s,y-s*.5]],zone.secondary,2);
 if(zone.motif==='conduits'){circle(c,x-s,y,s*.15,zone.secondary);circle(c,x+s,y,s*.15,zone.secondary);}
 if(zone.motif==='lattice'){line(c,[[x-s,y-s*.5],[x+s,y+s*.6]],zone.secondary+'80',1);line(c,[[x+s,y-s*.5],[x-s,y+s*.6]],zone.secondary+'80',1);}
 if(zone.motif==='orbits'){c.strokeStyle=zone.secondary+'90';c.lineWidth=1;c.beginPath();c.ellipse(x,y,s*1.15,s*.64,0,0,Math.PI*2);c.stroke();}
 if(moving){text(c,'↔',x,y+s*.22,Math.max(10,s*.6),'#fff4df');}
}
function pickup(c,kind,x,y,s,accent){if(kind==='shard')diamond(c,x,y,s*.45,accent);
 if(kind==='crystal'){polygon(c,[[x,y-s*.7],[x+s*.4,y-s*.2],[x+s*.3,y+s*.5],[x-s*.3,y+s*.5],[x-s*.4,y-s*.2]],'#eed3ff','#c9a9ff');line(c,[[x,y-s*.5],[x,y+s*.35]],'#ffffff',2);}
 if(kind==='orb'){circle(c,x,y,s*.48,'#f4c9e2');c.strokeStyle='#fff2fb';c.lineWidth=2;c.beginPath();c.arc(x,y,s*.65,0,Math.PI*2);c.stroke();line(c,[[x-s*.2,y],[x+s*.2,y]],'#392843',2);}
 if(kind==='shield')polygon(c,[[x-s*.48,y-s*.45],[x+s*.48,y-s*.45],[x+s*.3,y+s*.28],[x,y+s*.6],[x-s*.3,y+s*.28]],'#9ee7f2','#efffff');
 if(kind==='slow'){circle(c,x,y,s*.6,'#d8baff');line(c,[[x,y-s*.35],[x,y],[x+s*.3,y]],'#312042',2);}
}
export function paintNeonTrack(c,m){environment(c,m);const a=m.zone.accent;
 polygon(c,[[207,180],[273,180],[476,600],[4,600]],'#141d31');
 for(let lane=0;lane<3;lane++)polygon(c,[[207+lane*22,180],[229+lane*22,180],[4+(lane+1)*157,600],[4+lane*157,600]],lane%2?'#19273b':'#1b2238');
 for(let i=0;i<4;i++)line(c,[[207+i*22,180],[4+i*157,600]],a+'85',i===0||i===3?3:1.5);
 const offset=m.reducedMotion?0:m.distance/240;for(let i=0;i<14;i++){const z=((i/14+offset)%1)**2,left=207-203*z,right=273+203*z,y=180+420*z;
  if(m.zone.motif==='arches'){for(let l=0;l<3;l++)line(c,[[left+(right-left)*(l+.15)/3,y],[left+(right-left)*(l+.85)/3,y]],a+'40',2);}
  else if(m.zone.motif==='lattice'){line(c,[[left,y],[right,y+20*z]],a+'24',1);line(c,[[right,y],[left,y+20*z]],a+'24',1);}
  else if(m.zone.motif==='orbits'){for(let l=0;l<3;l++)circle(c,left+(right-left)*(l+.5)/3,y,Math.max(1,3*z),a+'40');}
  else {line(c,[[left,y],[right,y]],a+'24',1);if(m.zone.motif==='conduits')line(c,[[left,y],[left+12*z,y-18*z]],m.zone.secondary+'60',3);if(m.zone.motif==='billboards')line(c,[[right-16*z,y],[right-8*z,y-8*z],[right,y]],m.zone.secondary+'60',2);}
 }
 const visible=m.rows.filter(r=>r.at-m.distance<220&&r.at-m.distance>-45).sort((r,s)=>s.at-r.at);
 for(const r of visible){const remaining=r.at-m.distance,z=clamp(1-remaining/220,0,1.18),depth=z**1.6,y=180+340*depth,s=8+24*depth;
  for(let lane=0;lane<3;lane++)if(r.blocked&(1<<lane)){
   const from=(lane+2)%3,blend=r.move?clamp((80-remaining)/40,0,1):1,display=r.move?from+(lane-from)*blend:lane;
   hazard(c,240+(display-1)*123*depth,y,s,m.zone,r.move);
   if(r.move&&remaining>0&&remaining<85){const x=240+(lane-1)*123*depth;c.setLineDash([4,3]);c.strokeStyle='#ffe2a1';c.strokeRect(x-s,y-s*.7,s*2,s*1.4);c.setLineDash([]);text(c,'!',x,y-s*.9,12,'#fff2cf');}
  }
  if(!r.checked)pickup(c,r.pickup,240+(r.pickupLane-1)*123*depth,y-s*1.1,s,a);
 }
 const intensity=clamp((m.speed()-38)/32,0,1);if(!m.reducedMotion)for(let i=0;i<5;i++){const y=230+(i*71+m.distance*2)%310;line(c,[[12,y],[12,y+12+intensity*28]],a+'55',1);line(c,[[468,y],[468,y+12+intensity*28]],a+'55',1);}
 if(m.pulseFlash>0&&!m.reducedMotion){c.strokeStyle='#e2c1ff';c.lineWidth=2;c.beginPath();c.ellipse(240+(m.visual-1)*123,518,40+(1-m.pulseFlash/.7)*80,20,0,0,Math.PI*2);c.stroke();}
 paintNeonVehicle(c,m);text(c,m.zone.name.toUpperCase(),240,32,15,a);text(c,'UNRANKED · DEVICE COLLECTION',240,590,11,'#d4dfef');
}
