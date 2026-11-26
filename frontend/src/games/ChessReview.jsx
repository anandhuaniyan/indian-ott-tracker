import React from "react";
import {ChessPiece} from "./ChessArt";

export const START_FEN = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1";

// Display-only replay of authoritative events; never used for legality or scores.
export function replayPieces(initial, moves, ply) {
  const result = {...initial};
  for (const move of moves.slice(0, ply)) {
    const piece = result[move.from] || move.piece;
    delete result[move.from];
    if (move.captured_square) delete result[move.captured_square];
    if (move.en_passant) delete result[move.to[0] + move.from[1]];
    const promotions = {2:"n", 3:"b", 4:"r", 5:"q"};
    const promoted = promotions[move.promotion];
    result[move.to] = promoted ? (piece === piece.toUpperCase() ? promoted.toUpperCase() : promoted) : piece;
    if (move.castling) {
      const rank = move.from[1], right = move.to[0] === "g";
      const from = (right ? "h" : "a") + rank, to = (right ? "f" : "d") + rank;
      result[to] = result[from]; delete result[from];
    }
  }
  return result;
}

export function ReviewControls({moves, ply, onChange, finished=false, newMoves=false, rootFen=START_FEN}) {
  const current=Math.max(0,Math.min(ply??moves.length,moves.length)),history=current<moves.length,move=moves[current-1];
  const rootWhite=rootFen.split(" ")[1]!=="b",white=rootWhite===(current%2===1);
  const number=(Number(rootFen.split(" ")[5])||1)+Math.floor((current-1+(rootWhite?0:1))/2);
  const promotions={2:"knight",3:"bishop",4:"rook",5:"queen"};
  return <nav className="chess-review" aria-label="Chess move history" data-history={history}>
    <div className="chess-review-bar">
      <button type="button" className="mp-btn" disabled={current===0} onClick={()=>onChange(current-1)} aria-label="View previous chess move" title="View previous chess move"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="m10 3-5 5 5 5"/></svg>Previous</button>
      <span className="chess-review-position" role="status" aria-live="polite" aria-atomic="true"><strong>{history?"History":finished?"Final":"Live"}</strong><span>Move {current} / {moves.length}</span>{newMoves&&history&&<small>New move available</small>}</span>
      <button type="button" className="mp-btn" disabled={current===moves.length} onClick={()=>onChange(current+1)} aria-label="View next chess move" title="View next chess move">Next<svg viewBox="0 0 16 16" aria-hidden="true"><path d="m6 3 5 5-5 5"/></svg></button>
    </div>
    <div className="chess-review-caption"><span>{current?`${number}${white?".":"…"} ${move?.san||""} · ${white?"White":"Black"} · ${move?.from}–${move?.to}${move?.castling?" · Castling":""}${move?.en_passant?" · En passant":move?.captured_piece?" · Capture":""}${move?.promotion?` · Promoted to ${promotions[move.promotion]}`:""}`:"Starting position"}</span>{history&&<button type="button" className="mp-btn chess-return-live" aria-label="Return to current chess position" title="Return to current chess position" onClick={()=>onChange(null)}>Return to {finished?"final":"live"}</button>}</div>
    {history&&<p className="chess-history-notice">Read-only history. The live match and clocks continue.</p>}
  </nav>;
}

export function CaptureSummary({moves}) {
  const values={p:1,n:3,b:3,r:5,q:9,k:0};
  const labels={p:"pawn",n:"knight",b:"bishop",r:"rook",q:"queen",k:"king"};
  const white=[],black=[];
  for(const move of moves) if(move.captured_piece) (move.captured_piece===move.captured_piece.toUpperCase()?black:white).push(move.captured_piece.toLowerCase());
  const score=white.reduce((s,p)=>s+values[p],0)-black.reduce((s,p)=>s+values[p],0);
  return <details className="chess-captures"><summary>Captured pieces · {score===0?"equal material captured":`${score>0?"White":"Black"} +${Math.abs(score)} captured value`}</summary>
    <p className="chess-capture-row"><span>White captured: {white.map(p=>labels[p]).join(" · ")||"none"}</span>{white.map((p,i)=><span key={i} className="chess-capture-piece" aria-hidden="true"><ChessPiece piece={p}/></span>)}</p><p className="chess-capture-row"><span>Black captured: {black.map(p=>labels[p]).join(" · ")||"none"}</span>{black.map((p,i)=><span key={i} className="chess-capture-piece" aria-hidden="true"><ChessPiece piece={p.toUpperCase()}/></span>)}</p>
    <small>Captured value is not a position evaluation; promotions can change the material balance.</small>
  </details>;
}

export function ChessGuide() {
  return <details className="chess-guide"><summary>Chess companion · controls and fundamentals</summary>
    <p>Tap your piece, then a marked square. You can also drag a piece. An illegal drop or cancelled gesture never submits a move. Arrow keys move focus; Enter selects; Escape clears selection. Previous and Next browse the recorded moves without undoing them. Return to live to play.</p>
    <p>Develop knights and bishops, compete for the centre, and castle when safe. Before moving, check your opponent’s checks, captures and threats. Avoid moving the same piece repeatedly without a reason.</p>
    <p>Trade pieces thoughtfully when ahead, keep your king active in the endgame, and review the move sequence after a match. Computer levels are casual training opponents, not certified Elo strengths.</p>
    <p>No position hints are provided during rated games. Your clock continues during reconnects. Changing the board finish or flipping the view does not change your match.</p>
  </details>;
}
