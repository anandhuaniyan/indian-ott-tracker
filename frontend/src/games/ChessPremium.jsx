import React,{useEffect,useRef} from 'react';
import {ChessPiece} from './ChessArt';

const value={p:1,n:3,b:3,r:5,q:9,k:0};
const names={p:'pawn',n:'knight',b:'bishop',r:'rook',q:'queen',k:'king'};
// Material on the displayed board, including promotions; never an engine score.
export function materialBalance(pieces){
 return Object.values(pieces).reduce((sum,p)=>sum+(p===p.toUpperCase()?1:-1)*(value[p.toLowerCase()]||0),0);
}
export function PlayerPanel({player,state,mp,pieces,moves,children}){
 if(!player)return null;
 const color=state.colors[player.id],white=color==='white',local=player.id===state.you;
 const captured=moves.filter(m=>m.captured_piece&&(m.captured_piece===m.captured_piece.toUpperCase())!==white).map(m=>m.captured_piece);
 const balance=materialBalance(pieces)*(white?1:-1),rating=player.rating;
 const connection=player.is_bot?'Computer':local?(mp.connected?'Connected':'Reconnecting'):player.connected===false?'Disconnected':player.connected===true?'Connected':null;
 return <section className="chess-player-panel" data-active={state.state==='PLAYING'&&state.current_turn===player.id} data-local={local} aria-label={`${local?'Your':'Opponent'} player panel`}>
  <ChessPiece piece={white?'K':'k'}/><div className="chess-player-identity"><strong>{player.name}{local?' · You':''}</strong><span>{white?'White':'Black'}{player.is_bot?` · ${player.bot_difficulty||'Computer'} · Unrated`:''}{Number.isFinite(rating)?` · ${rating}`:''}{connection?` · ${connection}`:''}</span>
  <div className="chess-player-captures" aria-label={`${white?'White':'Black'} captured ${captured.map(p=>names[p.toLowerCase()]).join(', ')||'no pieces'}`}>
   {captured.map((p,i)=><span key={i} aria-hidden="true"><ChessPiece piece={p}/></span>)}
   {balance>0&&<small aria-label={`${color} material advantage ${balance}; material count only, not engine evaluation`}>+{balance}</small>}
  </div></div>{children}
 </section>;
}
export function notationRows(moves,rootFen){
 const parts=rootFen.split(' '),rootBlack=parts[1]==='b',start=Number(parts[5])||1,rows=[];
 moves.forEach((move,i)=>{const offset=i+(rootBlack?1:0),number=start+Math.floor(offset/2),side=offset%2?'black':'white';let row=rows.at(-1);if(row?.number!==number){row={number};rows.push(row);}row[side]={...move,ply:i+1};});
 return rows;
}
export function MoveList({moves,rootFen,ply,onChange,finished}){
 const scroller=useRef(null);
 useEffect(()=>{
  const list=scroller.current,active=list?.querySelector('[aria-current="step"]');
  if(!active)return;
  const a=active.getBoundingClientRect(),b=list.getBoundingClientRect();
  if(a.top<b.top)list.scrollTop-=b.top-a.top;else if(a.bottom>b.bottom)list.scrollTop+=a.bottom-b.bottom;
 },[ply,moves.length]);
 return <details className="chess-move-list" open><summary>Move history <span>{moves.length} plies</span></summary>
  <div className="chess-notation-header" aria-hidden="true"><span>Move</span><span>White</span><span>Black</span></div>
  <ol className="chess-notation" ref={scroller} aria-label="Recorded chess moves">
   {notationRows(moves,rootFen).map(row=><li key={row.number}><span>{row.number}.</span>{['white','black'].map(side=>row[side]?<button type="button" key={side} aria-label={`View move ${row[side].ply}: ${row[side].san}`} aria-current={ply===row[side].ply?'step':undefined} onClick={()=>onChange(row[side].ply)}>{row[side].san}</button>:<span key={side} aria-label={`No ${side} move`}>—</span>)}</li>)}
  </ol>{!moves.length&&<p>The first move will appear here.</p>}
  <p className="chess-notation-help">{finished?'Review any recorded move.':'Select a recorded move to review. Live clocks continue.'} No suggested moves.</p>
 </details>;
}
