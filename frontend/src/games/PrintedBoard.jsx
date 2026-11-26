import React from "react";

// The index remains the server's clockwise route; only the printed face rotates.
export function printedEdge(index) {
  if (index % 10 === 0) return "corner";
  return ["bottom", "left", "top", "right"][Math.floor(index / 10)];
}

export function PrintedIcon({kind, variant=0}) {
  const drawings = {
    transport: <><path fill="#17291f" d="M16 18h28v26H16zM19 9h22v9H19zM10 28h6v12h-6zM44 28h6v12h-6z"/><path fill="#d5e8d3" d="M21 23h7v9h-7zM32 23h7v9h-7z"/><circle cx="23" cy="39" r="3" fill="#f4ce62"/><circle cx="37" cy="39" r="3" fill="#f4ce62"/><path d="m18 52 6-8m18 8-6-8M19 49h22"/></>,
    utility: variant === 28 ? <><path fill="#55aaca" d="M30 7C25 18 14 28 14 38a16 16 0 0 0 32 0C46 28 35 18 30 7Z"/><path d="M21 36q-2 10 7 12" fill="none" stroke="#fff"/></> : <><path fill="#f8ce4a" d="m35 5-20 28h13l-3 22 21-30H32Z"/></>,
    chance: <><path fill="#f3a344" d="M19 20C19 4 45 5 45 21c0 10-15 11-15 21h-7c-1-15 14-14 14-22 0-7-10-7-10 0Z"/><circle cx="27" cy="51" r="4" fill="#f3a344"/></>,
    community: <><path fill="#5aaacb" d="M9 25h42v25H9zM9 25l8-12h26l8 12Z"/><path fill="#eaf2dc" d="M25 13h10v37H25z"/><path d="M9 30h42"/><path fill="#f6c852" d="M25 28h10v10H25z"/><path fill="#fff9e8" d="m17 6 16 2-2 12-16-2z"/></>,
    tax: <><ellipse cx="25" cy="44" rx="17" ry="6" fill="#f3c650"/><path fill="#f3c650" d="M8 35v9c0 8 34 8 34 0v-9Z"/><ellipse cx="25" cy="35" rx="17" ry="6" fill="#ffdc71"/><circle cx="37" cy="21" r="13" fill="#ffdc71"/><path d="M37 13v16m5-12c-12-5-13 9-1 6" fill="none"/></>,
    go: <><path fill="#bb3330" d="M51 33H23v-8L8 38l15 13v-8h28Z"/><path d="M15 12h30"/><path d="M20 7v10m20-10v10"/></>,
    jail: <><path fill="#eda54e" d="M9 10h42v42H9z"/><path fill="#f9edd0" d="M16 17h28v28H16z"/><path d="M22 17v28m8-28v28m8-28v28M16 23h28m-28 16h28"/></>,
    go_jail: <><path fill="#5b95b8" d="M9 11h30v32H9z"/><path d="M17 15v22m8-22v22m8-22v22"/><path fill="#bd3830" d="M51 34H30v-7L17 40l13 13v-8h21Z"/></>,
    free: <><path fill="#ce3c34" d="m11 25 7-12h25l7 12v19H10V25Z"/><path fill="#e7f1db" d="m20 17-4 10h29l-5-10Z"/><circle cx="17" cy="43" r="6" fill="#17291f"/><circle cx="44" cy="43" r="6" fill="#17291f"/><path d="M15 32h8m16 0h7" stroke="#ffe9a1"/></>,
  };
  return <svg className="mp-printed-icon" viewBox="0 0 60 60" fill="none" stroke="#17291f" strokeWidth="2" strokeLinejoin="round" strokeLinecap="round" aria-hidden="true" focusable="false">{drawings[kind]}</svg>;
}

export function PrintedSpace({space, index, buildings=0}) {
  const corner = index % 10 === 0;
  const kind = space.type === "event" ? (space.name === "Chance" ? "chance" : "community") : space.type;
  return <>
    {space.type === "property" && <span className="mp-district-bar" aria-hidden="true">{Array.from({length:buildings===5?1:Math.min(4,Math.max(0,buildings))},(_,i)=><svg key={i} className={`mp-board-building${buildings===5?" is-landmark":""}`} viewBox="0 0 16 16"><path d={buildings===5?"M3 14V2h10v12ZM6 5h1m2 0h1M6 8h1m2 0h1M7 14v-3h2v3":"M2 7 8 2l6 5v7H2ZM7 14v-4h2v4"}/></svg>)}</span>}
    <span className={`mp-printed-face${corner ? " is-corner-face" : ""}`}>
      <strong title={space.name}>{space.short_name || space.name}</strong>
      {space.type !== "property" && <PrintedIcon kind={kind} variant={index}/>}
      <small>{space.price ? `$${space.price}` : space.type === "go" ? "COLLECT $200" : space.type === "tax" ? `PAY $${space.amount}` : space.type === "jail" ? "JUST VISITING" : ""}</small>
    </span>
  </>;
}

export function PrintedCenter() {
  return <>
    <div className="mp-printed-edition" aria-hidden="true">OTTTRACKER · THE CLASSIC CITY TRADING GAME</div>
    <div className="mp-printed-deck mp-community-deck" aria-hidden="true"><PrintedIcon kind="community"/><span>COMMUNITY</span></div>
    <div className="mp-printed-brand"><p>BUY · TRADE · BUILD</p><h2>PROPERTY<br/><span>EMPIRE</span></h2></div>
    <div className="mp-printed-deck mp-chance-deck" aria-hidden="true"><PrintedIcon kind="chance"/><span>CHANCE</span></div>
    <div className="mp-printed-imprint" aria-hidden="true">AN OTTTRACKER ORIGINAL<br/>BUILD YOUR OWN EMPIRE</div>
  </>;
}
