import os

COLOR_CLASH_JSX = """
import React, { useState, useEffect } from "react";
import GameLayout from "./GameLayout";
import Lobby from "./Lobby";
import { useMultiplayer } from "./useMultiplayer";

export default function ColorClash() {
  const { roomCode, gameState, connected, createRoom, connect, sendAction } = useMultiplayer("ColorClashGame");
  const [joinCode, setJoinCode] = useState("");

  if (!connected && !gameState) {
    return (
      <GameLayout title="Color Clash" instructions="Match colors or numbers to empty your hand.">
        <div style={{ padding: "4rem", color: "white", textAlign: "center", background: "radial-gradient(circle, #2a0845 0%, #6441A5 100%)", minHeight: "80vh", borderRadius: "12px", boxShadow: "0 10px 30px rgba(0,0,0,0.5)" }}>
          <h1 style={{ fontSize: "4rem", marginBottom: "2rem", textShadow: "0 4px 15px rgba(0,0,0,0.4)" }}>Color Clash</h1>
          <div style={{ display: "flex", gap: "1rem", justifyContent: "center", alignItems: "center" }}>
            <button className="btn primary" style={{ fontSize: "1.2rem", padding: "1rem 2rem", borderRadius: "30px", background: "#ef4444" }} onClick={createRoom}>Create Room</button>
            <div style={{ display: "flex", gap: "0.5rem", background: "rgba(0,0,0,0.3)", padding: "0.5rem", borderRadius: "30px" }}>
              <input type="text" value={joinCode} onChange={e => setJoinCode(e.target.value)} placeholder="Enter Code" style={{ padding: "0.5rem 1rem", borderRadius: "20px", border: "none", outline: "none", fontSize: "1.1rem" }}/>
              <button className="btn" style={{ borderRadius: "20px", padding: "0.5rem 1.5rem" }} onClick={() => connect(joinCode.toUpperCase())}>Join</button>
            </div>
          </div>
        </div>
      </GameLayout>
    );
  }

  if (gameState?.state === "LOBBY") {
    return (
      <GameLayout title="Color Clash" instructions="Match colors or numbers.">
        <div style={{ background: "radial-gradient(circle, #2a0845 0%, #6441A5 100%)", minHeight: "80vh", padding: "2rem", borderRadius: "12px" }}>
          <Lobby 
            roomCode={gameState.room_code}
            isHost={true}
            players={gameState.players}
            options={gameState.options}
            onReady={() => sendAction("TOGGLE_READY")}
            onStart={() => sendAction("START_GAME")}
            onAddBot={(name, diff) => sendAction("ADD_BOT", { name, difficulty: diff })}
            onRemovePlayer={(id) => sendAction("REMOVE_PLAYER", { target_id: id })}
            onLeave={() => window.location.reload()}
          />
        </div>
      </GameLayout>
    );
  }

  const renderCard = (card, onClick = null) => {
    if (!card) return null;
    const bg = card.color === "Wild" ? "linear-gradient(135deg, #ef4444 25%, #3b82f6 25%, #3b82f6 50%, #22c55e 50%, #22c55e 75%, #eab308 75%)" : card.color.toLowerCase();
    return (
      <div 
        onClick={onClick}
        style={{ 
          width: "90px", height: "130px", background: bg, 
          borderRadius: "10px", border: "4px solid white", 
          display: "flex", alignItems: "center", justifyContent: "center", 
          fontSize: "2rem", fontWeight: "900", color: card.color === "Wild" ? "white" : "white",
          boxShadow: "0 8px 16px rgba(0,0,0,0.3)", cursor: onClick ? "pointer" : "default",
          textShadow: "1px 1px 2px black", transition: "transform 0.2s"
        }}
        onMouseOver={e => onClick && (e.currentTarget.style.transform = "translateY(-10px)")}
        onMouseOut={e => onClick && (e.currentTarget.style.transform = "translateY(0)")}
      >
        {card.value === "Reverse Draw Two" ? "+2 R" : card.value === "Reverse Skip" ? "R S" : card.value === "Wild Draw Four" ? "+4" : card.value === "Wild Power Reverse" ? "PWR R" : card.value === "Draw Two" ? "+2" : card.value}
      </div>
    );
  }

  return (
    <GameLayout title="Color Clash" instructions="Match colors or numbers to empty your hand.">
      <div style={{ background: "radial-gradient(circle, #1a2a6c, #112, #b21f1f)", minHeight: "80vh", borderRadius: "12px", padding: "2rem", color: "white", position: "relative", overflow: "hidden" }}>
        
        {/* Opponents */}
        <div style={{ display: "flex", justifyContent: "center", gap: "2rem", marginBottom: "4rem" }}>
          {gameState?.players?.map(p => (
            <div key={p.id} style={{ 
              background: p.id === gameState.current_turn ? "rgba(255,255,255,0.2)" : "rgba(0,0,0,0.5)", 
              padding: "1rem 2rem", borderRadius: "20px", 
              boxShadow: p.id === gameState.current_turn ? "0 0 20px #eab308" : "none",
              display: "flex", flexDirection: "column", alignItems: "center", transition: "0.3s"
            }}>
              <div style={{ width: "40px", height: "40px", borderRadius: "50%", background: "#444", marginBottom: "0.5rem" }} />
              <span style={{ fontWeight: "bold" }}>{p.name}</span>
              <span style={{ color: "#aaa" }}>{gameState.hand_sizes?.[p.id]} Cards</span>
            </div>
          ))}
        </div>

        {/* Table Center */}
        <div style={{ display: "flex", justifyContent: "center", alignItems: "center", gap: "4rem", marginBottom: "4rem" }}>
          <div style={{ textAlign: "center" }}>
            <div 
              style={{ width: "90px", height: "130px", background: "#222", borderRadius: "10px", border: "4px solid #444", display: "flex", alignItems: "center", justifyContent: "center", cursor: "pointer", boxShadow: "0 10px 20px rgba(0,0,0,0.5)" }}
              onClick={() => sendAction("DRAW")}
            >
              <span style={{ color: "white", fontSize: "1.2rem", fontWeight: "bold" }}>DRAW</span>
            </div>
          </div>
          
          <div style={{ position: "relative" }}>
            {renderCard(gameState?.top_card)}
            <div style={{ position: "absolute", bottom: "-30px", left: "50%", transform: "translateX(-50%)", background: "black", padding: "0.2rem 1rem", borderRadius: "10px", fontSize: "0.9rem", color: gameState?.current_color?.toLowerCase() }}>
              {gameState?.current_color?.toUpperCase()}
            </div>
          </div>

          <div style={{ textAlign: "center" }}>
            <div style={{ fontSize: "3rem", color: "rgba(255,255,255,0.5)" }}>
              {gameState?.direction === 1 ? "↻" : "↺"}
            </div>
          </div>
        </div>

        {/* Pending Actions / Challenge UI */}
        {gameState?.challenge_state?.challenger_player && (
          <div style={{ position: "absolute", top: "50%", left: "50%", transform: "translate(-50%, -50%)", background: "rgba(0,0,0,0.9)", padding: "2rem", borderRadius: "16px", zIndex: 10, textAlign: "center" }}>
            <h2 style={{ color: "#ef4444" }}>WILD DRAW FOUR PLAYED!</h2>
            <p>Challenge legality?</p>
            <div style={{ display: "flex", gap: "1rem", justifyContent: "center", marginTop: "1rem" }}>
              <button className="btn primary" onClick={() => sendAction("ACCEPT_WDF")}>ACCEPT (+4)</button>
              <button className="btn secondary" style={{ background: "#ef4444", color: "white" }} onClick={() => sendAction("CHALLENGE_WDF")}>CHALLENGE</button>
            </div>
          </div>
        )}
        
        {/* Your Hand */}
        <div style={{ background: "rgba(0,0,0,0.4)", padding: "2rem", borderRadius: "16px", backdropFilter: "blur(10px)" }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "1rem" }}>
            <h3 style={{ margin: 0 }}>Your Hand</h3>
            {gameState?.hand?.length === 2 && (
              <button className="btn primary" style={{ background: "#ef4444", animation: "pulse 1s infinite" }} onClick={() => sendAction("CALL_LAST_CARD")}>LAST CARD!</button>
            )}
          </div>
          <div style={{ display: "flex", gap: "0.5rem", overflowX: "auto", paddingBottom: "1rem" }}>
            {gameState?.hand?.map((card, i) => (
              renderCard(card, () => {
                const declared = card.color === "Wild" ? prompt("Choose color: Red, Blue, Green, Yellow") : "Red";
                sendAction("PLAY_CARD", { card_index: i, declared_color: declared });
              })
            ))}
          </div>
        </div>
        
        {gameState?.state === "FINISHED" && (
          <div style={{ position: "absolute", top: 0, left: 0, right: 0, bottom: 0, background: "rgba(0,0,0,0.8)", display: "flex", alignItems: "center", justifyContent: "center", zIndex: 20 }}>
            <div style={{ textAlign: "center" }}>
              <h1 style={{ fontSize: "5rem", color: "#eab308", textShadow: "0 0 20px #eab308" }}>GAME OVER</h1>
              <h2 style={{ fontSize: "2rem" }}>Winner: {gameState.players.find(p => p.id === gameState.winner_id)?.name}</h2>
              <button className="btn primary" style={{ marginTop: "2rem" }} onClick={() => window.location.reload()}>Leave</button>
            </div>
          </div>
        )}

      </div>
    </GameLayout>
  );
}
"""

