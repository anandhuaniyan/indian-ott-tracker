import React,{useLayoutEffect,useRef,useState} from "react";
import {ChessPiece} from "./ChessArt";
import {pieceIdentities,pieceTransform} from "./chessPresentation";
import {replayPieces} from "./ChessReview";

export const CHESS_MOVE_MS=220;
// Display-only append detection: a server reply may contain player AND AI moves.
export function appendedMoves(previous,next){
  if(!previous||!previous.connected||!next.connected||previous.match!==next.match||previous.root!==next.root||previous.black!==next.black||previous.geometry!==next.geometry||previous.reviewing||next.reviewing)return [];
  if(next.moves.length<=previous.moves.length||!previous.moves.every((m,i)=>JSON.stringify(m)===JSON.stringify(next.moves[i])))return [];
  return next.moves.slice(previous.moves.length);
}
export default function ChessMotion({pieces,initial,frame,cell,dragging,selected}){
  const layer=useRef(null),previous=useRef(null),queue=useRef([]),active=useRef(false),timer=useRef(null),animations=useRef([]),generation=useRef(0);
  const [visual,setVisual]=useState(()=>({pieces,ids:pieceIdentities(initial,frame.moves),moving:[],serial:0}));
  const serial=useRef(0);
  const latest=useRef({pieces,initial,frame});latest.current={pieces,initial,frame};
  function cancel(){generation.current++;clearTimeout(timer.current);animations.current.forEach(a=>a.cancel());animations.current=[];queue.current=[];active.current=false;}
  function next(){
    if(active.current||!queue.current.length)return;
    active.current=true;setVisual(queue.current.shift());
  }
  const signature=JSON.stringify(frame);
  useLayoutEffect(()=>{
    const old=previous.current,appended=appendedMoves(old,frame);
    const same=old&&old.connected===frame.connected&&old.match===frame.match&&old.root===frame.root&&old.black===frame.black&&old.geometry===frame.geometry&&old.reviewing===frame.reviewing&&JSON.stringify(old.moves)===JSON.stringify(frame.moves)&&JSON.stringify(old.pieces)===JSON.stringify(pieces);
    previous.current={...frame,pieces};
    if(same)return;
    const reduced=window.matchMedia?.('(prefers-reduced-motion: reduce)').matches||layer.current.closest('[data-effects="off"]');
    if(!appended.length||reduced){cancel();setVisual({pieces,ids:pieceIdentities(initial,frame.moves),moving:[],serial:++serial.current});return;}
    let before=old.pieces;
    for(let i=old.moves.length;i<frame.moves.length;i++){
      const move=frame.moves[i],after=replayPieces(initial,frame.moves,i+1),ids=pieceIdentities(initial,frame.moves.slice(0,i+1));
      const moving=[{from:move.from,to:move.to,piece:before[move.from]}];
      if(move.castling){const right=move.to[0]==='g',rank=move.from[1];moving.push({from:(right?'h':'a')+rank,to:(right?'f':'d')+rank,piece:before[(right?'h':'a')+rank]});}
      queue.current.push({pieces:after,ids,moving,capture:move.captured_piece?{square:move.captured_square||(move.en_passant?move.to[0]+move.from[1]:move.to),piece:move.captured_piece}:null,promotion:!!move.promotion,serial:++serial.current});before=after;
    }
    next();
  },[signature,pieces&&JSON.stringify(pieces)]);
  useLayoutEffect(()=>{
    if(!visual.moving.length)return;
    const token=generation.current;
    // Explicit keyframes survive React's DOM reordering (notably castling).
    animations.current=visual.moving.map(move=>{
      const node=layer.current.querySelector(`[data-chess-piece="${move.to}"]`);
      return node?.animate?.([{transform:pieceTransform(move.from,frame.black,cell)},{transform:pieceTransform(move.to,frame.black,cell)}],{duration:CHESS_MOVE_MS,easing:'cubic-bezier(.2,.65,.3,1)'});
    }).filter(Boolean);
    timer.current=setTimeout(()=>{
      if(token!==generation.current)return;
      animations.current.forEach(a=>a.cancel());animations.current=[];active.current=false;
      if(queue.current.length)next();else setVisual(v=>({...v,landed:v.moving.map(m=>m.to),moving:[],capture:null,promotion:false}));
    },CHESS_MOVE_MS);
  },[visual.serial]);
  useLayoutEffect(()=>()=>cancel(),[]);
  useLayoutEffect(()=>{
    const media=window.matchMedia?.('(prefers-reduced-motion: reduce)'),root=layer.current.closest('[data-effects]');
    const preference=()=>{if(media?.matches||root?.dataset.effects==='off'){cancel();const value=latest.current;setVisual({pieces:value.pieces,ids:pieceIdentities(value.initial,value.frame.moves),moving:[],serial:++serial.current});}};
    media?.addEventListener?.('change',preference);
    const observer=root&&typeof MutationObserver!=='undefined'?new MutationObserver(preference):null;observer?.observe(root,{attributes:true,attributeFilter:['data-effects']});
    return()=>{media?.removeEventListener?.('change',preference);observer?.disconnect();};
  },[]);
  return <div className="chess-pieces" ref={layer} data-motion={visual.moving.length?'travel':'instant'} aria-hidden="true">
    {dragging&&visual.pieces[dragging.from]&&<div className="chess-piece chess-drag-ghost" data-drag-ghost style={{transform:`${pieceTransform(dragging.from,frame.black,cell)} translate(${dragging.dx}px,${dragging.dy}px)`}}><ChessPiece piece={visual.pieces[dragging.from]}/></div>}
    {Object.entries(visual.pieces).map(([square,piece])=>{const moving=visual.moving.find(m=>m.to===square);return <div key={visual.ids[square]||square} data-chess-piece={square} data-held={dragging?.from===square} data-selected={selected===square} data-landed={visual.landed?.includes(square)||false} data-moving={!!moving} className="chess-piece" style={{transform:pieceTransform(square,frame.black,cell)}}><ChessPiece piece={visual.promotion&&moving?moving.piece:piece}/></div>;})}
    {visual.capture&&<div key={'capture-'+visual.serial} className="chess-piece chess-motion-capture" data-captured-piece style={{transform:pieceTransform(visual.capture.square,frame.black,cell)}}><ChessPiece piece={visual.capture.piece}/></div>}
  </div>;
}
