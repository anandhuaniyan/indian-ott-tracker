import { useCallback, useEffect, useRef, useState } from "react";
const CODE = /^[23456789ABCDEFGHJKLMNPQRSTUVWXYZ]{6}$/;
const savedRoomKey = gameKey => `ott.games.room.${gameKey}`;
export function useMultiplayer(gameKey) {
  const [roomCode, setRoomCode] = useState(null), [gameState, setGameState] = useState(null);
  const [status, setStatus] = useState("idle"), [error, setError] = useState("");
  const socket = useRef(null), timer = useRef(null), heartbeat = useRef(null), lastJoin = useRef(null), stateRef = useRef(null);
  const messageListeners=useRef(new Set());
  const subscribeMessage=useCallback(listener=>{messageListeners.current.add(listener);return ()=>messageListeners.current.delete(listener);},[]);
  stateRef.current = gameState;
  const disconnect = useCallback(() => {
    clearTimeout(timer.current);
    clearInterval(heartbeat.current);
    const ws = socket.current; socket.current = null;
    if (ws) { ws.onopen = null; ws.onerror = null; ws.onclose = null; ws.onmessage = null; ws.close(); }
  }, []);
  useEffect(() => () => disconnect(), [disconnect]);
  const open = useCallback((rawCode, create = false) => {
    const code = rawCode.trim().toUpperCase();
    if (!CODE.test(code)) { setError("Enter a six-character room code."); return; }
    disconnect(); if (lastJoin.current !== code) setGameState(null); setStatus("connecting"); setError("");
    lastJoin.current = code; setRoomCode(code);
    const ws = new WebSocket(`${location.protocol === "https:" ? "wss:" : "ws:"}//${location.host}/api/v1/multiplayer/ws/${code}`);
    socket.current = ws;
    timer.current = setTimeout(() => {
      if (socket.current === ws) { disconnect(); setStatus("disconnected"); setError("Connection timed out. Sign in, then try reconnecting."); }
    }, 10000);
    ws.onopen = () => {
      if (socket.current !== ws) return;
      ws.send(JSON.stringify({action: create ? "CREATE_ROOM" : "JOIN_ROOM", payload: {game_key: gameKey}}));
      heartbeat.current = setInterval(() => { if (socket.current === ws && ws.readyState === WebSocket.OPEN) ws.send(JSON.stringify({action:"PING",payload:{}})); }, 25000);
    };
    ws.onmessage = event => {
      if (socket.current !== ws) return;
      try {
        const message = JSON.parse(event.data);
        if(message.type==="ROOM_LEFT"){
          disconnect();setGameState(null);setRoomCode(null);setStatus("idle");setError(message.detail);lastJoin.current=null;
          try{sessionStorage.removeItem(savedRoomKey(gameKey));}catch{}
          return;
        }
        if(message.type?.startsWith("VOICE_")){for(const listener of messageListeners.current)listener(message);return;}
        if (message.type === "ERROR") { clearTimeout(timer.current); setError(message.detail); if (!stateRef.current) setStatus("idle"); return; }
        if (message.state) { clearTimeout(timer.current); setGameState(message); setStatus("connected"); setError(""); try {sessionStorage.setItem(savedRoomKey(gameKey),code);} catch {} }
      } catch { setError("Unexpected server response. Try reconnecting."); }
    };
    ws.onclose = event => {
      if (socket.current !== ws) return;
      clearTimeout(timer.current); setStatus("disconnected");
      clearInterval(heartbeat.current);
      setError(event.code === 1008 ? "Sign in to join multiplayer games. Your room will stay available." : "Connection lost. Reconnect to resume your room.");
    };
    ws.onerror = () => { if (socket.current === ws) setError("Unable to connect. Check your connection and sign-in."); };
  }, [disconnect, gameKey]);
  useEffect(() => {
    const invite=(new URLSearchParams(location.search).get("room")||"").toUpperCase();
    if(CODE.test(invite)) open(invite);
    else try {const saved=sessionStorage.getItem(savedRoomKey(gameKey));if(saved && CODE.test(saved)) open(saved);}
    catch {}
    return disconnect;
  }, [gameKey,open,disconnect]);
  const connect = useCallback(code => open(code), [open]);
  const createRoom = useCallback(() => {
    const alphabet = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ";
    const bytes = crypto.getRandomValues(new Uint8Array(6));
    open([...bytes].map(n => alphabet[n % alphabet.length]).join(""), true);
  }, [open]);
  const sendAction = useCallback((action, payload = {}) => {
    if (socket.current?.readyState !== WebSocket.OPEN) { setError("Reconnect before taking your turn."); return false; }
    setError(""); socket.current.send(JSON.stringify({action, payload}));
    return true;
  }, []);
  const leave = useCallback(() => {
    if (socket.current?.readyState === WebSocket.OPEN) socket.current.send(JSON.stringify({action:"LEAVE_ROOM", payload:{}}));
    disconnect(); setGameState(null); setRoomCode(null); setStatus("idle"); setError(""); lastJoin.current = null;
    try {sessionStorage.removeItem(savedRoomKey(gameKey));} catch {}
  }, [disconnect,gameKey]);
  return {roomCode, gameState, connected: status === "connected", status, error, createRoom, connect, sendAction, leave, subscribeMessage, reconnect: () => lastJoin.current && open(lastJoin.current)};
}
