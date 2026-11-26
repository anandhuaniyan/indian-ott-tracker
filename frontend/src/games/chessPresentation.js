// Display-only helpers. FEN, moves, clocks and results always come from the server.
export function pieceIdentities(initial, moves = []) {
  const map = Object.fromEntries(Object.entries(initial).map(([square, piece]) => [square, `${piece}:${square}`]));
  for (const move of moves) {
    const identity = map[move.from] || `${move.piece || "piece"}:${move.from}`;
    delete map[move.from];
    if (move.captured_square) delete map[move.captured_square];
    if (move.en_passant) delete map[move.to[0] + move.from[1]];
    map[move.to] = identity;
    if (move.castling) {
      const rank = move.from[1], right = move.to[0] === "g";
      const from = (right ? "h" : "a") + rank, to = (right ? "f" : "d") + rank;
      map[to] = map[from] || `rook:${from}`;
      delete map[from];
    }
  }
  return map;
}

export function continuousFrame(previous, next) {
  if (!previous || !previous.connected || !next.connected || previous.match !== next.match ||
      previous.root !== next.root || previous.black !== next.black || previous.geometry !== next.geometry || previous.reviewing || next.reviewing) return false;
  if (next.moves.length < previous.moves.length || next.moves.length > previous.moves.length + 1) return false;
  return previous.moves.every((m, i) => JSON.stringify(m) === JSON.stringify(next.moves[i]));
}

export function resultTitle(reason, winner) {
  const titles = {
    checkmate: "Checkmate", stalemate: "Stalemate", resignation: "Resignation",
    timeout: "Time expired", "timeout draw": "Time expired · draw", agreement: "Draw agreed",
    "insufficient material": "Draw · insufficient material", "fivefold repetition": "Draw · repetition",
    "seventyfive moves": "Draw · 75-move rule", "claimed repetition": "Draw · repetition",
    "claimed fifty-move rule": "Draw · 50-move rule",
  };
  return titles[reason] || (winner ? "Match won" : "Draw");
}

// Percent-of-piece transforms accumulate WebKit subpixel rounding across files.
// Measure the shared board layer instead; all art uses this same cell geometry.
export function pieceTransform(square, black, cell) {
  const file="abcdefgh".indexOf(square[0]),rank=8-Number(square[1]);
  return `translate(${(black?7-file:file)*cell.width}px,${(black?7-rank:rank)*cell.height}px)`;
}
