import React, {useEffect, useState} from "react";
import {Link, useNavigate, useSearchParams} from "react-router-dom";
import {API} from "../services/api";
import {ROOM_CODE, roomJoinPath} from "./roomLinks";

export default function RoomJoin() {
  const [params]=useSearchParams(), navigate=useNavigate();
  const code=(params.get("code")||"").trim().toUpperCase();
  const [error,setError]=useState(""), [login,setLogin]=useState(false);
  useEffect(()=>{
    setLogin(false);setError("");
    if(!ROOM_CODE.test(code)){setError("Enter a valid six-character room code from your host.");return;}
    const controller=new AbortController();
    (async()=>{
      try {
        const response=await fetch(`${API}/api/v1/multiplayer/rooms/${code}`,{credentials:"include",signal:controller.signal});
        if(response.status===401){setLogin(true);return;}
        const result=await response.json();
        if(!response.ok)throw new Error(result.detail||"Unable to resolve invite. Please retry.");
        const allowed=["property-empire","five-lines","color-clash","reverse-chaos","chess","sequence-finder"];
        if(!allowed.includes(result.game_key))throw new Error("This invite is for an unsupported game.");
        navigate(`/games/${result.game_key}?room=${code}`,{replace:true});
      } catch(error){if(error.name!=="AbortError")setError(error.message);}
    })();
    return ()=>controller.abort();
  },[code,navigate]);
  return <main className="page"><h1>Join a private table</h1>{login?<><p>Sign in to join. Your invite will be kept; the link never grants access by itself.</p><Link className="mp-btn" to={`/login?returnTo=${encodeURIComponent(roomJoinPath(code))}`}>Sign in and join</Link></>:error?<p role="alert">{error}</p>:<p role="status">Checking your invite…</p>}<Link to="/games">Back to games</Link></main>;
}
