import React,{useEffect,useRef,useState} from 'react';
import {useLocation,useNavigationType} from 'react-router-dom';

export function focusTvResults(){
  // Detail request controls can unmount during loading. The frame survives both
  // error recovery and page changes, unlike a conditional detail heading.
  const target=document.getElementById('tv-results-heading')||document.querySelector('.tv-feature');
  if(!target)return;
  target.tabIndex=-1;target.classList.add('tv-focus-target');target.focus({preventScroll:true});
}

// Only TV pathname transitions transfer focus. Filter/query edits keep the user's
// control; a user who moves focus while details load must not have it stolen.
export function TvRouteFocus(){
  const {pathname}=useLocation(),navigationType=useNavigationType(),previous=useRef(null);
  useEffect(()=>{
    if(previous.current===pathname)return;
    const initial=previous.current===null;previous.current=pathname;
    // A client-side entry from the global navigation mounts this component.
    // Direct loads retain the browser's initial focus behavior.
    if(initial&&navigationType==='POP')return;
    const origin=document.activeElement;
    let observer;
    const focus=()=>{
      const target=document.querySelector('.tv-feature h1');if(!target)return;
      const active=document.activeElement;
      if(active===document.body||(active===origin&&(active?.tagName==='A'||active?.matches('.tv-navigation summary')))){
        target.tabIndex=-1;target.classList.add('tv-focus-target');target.focus({preventScroll:true});
      }
      observer?.disconnect();
    };
    observer=new MutationObserver(focus);observer.observe(document.getElementById('root')||document.body,{childList:true,subtree:true});focus();
    return()=>observer.disconnect();
  },[pathname,navigationType]);
  return null;
}

export function ResultFeedback({resource,requestKey,params,unit='series',context=''}){
  const location=useLocation(),scope=new URLSearchParams(params);scope.delete('cursor');scope.sort();
  const trail=location.state?.tvCursorTrail,scopeKey=`${location.pathname}?${scope}`;
  const page=!params.get('cursor')?'Page 1':trail?.scope===scopeKey&&Array.isArray(trail.previous)?`Page ${trail.previous.length+1}`:'Linked page; page number unavailable';
  const count=resource.data?.items?.length||0;
  const issues=resource.data?.response_issues;
  const partial=issues && (issues.omitted||issues.adjusted) ? ` Some catalogue information could not be displayed. ${issues.omitted} records omitted; ${issues.adjusted} records have unconfirmed fields.` : '';
  const message=`${count} ${unit} on this page. ${page}.${context?' '+context:''}${partial}`;
  const identity=`${requestKey}:${resource.loading?'loading':resource.error?'error':message}`;
  const [announcement,setAnnouncement]=useState({});
  useEffect(()=>{
    if(resource.error)return;
    const timer=setTimeout(()=>setAnnouncement({identity,text:resource.loading?'Loading results…':message}),resource.loading?500:200);
    return()=>clearTimeout(timer);
  },[identity,message,resource.loading,resource.error]);
  return <section className="tv-result-feedback" aria-label="Results summary">
    <h2 id="tv-results-heading" tabIndex={-1} className="tv-focus-target">{unit==='series'?'Series results':'Calendar results'}</h2>
    <p className="tv-muted" id="tv-results-status" role="status" aria-live="polite" aria-atomic="true">{announcement.identity===identity?announcement.text:''}</p>
  </section>;
}
