// @vitest-environment jsdom
import React from "react";
import {cleanup, fireEvent, render, screen, waitFor} from "@testing-library/react";
import {MemoryRouter} from "react-router-dom";
import {afterEach, beforeEach, describe, expect, it, vi} from "vitest";
import PropertyEmpire from "./PropertyEmpire";
import FiveLines from "./FiveLines";
import ColorClash from "./ColorClash";
import ReverseChaos from "./ReverseChaos";

const mock=vi.hoisted(()=>({state:null,status:"idle",error:"",action:vi.fn(),create:vi.fn(),connect:vi.fn(),leave:vi.fn()}));
vi.mock("./useMultiplayer",()=>({useMultiplayer:()=>({gameState:mock.state,status:mock.status,error:mock.error,connected:mock.status==="connected",sendAction:mock.action,createRoom:mock.create,connect:mock.connect,leave:mock.leave,reconnect:vi.fn(),subscribeMessage:()=>()=>{}})}));
vi.mock("../components/Seo",()=>({default:()=>null}));
beforeEach(()=>{mock.state=null;mock.status="idle";mock.error="";vi.clearAllMocks();localStorage.clear();HTMLDialogElement.prototype.showModal=function(){this.open=true;};HTMLDialogElement.prototype.close=function(){this.open=false;};});
afterEach(()=>{cleanup();vi.unstubAllGlobals();});
const players=[{id:"1",name:"Asha",is_bot:false},{id:"2",name:"Computer",is_bot:true,bot_difficulty:"Hard"}];
const base={state:"PLAYING",host_id:"1",you:"1",room_code:"ABC234",players,current_turn:"1",history:[],turns:0,action_sequence:1};
const cards={...base,hand:[{color:"Red",value:"1"},{color:"Wild",value:"Wild"}],hand_sizes:{"1":2,"2":7},top_card:{color:"Red",value:"8"},current_color:"Red",direction:1,deck_count:60,playable_indices:[0,1]};
const show=C=>render(<MemoryRouter><C/></MemoryRouter>);