with open(r"C:\Users\YOUR_USER\indian-ott-tracker\project\frontend\src\games\ColorClash.jsx", "w", encoding="utf-8") as f:
    f.write(COLOR_CLASH_JSX)
    
with open(r"C:\Users\YOUR_USER\indian-ott-tracker\project\frontend\src\games\ReverseChaos.jsx", "w", encoding="utf-8") as f:
    f.write(COLOR_CLASH_JSX.replace("ColorClash", "ReverseChaos").replace("Color Clash", "Reverse Chaos"))
    
PROPERTY_EMPIRE_JSX = """
import React, { useState } from "react";
import GameLayout from "./GameLayout";
import Lobby from "./Lobby";
import { useMultiplayer } from "./useMultiplayer";

export default function PropertyEmpire() {
  const { roomCode, gameState, connected, createRoom, connect, sendAction } = useMultiplayer("PropertyEmpireGame");
  const [joinCode, setJoinCode] = useState("");

  if (!connected && !gameState) {
    return (
      <GameLayout title="Property Empire" instructions="Build your empire, block by block.">
        <div style={{ padding: "4rem", color: "white", textAlign: "center", background: "linear-gradient(135deg, #166534 0%, #14532d 100%)", minHeight: "80vh", borderRadius: "12px", boxShadow: "0 10px 30px rgba(0,0,0,0.5)" }}>
          <h1 style={{ fontSize: "4rem", marginBottom: "2rem", textShadow: "0 4px 15px rgba(0,0,0,0.4)" }}>Property Empire</h1>
          <div style={{ display: "flex", gap: "1rem", justifyContent: "center", alignItems: "center" }}>
            <button className="btn primary" style={{ fontSize: "1.2rem", padding: "1rem 2rem", borderRadius: "30px" }} onClick={createRoom}>Create Room</button>
            <div style={{ display: "flex", gap: "0.5rem", background: "rgba(0,0,0,0.3)", padding: "0.5rem", borderRadius: "30px" }}>
              <input type="text" value={joinCode} onChange={e => setJoinCode(e.target.value)} placeholder="Enter Code" style={{ padding: "0.5rem 1rem", borderRadius: "20px", border: "none", outline: "none", fontSize: "1.1rem" }}/>
              <button className="btn" style={{ borderRadius: "20px", padding: "0.5rem 1.5rem" }} onClick={() => connect(joinCode.toUpperCase())}>Join</button>
            </div>
          </div>
        </div>
      </GameLayout>
    );
  }

  if (gameState?.state === "LOBBY") {
    return (
      <GameLayout title="Property Empire" instructions="Build your empire.">
        <div style={{ background: "linear-gradient(135deg, #166534 0%, #14532d 100%)", minHeight: "80vh", padding: "2rem", borderRadius: "12px" }}>
          <Lobby roomCode={gameState.room_code} isHost={true} players={gameState.players} options={gameState.options} onReady={() => sendAction("TOGGLE_READY")} onStart={() => sendAction("START_GAME")} onAddBot={(name, diff) => sendAction("ADD_BOT", { name, difficulty: diff })} onRemovePlayer={(id) => sendAction("REMOVE_PLAYER", { target_id: id })} onLeave={() => window.location.reload()} />
        </div>
      </GameLayout>
    );
  }

  return (
    <GameLayout title="Property Empire" instructions="Build your empire, block by block.">
      <div style={{ background: "#cce3de", minHeight: "80vh", borderRadius: "12px", padding: "2rem", color: "black", display: "flex", gap: "2rem", fontFamily: "sans-serif" }}>
        
        {/* Board */}
        <div style={{ flex: "0 0 600px", height: "600px", background: "#e8f5e9", border: "2px solid #2e7d32", position: "relative", display: "grid", gridTemplateColumns: "repeat(11, 1fr)", gridTemplateRows: "repeat(11, 1fr)" }}>
           <div style={{ gridColumn: "2 / 11", gridRow: "2 / 11", background: "#c8e6c9", display: "flex", alignItems: "center", justifyContent: "center", flexDirection: "column" }}>
              <h1 style={{ color: "#2e7d32", fontSize: "3rem", transform: "rotate(-45deg)" }}>PROPERTY<br/>EMPIRE</h1>
           </div>
           {/* Simple tokens overlay */}
           {gameState?.players?.map((p, i) => (
             <div key={p.id} style={{ position: "absolute", width: "20px", height: "20px", background: ["red","blue","green","yellow","purple","orange"][i%6], borderRadius: "50%", border: "2px solid white", zIndex: 10, transition: "0.5s",
               left: `calc(${(gameState.positions?.[p.id] % 10) * 9}% + 20px)`, top: `calc(${Math.floor(gameState.positions?.[p.id] / 10) * 9}% + 20px)`
             }} />
           ))}
        </div>

        {/* Sidebar UI */}
        <div style={{ flex: 1, display: "flex", flexDirection: "column", gap: "1rem" }}>
          
          <div style={{ background: "white", padding: "1.5rem", borderRadius: "12px", boxShadow: "0 4px 6px rgba(0,0,0,0.1)" }}>
            <h3 style={{ margin: "0 0 1rem 0", color: "#166534" }}>Players</h3>
            {gameState?.players?.map((p, i) => (
              <div key={p.id} style={{ display: "flex", justifyContent: "space-between", padding: "0.5rem", background: p.id === gameState.current_turn ? "#bbf7d0" : "transparent", borderRadius: "8px", fontWeight: p.id === gameState.current_turn ? "bold" : "normal" }}>
                <span><span style={{ display: "inline-block", width: "12px", height: "12px", background: ["red","blue","green","yellow","purple","orange"][i%6], borderRadius: "50%", marginRight: "8px" }}/>{p.name}</span>
                <span>${gameState.balances?.[p.id]}</span>
              </div>
            ))}
          </div>

          <div style={{ background: "white", padding: "1.5rem", borderRadius: "12px", boxShadow: "0 4px 6px rgba(0,0,0,0.1)", flex: 1 }}>
             <h3 style={{ margin: "0 0 1rem 0", color: "#166534" }}>Action Panel</h3>
             <p style={{ fontWeight: "bold", fontSize: "1.2rem", color: "#555" }}>Phase: {gameState?.state_subphase}</p>
             
             {gameState?.state_subphase === "IDLE" && (
                <button style={{ width: "100%", padding: "1.5rem", fontSize: "1.5rem", background: "#22c55e", color: "white", border: "none", borderRadius: "8px", cursor: "pointer", boxShadow: "0 4px 0 #16a34a" }} onClick={() => sendAction("ROLL_DICE")}>ROLL DICE</button>
             )}

             {gameState?.state_subphase === "BUY_DECISION" && (
                <div style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
                  <div style={{ padding: "1rem", background: "#f1f5f9", borderRadius: "8px", border: "1px solid #cbd5e1" }}>
                    <h4>Property Available</h4>
                    <p>Price: ${gameState?.board?.[gameState.positions?.[gameState.current_turn]]?.price}</p>
                  </div>
                  <button style={{ padding: "1rem", background: "#3b82f6", color: "white", border: "none", borderRadius: "8px", cursor: "pointer" }} onClick={() => sendAction("BUY_PROPERTY")}>BUY PROPERTY</button>
                  <button style={{ padding: "1rem", background: "#ef4444", color: "white", border: "none", borderRadius: "8px", cursor: "pointer" }} onClick={() => sendAction("DECLINE_PROPERTY")}>AUCTION</button>
                </div>
             )}
             
             {gameState?.state_subphase === "AUCTION" && (
                <div style={{ padding: "1rem", background: "#fef3c7", borderRadius: "8px", border: "1px solid #fde68a" }}>
                  <h4>Auction in Progress</h4>
                  <p>Current Bid: <strong>${gameState.auction_state?.current_bid}</strong></p>
                  <div style={{ display: "flex", gap: "0.5rem", marginTop: "1rem" }}>
                    <button style={{ flex: 1, padding: "1rem", background: "#3b82f6", color: "white", border: "none", borderRadius: "8px", cursor: "pointer" }} onClick={() => sendAction("BID", { amount: gameState.auction_state.current_bid + 10 })}>BID +$10</button>
                    <button style={{ flex: 1, padding: "1rem", background: "#64748b", color: "white", border: "none", borderRadius: "8px", cursor: "pointer" }} onClick={() => sendAction("PASS_BID")}>PASS</button>
                  </div>
                </div>
             )}

             {gameState?.state_subphase === "END_TURN" && (
                <button style={{ width: "100%", padding: "1.5rem", fontSize: "1.5rem", background: "#64748b", color: "white", border: "none", borderRadius: "8px", cursor: "pointer" }} onClick={() => sendAction("END_TURN")}>END TURN</button>
             )}
          </div>

        </div>

        {gameState?.state === "FINISHED" && (
          <div style={{ position: "absolute", top: 0, left: 0, right: 0, bottom: 0, background: "rgba(0,0,0,0.8)", display: "flex", alignItems: "center", justifyContent: "center", zIndex: 20 }}>
            <div style={{ textAlign: "center", color: "white" }}>
              <h1 style={{ fontSize: "5rem", color: "#eab308", textShadow: "0 0 20px #eab308" }}>MONOPOLY SECURED</h1>
              <h2 style={{ fontSize: "2rem" }}>Winner: {gameState.players.find(p => p.id === gameState.winner_id)?.name}</h2>
              <button className="btn primary" style={{ marginTop: "2rem" }} onClick={() => window.location.reload()}>Leave</button>
            </div>
          </div>
        )}

      </div>
    </GameLayout>
  );
}
"""

