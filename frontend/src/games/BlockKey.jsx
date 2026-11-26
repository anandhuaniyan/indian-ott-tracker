import React,{Suspense,lazy,useState} from "react";
import ArcadeGame from "./ArcadeGame";
const BlockCampaign=lazy(()=>import('./BlockCampaign'));
export default function Game() {
  const [campaign,setCampaign]=useState(false);
  return campaign?<Suspense fallback={<p role="status">Loading chambers…</p>}><BlockCampaign onScoreMode={()=>setCampaign(false)}/></Suspense>:<><div className="game-page" style={{paddingBottom:0}}><button className="game-primary" onClick={()=>setCampaign(true)}>Explore campaign · unranked</button><p>Start a separate journey of 30 authored chambers. Entering it leaves the current score run.</p></div><ArcadeGame gameKey="block-key"/></>;
}
