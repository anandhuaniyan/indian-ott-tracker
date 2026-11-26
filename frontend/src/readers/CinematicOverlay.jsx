import React,{useEffect,useRef} from 'react';
import MirrorSequence from './MirrorSequence';
import CornerWatcher from './CornerWatcher';

export function creatureFrames(sequence,mobile=false) {
  const {event,reducedMotion,intensity}=sequence;
  const direction=event.direction==='left'?-1:event.direction==='right'?1:0;
  const distance=(mobile?12:22)*intensity;
  const scale=reducedMotion?1:1+(mobile?.12:.24)*intensity;
  let from='translate3d(0,0,0) scale(.92)',to=`translate3d(0,0,0) scale(${scale})`;
  if(event.entrance==='materialize')from=to='translate3d(0,0,0) scale(1)';
  if(event.entrance==='cross'){from=`translate3d(${direction||-1}00%,0,0) scale(1)`;to=`translate3d(${-(direction||-1)*distance}%,0,0) scale(1)`;}
  else if(direction)from=`translate3d(${direction*distance}%,0,0) scale(.92)`;
  if(reducedMotion)from=to='translate3d(0,0,0) scale(1)';
  const total=sequence.end-sequence.start,reveal=(sequence.reveal-sequence.start)/total;
  const entrance=Math.min(.2,(event.entranceDuration??.12)*1000/total);
  const exit=1-sequence.exitDuration/total;
  return [
    {offset:0,opacity:0,transform:from},
    {offset:reveal,opacity:0,transform:from},
    {offset:Math.min(exit,reveal+entrance),opacity:1,transform:from},
    {offset:exit,opacity:1,transform:to},
    {offset:1,opacity:0,transform:event.exit==='retreat'&&!reducedMotion?'scale(.85)':to},
  ];
}

export function edgeFrames(sequence) {
  const still=sequence.reducedMotion,total=sequence.end-sequence.start,reveal=(sequence.reveal-sequence.start)/total;
  const pose=still?'none':'scale(1)';
  // A duplicate reveal offset gives an immediate cut, synchronized to the stinger.
  return [{offset:0,opacity:0,transform:pose},{offset:reveal,opacity:0,transform:pose},{offset:reveal,opacity:1,transform:pose},{offset:.9,opacity:1,transform:pose},{offset:1,opacity:0,transform:pose}];
}

export default function CinematicOverlay({sequence}) {
  const image=useRef(null),layer=useRef(null),shadow=useRef(null),flash=useRef(null);
  useEffect(()=>{
    if(!sequence || sequence.event.scene || sequence.event.watcher)return;
    const duration=sequence.end-sequence.start,animations=[],timers=[];
    const animate=(node,frames)=>{
      if(!node?.animate){
        if(node)timers.push(setTimeout(()=>{node.style.opacity=node===image.current?'1':'.65';},Math.max(0,sequence.reveal-performance.now())));
        return;
      }
      const animation=node.animate(frames,{duration,fill:'both',easing:'linear'});
      animation.startTime=document.timeline.currentTime+(sequence.start-performance.now());animations.push(animation);
    };
    const edge=sequence.event.presentation==='edge-haunt';
    animate(image.current,edge?edgeFrames(sequence):creatureFrames(sequence,innerWidth<=640));
    if(edge && !sequence.reducedMotion)animate(shadow.current,[{offset:0,opacity:0,transform:'translateX(110vw)'},{offset:.28,opacity:0,transform:'translateX(110vw)'},{offset:.45,opacity:.32,transform:'translateX(60vw)'},{offset:.75,opacity:.24,transform:'translateX(-25vw)'},{offset:1,opacity:0,transform:'translateX(-30vw)'}]);
    if(edge && sequence.flashing && !sequence.reducedMotion)animate(flash.current,[{offset:0,opacity:0},{offset:.12,opacity:0},{offset:.16,opacity:.12},{offset:.24,opacity:0},{offset:1,opacity:0}]);
    animate(layer.current,[{opacity:0,offset:0},{opacity:.65,offset:(sequence.reveal-sequence.start)/duration},{opacity:.65,offset:1-sequence.exitDuration/duration},{opacity:0,offset:1}]);
    return()=>{animations.forEach(animation=>animation.cancel());timers.forEach(clearTimeout);};
  },[sequence]);
  if(!sequence)return null;
  if(sequence.event.watcher)return <CornerWatcher sequence={sequence}/>;
  if(sequence.event.scene)return <MirrorSequence sequence={sequence}/>;
  return <div className={`reader-horror-overlay ${sequence.event.presentation==='edge-haunt'?'reader-edge-haunt':''}`} data-horror-event={sequence.event.id} data-horror-reveal={sequence.reveal} aria-hidden="true">
    <div ref={layer} className="reader-horror-shade"/>
    {sequence.event.presentation==='edge-haunt'&&<><img ref={shadow} className="reader-passing-shadow" src="/local-reader-art/shadow.png" alt=""/>{sequence.flashing&&!sequence.reducedMotion&&<div ref={flash} className="reader-haunt-flash"/>}</>}
    <img ref={image} className="reader-horror-creature" src={sequence.url} alt="" decoding="async"/>
  </div>;
}
