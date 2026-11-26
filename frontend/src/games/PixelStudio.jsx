import React,{useEffect,useRef,useState} from 'react';
import {createPortal} from 'react-dom';
import {PIXEL_COLLECTION,PIXEL_STORAGE_KEY,availablePixelArt,completePixelProgress,nextPixelArt,readPixelProgress,savePixelProgress} from './pixelCollection';
import './pixel-studio.css';

export function PixelPreview({art,label,className=''}){
  return <svg className={'pixel-preview '+className} viewBox={`0 0 ${art.width} ${art.width}`} role="img" aria-label={label} shapeRendering="crispEdges">
    {art.cells.map((v,i)=><rect key={i} x={i%art.width} y={Math.floor(i/art.width)} width="1" height="1" fill={art.palette[v]}/>)}
  </svg>;
}

export default function PixelStudio({resultHost,snapshot,mode,onPlay,onReplay,onNext,onFinish}){
  const [progress,setProgress]=useState(readPixelProgress),[saved,setSaved]=useState(()=>{try{localStorage.getItem(PIXEL_STORAGE_KEY);return true;}catch{return false;}}),[tier,setTier]=useState('Easy'),[help,setHelp]=useState(()=>!readPixelProgress().guidanceDismissed);
  const completedRevision=useRef(null),resultHeading=useRef(null),[gallery,setGallery]=useState(mode==='READY');
  useEffect(()=>{
    if(!snapshot?.complete||!snapshot.collectionId||completedRevision.current===snapshot.revision)return;
    completedRevision.current=snapshot.revision;
    // Functional state updater stays pure: storage is written only by the event/effect below.
    setProgress(old=>completePixelProgress(old,snapshot.collectionId,snapshot.corrections));
  },[snapshot?.complete,snapshot?.revision,snapshot?.collectionId,snapshot?.corrections]);
  const firstWrite=useRef(true);
  useEffect(()=>{if(firstWrite.current){firstWrite.current=false;return;}setSaved(savePixelProgress(progress));},[progress]);
  useEffect(()=>{if(mode==='LEVEL COMPLETE')resultHeading.current?.focus({preventScroll:true});},[mode]);
  useEffect(()=>{if(mode==='PLAYING')setGallery(false);},[mode]);
  if(!snapshot)return null;
  const art={...snapshot},count=Object.keys(progress.completed).length,busy=['PLAYING','PAUSED','LEVEL COMPLETE'].includes(mode),next=nextPixelArt(snapshot.collectionId,progress);
  const dismiss=()=>{setHelp(false);setProgress(old=>({...old,guidanceDismissed:true}));};
  return <section className="pixel-studio" aria-label="Pixel art studio">
    <div className="pixel-studio-heading"><div><p className="game-kicker">{snapshot.practice?'COLLECTION / PRACTICE · NO RANKED SCORE':'PIXEL STUDIO'}</p><h2>{snapshot.name}</h2><p>{snapshot.tier} · {snapshot.width} × {snapshot.width} cells</p></div><button aria-expanded={help} onClick={()=>setHelp(v=>!v)}>Painting guide</button></div>
    {help&&<aside className="pixel-guidance" aria-label="Painting guide"><strong>A little colour, one cell at a time.</strong><p>Select a numbered paint and tap or drag across matching numbers. The outlined cells match your paint. The reference shows the finished artwork.</p><p>Flood paint fills one connected region of your selected colour (three uses in Collection and Remix/Daily; unavailable in ranked Classic). Zoom artwork makes cells larger. Turn <strong>Pan zoomed artwork</strong> on to move the view without painting, then off to paint.</p><p>Keyboard: 1–5 selects paint, arrows move the outlined cell, Space paints; E flood-fills when available. On-screen movement and <strong>Paint selected cell</strong> work too. Escape pauses.</p><button onClick={dismiss}>Got it</button></aside>}
    <div className="pixel-studio-progress"><div><strong>{Math.round(snapshot.filled/snapshot.total*100)}% painted</strong><span>{snapshot.filled} / {snapshot.total} cells · {snapshot.corrections} corrections</span><progress aria-label="Artwork completion" max={snapshot.total} value={snapshot.filled}/><p>Selected: <strong>Paint {snapshot.selected+1}</strong> · {snapshot.remaining[snapshot.selected]} cells left<br/>Outlined cell: row {Math.floor(snapshot.focus/snapshot.width)+1}, column {snapshot.focus%snapshot.width+1} · needs paint {snapshot.needed}</p></div><figure><PixelPreview art={art} label={`Finished reference for ${snapshot.name}`}/><figcaption>Finished reference</figcaption></figure></div>
    <p className="pixel-feedback" role="status" aria-live="polite" aria-atomic="true">{snapshot.complete?'Every cell painted. Your artwork is ready.':snapshot.feedback}</p>
    {mode==='LEVEL COMPLETE'&&resultHost?.current&&createPortal(<div className="pixel-studio"><section className="pixel-result" aria-label="Artwork results"><div><PixelPreview art={art} label={`Completed artwork: ${snapshot.name}`} className="pixel-reveal"/></div><div><h3 tabIndex="-1" ref={resultHeading}>Artwork complete</h3><p>{snapshot.name} · {snapshot.total} cells</p><p>{Math.floor(snapshot.seconds/60)}:{String(Math.floor(snapshot.seconds%60)).padStart(2,'0')} painting time · {snapshot.corrections} corrections</p><p>{snapshot.practice?`Collection ${count} / ${PIXEL_COLLECTION.length} complete. No ranked score earned.`:'Your edition score and original rules are unchanged. Replay starts unranked practice; finish your run first to save its score.'}</p><div className="pixel-result-actions"><button className="game-primary" onClick={()=>snapshot.practice?onPlay(next.id):onNext()}>{snapshot.practice?'Next artwork':'Next level'}</button><button onClick={onReplay}>Replay this artwork{snapshot.practice?'':' · practice'}</button><button onClick={onFinish}>{snapshot.practice?'Finish practice':'Finish run'}</button></div></div></section></div>,resultHost.current)}
    <details className="pixel-gallery" open={gallery} onToggle={e=>setGallery(e.currentTarget.open)}><summary>Art collection · {count} / {PIXEL_COLLECTION.length} complete</summary><p>Original artworks for relaxed, noncompetitive practice. Start with eight artworks across all three tiers; more appear as you finish different pieces. {busy&&!snapshot.practice?'Finish this edition run to start collection practice.':''}</p><div className="pixel-tier-controls" role="group" aria-label="Gallery difficulty">{['Easy','Medium','Advanced'].map(t=><button key={t} aria-pressed={tier===t} onClick={()=>setTier(t)}>{t}</button>)}</div><div className="pixel-gallery-grid">{PIXEL_COLLECTION.filter(p=>p.tier===tier).map(p=>{const available=availablePixelArt(p,progress),done=progress.completed[p.id];return <button key={p.id} className="pixel-gallery-item" disabled={!available||busy&&!snapshot.practice} aria-label={`${p.name}, ${p.tier}, ${done?'completed':available?'available':`complete ${p.unlockAt} different artworks to unlock`}`} onClick={()=>{setGallery(false);onPlay(p.id);}}><PixelPreview art={p} label={`${p.name} thumbnail`}/><strong>{p.name}</strong><span>{p.tier} · {p.width} × {p.width}</span><span>{done?'Completed · Replay':available?'Available · Paint':`Unlock at ${p.unlockAt} completed`}</span></button>;})}</div></details>
    <p className="pixel-device-note" role="status">{saved?'Collection completion and guidance are saved on this device only.':'Device storage is unavailable. This session works, but collection progress may be lost on reload.'} Clearing browser data removes this collection record; it does not affect your online scores.</p>
  </section>;
}