describe("room entries",()=>{
  it.each([PropertyEmpire,FiveLines,ColorClash,ReverseChaos])("creates or joins with labelled controls",C=>{
    show(C);fireEvent.click(screen.getByRole("button",{name:"Create private room"}));expect(mock.create).toHaveBeenCalledOnce();
    fireEvent.change(screen.getByLabelText("Have an invite?"),{target:{value:"ABC234"}});fireEvent.click(screen.getByRole("button",{name:"Join room"}));expect(mock.connect).toHaveBeenCalledWith("ABC234");
  });
  it("does not show host controls to a guest",()=>{
    mock.state={...base,state:"LOBBY",host_id:"2"};mock.status="connected";show(ColorClash);
    expect(screen.queryByRole("button",{name:"Start match"})).toBeNull();
  });
  it("presents connection failures",()=>{mock.error="Sign in to join";show(ColorClash);expect(screen.getByRole("alert").textContent).toContain("Sign in to join");});
  it("starts a quick match only after the bot is confirmed",()=>{
    const view=show(ColorClash);fireEvent.click(screen.getByRole("button",{name:"Play vs computer"}));expect(mock.create).toHaveBeenCalledOnce();
    mock.status="connected";mock.state={...base,state:"LOBBY",players:[players[0]]};view.rerender(<MemoryRouter><ColorClash/></MemoryRouter>);
    expect(mock.action).toHaveBeenCalledWith("ADD_BOT",{name:"Computer 1",difficulty:"Normal"});expect(mock.action).not.toHaveBeenCalledWith("START_GAME");
    mock.state={...base,state:"LOBBY"};view.rerender(<MemoryRouter><ColorClash/></MemoryRouter>);expect(mock.action).toHaveBeenCalledWith("START_GAME");
    view.rerender(<MemoryRouter><ColorClash/></MemoryRouter>);expect(mock.action.mock.calls.filter(c=>c[0]==="START_GAME")).toHaveLength(1);
  });
  it("stores the motion preference and restores it on the next table",()=>{
    const view=show(ColorClash);fireEvent.click(screen.getByLabelText("Motion effects"));expect(localStorage.getItem("ott.games.table.effects")).toBe("off");expect(view.container.querySelector(".mp-root").dataset.effects).toBe("off");view.unmount();
    show(ReverseChaos);expect(screen.getByLabelText("Motion effects").checked).toBe(false);
  });
  it("keeps the game available if fullscreen is unsupported",async()=>{
    show(ColorClash);fireEvent.click(screen.getByRole("button",{name:"Focus table"}));await waitFor(()=>expect(screen.getByText(/Full screen is unavailable/)).toBeTruthy());expect(screen.getByRole("button",{name:"Create private room"})).toBeTruthy();
  });
});
describe("card table",()=>{
  beforeEach(()=>{mock.state=cards;mock.status="connected";});
  it("plays a legal card and draws",()=>{show(ColorClash);fireEvent.click(screen.getByRole("button",{name:"Play Red 1"}));expect(mock.action).toHaveBeenCalledWith("PLAY_CARD",{card_index:0});fireEvent.click(screen.getByRole("button",{name:"Draw one card and end turn"}));expect(mock.action).toHaveBeenCalledWith("DRAW");});
  it("uses a labelled colour dialog rather than prompt",()=>{show(ColorClash);fireEvent.click(screen.getByRole("button",{name:"Play Wild Wild"}));expect(screen.getByRole("dialog")).toBeTruthy();fireEvent.click(screen.getByRole("button",{name:"Blue",exact:true}));fireEvent.click(screen.getByRole("button",{name:"Play wild card"}));expect(mock.action).toHaveBeenCalledWith("PLAY_CARD",expect.objectContaining({declared_color:"Blue"}));});
  it("disables off-turn card play",()=>{mock.state={...cards,current_turn:"2"};show(ColorClash);expect(screen.getByRole("button",{name:"Play Red 1"}).disabled).toBe(true);});
  it("exposes all available chaos counters",()=>{mock.state={...cards,hand:[{color:"Red",value:"Shield"},{color:"Blue",value:"Mirror"},{color:"Wild",value:"NO-U"}],pending_penalty:{amount:2,source:"2",target:"1"}};show(ReverseChaos);for(const label of ["Use Shield","Use Mirror","Use NO-U","Accept +2"])expect(screen.getByRole("button",{name:label})).toBeTruthy();fireEvent.click(screen.getByRole("button",{name:"Use Shield"}));expect(mock.action).toHaveBeenCalledWith("PLAY_SHIELD",{declared_color:"Red"});});
  it("offers the four-card challenge only to its recipient",()=>{mock.state={...cards,challenge_state:{challenger_player:"1"}};show(ColorClash);fireEvent.click(screen.getByRole("button",{name:"Challenge",exact:true}));expect(mock.action).toHaveBeenCalledWith("CHALLENGE_WDF");});
  it("resolves hand swaps with an explicit target",()=>{mock.state={...cards,hand:[{color:"Wild",value:"Swap Hands"}],playable_indices:[0]};show(ReverseChaos);fireEvent.click(screen.getByRole("button",{name:"Play Wild Swap Hands"}));expect(screen.getByLabelText("Swap hands with").value).toBe("2");fireEvent.click(screen.getByRole("button",{name:"Play wild card"}));expect(mock.action).toHaveBeenCalledWith("PLAY_CARD",expect.objectContaining({target_id:"2"}));});
  it("preserves server card indices when sorting the hand",()=>{
    mock.state={...cards,hand:[{color:"Red",value:"7"},{color:"Blue",value:"2"},{color:"Yellow",value:"9"}],playable_indices:[1]};show(ColorClash);fireEvent.change(screen.getByLabelText("Hand order"),{target:{value:"playable"}});
    const buttons=screen.getAllByRole("button",{name:/^Play (Red|Blue|Yellow)/});expect(buttons[0].getAttribute("aria-label")).toBe("Play Blue 2");fireEvent.click(buttons[0]);expect(mock.action).toHaveBeenCalledWith("PLAY_CARD",{card_index:1});
  });
  it("closes stale wild choices when the server advances",()=>{
    const view=show(ColorClash);fireEvent.click(screen.getByRole("button",{name:"Play Wild Wild"}));mock.state={...cards,action_sequence:2,hand:[cards.hand[0]]};view.rerender(<MemoryRouter><ColorClash/></MemoryRouter>);expect(screen.queryByRole("dialog")).toBeNull();
  });
});
it("renders labelled suit cards and legal board cells",()=>{
  mock.status="connected";mock.state={...base,teams:{"1":"0","2":"1"},sequences:{"0":0,"1":0},required_sequences:2,hand:[{value:"A",suit:"Hearts",special:null}],legal_moves:[[[1,1]]],can_exchange:true,board:Array.from({length:10},()=>Array.from({length:10},()=>({card:{value:"A",suit:"Hearts"},chip:null,protected:false})))};
  show(FiveLines);fireEvent.click(screen.getByRole("button",{name:"Select A of Hearts"}));fireEvent.click(screen.getByRole("button",{name:"A of Hearts, row 2, column 2, empty, legal move"}));expect(mock.action).toHaveBeenCalledWith("PLAY_CARD",{card_index:0,x:1,y:1});
  vi.stubGlobal("matchMedia",()=>({matches:true}));mock.action.mockClear();fireEvent.click(screen.getByRole("button",{name:"A of Hearts, row 2, column 2, empty, legal move"}));expect(mock.action).not.toHaveBeenCalled();expect(screen.queryByRole("dialog",{name:"Confirm board move"})).toBeNull();
});
it("renders all city spaces and property management",()=>{
  mock.status="connected";mock.state={...base,board:Array.from({length:40},(_,i)=>({name:`District ${i}`,type:"property",price:60,color:[1,3].includes(i)?"brown":"blue",rent:[2,10,30,90,160,250]})),balances:{"1":1500,"2":1500},worths:{"1":1560,"2":1500},positions:{"1":0,"2":0},properties:{"1":{owner:"1",buildings:0,mortgaged:false},"3":{owner:"1",buildings:0,mortgaged:false}},bankrupt:[],trade_offers:{},last_dice:[2,3],state_subphase:"IDLE",turn_limit:80};
  show(PropertyEmpire);expect(screen.getAllByRole("button",{name:/District \d+, price/})).toHaveLength(40);fireEvent.click(screen.getByRole("button",{name:"District 1, price 60, owned by Asha, 0 buildings"}));fireEvent.click(screen.getByRole("button",{name:"build",exact:true}));expect(mock.action).toHaveBeenCalledWith("BUILD",{property_idx:1});
  vi.stubGlobal("matchMedia",()=>({matches:true}));fireEvent.click(screen.getByRole("button",{name:"District 3, price 60, owned by Asha, 0 buildings"}));expect(screen.getByRole("dialog",{name:"District 3"})).toBeTruthy();fireEvent.click(screen.getByRole("button",{name:"Close details"}));expect(screen.queryByRole("dialog")).toBeNull();
});
it("marks a public-board hint and draws protected sequence trails",()=>{
  const board=Array.from({length:10},()=>Array.from({length:10},()=>({card:{value:"A",suit:"Hearts"},chip:null,protected:false})));board[0][0]={...board[0][0],chip:"0",protected:true};
  mock.status="connected";mock.state={...base,teams:{"1":"0","2":"1"},sequences:{"0":1,"1":0},required_sequences:2,sequence_paths:[{team:"0",cells:[[0,0],[1,0],[2,0],[3,0],[4,0]]}],hand:[{value:"A",suit:"Hearts",special:null}],legal_moves:[[[1,1]]],can_exchange:true,board};
  const view=show(FiveLines);fireEvent.click(screen.getByRole("button",{name:"Select A of Hearts"}));fireEvent.click(screen.getByRole("button",{name:"Show tactical hint"}));expect(screen.getByRole("button",{name:/row 2, column 2, empty, legal move, suggested move/})).toBeTruthy();expect(screen.getByText(/not a guaranteed best move/)).toBeTruthy();expect(view.container.querySelectorAll(".mp-sequence-path")).toHaveLength(1);expect(view.container.querySelectorAll(".mp-chip-lock")).toHaveLength(1);
});

