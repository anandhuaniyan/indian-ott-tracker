import React,{useState} from "react";
import ArcadeGame from "./ArcadeGame";
import Farmstead from './Farmstead.jsx';
export default function Game() {
  const [farmstead,setFarmstead]=useState(true);
  return farmstead?<Farmstead onClassic={()=>setFarmstead(false)}/>:<><div className="farm-mode-switch"><button onClick={()=>setFarmstead(true)}>Explore Farmstead · 8 local contracts</button></div><ArcadeGame gameKey="farm-build" /></>;
}
