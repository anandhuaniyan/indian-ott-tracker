import {useCallback, useEffect, useRef, useState} from "react";
import {API} from "../services/api";

export function useRoomVoice(mp) {
  const [status,setStatus]=useState("off"),[error,setError]=useState(""),[peers,setPeers]=useState({});
  const [micMuted,setMicMuted]=useState(false),[incomingMuted,setIncomingMuted]=useState(false);
  const [connectionStates,setConnectionStates]=useState({});
  const resources=useRef({stream:null,connections:new Map(),context:null,analyser:null,timer:null,configTimer:null,configAbort:null,ice:[],epoch:0});
  const latest=useRef(null);latest.current={mp,micMuted,incomingMuted};
  const closePeers=useCallback(()=>{
    for(const peer of resources.current.connections.values()){
      peer.pc.ontrack=peer.pc.onicecandidate=peer.pc.onconnectionstatechange=null;
      peer.pc.close();peer.audio.pause();peer.audio.srcObject=null;
    }
    resources.current.connections.clear();setPeers({});setConnectionStates({});
  },[]);
  const stop=useCallback(()=>{
    const r=resources.current;r.epoch++;
    if(r.stream&&latest.current.mp.connected)latest.current.mp.sendAction("VOICE_LEAVE");
    closePeers();clearInterval(r.timer);r.timer=null;
    clearInterval(r.configTimer);r.configTimer=null;r.configAbort?.abort();r.configAbort=null;
    r.stream?.getTracks().forEach(track=>{track.onended=null;track.stop();});r.stream=null;
    r.context?.close().catch(()=>{});r.context=null;r.analyser=null;
    setStatus("off");setMicMuted(false);
  },[closePeers]);
  useEffect(()=>stop,[stop,mp.roomCode]);
  const playIncoming=useCallback(async()=>{
    for(const peer of resources.current.connections.values()){
      try {await peer.audio.play();setError("");}
      catch {setError("Tap Enable incoming audio to hear the room.");}
    }
  },[]);
  const syncConnectionStatus=useCallback(()=>{
    const states=[...resources.current.connections.values()].map(peer=>peer.pc.connectionState);
    setStatus(states.some(state=>["failed","disconnected"].includes(state))?"reconnecting":
      states.some(state=>state!=="connected")?"connecting":"connected");
  },[]);

  const createPeer=useCallback(id=>{
    const r=resources.current;
    if(r.connections.has(id))return r.connections.get(id);
    const pc=new RTCPeerConnection({iceServers:r.ice}),audio=new Audio();
    audio.autoplay=true;audio.muted=latest.current.incomingMuted;
    const peer={pc,audio,candidates:[],negotiating:false};r.connections.set(id,peer);
    r.stream.getTracks().forEach(track=>pc.addTrack(track,r.stream));
    pc.onicecandidate=e=>{if(e.candidate)latest.current.mp.sendAction("VOICE_SIGNAL",{target:id,signal:{candidate:e.candidate.toJSON()}});};
    pc.ontrack=e=>{audio.srcObject=e.streams[0]||new MediaStream([e.track]);playIncoming();};
    pc.onconnectionstatechange=()=>{
      setConnectionStates(values=>({...values,[id]:pc.connectionState}));
      if(["failed","disconnected"].includes(pc.connectionState)){
        setError("Audio connection interrupted. Use Retry voice; gameplay stays available.");
      }
      syncConnectionStatus();
    };
    return peer;
  },[playIncoming,syncConnectionStatus]);
  useEffect(()=>mp.subscribeMessage(message=>{
    const r=resources.current;
    if(message.type==="VOICE_ERROR"){if(message.fatal)stop();setError(message.detail);return;}
    if(message.type==="VOICE_PEERS")setPeers(message.peers);
    if(!r.stream)return;
    if(message.type==="VOICE_PEERS"){
      setPeers(message.peers);
      if(!message.peers[latest.current.mp.gameState?.you])return;
      for(const [id,peer] of r.connections){if(!message.peers[id]){peer.pc.close();peer.audio.pause();peer.audio.srcObject=null;r.connections.delete(id);}}
      for(const id of Object.keys(message.peers)){
        if(id===latest.current.mp.gameState?.you)continue;
        const existed=r.connections.has(id),peer=createPeer(id);
        if(!existed&&String(latest.current.mp.gameState.you)<id){
          (async()=>{
            try {
              const offer=await peer.pc.createOffer();if(r.connections.get(id)!==peer)return;
              await peer.pc.setLocalDescription(offer);if(r.connections.get(id)!==peer)return;
              latest.current.mp.sendAction("VOICE_SIGNAL",{target:id,signal:{description:peer.pc.localDescription.toJSON()}});
            }
            catch {if(r.connections.get(id)===peer)setError("Could not connect audio. Retry voice.");}
          })();
        }
      }
      syncConnectionStatus();
    } else if(message.type==="VOICE_SIGNAL"){
      const peer=createPeer(message.from);
      (async()=>{
        try {
          if(message.signal.description){
            await peer.pc.setRemoteDescription(message.signal.description);
            for(const candidate of peer.candidates.splice(0))await peer.pc.addIceCandidate(candidate);
            if(message.signal.description.type==="offer"){
              await peer.pc.setLocalDescription(await peer.pc.createAnswer());
              if(r.connections.get(message.from)!==peer)return;
              latest.current.mp.sendAction("VOICE_SIGNAL",{target:message.from,signal:{description:peer.pc.localDescription.toJSON()}});
            }
          } else if(peer.pc.remoteDescription)await peer.pc.addIceCandidate(message.signal.candidate);
          else if(peer.candidates.length<32)peer.candidates.push(message.signal.candidate);
        } catch {if(r.connections.get(message.from)===peer)setError("Audio negotiation failed. Retry voice; your game is unaffected.");}
      })();
    }
  }),[mp.subscribeMessage,createPeer,stop,syncConnectionStatus]);

  useEffect(()=>{
    const r=resources.current;
    if(!r.stream)return;
    if(!mp.connected){closePeers();setStatus("reconnecting");}
    else {mp.sendAction("VOICE_JOIN");setStatus("connecting");}
  },[mp.connected,mp.sendAction,closePeers]);
  async function join() {
    if(!mp.connected||!mp.gameState){setError("Join a connected room first.");return;}
    if(!navigator.mediaDevices?.getUserMedia){setError("Microphone requires HTTPS or localhost and a supported browser.");return;}
    stop();const r=resources.current,epoch=++r.epoch;
    setStatus("connecting");setError("");
    try {
      r.configAbort=new AbortController();
      const response=await fetch(`${API}/api/v1/multiplayer/rooms/${mp.roomCode}/voice-config`,{credentials:"include",signal:r.configAbort.signal});
      if(!response.ok)throw new Error("Room audio configuration unavailable.");
      const config=await response.json();
      if(epoch!==r.epoch)return;
      const stream=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:true,noiseSuppression:true},video:false});
      if(epoch!==r.epoch){stream.getTracks().forEach(track=>track.stop());return;}
      r.stream=stream;r.ice=config.iceServers;
      stream.getAudioTracks().forEach(track=>{track.onended=()=>{stop();setError("Microphone disconnected. Enable voice again when ready.");};});
      const AudioContextClass=window.AudioContext||window.webkitAudioContext;
      if(AudioContextClass){
        r.context=new AudioContextClass();r.analyser=r.context.createAnalyser();
        r.analyser.fftSize=256;r.context.createMediaStreamSource(stream).connect(r.analyser);
        r.context.resume().catch(()=>{});
      }
      mp.sendAction("VOICE_JOIN");
      r.configTimer=setInterval(async()=>{
        if(!latest.current.mp.connected||epoch!==r.epoch)return;
        try {
          const response=await fetch(`${API}/api/v1/multiplayer/rooms/${mp.roomCode}/voice-config`,{credentials:"include",signal:r.configAbort.signal});
          if(!response.ok)throw new Error("Voice configuration refresh failed. Retry voice if audio stops.");
          const renewed=await response.json();if(epoch!==r.epoch)return;
          r.ice=renewed.iceServers;
          for(const [id,peer] of r.connections){
            peer.pc.setConfiguration({iceServers:r.ice});
            if(renewed.relayConfigured&&String(latest.current.mp.gameState.you)<id&&peer.pc.signalingState==="stable"){
              await peer.pc.setLocalDescription(await peer.pc.createOffer({iceRestart:true}));
              if(epoch!==r.epoch||r.connections.get(id)!==peer)return;
              latest.current.mp.sendAction("VOICE_SIGNAL",{target:id,signal:{description:peer.pc.localDescription.toJSON()}});
            }
          }
        }catch(error){if(epoch===r.epoch&&error.name!=="AbortError")setError(error.message);}
      },480000);
      let lastSpeaking=false,lastSent=0;
      r.timer=setInterval(()=>{
        if(!latest.current.mp.connected)return;
        let speaking=false;
        if(r.analyser&&!latest.current.micMuted){
          const samples=new Uint8Array(r.analyser.fftSize);r.analyser.getByteTimeDomainData(samples);
          speaking=Math.sqrt(samples.reduce((sum,v)=>sum+((v-128)/128)**2,0)/samples.length)>.025;
        }
        if(speaking!==lastSpeaking||Date.now()-lastSent>20000){
          latest.current.mp.sendAction("VOICE_STATUS",{muted:latest.current.micMuted,speaking});
          lastSpeaking=speaking;lastSent=Date.now();
        }
      },500);
    } catch(error){if(epoch===r.epoch){stop();setError(error.name==="NotAllowedError"?"Microphone permission denied. The game still works without voice.":error.message||"Microphone unavailable.");}}
  }
  function toggleMic(){
    const muted=!micMuted;setMicMuted(muted);resources.current.stream?.getAudioTracks().forEach(track=>{track.enabled=!muted;});
    if(mp.connected)mp.sendAction("VOICE_STATUS",{muted,speaking:false});
  }
  function toggleIncoming(){
    const muted=!incomingMuted;setIncomingMuted(muted);
    for(const peer of resources.current.connections.values())peer.audio.muted=muted;
    if(!muted)playIncoming();
  }
  return {status,error,peers,connectionStates,micMuted,incomingMuted,join,stop,toggleMic,toggleIncoming,playIncoming};
}
