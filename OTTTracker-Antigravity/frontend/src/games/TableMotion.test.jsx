// @vitest-environment jsdom
import React from "react";
import {act,cleanup,render,screen} from "@testing-library/react";
import {afterEach,beforeEach,describe,expect,it,vi} from "vitest";
import {boardRouteGeometry,CityMovement,describeMoves,newActivity,sequenceKey,TableMotionProvider,useTableMotion} from "./TableMotion";

const base={room_code:"ABC234",you:"1",state:"PLAYING",turns:1,action_sequence:1,players:[{id:"1"},{id:"2"}],current_turn:"1",history:[],hand_sizes:{1:3,2:5},deck_count:40,top_card:{color:"Red",value:"7"},direction:1};
function Probe(){const motion=useTableMotion();return <output data-testid="motion">{JSON.stringify(motion)}</output>;}
const show=(state=base,extra={})=><TableMotionProvider state={state} connected effects {...extra}><Probe/></TableMotionProvider>;
const current=()=>JSON.parse(screen.getByTestId("motion").textContent);
let media;
beforeEach(()=>{vi.useFakeTimers();media={matches:false,addEventListener:vi.fn(),removeEventListener:vi.fn()};vi.stubGlobal("matchMedia",()=>media);});
afterEach(()=>{cleanup();vi.useRealTimers();vi.unstubAllGlobals();});
describe("authoritative move differences",()=>{
  it("keeps travelling tokens in the board coordinate system at mobile scale",()=>{
    expect(boardRouteGeometry({left:10,top:20,width:390,height:390},780,780,[{left:40,top:50,width:20,height:20}])).toEqual({width:780,height:780,points:[[80,80]]});
    expect(boardRouteGeometry({left:10,top:20,width:780,height:780},780,780,[{left:70,top:80,width:40,height:40}]).points).toEqual([[80,80]]);
  });
  it("suppresses initial, duplicate, older, other-room and rematch snapshots",()=>{
    for(const before of [null,{...base,state:"FINISHED"},{...base,room_code:"OTHER"},{...base,you:"2"},{...base,action_sequence:3},{...base,turns:10}]) expect(describeMoves(before,{...base,action_sequence:2})).toMatchObject({tokens:[],chips:[],deltas:{}});
    expect(describeMoves(base,base).play).toBeUndefined();
  });
  it("finds new activity through the rolling 12-note window",()=>{expect(newActivity(["a","b","c"],["b","c","d"])).toEqual(["d"]);expect(newActivity(["a"],["a"])).toEqual([]);});
  it("animates an identical face played again, not a last-card call",()=>{
    expect(describeMoves(base,{...base,action_sequence:2,history:["Player played Red 7."]}).play).toBe(true);
    expect(describeMoves(base,{...base,action_sequence:2,history:["Player called last card."]}).play).toBe(false);
  });
  it("uses public counts for draw motion, without reading another hand",()=>{
    const diff=describeMoves(base,{...base,action_sequence:2,deck_count:38,hand_sizes:{1:3,2:7}});
    expect(diff.draw).toBe(true);expect(diff.deltas["2"]).toEqual({value:2,cash:false});
  });
  it("routes normal moves across Start, but treats detention as a direct transfer",()=>{
    const before={...base,positions:{1:38,2:29},balances:{1:1500,2:1200},last_dice:[1,1]};
    const diff=describeMoves(before,{...before,action_sequence:2,positions:{1:3,2:10},jail_turns:{2:3},balances:{1:1700,2:1200},last_dice:[2,3]});
    expect(diff.tokens[0].route).toEqual([38,39,0,1,2,3]);expect(diff.tokens[1].route).toEqual([29,10]);expect(diff.roll).toBe(true);expect(diff.deltas[1]).toEqual({value:200,cash:true});
  });
  it("does not tumble the dice for a purchase",()=>{
    const before={...base,positions:{1:3},balances:{1:1500},last_dice:[2,3]};
    expect(describeMoves(before,{...before,action_sequence:2,balances:{1:1440},history:["Player bought a district."]}).roll).toBe(false);
  });
  it("shows the confirmed roll path to Go To Jail before the detention transfer",()=>{
    const before={...base,players:[{id:"1",name:"Local"}],positions:{1:28},jail_turns:{1:0}};
    expect(describeMoves(before,{...before,action_sequence:2,positions:{1:10},jail_turns:{1:3},last_dice:[4,5],history:["Local rolled 2: Go To Jail."]}).tokens[0].route).toEqual([28,29,30,10]);
  });
  it.each([[undefined,{owner:"1",buildings:0,mortgaged:false},"purchase"],[{owner:"1",buildings:0,mortgaged:false},{owner:"1",buildings:1,mortgaged:false},"develop"],[{owner:"1",buildings:1,mortgaged:false},{owner:"1",buildings:0,mortgaged:false},"reduce"],[{owner:"1",buildings:0,mortgaged:false},{owner:"1",buildings:0,mortgaged:true},"mortgage"],[{owner:"1",buildings:0,mortgaged:true},{owner:"1",buildings:0,mortgaged:false},"redeem"],[{owner:"1",buildings:0,mortgaged:false},{owner:"2",buildings:0,mortgaged:false},"trade"]])("animates confirmed asset changes: %s → %s",(old,next,kind)=>{
    const before={...base,properties:old?{3:old}:{}},after={...before,action_sequence:2,properties:{3:next}};
    expect(describeMoves(before,after).assets).toEqual([{index:3,kind,signature:JSON.stringify(next)}]);expect(describeMoves(before,after).moment.label).toBeTruthy();
    expect(describeMoves(after,{...after,action_sequence:3}).assets).toEqual([]);
  });
  it("tracks team zero, removed chips and only new sequence paths",()=>{
    const cell=chip=>({chip,card:{suit:"Hearts",value:"A"}}), old={team:"0",cells:[[0,0],[1,0]]}, next={team:"1",cells:[[0,1],[1,1]]};
    const before={...base,board:[[cell(null),cell("0")]],sequence_paths:[old]};
    const diff=describeMoves(before,{...before,action_sequence:2,board:[[cell("0"),cell(null)]],sequence_paths:[old,next]});
    expect(diff.chips).toEqual([{x:0,y:0,from:null,to:"0"},{x:1,y:0,from:"0",to:null}]);expect(diff.lines).toEqual([sequenceKey(next)]);
  });
  it.each([["Player blocked the penalty.","shield"],["Player reflected the penalty.","mirror"],["Player swapped hands with Computer.","swap"]])("recognises confirmed counters: %s",(note,special)=>expect(describeMoves(base,{...base,action_sequence:2,history:[note]}).special).toBe(special));
});
describe("bounded, cancellable presentation",()=>{
  it("keeps public discard memory with motion off but never replays on reconnect",()=>{
    const first={...base,players:[{id:"1",name:"Local"},{id:"2",name:"Remote"}]};
    const played={...first,action_sequence:2,top_card:{color:"Blue",value:"8"},history:["Remote played Blue 8."]};
    const view=render(show(first,{effects:false}));view.rerender(show(played,{effects:false}));
    expect(current().discardTrail).toEqual([first.top_card]);expect(current().flights).toEqual([]);
    view.rerender(show(played,{connected:false}));expect(current().discardTrail).toEqual([]);
    view.rerender(show(played));expect(current().flights).toEqual([]);
  });
  it("carries card travel through rapid revisions without extending its deadline",()=>{
    const first={...base,players:[{id:"1",name:"Local"},{id:"2",name:"Remote"}]};
    const played={...first,action_sequence:2,history:["Remote played Red 8."],top_card:{color:"Red",value:"8"},hand_sizes:{1:3,2:4}};
    const view=render(show(first));view.rerender(show(played));expect(current().flights[0]).toMatchObject({kind:"play",playerId:"2",revision:2});
    act(()=>vi.advanceTimersByTime(1000));view.rerender(show({...played,action_sequence:3}));expect(current().flights).toHaveLength(1);
    act(()=>vi.advanceTimersByTime(2600));expect(current().flights).toEqual([]);expect(vi.getTimerCount()).toBe(0);
  });
  const played={...base,action_sequence:2,top_card:{color:"Red",value:"8"}};
  it("does not replay a loaded match and expires decoration independently of input",()=>{
    const view=render(show());expect(current().play).toBeUndefined();view.rerender(show(played));expect(current().play).toBe(true);
    act(()=>vi.advanceTimersByTime(1400));expect(current().play).toBeUndefined();
  });
  it("replaces rapid updates and expires on the latest deadline",()=>{
    const view=render(show());view.rerender(show(played));act(()=>vi.advanceTimersByTime(1000));view.rerender(show({...played,action_sequence:3,direction:-1}));expect(current().reverse).toBe(true);expect(current().playRevision).toBe(2);
    act(()=>vi.advanceTimersByTime(400));expect(current().reverse).toBe(true);act(()=>vi.advanceTimersByTime(1000));expect(current().reverse).toBeUndefined();
  });
  it("cancels on disconnect and never replays a reconnect snapshot",()=>{
    const view=render(show());view.rerender(show(played));view.rerender(show(played,{connected:false}));expect(current().play).toBeUndefined();view.rerender(show(played));expect(current().play).toBeUndefined();
  });
  it("cancels when motion is switched off and does not replay on enable",()=>{
    const view=render(show());view.rerender(show(played));view.rerender(show(played,{effects:false}));expect(current().play).toBeUndefined();view.rerender(show(played));expect(current().play).toBeUndefined();
  });
  it("responds immediately to OS reduced-motion changes and cleans up listeners",()=>{
    const view=render(show());view.rerender(show(played));const listener=media.addEventListener.mock.calls[0][1];media.matches=true;act(()=>listener());expect(current().play).toBeUndefined();view.unmount();expect(media.removeEventListener).toHaveBeenCalledWith("change",listener);expect(vi.getTimerCount()).toBe(0);
  });
  it("expires asset feedback independently and cancels it when motion is off",()=>{
    const first={...base,properties:{}},bought={...first,action_sequence:2,properties:{3:{owner:"1",buildings:0,mortgaged:false}}};
    const view=render(show(first));expect(current().assets).toEqual([]);view.rerender(show(bought));expect(current().assets).toHaveLength(1);expect(current().moment.label).toBe("District acquired");
    act(()=>vi.advanceTimersByTime(300));view.rerender(show({...bought,action_sequence:3}));expect(current().assets[0].revision).toBe(2);
    act(()=>vi.advanceTimersByTime(1100));expect(current().assets).toEqual([]);expect(current().moment).toBeUndefined();
    view.rerender(show({...bought,action_sequence:4,properties:{3:{owner:"1",buildings:1,mortgaged:false}}}));expect(current().assets).toHaveLength(1);
    view.rerender(show({...bought,action_sequence:4},{effects:false}));expect(current().assets).toEqual([]);expect(vi.getTimerCount()).toBe(0);
  });
  it("cancels native token animation on a newer update or unmount",()=>{
    const cancel=vi.fn(), animate=vi.fn(()=>({cancel}));Element.prototype.animate=animate;
    function City(){return <div className="mp-estate-board"><button className="mp-pos-0"/><button className="mp-pos-1"/><button className="mp-pos-2"/><CityMovement players={base.players}/><Probe/></div>;}
    const city=state=><TableMotionProvider state={state} connected effects><City/></TableMotionProvider>;
    const first={...base,positions:{1:0}}, view=render(city(first));view.rerender(city({...first,action_sequence:2,positions:{1:1}}));expect(animate).toHaveBeenCalledOnce();
    view.rerender(city({...first,action_sequence:3,positions:{1:2}}));expect(cancel).toHaveBeenCalledOnce();view.unmount();expect(cancel).toHaveBeenCalledTimes(2);delete Element.prototype.animate;
  });
  it("keeps a route through rapid purchases and duplicate snapshots without replay or extending its deadline",()=>{
    const first={...base,positions:{1:0},balances:{1:1500},last_dice:[1,1]}, moved={...first,action_sequence:2,positions:{1:5},last_dice:[2,3]};
    const view=render(show(first));view.rerender(show(moved));act(()=>vi.advanceTimersByTime(300));
    const bought={...moved,action_sequence:3,balances:{1:1400}};view.rerender(show(bought));expect(current().tokens[0].revision).toBe(2);expect(current().rollRevision).toBe(2);
    act(()=>vi.advanceTimersByTime(300));view.rerender(show({...bought}));expect(current().tokens[0].revision).toBe(2);
    act(()=>vi.advanceTimersByTime(800));expect(current().tokens).toEqual([]);expect(current().roll).toBeUndefined();
  });
});
