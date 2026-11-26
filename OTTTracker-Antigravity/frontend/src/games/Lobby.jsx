import React, { useState } from "react";
import { Link } from "react-router-dom";

export default function Lobby({ roomCode, isHost, players, options, onReady, onStart, onAddBot, onRemovePlayer, onLeave }) {
  const [botName, setBotName] = useState("AI");
  const [botDifficulty, setBotDifficulty] = useState("Normal");
  
  return (
    <div className="lobby-container" style={{ padding: "2rem", maxWidth: "800px", margin: "0 auto", color: "white" }}>
      <header style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "2rem" }}>
        <h2>Room Code: <span style={{ color: "var(--game-accent, #22c55e)" }}>{roomCode}</span></h2>
        <button className="btn primary" onClick={() => navigator.clipboard.writeText(`Join my OTTTracker game. Room code: ${roomCode}`)}>Copy Room Code</button>
      </header>
      
      <div className="players-list" style={{ background: "rgba(0,0,0,0.5)", padding: "1.5rem", borderRadius: "12px", marginBottom: "2rem" }}>
        <h3>Players ({players.length}/6)</h3>
        <ul style={{ listStyle: "none", padding: 0 }}>
          {players.map(p => (
            <li key={p.id} style={{ display: "flex", justifyContent: "space-between", padding: "0.75rem 0", borderBottom: "1px solid #333" }}>
              <span>
                {p.name} {p.is_bot && <span style={{ fontSize: "0.8em", color: "#888" }}>[BOT - {p.bot_difficulty}]</span>} 
                {p.id === players[0]?.id && " (Host)"}
              </span>
              <span>
                {p.ready ? <span style={{ color: "#22c55e" }}>Ready</span> : <span style={{ color: "#ef4444" }}>Waiting</span>}
                {isHost && p.id !== players[0]?.id && (
                  <button style={{ marginLeft: "1rem", background: "transparent", color: "#ef4444", border: "1px solid #ef4444" }} onClick={() => onRemovePlayer(p.id)}>Kick</button>
                )}
              </span>
            </li>
          ))}
        </ul>
      </div>

      {isHost && (
        <div className="host-controls" style={{ background: "rgba(0,0,0,0.3)", padding: "1.5rem", borderRadius: "12px", marginBottom: "2rem" }}>
          <h3>Host Controls</h3>
          <div style={{ display: "flex", gap: "1rem", marginTop: "1rem" }}>
            <select value={botDifficulty} onChange={(e) => setBotDifficulty(e.target.value)} style={{ padding: "0.5rem", background: "#222", color: "white" }}>
              <option value="Easy">Easy</option>
              <option value="Normal">Normal</option>
              <option value="Hard">Hard</option>
            </select>
            <button className="btn secondary" onClick={() => onAddBot(botName, botDifficulty)}>Add Computer</button>
          </div>
        </div>
      )}

      <footer style={{ display: "flex", justifyContent: "space-between", marginTop: "2rem" }}>
        <button className="btn" onClick={onLeave}>Leave Room</button>
        <div style={{ display: "flex", gap: "1rem" }}>
          {!isHost && <button className="btn secondary" onClick={onReady}>Toggle Ready</button>}
          {isHost && <button className="btn primary" onClick={onStart} disabled={players.length < 2}>Start Game</button>}
        </div>
      </footer>
    </div>
  );
}