with open(r"C:\Users\YOUR_USER\indian-ott-tracker\project\frontend\src\games\PropertyEmpire.jsx", "w", encoding="utf-8") as f:
    f.write(PROPERTY_EMPIRE_JSX)
    
FIVE_LINES_JSX = """
import React, { useState } from "react";
import GameLayout from "./GameLayout";
import Lobby from "./Lobby";
import { useMultiplayer } from "./useMultiplayer";

export default function FiveLines() {
  const { roomCode, gameState, connected, createRoom, connect, sendAction } = useMultiplayer("FiveLinesGame");
  const [joinCode, setJoinCode] = useState("");
  const [selectedCard, setSelectedCard] = useState(null);

  if (!connected && !gameState) {
    return (
      <GameLayout title="Five Lines" instructions="Cards meet the board. Get 5 in a row.">
        <div style={{ padding: "4rem", color: "white", textAlign: "center", background: "linear-gradient(135deg, #1e3a8a 0%, #172554 100%)", minHeight: "80vh", borderRadius: "12px" }}>
          <h1 style={{ fontSize: "4rem", marginBottom: "2rem" }}>Five Lines</h1>
          <div style={{ display: "flex", gap: "1rem", justifyContent: "center" }}>
            <button className="btn primary" onClick={createRoom}>Create Room</button>
            <div style={{ display: "flex", gap: "0.5rem" }}>
              <input type="text" value={joinCode} onChange={e => setJoinCode(e.target.value)} placeholder="Enter Code" style={{ padding: "0.5rem" }}/>
              <button className="btn" onClick={() => connect(joinCode.toUpperCase())}>Join</button>
            </div>
          </div>
        </div>
      </GameLayout>
    );
  }

  if (gameState?.state === "LOBBY") {
    return (
      <GameLayout title="Five Lines" instructions="Get 5 in a row.">
        <div style={{ background: "linear-gradient(135deg, #1e3a8a 0%, #172554 100%)", minHeight: "80vh", padding: "2rem", borderRadius: "12px" }}>
          <Lobby roomCode={gameState.room_code} isHost={true} players={gameState.players} options={gameState.options} onReady={() => sendAction("TOGGLE_READY")} onStart={() => sendAction("START_GAME")} onAddBot={(name, diff) => sendAction("ADD_BOT", { name, difficulty: diff })} onRemovePlayer={(id) => sendAction("REMOVE_PLAYER", { target_id: id })} onLeave={() => window.location.reload()} />
        </div>
      </GameLayout>
    );
  }

  return (
    <GameLayout title="Five Lines" instructions="Cards meet the board. Get 5 in a row.">
      <div style={{ background: "#0f172a", minHeight: "80vh", borderRadius: "12px", padding: "2rem", color: "white", display: "flex", gap: "2rem" }}>
        
        <div style={{ flex: "0 0 600px" }}>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(10, 1fr)", gap: "2px", background: "#1e293b", padding: "10px", borderRadius: "8px", border: "4px solid #334155" }}>
            {gameState?.board?.map((row, y) => row.map((cell, x) => (
              <div 
                key={`${x}-${y}`} 
                onClick={() => {
                  if (selectedCard !== null) {
                    sendAction("PLAY_CARD", { card_index: selectedCard, x, y });
                    setSelectedCard(null);
                  }
                }}
                style={{ 
                  aspectRatio: "1/1", 
                  background: cell === "FREE" ? "#3b82f6" : "#cbd5e1", 
                  borderRadius: "4px", position: "relative",
                  display: "flex", alignItems: "center", justifyContent: "center",
                  color: "black", fontSize: "0.7rem", fontWeight: "bold",
                  cursor: selectedCard !== null ? "pointer" : "default",
                  boxShadow: selectedCard !== null ? "inset 0 0 10px #eab308" : "none"
                }}
              >
                {cell !== "FREE" && cell?.card?.value + cell?.card?.suit.charAt(0)}
                {cell !== "FREE" && cell?.chip !== null && (
                  <div style={{ position: "absolute", top: "10%", left: "10%", right: "10%", bottom: "10%", borderRadius: "50%", background: cell.chip === "0" ? "#ef4444" : cell.chip === "1" ? "#3b82f6" : "#22c55e", boxShadow: "inset -2px -2px 5px rgba(0,0,0,0.5)" }} />
                )}
                {cell === "FREE" && "★"}
              </div>
            )))}
          </div>
        </div>

        <div style={{ flex: 1, display: "flex", flexDirection: "column", gap: "1rem" }}>
           <div style={{ background: "rgba(255,255,255,0.1)", padding: "1.5rem", borderRadius: "12px" }}>
              <h3>Teams</h3>
              {Object.keys(gameState?.sequences || {}).map(teamId => (
                <div key={teamId} style={{ marginBottom: "0.5rem" }}>
                  <span style={{ display: "inline-block", width: "15px", height: "15px", borderRadius: "50%", background: teamId === "0" ? "#ef4444" : teamId === "1" ? "#3b82f6" : "#22c55e", marginRight: "10px" }} />
                  Team {teamId}: {gameState.sequences[teamId]} Sequences
                </div>
              ))}
           </div>

           <div style={{ background: "rgba(255,255,255,0.1)", padding: "1.5rem", borderRadius: "12px", flex: 1 }}>
              <h3 style={{ color: "#eab308" }}>Your Hand</h3>
              <p>Select a card, then click the board.</p>
              <div style={{ display: "flex", flexWrap: "wrap", gap: "0.5rem", marginTop: "1rem" }}>
                {gameState?.hand?.map((c, i) => (
                  <div 
                    key={i} 
                    onClick={() => setSelectedCard(i === selectedCard ? null : i)}
                    style={{ 
                      width: "60px", height: "90px", background: "white", color: ["Hearts", "Diamonds"].includes(c.suit) ? "red" : "black",
                      borderRadius: "6px", display: "flex", alignItems: "center", justifyContent: "center",
                      fontWeight: "bold", fontSize: "1.2rem", cursor: "pointer",
                      border: selectedCard === i ? "4px solid #eab308" : "1px solid #ccc",
                      transform: selectedCard === i ? "translateY(-10px)" : "none", transition: "0.2s"
                    }}
                  >
                    {c.value}
                  </div>
                ))}
              </div>
           </div>
        </div>

        {gameState?.state === "FINISHED" && (
          <div style={{ position: "absolute", top: 0, left: 0, right: 0, bottom: 0, background: "rgba(0,0,0,0.8)", display: "flex", alignItems: "center", justifyContent: "center", zIndex: 20 }}>
            <div style={{ textAlign: "center", color: "white" }}>
              <h1 style={{ fontSize: "5rem", color: "#eab308" }}>VICTORY</h1>
              <button className="btn primary" style={{ marginTop: "2rem" }} onClick={() => window.location.reload()}>Leave</button>
            </div>
          </div>
        )}

      </div>
    </GameLayout>
  );
}
"""

with open(r"C:\Users\YOUR_USER\indian-ott-tracker\project\frontend\src\games\FiveLines.jsx", "w", encoding="utf-8") as f:
    f.write(FIVE_LINES_JSX)
