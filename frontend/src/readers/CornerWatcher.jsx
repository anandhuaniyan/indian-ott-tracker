import React,{useEffect,useRef} from 'react';

// Prefer the authored corner in the prose gutter. Narrow screens use a reserved
// toolbar title slot instead; neither the story nor the controls are covered.
export function watcherPlacement({width,height,prose,toolbar,size,corner}) {
  const left=corner==='top-left',gutter=left?prose.left:width-prose.right;
  if(gutter>=size+24)return {left:left?12:width-size-12,top:corner==='bottom-right'?height-size*1.5-90:Math.max(12,(toolbar.bottom||toolbar.top)+12),width:size,height:size*1.5,corner};
  const small=Math.min(64,size);
  return {left:width-small-16,top:Math.max(8,toolbar.top+8),width:small,height:88,corner:'top-right-slot'};
}

export default function CornerWatcher({sequence}) {
  const stage=useRef(null),figure=useRef(null),close=useRef(null);
  useEffect(()=>{
    const config=sequence.event.watcher;let raf;
    const tick=()=>{
      const now=performance.now(),toolbar=document.querySelector('.reader-toolbar')?.getBoundingClientRect(),prose=document.querySelector('.reader-prose')?.getBoundingClientRect();
      if(!stage.current || !toolbar || !prose)return;
      const placement=watcherPlacement({width:innerWidth,height:innerHeight,toolbar,prose,size:config.size,corner:config.corner});
      const revealing=sequence.watcherPhase==='scare' && now>=sequence.reveal;
      const stillCorner=sequence.reducedMotion && config.reduced_motion==='still-corner';
      stage.current.dataset.phase=revealing?'scare':'watching';stage.current.dataset.corner=placement.corner;
      const age=Math.max(0,(now-sequence.start)/1000),idle=!sequence.reducedMotion && config.idle!=='still';
      const hiddenBlink=idle && config.idle==='disappear' && age%9>8.82;
      Object.assign(figure.current.style,{left:`${placement.left}px`,top:`${placement.top}px`,width:`${placement.width}px`,height:`${placement.height}px`,opacity:now<sequence.start || hiddenBlink || (revealing&&!stillCorner)?0:revealing?1:.82,transform:idle&&config.idle==='head-tilt'?`rotate(${Math.sin(age*.4)*.65}deg) translateY(${Math.sin(age*.7)*.6}px)`:'none'});
      const opacity=revealing&&!stillCorner?1:0;
      close.current.style.opacity=String(opacity);
      close.current.style.transform=!sequence.reducedMotion && config.scare==='snap-forward' && revealing?`scale(${1+Math.min(1,(now-sequence.reveal)/80)*.035})`:'none';
      if(revealing && config.exit==='quick-fade' && now>sequence.end-80){const fade=Math.max(0,(sequence.end-now)/80);close.current.style.opacity=String(opacity*fade);if(stillCorner)figure.current.style.opacity=String(fade);}
      raf=requestAnimationFrame(tick);
    };
    tick();return()=>cancelAnimationFrame(raf);
  },[sequence]);
  return <div ref={stage} className="reader-watcher-stage" data-phase="watching" data-reveal={sequence.reveal||''} data-event={sequence.event.id} data-reduced={sequence.reducedMotion} aria-hidden="true">
    <img ref={figure} className="reader-corner-watcher" src={sequence.url} alt="" decoding="async"/>
    <img ref={close} className="reader-watcher-close" src={sequence.closeUrl} alt="" decoding="async"/>
  </div>;
}
