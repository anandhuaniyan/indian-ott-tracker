// The server supplies indices, not physical card IDs. Equal faces are visually
// interchangeable; occurrence keys preserve unique faces during sorting/removal.
export function identifyCards(hand) {
  const occurrences=new Map();
  return hand.map((card,index)=>{
    const face=JSON.stringify([card.color,card.value,card.suit,card.special]);
    const occurrence=occurrences.get(face) || 0;occurrences.set(face,occurrence+1);
    return {card,index,key:`${face}:${occurrence}`};
  });
}
