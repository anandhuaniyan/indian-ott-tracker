// Hints inspect only the public board and the viewer's own legal moves.
export function recommendSquare(board,team,legal,special) {
  function score([x,y]) {
    let total=0;
    for (const [dx,dy] of [[1,0],[0,1],[1,1],[1,-1]]) for(let offset=0;offset<5;offset++) {
      const coords=Array.from({length:5},(_,i)=>[x+dx*(i-offset),y+dy*(i-offset)]);
      if(coords.some(([a,b])=>a<0||a>9||b<0||b>9)) continue;
      const cells=coords.filter(([a,b])=>a!==x||b!==y).map(([a,b])=>board[b][a]);
      const own=cells.filter(c=>c==="FREE"||c.chip===team).length;
      const other=cells.filter(c=>c!=="FREE"&&c.chip!==null&&c.chip!==team).map(c=>c.chip);
      if(special!=="one-eyed" && !other.length) total+=10**own;
      if(other.length>=3 && new Set(other).size===1 && !cells.some(c=>c!=="FREE"&&c.chip===team)) total+=2*10**other.length;
    }
    return total;
  }
  return legal.reduce((best,point)=>!best||score(point)>score(best)?point:best,null);
}

export function propertyControls(state,index) {
  const me=state.you, asset=state.properties[String(index)], space=state.board[index];
  const turn=state.current_turn===me && ["IDLE","END_TURN"].includes(state.state_subphase);
  const group=state.board.map((s,i)=>s.color&&s.color===space.color?state.properties[String(i)]:null).filter(Boolean);
  const required=state.board.filter(s=>space.color&&s.color===space.color).length;
  const owned=group.filter(a=>a.owner===me).length;
  const cost=50*(1+Math.floor(index/10));
  const cash=state.balances[me], own=asset?.owner===me;
  return {
    owned, required, cost,
    TRADEABLE:own&&asset.buildings===0&&!group.some(a=>a.buildings>0),
    BUILD:turn&&own&&!!space.color&&owned===required&&!group.some(a=>a.mortgaged)&&asset.buildings<5&&asset.buildings===Math.min(...group.map(a=>a.buildings))&&cash>=cost,
    SELL_BUILDING:turn&&own&&asset.buildings>0&&asset.buildings===Math.max(...group.map(a=>a.buildings)),
    MORTGAGE:turn&&own&&!asset.mortgaged&&!group.some(a=>a.buildings>0),
    UNMORTGAGE:turn&&own&&asset.mortgaged&&cash>=Math.floor(Math.floor(space.price/2)*110/100),
  };
}
