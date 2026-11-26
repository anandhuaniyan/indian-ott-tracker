// @vitest-environment jsdom
import React from "react";
import {cleanup, fireEvent, render, screen} from "@testing-library/react";
import {afterEach, describe, expect, it, vi} from "vitest";
import {Board} from "./FiveLines";

vi.mock("./RoomGame",()=>({default:()=>null, PlayerStrip:()=>null}));
vi.mock("./useHandMotion",()=>({identifyCards:hand=>hand.map((card,index)=>({card,index,key:String(index)})),useHandMotion:()=>null}));
vi.mock("./FittedBoard",()=>({default:({children})=><div>{children}</div>}));
vi.mock("./TableArtwork",()=>({ChipArt:()=>null,SuitGlyph:()=>null,SuitedFace:({card})=><span>{card.value}</span>}));
vi.mock("./GameStage",()=>({TeamProgress:()=>null}));
afterEach(cleanup);

function state(revision=1) {
  return {action_sequence:revision,you:"a",current_turn:"a",teams:{a:"0",b:"1"},
    players:[{id:"a"},{id:"b"}],sequences:{0:0,1:0},required_sequences:2,
    hand:[{value:"2",suit:"Hearts"},{value:"3",suit:"Clubs"}],legal_moves:[[[0,0]],[]],
    board:Array.from({length:10},()=>Array.from({length:10},()=>({card:{value:"2",suit:"Hearts"},chip:null}))),
    sequence_paths:[],can_exchange:true};
}

describe("Five Lines direct moves",()=>{
  it("immediately sends a legal target once, without a confirmation dialog",()=>{
    const sendAction=vi.fn();
    render(<Board state={state()} mp={{sendAction}}/>);
    fireEvent.click(screen.getByRole("button",{name:"Select 2 of Hearts"}));
    const target=screen.getByRole("button",{name:/row 1, column 1, empty, legal move/});
    fireEvent.click(target); fireEvent.click(target);
    expect(sendAction).toHaveBeenCalledTimes(1);
    expect(sendAction).toHaveBeenCalledWith("PLAY_CARD",{card_index:0,x:0,y:0});
    expect(screen.queryByRole("dialog")).toBeNull();
  });
  it("never sends an illegal target and keeps blocked cards available for exchange",()=>{
    const sendAction=vi.fn();
    render(<Board state={state()} mp={{sendAction}}/>);
    fireEvent.click(screen.getByRole("button",{name:"Select 2 of Hearts"}));
    fireEvent.click(screen.getByRole("button",{name:/row 1, column 2, empty$/}));
    expect(sendAction).not.toHaveBeenCalled();
    fireEvent.click(screen.getByRole("button",{name:"Select 3 of Clubs"}));
    fireEvent.click(screen.getByRole("button",{name:"Exchange blocked card"}));
    expect(sendAction).toHaveBeenCalledWith("DEAD_CARD_EXCHANGE",{card_index:1});
    expect(screen.getByText("Blocked")).toBeVisible();
  });
  it("resets selection and duplicate guard on the authoritative revision",()=>{
    const sendAction=vi.fn(), mp={sendAction};
    const view=render(<Board state={state()} mp={mp}/>);
    fireEvent.click(screen.getByRole("button",{name:"Select 2 of Hearts"}));
    fireEvent.click(screen.getByRole("button",{name:/row 1, column 1, empty, legal move/}));
    view.rerender(<Board state={state(2)} mp={mp}/>);
    expect(screen.getByRole("button",{name:"Select 2 of Hearts"})).toHaveAttribute("aria-pressed","false");
    fireEvent.click(screen.getByRole("button",{name:"Select 2 of Hearts"}));
    fireEvent.click(screen.getByRole("button",{name:/row 1, column 1, empty, legal move/}));
    expect(sendAction).toHaveBeenCalledTimes(2);
  });
});
