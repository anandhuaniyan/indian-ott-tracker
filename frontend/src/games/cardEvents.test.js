// @vitest-environment jsdom
import {describe,expect,it} from "vitest";
import {cardEvents,publicCardPlays,activitySince,MOTION} from "./cardEvents";
const players=[{id:"1",name:"Asha"},{id:"2",name:"Computer"},{id:"3",name:"Dev"}];
const red=value=>({color:"Red",value});
const base={room_code:"ABC234",you:"1",state:"PLAYING",action_sequence:1,turns:0,players,current_turn:"1",history:[],hand_sizes:{1:3,2:3,3:3},hand:[red("4"),red("Skip"),red("1")],top_card:red("8"),direction:1};
describe("private-safe public card choreography",()=>{
  it("parses local, AI and remote public plays in their observed order",()=>{
    const notes=["Asha played Red 4.","Computer played Red 6.","Dev played Blue 6."];
    const result=cardEvents(base,{...base,action_sequence:2,turns:3,history:notes,hand:[red("Skip"),red("1")],hand_sizes:{1:2,2:2,3:2},top_card:{color:"Blue",value:"6"}});
    expect(result.flights.filter(f=>f.kind==="play").map(f=>f.playerId)).toEqual(["1","2","3"]);expect(result.played).toHaveLength(3);expect(result.flights[0].cardKey).toBeTruthy();expect(result.flights[1].cardKey).toBeUndefined();
  });
  it("does not guess a seat for duplicate names or a card face from unknown notes",()=>{
    expect(publicCardPlays(["Asha played Red 4."],[players[0],{id:"9",name:"Asha"}])).toEqual([]);
    expect(publicCardPlays(["Computer played Secret Card."],players)).toEqual([]);
  });
  it.each(["2","3"])("draws card backs to hidden seat %s without reading hidden hands",pid=>{
    const after={...base,action_sequence:2,hand_sizes:{...base.hand_sizes,[pid]:5}};Object.defineProperty(after,"hands",{get(){throw new Error("private hand accessed");}});
    const events=cardEvents(base,after).flights;expect(events).toHaveLength(2);expect(events.every(f=>f.playerId===pid&&f.kind==="draw"&&!f.card&&!f.cardKey)).toBe(true);
  });
  it("handles draw penalties even when the draw deck was recycled",()=>{expect(cardEvents(base,{...base,action_sequence:2,deck_count:70,hand_sizes:{1:9,2:3,3:3},history:["Challenge failed: +6."]}).flights).toHaveLength(6);});
  it("never interprets a hand swap as a massive draw",()=>{
    const after={...base,action_sequence:2,history:["Asha played Wild Swap Hands.","Asha swapped hands with Computer."],hand_sizes:{1:8,2:2,3:3}};
    expect(cardEvents(base,after).flights.some(f=>f.kind==="draw")).toBe(false);
  });
  it("deals seven backs to every seat only after an observed lobby start",()=>{
    const result=cardEvents({...base,state:"LOBBY"},{...base,action_sequence:2,hand_sizes:{1:7,2:7,3:7}});
    expect(result.flights).toHaveLength(21);expect(result.flights.every(f=>f.kind==="deal"&&!f.card)).toBe(true);expect(result.flights.slice(0,3).map(f=>f.playerId)).toEqual(["1","2","3"]);
    expect(cardEvents(null,base).flights).toEqual([]);
  });
  it("suppresses stale, duplicate, foreign-room and backwards snapshots",()=>{
    for(const after of [base,{...base,action_sequence:0},{...base,action_sequence:2,room_code:"OTHER"},{...base,action_sequence:2,you:"3"},{...base,action_sequence:2,turns:-1}]) expect(cardEvents(base,after).flights).toEqual([]);
  });
  it("reflects a NO-U penalty back to its actual source",()=>{
    const before={...base,pending_penalty:{source:"2",target:"1",amount:2}};
    const after={...before,action_sequence:2,history:["Asha reflected the penalty."],top_card:{color:"Wild",value:"NO-U"},pending_penalty:{source:"1",target:"2",amount:2},hand_sizes:{1:2,2:3,3:3}};
    expect(cardEvents(before,after).flights).toContainEqual(expect.objectContaining({kind:"reflect",fromPlayer:"1",toPlayer:"2",amount:2}));expect(cardEvents(before,after).notices[0].label).toBe("NO-U · REFLECTED");
  });
  it("keeps counter chains in public order even when bots resolve the window in one snapshot",()=>{
    const after={...base,action_sequence:2,history:["Asha played Red Reverse Draw Two.","Computer reflected the penalty.","Asha blocked the penalty."],top_card:red("Shield"),pending_penalty:null,hand_sizes:{1:1,2:2,3:3}};
    const events=cardEvents(base,after).flights;expect(events.filter(f=>f.kind==="play").map(f=>f.playerId)).toEqual(["1","2","1"]);expect(events.find(f=>f.kind==="reflect").toPlayer).toBe("1");expect(events.find(f=>f.counter==="reflect").card).toBeNull();
  });
  it.each(["Reverse","Skip","Draw Two","Wild","Wild Draw Four","Reverse Skip","Wild Power Reverse"])("decorates confirmed special action %s",value=>{
    const colour=value.includes("Wild")?"Wild":"Red",after={...base,action_sequence:2,history:[`Asha played ${colour} ${value}.`],hand_sizes:{1:2,2:3,3:3}};
    expect(cardEvents(base,after).notices.some(n=>n.label===value.toUpperCase())).toBe(true);
  });
  it("announces challenge and declaration from confirmed notes, not button clicks",()=>{
    const after={...base,action_sequence:2,history:["Challenge successful. The previous player draws four.","Asha called last card."]};expect(cardEvents(base,after).notices.map(n=>n.kind)).toEqual(["challenge","last"]);
  });
  it("tracks a rolling activity window and bounds travel lifetimes",()=>{expect(activitySince(["a","b"],["b","c"])).toEqual(["c"]);expect(MOTION.lifetime).toBeLessThanOrEqual(4000);});
});
