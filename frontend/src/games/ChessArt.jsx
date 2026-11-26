import React, {useId} from "react";

const forms={
  p:<><path d="M35 39h10c-1 14 0 23 10 32H25c10-9 11-18 10-32Z"/><ellipse cx="40" cy="39" rx="12" ry="4"/><circle cx="40" cy="25" r="11"/><path d="M33 20c2-3 5-4 8-4" className="chess-art-glint"/></>,
  r:<><path d="M28 35h24l-3 27 8 9H23l8-9Z"/><path d="M22 15h9v9h5v-9h8v9h5v-9h9v19l-7 5H29l-7-5Z"/><path d="M28 31h24M29 43h22M28 65h24" className="chess-art-engraving"/><path d="M33 46 32 60" className="chess-art-glint"/></>,
  n:<><path d="M23 71c0-10 3-20 12-28l-11 3-7-9 12-12 9-6 1-9 9 7c15 4 16 19 13 31-2 9-1 17 2 23Z"/><path d="M46 22c7 7 9 15 5 24-5 7-12 10-15 19M28 35l9-5M21 39l9 1M43 14l-1 9" className="chess-art-engraving"/><path d="M48 25c3 5 4 9 3 13" className="chess-art-glint"/><circle cx="36" cy="28" r="2.3" className="chess-art-eye"/><path d="M55 24 60 29M56 33l6 3M55 42l6 3" className="chess-art-engraving"/></>,
  b:<><path d="M35 44h10c-2 10 1 20 10 27H25c9-7 12-17 10-27Z"/><path d="M40 12C33 20 25 26 25 34c0 8 7 12 15 12s15-4 15-12c0-8-8-14-15-22Z"/><path d="m42 19 7 13" className="chess-art-cut"/><ellipse cx="40" cy="48" rx="12" ry="3"/><circle cx="40" cy="10" r="3.5"/><path d="M31 31c0-3 2-6 4-8" className="chess-art-glint"/></>,
  q:<><path d="M32 41h16c-3 14-1 23 9 30H23c10-7 12-16 9-30Z"/><path d="m21 22 9 10 2-17 8 15 8-15 2 17 9-10-6 19H27Z"/><ellipse cx="40" cy="42" rx="14" ry="4"/><circle cx="20" cy="20" r="3"/><circle cx="31" cy="12" r="3"/><circle cx="40" cy="9" r="3.5"/><circle cx="49" cy="12" r="3"/><circle cx="60" cy="20" r="3"/><path d="M35 49c0 7-1 12-5 17" className="chess-art-glint"/></>,
  k:<><path d="M32 40h16c-3 15-1 23 9 31H23c10-8 12-16 9-31Z"/><path d="M40 25c-15-10-24 4-16 13l7 7h18l7-7c8-9-1-23-16-13Z"/><ellipse cx="40" cy="45" rx="14" ry="3.5"/><path d="M37 5h6v7h7v6h-7v9h-6v-9h-7v-6h7Z"/><path d="M30 30c-3 1-4 4-2 6M35 52c0 6-1 10-5 14" className="chess-art-glint"/></>
};
export function ChessPiece({piece}) {
  const id=useId().replace(/[^a-zA-Z0-9_-]/g,""),white=piece===piece.toUpperCase();
  const tones=white?["#b9a98a","#f5eedc","#fffdf0","#e8dcc0","#b5a07a"]:["#11151a","#454b50","#697077","#252b31","#080c11"];
  return <svg className="chess-set-piece" data-piece={piece} data-material={white?"ivory":"charcoal"} viewBox="0 0 80 100" width="80" height="100" aria-hidden="true" focusable="false"><defs>
    <linearGradient id={id} gradientUnits="userSpaceOnUse" x1="15" y1="30" x2="65" y2="48">{tones.map((color,i)=><stop key={i} offset={i/4} stopColor={color}/>)}</linearGradient>
    <linearGradient id={`${id}-rim`} x1="0" y1="0" x2="0" y2="1"><stop stopColor={white?"#fff9e6":"#7d858c"}/><stop offset=".45" stopColor={white?"#d6c6a5":"#2d343b"}/><stop offset="1" stopColor={white?"#a18a60":"#10151b"}/></linearGradient>
  </defs><ellipse cx="40" cy="88" rx="27" ry="4.5" fill="#000" opacity=".24"/><ellipse cx="40" cy="87" rx="21" ry="2.5" fill="#000" opacity=".18"/>
    <g fill={`url(#${id})`} stroke={white?"#67583d":"#a2a9ab"} strokeWidth="1.6" strokeLinejoin="round" strokeLinecap="round">{forms[piece.toLowerCase()]}
      <path d="M26 68h28l4 5-3 4H25l-3-4Z" fill={`url(#${id}-rim)`}/>
      <path d="M25 77c-4 1-8 4-9 8 12 5 36 5 48 0-1-4-5-7-9-8Z"/>
      <path d="M16 84c13 4 35 4 48 0v4c-13 5-35 5-48 0Z" fill={`url(#${id}-rim)`}/>
      <path d="M24 80c8-2 23-2 31 0M28 71h23" className="chess-art-glint"/>
    </g>
  </svg>;
}
export default function ChessArt(){return <svg viewBox="0 0 300 250" aria-hidden="true"><defs><linearGradient id="chess-gold"><stop stopColor="#dfbd79"/><stop offset="1" stopColor="#8f6838"/></linearGradient></defs><rect x="28" y="24" width="244" height="202" rx="22" fill="#14252e" stroke="url(#chess-gold)" strokeWidth="5"/>{Array.from({length:64},(_,i)=><rect key={i} x={48+(i%8)*25.5} y={34+Math.floor(i/8)*23} width="25.5" height="23" fill={(i+Math.floor(i/8))%2?"#536f6a":"#d4cbb0"}/>)}<g transform="translate(65 56) scale(1.35)"><ChessPiece piece="K"/></g><g transform="translate(147 66) scale(1.2)"><ChessPiece piece="n"/></g></svg>;}
