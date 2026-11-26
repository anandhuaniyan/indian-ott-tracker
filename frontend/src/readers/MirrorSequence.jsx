import React,{useEffect,useRef} from 'react';

export function mirrorFrame(elapsed,tension=3.2,reduced=false){
  if(reduced)return elapsed<tension?1:5;
  if(elapsed>=tension)return elapsed<tension+.07?5:elapsed<tension+.15?6:7;
  return Math.min(4,Math.max(0,Math.floor((elapsed-.5)/((tension-.5)/5))));
}
export default function MirrorSequence({sequence}){
  const root=useRef(null),reflection=useRef(null),creature=useRef(null),fallback=useRef(null);
  useEffect(()=>{
    const scene=sequence.event.scene,img=new Image();let live=true,raf;
    const stats={frames:0,gaps:[],poses:new Set(),last:0};
    img.src=sequence.url;
    const paint=()=>{
      if(!live)return;const now=performance.now(),elapsed=Math.max(0,(now-sequence.start)/1000),impact=elapsed>=scene.tension;
      const index=Math.min(scene.frames-1,Math.round(mirrorFrame(elapsed,scene.tension,sequence.reducedMotion)/7*(scene.frames-1))),w=img.naturalWidth/scene.columns,h=img.naturalHeight/scene.rows;
      if(img.complete&&w&&h){
        for(const canvas of [reflection.current,creature.current]){
          const ctx=canvas?.getContext('2d');if(ctx){if(canvas.width!==w){canvas.width=w;canvas.height=h;}ctx.clearRect(0,0,w,h);ctx.drawImage(img,index%scene.columns*w,Math.floor(index/scene.columns)*h,w,h,0,0,w,h);}else if(fallback.current){fallback.current.style.display='block';fallback.current.style.backgroundImage=`url(${sequence.url})`;fallback.current.style.backgroundPosition=`${index%scene.columns/(scene.columns-1)*100}% ${Math.floor(index/scene.columns)/(scene.rows-1)*100}%`;}
        }
        stats.poses.add(index);
      }
      if(root.current){
        root.current.dataset.phase=elapsed<.5?'sign':impact?'impact':'reflection';root.current.dataset.pose=index;
        root.current.dataset.stats=JSON.stringify({frames:stats.frames,poses:[...stats.poses],maxGap:Math.max(0,...stats.gaps)});
        if(creature.current){creature.current.style.opacity=impact?'1':'0';creature.current.style.transform=sequence.reducedMotion?'none':`scale(${impact?1+Math.min(.12,(elapsed-scene.tension)*.8):1})`;}
        const jolt=!sequence.reducedMotion && impact && elapsed<scene.tension+.16?Math.sin((elapsed-scene.tension)*100)*3*sequence.intensity:0;
        root.current.style.transform=`translateX(${jolt}px)`;
      }
      if(stats.last)stats.gaps.push(now-stats.last);stats.last=now;stats.frames++;
      if(now<sequence.end)raf=requestAnimationFrame(paint);
    };
    raf=requestAnimationFrame(paint);
    return()=>{live=false;cancelAnimationFrame(raf);img.src='';};
  },[sequence]);
  return <div ref={root} className={`reader-mirror-stage reader-scene-${sequence.event.scene.kind}`} data-phase="sign" aria-hidden="true" data-reveal={sequence.reveal}>
    <div className="reader-mirror-darkness"/>
    <div className="reader-reflection-well"><div className="reader-reflection-ring"/><canvas ref={reflection} className="reader-reflection-queen"/><div className="reader-reflection-water"/></div>
    <canvas ref={creature} className="reader-mirror-creature"/>
    <div ref={fallback} className="reader-mirror-fallback" style={{backgroundSize:`${sequence.event.scene.columns*100}% ${sequence.event.scene.rows*100}%`}}/>
  </div>;
}
