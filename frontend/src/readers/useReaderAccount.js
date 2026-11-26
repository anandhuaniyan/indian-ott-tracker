import { useCallback, useEffect, useRef, useState } from "react";
import { API, userGet, userPost } from "../services/api";
import { normalizePreferences } from "./sceneEngine";

const key="ott-reader-anonymous-v1";
export function readAnonymous() {
  try {
    const saved=JSON.parse(localStorage.getItem(key)||"{}");
    const valid=row=>row && Number.isInteger(row.novel_id) && Number.isInteger(row.chapter_id) && typeof row.passage_id==='string' && row.passage_id.length<=64;
    return {progress:Array.isArray(saved.progress)?saved.progress.filter(valid).slice(0,100).map(row=>({...row,percent:Number.isFinite(row.percent)?Math.min(100,Math.max(0,row.percent)):0})):[],bookmarks:Array.isArray(saved.bookmarks)?saved.bookmarks.filter(valid).slice(0,200):[],preferences:normalizePreferences(saved.preferences||{})};
  }
  catch { return {progress:[],bookmarks:[],preferences:normalizePreferences()}; }
}
export function useReaderAccount() {
  const [identity,setIdentity]=useState(undefined),[state,setState]=useState(readAnonymous),[notice,setNotice]=useState("");
  const generation=useRef(0);
  useEffect(()=>{
    let alive=true;
    const load=async()=>{
      const gen=++generation.current;setIdentity(undefined);setState(readAnonymous());
      try {
        const user=await userGet('/api/v1/auth/me');
        const data=await userGet('/api/v1/readers-corner/me');
        if(alive && gen===generation.current){setIdentity(user);setState({...data,preferences:normalizePreferences(data.preferences)});setNotice("");}
      } catch(error){if(alive && gen===generation.current){setIdentity(null);if(error.status && error.status!==401)setNotice('Account sync unavailable. Reading continues on this device.');}}
    };
    load();window.addEventListener('user-auth-changed',load);
    return()=>{alive=false;generation.current++;window.removeEventListener('user-auth-changed',load);};
  },[]);
  const update=useCallback(updater=>setState(previous=>{
    const next=updater(previous);
    if(identity===null) try {localStorage.setItem(key,JSON.stringify(next));}catch {setNotice('Browser storage is unavailable; progress lasts for this session.');}
    return next;
  }),[identity]);
  const saveProgress=useCallback(async location=>{
    update(previous=>({...previous,progress:[{...location,updated_at:new Date().toISOString()},...previous.progress.filter(p=>p.novel_id!==location.novel_id)].slice(0,100)}));
    if(identity) try{await userPost('/api/v1/readers-corner/me/progress',{novel_id:location.novel_id,chapter_id:location.chapter_id,passage_id:location.passage_id});}catch{setNotice('Progress is saved in this session; account sync will retry at your next passage.');}
  },[identity,update]);
  const bookmark=async location=>{
    const existing=state.bookmarks.find(b=>b.chapter_id===location.chapter_id && b.passage_id===location.passage_id);
    try {
      if(existing && identity){const r=await fetch(`${API}/api/v1/readers-corner/me/bookmarks/${existing.id}`,{method:'DELETE',credentials:'include'});if(!r.ok)throw new Error();}
      const saved=!existing ? identity ? await userPost('/api/v1/readers-corner/me/bookmarks',location) : {...location,id:crypto.randomUUID?.()||`${Date.now()}-${Math.random()}`} : null;
      update(previous=>({...previous,bookmarks:existing?previous.bookmarks.filter(b=>b.id!==existing.id):[saved,...previous.bookmarks].slice(0,200)}));
    }catch{setNotice('Bookmark could not be saved. Please try again.');}
  };
  const savePreferences=useCallback(async preferences=>{
    const safe=normalizePreferences(preferences);update(previous=>({...previous,preferences:safe}));
    if(identity)try{await userPost('/api/v1/readers-corner/me/preferences',safe);}catch{setNotice('Settings apply here; account sync is currently unavailable.');}
  },[identity,update]);
  return {identity,state,notice,saveProgress,bookmark,savePreferences};
}
