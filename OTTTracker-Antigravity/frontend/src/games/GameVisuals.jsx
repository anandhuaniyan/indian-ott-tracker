import React from "react";
import {DistrictScene, TokenSculpture} from "./TableArtwork";

// Original vector art. Decorative glyphs always accompany readable labels.
export function TableIcon({kind="spark", className=""}) {
  const paths={
    city:<><path d="M4 28V13l7-4v19M11 28V5l10-3v26M21 28V12l7 3v13M2 28h28M15 9h2m-2 5h2m-2 5h2M7 16v2m17 0v2"/></>,
    coin:<><circle cx="16" cy="16" r="13"/><circle cx="16" cy="16" r="9"/><path d="M20 11c-9-4-11 5-4 5s5 9-4 5M16 7v18"/></>,
    hammer:<><path d="m9 4 13 7-4 7-13-7ZM15 16 7 29l-4-2 8-13M22 11l6 4-4 7-6-4"/></>,
    flag:<><path d="M8 29V3m0 1h18l-4 6 4 6H8M3 29h11"/></>,
    chevron:<path d="m6 12 10 10 10-10"/>,
    trophy:<><path d="M8 4h16v9c0 7-16 7-16 0Z"/><path d="M8 7H3v4c0 4 5 5 7 5M24 7h5v4c0 4-5 5-7 5M16 19v7M10 28h12"/></>,
    shield:<><path d="m16 3 11 5v8c0 7-11 13-11 13S5 23 5 16V8Z"/><path d="m10 16 4 4 8-9"/></>,
    mirror:<><path d="M7 5h7v22H7ZM18 5h7v22h-7Z"/><path d="m10 9 2-2m8 18 3-3M4 16H1m30 0h-3"/></>,
    swap:<><path d="M4 10h23l-5-5M28 22H5l5 5M27 10l-5 5M5 22l5-5"/></>,
    reverse:<><path d="M5 12a12 12 0 0 1 21-4l2 3M28 4v7h-7M27 20A12 12 0 0 1 6 24l-2-3M4 28v-7h7"/></>,
    skip:<><circle cx="16" cy="16" r="12"/><path d="m7 7 18 18"/></>,
    cards:<><rect x="5" y="5" width="16" height="22" rx="3"/><path d="M24 8h3v19h-3M10 10h6M10 14h6M10 18h3"/></>,
    focus:<><path d="M4 12V4h8M20 4h8v8M28 20v8h-8M12 28H4v-8"/></>,
    spark:<><path d="m16 3 3 9 10 4-10 4-3 9-3-9-10-4 10-4Z"/><path d="M26 2v6M23 5h6"/></>,
  };
  return <svg className={`mp-icon ${className}`} viewBox="0 0 32 32" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{paths[kind] || paths.spark}</svg>;
}

export function CardSymbol({value}) {
  if (/^\d+$/.test(value)) return <strong className="mp-card-rank">{value}</strong>;
  const type=value.includes("Shield")?"shield":value==="Mirror"?"mirror":value==="Swap Hands"?"swap":value.includes("Skip")?"skip":value.includes("Reverse")||value==="NO-U"?"reverse":value.includes("Draw")?"cards":"spark";
  return <span className="mp-action-art"><TableIcon kind={type}/>{value.includes("Draw") && <b>{value.includes("Four")?"+4":"+2"}</b>}{value.includes("Wild") && <span className="mp-wild-spectrum"/>}</span>;
}

export function SeatToken({seat=0}) {
  return <TokenSculpture seat={seat}/>;
}

export function DistrictArt({type="property",level=0,variant=0}) {
  return <DistrictScene type={type} level={level} variant={variant}/>;
}

export function Dice({values=[1,1],revision=0,rolling=false}) {
  return <div className={`mp-dice mp-real-dice${rolling?" is-rolling":""}`} key={`dice-${revision}`} aria-label={`Dice: ${values.join(" and ")}`}>{values.map((value,i)=><span key={i} className={`mp-die mp-die-${value}`} aria-hidden="true">{Array.from({length:9},(_,p)=><i key={p} className={`mp-pip mp-pip-${p}`}/>)}</span>)}</div>;
}

export function MatchBrief({state,gameKey}) {
  const mine=state.current_turn===state.you, current=state.players.find(p=>p.id===state.current_turn)?.name;
  let label="MAKE YOUR MOVE", instruction=mine?"You’re up. Choose your next play.":`${current || "Another player"} is taking their turn.`;
  if (gameKey==="property-empire" && state.state_subphase==="AUCTION") {
    label="CITY AUCTION";instruction="Bid on the district or pass. Any eligible player can participate.";
  } else if (gameKey==="property-empire" && mine) {
    label=state.balances?.[state.you]<0?"RECOVER YOUR CASH":state.state_subphase==="BUY_DECISION"?"BUILD YOUR EMPIRE":"YOUR ACTION DESK";
    instruction=state.balances?.[state.you]<0?"Sell buildings or mortgage assets before you end your turn.":state.state_subphase==="BUY_DECISION"?"Buy this district or open an auction for everyone.":state.state_subphase==="END_TURN"?"Manage your portfolio, then end your turn.":"Roll the dice to explore the city.";
  } else if (gameKey==="five-lines" && mine) instruction="Select a card, then a highlighted square. Build five in a row.";
  else if (state.pending_penalty?.target===state.you) {label="COUNTER WINDOW";instruction=`Block or reflect +${state.pending_penalty.amount}, or accept the draw.`;}
  else if (state.challenge_state?.challenger_player===state.you) {label="YOUR CHALLENGE";instruction="Accept four cards or challenge the wild play.";}
  else if (mine && state.hand) instruction=`${state.playable_indices?.length || 0} legal cards. Match the colour or symbol, or draw one.`;
  if (state.state==="FINISHED") {label="MATCH COMPLETE";instruction="The final board is preserved. Review your match or play again.";}
  return <section className="mp-match-brief" aria-label="Match guidance"><div className="mp-brief-mark"><TableIcon kind={gameKey==="property-empire"?"spark":gameKey==="five-lines"?"shield":"cards"}/></div><div><p className="mp-eyebrow">{label}</p><p>{instruction}</p></div><div className="mp-round-counter"><strong>{Math.min((state.turns || 0)+(state.state==="FINISHED"?0:1),state.turn_limit || (gameKey==="property-empire"?80:200))}</strong><span>TURN / {state.turn_limit || (gameKey==="property-empire"?80:200)}</span></div></section>;
}

export function ActionEcho({state}) {
  return <div className="mp-action-echo" key={state.action_sequence} aria-label="Latest table action"><TableIcon kind="spark"/><span>{state.history?.at(-1) || "The table is ready."}</span></div>;
}

export function VictoryArt({children}) {
  return <div className="mp-victory-art" aria-hidden="true"><div className="mp-victory-halo"/>{children || <TableIcon kind="trophy"/>}{Array.from({length:12},(_,i)=><i key={i} className={`mp-confetti mp-confetti-${i}`}/>)}</div>;
}
