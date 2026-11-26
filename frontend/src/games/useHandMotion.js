import {useLayoutEffect,useRef} from "react";
import {useTableMotion} from "./TableMotion";

export {identifyCards} from "./cardIdentity";

export function useHandMotion(order) {
  const ref=useRef(null), previous=useRef(null), wasEnabled=useRef(false), {enabled}=useTableMotion();
  useLayoutEffect(()=>{
    const elements=[...ref.current.querySelectorAll("[data-card-key]")];
    // Batch geometry reads before starting compositor-only animations.
    const next=new Map(elements.map(element=>[element.dataset.cardKey,{element,rect:element.getBoundingClientRect()}]));
    const animations=[];
    if(enabled&&wasEnabled.current&&previous.current) {
      let introduced=0;
      for(const [key,{element,rect}] of next) {
        const old=previous.current.get(key), x=old?old.rect.left-rect.left:0, y=old?old.rect.top-rect.top:12;
        if(!old||Math.abs(x)>.5||Math.abs(y)>.5) {
          const animation=element.animate?.([{transform:`translate(${x}px,${y}px)${old?"":" rotate(-3deg) scale(.96)"}`,opacity:old?1:.45},{transform:"none",opacity:1}],{duration:old?320:380,easing:"cubic-bezier(.2,.8,.2,1)",delay:old?0:Math.min(introduced++*35,105)});
          if(animation) animations.push(animation);
        }
      }
    }
    previous.current=next;wasEnabled.current=enabled;
    const cancel=()=>animations.splice(0).forEach(animation=>animation.cancel());
    const rebase=()=>{
      cancel();
      previous.current=new Map(elements.map(element=>[element.dataset.cardKey,{element,rect:element.getBoundingClientRect()}]));
    };
    // Scrolling or rotating changes the physical coordinate system.
    window.addEventListener("resize",rebase);
    window.addEventListener("scroll",rebase,true);
    return ()=>{cancel();window.removeEventListener("resize",rebase);window.removeEventListener("scroll",rebase,true);};
  },[order,enabled]);
  return ref;
}
