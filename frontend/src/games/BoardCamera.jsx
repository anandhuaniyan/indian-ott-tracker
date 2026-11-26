import React, {cloneElement, useEffect, useLayoutEffect, useRef, useState} from "react";
import "./board-camera.css";

export const CAMERA_MAX = 4;
export function constrainCamera(camera, size, natural = 780) {
  const zoom = Math.max(1, Math.min(CAMERA_MAX, camera.zoom));
  const scale = size / natural * zoom, low = size - natural * scale;
  return {zoom, x: Math.max(low, Math.min(0, camera.x)), y: Math.max(low, Math.min(0, camera.y))};
}
export function zoomCamera(camera, zoom, point, size, natural = 780) {
  const next = Math.max(1, Math.min(CAMERA_MAX, zoom)), ratio = next / camera.zoom;
  return constrainCamera({zoom: next, x: point.x - (point.x-camera.x)*ratio, y: point.y-(point.y-camera.y)*ratio}, size, natural);
}
const midpoint = points => ({x:(points[0].x+points[1].x)/2,y:(points[0].y+points[1].y)/2});
const distance = points => Math.hypot(points[0].x-points[1].x,points[0].y-points[1].y);

// A single, fixed board coordinate system contains every original animation layer.
export default function BoardCamera({children, natural=780, tokenIndex=0, moving=false, paused=false}) {
  const root=useRef(null), viewport=useRef(null), pointers=useRef(new Map()), gesture=useRef(null);
  const suppress=useRef(false), current=useRef({zoom:1,x:0,y:0}), measuredSize=useRef(280);
  const [camera,setCamera]=useState(current.current), [size,setSize]=useState(280);
  const [follow,setFollow]=useState(false), [suspended,setSuspended]=useState(false), [fullscreen,setFullscreen]=useState(false), [notice,setNotice]=useState("");
  const commit=next=>{current.current=next;setCamera(next);};
  const manual=()=>{if(follow)setSuspended(true);};
  useLayoutEffect(()=>{
    let previousWidth=0,previousHeight=0;
    const measure=()=>{
      const width=root.current?.clientWidth || 280;
      const height=window.visualViewport?.height || window.innerHeight;
      if(width===previousWidth && height===previousHeight)return;
      previousWidth=width;previousHeight=height;
      const controls=root.current?.querySelector('.mp-camera-controls')?.offsetHeight || 88;
      const hint=root.current?.querySelector('.mp-camera-hint')?.offsetHeight || 40;
      const landscape=window.matchMedia?.('(orientation: landscape) and (max-height: 500px) and (min-width: 600px)').matches;
      const next=Math.max(1,Math.min(landscape?width-164:width,landscape?height-100:height-controls-hint-110,natural));
      const old=measuredSize.current;
      if(old!==next){const c=current.current;commit(constrainCamera({...c,x:c.x*next/old,y:c.y*next/old},next,natural));measuredSize.current=next;setSize(next);}
      if(pointers.current.size)suppress.current=true;
      pointers.current.clear();gesture.current=null;
    };
    measure();const observer=typeof ResizeObserver==='undefined'?null:new ResizeObserver(measure);
    observer?.observe(root.current);window.addEventListener('resize',measure);window.visualViewport?.addEventListener('resize',measure);
    const changed=()=>{setFullscreen(Boolean(document.fullscreenElement));measure();};
    document.addEventListener('fullscreenchange',changed);
    return ()=>{observer?.disconnect();window.removeEventListener('resize',measure);window.visualViewport?.removeEventListener('resize',measure);document.removeEventListener('fullscreenchange',changed);};
  },[natural]);
  useEffect(()=>{
    const view=viewport.current;
    const wheel=e=>{if(!e.ctrlKey)return;e.preventDefault();manual();const b=view.getBoundingClientRect();commit(zoomCamera(current.current,current.current.zoom*Math.exp(-e.deltaY*.005),{x:e.clientX-b.left,y:e.clientY-b.top},size,natural));};
    view.addEventListener('wheel',wheel,{passive:false});return ()=>view.removeEventListener('wheel',wheel);
  },[size,natural,follow]);
  useEffect(()=>{
    if(!follow||suspended||paused)return;
    let frame;
    const track=()=>{
      const view=viewport.current, board=view?.firstElementChild;
      if(!board||document.querySelector('dialog[open]'))return;
      const token=(moving && board.querySelector('.mp-moving-piece')) || board.querySelector(`.mp-pos-${tokenIndex} .mp-token`) || board.querySelector(`.mp-pos-${tokenIndex}`);
      let settling=false;
      if(token){
        const rect=token.getBoundingClientRect(), bounds=view.getBoundingClientRect(), c=current.current;
        const x=rect.left+rect.width/2-bounds.left,y=rect.top+rect.height/2-bounds.top, margin=Math.min(54,size/4);
        const dx=x<margin?margin-x:x>size-margin?size-margin-x:0,dy=y<margin?margin-y:y>size-margin?size-margin-y:0;
        const reduced=window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
        if(Math.abs(dx)+Math.abs(dy)>1){const next=constrainCamera({...c,x:c.x+dx*(reduced?1:.22),y:c.y+dy*(reduced?1:.22)},size,natural);settling=Math.abs(next.x-c.x)+Math.abs(next.y-c.y)>.2;if(settling)commit(next);}
      }
      if(moving||settling)frame=requestAnimationFrame(track);
    };
    track();return ()=>cancelAnimationFrame(frame);
  },[follow,suspended,paused,moving,tokenIndex,size,natural]);
  const local=e=>{const b=viewport.current.getBoundingClientRect();return {x:e.clientX-b.left,y:e.clientY-b.top};};
  const begin=()=>{
    const points=[...pointers.current.values()], c=current.current;
    gesture.current=points.length>1?{camera:c,mid:midpoint(points),distance:distance(points),pinch:true}:{camera:c,point:points[0],drag:false};
  };
  const down=e=>{
    if(e.button!==0)return;
    if(!pointers.current.size)suppress.current=false;
    pointers.current.set(e.pointerId,local(e));begin();
    if(pointers.current.size>1){suppress.current=true;manual();}
  };
  const move=e=>{
    if(!pointers.current.has(e.pointerId))return;
    pointers.current.set(e.pointerId,local(e));const g=gesture.current, points=[...pointers.current.values()];if(!g)return;
    if(points.length>1 && g.pinch){
      const mid=midpoint(points), zoomed=zoomCamera(g.camera,g.camera.zoom*distance(points)/Math.max(1,g.distance),g.mid,size,natural);
      commit(constrainCamera({...zoomed,x:zoomed.x+mid.x-g.mid.x,y:zoomed.y+mid.y-g.mid.y},size,natural));suppress.current=true;manual();
    }else if(points.length===1){
      const dx=points[0].x-g.point.x,dy=points[0].y-g.point.y;
      if(Math.hypot(dx,dy)>7)g.drag=true;
      if(g.drag){suppress.current=true;if(current.current.zoom>1){manual();commit(constrainCamera({...g.camera,x:g.camera.x+dx,y:g.camera.y+dy},size,natural));}}
    }
    if(suppress.current){e.preventDefault();e.currentTarget.setPointerCapture?.(e.pointerId);}
  };
  const end=e=>{if(e.type==='pointercancel')suppress.current=true;pointers.current.delete(e.pointerId);if(pointers.current.size)begin();else gesture.current=null;};
  const zoom=(factor,point={x:size/2,y:size/2})=>{manual();commit(zoomCamera(current.current,current.current.zoom*factor,point,size,natural));};
  const fit=()=>{manual();pointers.current.clear();gesture.current=null;commit({zoom:1,x:0,y:0});};
  const pan=(x,y)=>{manual();commit(constrainCamera({...current.current,x:current.current.x+x,y:current.current.y+y},size,natural));};
  const toggleFullscreen=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await root.current.closest('.mp-root')?.requestFullscreen();}catch{setNotice('Fullscreen unavailable in this browser. Camera controls still work.');}};
  return <div className="mp-camera" ref={root}>
    <div className="mp-camera-controls" role="group" aria-label="Board camera controls">
      <button className="mp-btn" aria-label="Zoom out" disabled={camera.zoom<=1} onClick={()=>zoom(1/1.35)}>−</button>
      <output aria-label="Board zoom">{Math.round(camera.zoom*100)}%</output>
      <button className="mp-btn" aria-label="Zoom in" disabled={camera.zoom>=CAMERA_MAX} onClick={()=>zoom(1.35)}>+</button>
      <button className="mp-btn" onClick={fit}>Fit board</button>
      <button className="mp-btn" aria-pressed={follow&&!suspended} onClick={()=>{setFollow(!follow||suspended);setSuspended(false);}}>{suspended?'Resume follow':'Follow token'}</button>
      {document.fullscreenEnabled&&<button className="mp-btn" onClick={toggleFullscreen}>{fullscreen?'Exit fullscreen':'Fullscreen'}</button>}
    </div>
    <p className="mp-camera-hint">Pinch or Ctrl+wheel to zoom. Drag to pan when zoomed. Tap a place for details.{suspended?' Token following paused.':''}</p>
    <div ref={viewport} className="mp-camera-viewport" role="group" aria-label="Interactive board camera" tabIndex={0}
      style={{width:size,height:size}} data-zoom={camera.zoom} data-x={camera.x} data-y={camera.y}
      onPointerDown={down} onPointerMove={move} onPointerUp={end} onPointerCancel={end} onLostPointerCapture={e=>{if(e.target===e.currentTarget)end(e);}}
      onClickCapture={e=>{if(suppress.current && e.detail!==0){e.preventDefault();e.stopPropagation();suppress.current=false;}}}
      onKeyDown={e=>{if(e.target!==e.currentTarget)return;const action={ArrowLeft:()=>pan(70,0),ArrowRight:()=>pan(-70,0),ArrowUp:()=>pan(0,70),ArrowDown:()=>pan(0,-70),'+':()=>zoom(1.35),'-':()=>zoom(1/1.35),Home:fit}[e.key];if(action){e.preventDefault();action();}}}>
      {cloneElement(children,{style:{...children.props.style,width:natural,height:natural,minWidth:0,position:'absolute',left:0,top:0,transformOrigin:'0 0',transform:`translate(${camera.x}px, ${camera.y}px) scale(${size/natural*camera.zoom})`}})}
    </div>
    {camera.zoom>1&&<div className="mp-camera-pan" role="group" aria-label="Pan board"><button className="mp-btn" aria-label="Pan left" onClick={()=>pan(70,0)}>←</button><button className="mp-btn" aria-label="Pan up" onClick={()=>pan(0,70)}>↑</button><button className="mp-btn" aria-label="Pan down" onClick={()=>pan(0,-70)}>↓</button><button className="mp-btn" aria-label="Pan right" onClick={()=>pan(-70,0)}>→</button></div>}
    {notice&&<p role="status">{notice}</p>}
  </div>;
}
