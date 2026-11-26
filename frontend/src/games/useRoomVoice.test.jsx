// @vitest-environment jsdom
import {act,cleanup,renderHook} from "@testing-library/react";
import {afterEach,describe,expect,it,vi} from "vitest";
import {useRoomVoice} from "./useRoomVoice";
afterEach(()=>{cleanup();vi.useRealTimers();vi.unstubAllGlobals();});
function transport(){return {roomCode:"ABC234",connected:true,gameState:{you:"1"},sendAction:vi.fn(),subscribeMessage:vi.fn(()=>()=>{})};}
describe("optional room microphone lifecycle",()=>{
  it("does not request a microphone on mount; permission denial leaves the game available",async()=>{
    const mic=vi.fn().mockRejectedValue(new DOMException("denied","NotAllowedError")),mp=transport();
    vi.stubGlobal("navigator",{mediaDevices:{getUserMedia:mic}});
    vi.stubGlobal("fetch",vi.fn().mockResolvedValue({ok:true,json:async()=>({iceServers:[]})}));
    const hook=renderHook(()=>useRoomVoice(mp));
    expect(mic).not.toHaveBeenCalled();
    await act(async()=>{await hook.result.current.join();});
    expect(hook.result.current.status).toBe("off");
    expect(hook.result.current.error).toContain("permission denied");
    expect(mp.connected).toBe(true);
    expect(mp.sendAction).not.toHaveBeenCalledWith("VOICE_JOIN");
  });
  it("detects speaking, mutes only microphone tracks, and releases every resource",async()=>{
    vi.useFakeTimers();
    const track={enabled:true,readyState:"live",stop:vi.fn(function(){this.readyState="ended";})};
    const stream={getTracks:()=>[track],getAudioTracks:()=>[track]},mp=transport();
    const closed=vi.fn().mockResolvedValue();
    vi.stubGlobal("navigator",{mediaDevices:{getUserMedia:vi.fn().mockResolvedValue(stream)}});
    vi.stubGlobal("fetch",vi.fn().mockResolvedValue({ok:true,json:async()=>({iceServers:[]})}));
    vi.stubGlobal("AudioContext",class {
      close=closed;resume=()=>Promise.resolve();
      createAnalyser(){return {fftSize:256,getByteTimeDomainData:buffer=>buffer.fill(150)};}
      createMediaStreamSource(){return {connect:()=>{}};}
    });
    const hook=renderHook(()=>useRoomVoice(mp));
    await act(async()=>{await hook.result.current.join();});
    act(()=>vi.advanceTimersByTime(500));
    expect(mp.sendAction).toHaveBeenCalledWith("VOICE_STATUS",{muted:false,speaking:true});
    act(()=>hook.result.current.toggleMic());expect(track.enabled).toBe(false);
    expect(hook.result.current.incomingMuted).toBe(false);
    act(()=>hook.result.current.toggleMic());expect(track.enabled).toBe(true);
    act(()=>hook.result.current.stop());
    expect(track.stop).toHaveBeenCalledOnce();expect(closed).toHaveBeenCalledOnce();
    expect(track.readyState).toBe("ended");expect(vi.getTimerCount()).toBe(0);
    expect(mp.sendAction).toHaveBeenCalledWith("VOICE_LEAVE");
  });
  it("does not call an unconnected audio peer connected merely because signaling joined",async()=>{
    const track={enabled:true,stop:vi.fn()},stream={getTracks:()=>[track],getAudioTracks:()=>[track]};
    let receive,peer;const mp=transport();
    mp.subscribeMessage=callback=>{receive=callback;return ()=>{};};
    vi.stubGlobal("navigator",{mediaDevices:{getUserMedia:vi.fn().mockResolvedValue(stream)}});
    vi.stubGlobal("fetch",vi.fn().mockResolvedValue({ok:true,json:async()=>({iceServers:[]})}));
    vi.stubGlobal("RTCPeerConnection",class {connectionState="new";constructor(){peer=this;}addTrack(){}close(){this.connectionState="closed";}});
    vi.stubGlobal("Audio",class {pause(){}play(){return Promise.resolve();}});
    const hook=renderHook(()=>useRoomVoice(mp));
    await act(async()=>{await hook.result.current.join();});
    // Lower peer ID initiates its own offer; no offer mock is needed here.
    act(()=>receive({type:"VOICE_PEERS",peers:{"1":{muted:false,speaking:false},"0":{muted:false,speaking:false}}}));
    expect(hook.result.current.status).toBe("connecting");
    act(()=>{peer.connectionState="failed";peer.onconnectionstatechange();});
    expect(hook.result.current.status).toBe("reconnecting");
    act(()=>receive({type:"VOICE_PEERS",peers:{"1":{muted:false,speaking:false},"0":{muted:false,speaking:false}}}));
    expect(hook.result.current.status).toBe("reconnecting");
    act(()=>{peer.connectionState="connected";peer.onconnectionstatechange();});
    expect(hook.result.current.status).toBe("connected");
  });
});
