// @vitest-environment jsdom
import {describe,expect,it} from "vitest";
import {propertyControls,recommendSquare} from "./multiplayerStrategy";

const empty=()=>Array.from({length:10},()=>Array.from({length:10},()=>({chip:null})));
describe("public-board tactical hints",()=>{
  it("finishes four of our chips instead of selecting an isolated square",()=>{
    const board=empty();for(let x=1;x<5;x++)board[3][x].chip="0";
    expect(recommendSquare(board,"0",[[8,8],[5,3]],null)).toEqual([5,3]);
  });
  it("removes a threatening enemy chip, without reading any opponent hand",()=>{
    const board=empty();for(let x=1;x<5;x++)board[3][x].chip="1";board[8][8].chip="1";
    expect(recommendSquare(board,"0",[[8,8],[2,3]],"one-eyed")).toEqual([2,3]);
  });
  it("returns no hint without legal cells",()=>expect(recommendSquare(empty(),"0",[],null)).toBeNull());
});
describe("property management availability",()=>{
  const state=()=>({you:"1",current_turn:"1",state_subphase:"IDLE",balances:{"1":500},board:[{color:"brown",price:60},{color:"brown",price:60},{type:"transport",price:200}],properties:{"0":{owner:"1",buildings:0,mortgaged:false},"1":{owner:"1",buildings:0,mortgaged:false},"2":{owner:"1",buildings:0,mortgaged:false}}});
  it("enforces complete unmortgaged districts and even development",()=>{
    const s=state();expect(propertyControls(s,0).BUILD).toBe(true);
    s.properties["0"].buildings=1;expect(propertyControls(s,0).BUILD).toBe(false);expect(propertyControls(s,1).BUILD).toBe(true);
    expect(propertyControls(s,1).MORTGAGE).toBe(false);expect(propertyControls(s,1).TRADEABLE).toBe(false);
  });
  it("does not offer construction on a station or out of turn",()=>{
    const s=state();expect(propertyControls(s,2).BUILD).toBe(false);
    s.current_turn="2";expect(propertyControls(s,0).BUILD).toBe(false);
  });
  it("requires the correct cash to repay a mortgage",()=>{
    const s=state();s.properties["0"].mortgaged=true;s.balances["1"]=32;
    expect(propertyControls(s,0).UNMORTGAGE).toBe(false);s.balances["1"]=33;expect(propertyControls(s,0).UNMORTGAGE).toBe(true);
  });
});
