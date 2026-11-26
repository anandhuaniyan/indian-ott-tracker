import React,{lazy,Suspense,useState} from "react";
import ArcadeGame from "./ArcadeGame";
import './snake-challenges.css';
const SnakeChallenges=lazy(()=>import('./SnakeChallenges'));
export default function Game() {
  const [challenges,setChallenges]=useState(false);
  return challenges?<Suspense fallback={<p role="status">Loading expedition…</p>}><SnakeChallenges onClassic={()=>setChallenges(false)}/></Suspense>:<><div className="game-page" style={{paddingBottom:0}}><button className="game-primary" onClick={()=>setChallenges(true)}>Explore Snake challenges · unranked</button><p>Six arenas, fifteen missions. Entering leaves the current Classic run.</p></div><ArcadeGame gameKey="snake"/></>;
}
