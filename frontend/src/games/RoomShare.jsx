import React, {useState} from "react";
import {roomJoinURL} from "./roomLinks";

export default function RoomShare({code,gameTitle="private table"}) {
  const [notice,setNotice]=useState("");
  const url=roomJoinURL(code);
  const message=`Join my OTTTracker ${gameTitle} game`;
  async function copy(value,label) {
    try {await navigator.clipboard.writeText(value);setNotice(`${label} copied.`);}
    catch {setNotice(`Copy unavailable. Select and copy the ${label.toLowerCase()} below.`);}
  }
  async function share() {
    try {await navigator.share({title:`OTTTracker ${gameTitle}`,text:message,url});setNotice("Invite shared.");}
    catch(error) {if(error.name!=="AbortError")setNotice("Sharing unavailable. Use Copy link instead.");}
  }
  return <div className="mp-room-share"><div className="mp-code-row"><strong className="mp-code">{code}</strong><button className="mp-btn" onClick={()=>copy(code,"Code")}>Copy code</button><button className="mp-btn" onClick={()=>copy(url,"Link")}>Copy link</button>{!!navigator.share&&<button className="mp-btn" onClick={share}>Share invite</button>}<a className="mp-btn" href={`https://wa.me/?text=${encodeURIComponent(`${message}: ${url}`)}`} target="_blank" rel="noopener noreferrer">WhatsApp</a></div><details><summary>Invite link</summary><input aria-label="Room invite link" readOnly value={url} onFocus={e=>e.target.select()} style={{width:"100%",minWidth:0}}/></details><p role="status">{notice}</p></div>;
}