describe("animated moves keep the actual game interactive",()=>{
  it("previews a wild card without sending or reindexing a cancelled move",()=>{
    mock.status="connected";mock.state=cards;show(ColorClash);
    fireEvent.change(screen.getByLabelText("Hand order"),{target:{value:"colour"}});
    fireEvent.click(screen.getByRole("button",{name:"Play Wild Wild"}));
    expect(screen.getByRole("dialog").querySelector(".mp-wild-preview .mp-card-face")).toBeTruthy();
    fireEvent.click(screen.getByRole("button",{name:"Cancel",exact:true}));expect(mock.action).not.toHaveBeenCalled();
    fireEvent.click(screen.getByRole("button",{name:"Play Red 1"}));expect(mock.action).toHaveBeenCalledWith("PLAY_CARD",{card_index:0});
  });
  it("preserves property-button focus when ownership artwork changes",()=>{
    mock.status="connected";const initial={...base,board:Array.from({length:40},(_,i)=>({name:`District ${i}`,type:"property",price:60,color:"brown",rent:[2,10,30,90,160,250]})),balances:{"1":1500,"2":1500},worths:{"1":1500,"2":1500},positions:{"1":0,"2":0},properties:{},bankrupt:[],trade_offers:{},state_subphase:"IDLE",turn_limit:80};mock.state=initial;
    const view=show(PropertyEmpire),district=screen.getByRole("button",{name:"District 1, price 60"});fireEvent.click(district);expect(screen.getByRole("dialog",{name:"District 1"})).toBeTruthy();fireEvent.click(screen.getByRole("button",{name:"Close details"}));district.focus();
    mock.state={...initial,action_sequence:2,properties:{"1":{owner:"1",buildings:0,mortgaged:false}}};view.rerender(<MemoryRouter><PropertyEmpire/></MemoryRouter>);
    expect(document.activeElement).toBe(district);expect(district).toHaveClass("is-asset-changing");expect(screen.getByText("REGISTERED OWNER")).toBeTruthy();expect(screen.getByLabelText("Development: 0 of 5 buildings")).toBeTruthy();
    fireEvent.click(screen.getByLabelText("Motion effects"));expect(district).not.toHaveClass("is-asset-changing");expect(screen.getByText("REGISTERED OWNER")).toBeTruthy();
  });
  it("renders the championship crest without permitting moves in a finished match",()=>{
    mock.status="connected";mock.state={...cards,state:"FINISHED",winner_id:"1"};const view=show(ColorClash);
    expect(view.container.querySelector(".mp-championship-crest")).toBeTruthy();expect(screen.getByRole("button",{name:"Play Red 1"})).toBeDisabled();expect(screen.getByRole("button",{name:"Draw one card and end turn"})).toBeDisabled();
  });
  it("renders one draw effect and keeps legal card controls usable",()=>{
    mock.status="connected";mock.state=cards;const view=show(ColorClash);
    mock.state={...cards,action_sequence:2,deck_count:59,hand_sizes:{"1":3,"2":7},hand:[...cards.hand,{color:"Blue",value:"2"}],top_card:{color:"Red",value:"4"}};
    view.rerender(<MemoryRouter><ColorClash/></MemoryRouter>);
    expect(view.container.querySelectorAll(".mp-draw-flight")).toHaveLength(1);expect(view.container.querySelectorAll(".mp-card-impact")).toHaveLength(1);
    fireEvent.click(screen.getByRole("button",{name:"Play Red 1"}));expect(mock.action).toHaveBeenCalledWith("PLAY_CARD",{card_index:0});
    fireEvent.click(screen.getByLabelText("Motion effects"));expect(view.container.querySelector(".mp-draw-flight")).toBeNull();expect(view.container.querySelector(".mp-card-impact")).toBeNull();
    expect(view.container.querySelector(".mp-play-area [style]")).toBeNull();
  });
  it.each([["Local Player blocked the penalty.","BLOCKED"],["Local Player reflected the penalty.","REFLECTED"],["Local Player swapped hands with Computer.","HAND SWAP"]])("shows a confirmed chaos effect: %s",(note,label)=>{
    mock.status="connected";mock.state=cards;const view=show(ReverseChaos);
    mock.state={...cards,action_sequence:2,history:[note]};view.rerender(<MemoryRouter><ReverseChaos/></MemoryRouter>);
    expect(view.container.querySelectorAll(".mp-card-impact")).toHaveLength(1);expect(screen.getByText(label)).toBeTruthy();
    expect(screen.getByRole("button",{name:"Draw one card and end turn"})).toBeEnabled();
  });
  it("keeps a square focused as its chip is placed and removed, with immediate accessible state",()=>{
    const board=Array.from({length:10},()=>Array.from({length:10},()=>({card:{value:"A",suit:"Hearts"},chip:null,protected:false})));
    mock.status="connected";const initial={...base,teams:{"1":"0","2":"1"},sequences:{"0":0,"1":0},required_sequences:2,hand:[{value:"A",suit:"Hearts"}],legal_moves:[[[1,1]]],board};mock.state=initial;
    const view=show(FiveLines), square=screen.getByRole("button",{name:"A of Hearts, row 2, column 2, empty"});square.focus();
    const placed=board.map((row,y)=>row.map((cell,x)=>x===1&&y===1?{...cell,chip:"0"}:cell));mock.state={...initial,action_sequence:2,board:placed};view.rerender(<MemoryRouter><FiveLines/></MemoryRouter>);
    expect(document.activeElement).toBe(square);expect(square).toHaveAccessibleName("A of Hearts, row 2, column 2, Team 1");expect(square.querySelector(".is-dropping")).toBeTruthy();
    mock.state={...initial,action_sequence:3};view.rerender(<MemoryRouter><FiveLines/></MemoryRouter>);
    expect(document.activeElement).toBe(square);expect(square).toHaveAccessibleName("A of Hearts, row 2, column 2, empty");expect(square.querySelector(".is-removing")).toHaveAttribute("aria-hidden","true");
  });
});
