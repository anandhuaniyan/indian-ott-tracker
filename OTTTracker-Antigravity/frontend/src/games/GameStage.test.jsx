// @vitest-environment jsdom
import React from "react";
import {act,cleanup,fireEvent,render,screen} from "@testing-library/react";
import {afterEach,describe,expect,it} from "vitest";
import {CardGuide,ChampionshipCrest,DevelopmentMeter,EntryScene,OpponentFan,OwnershipSeal,TeamProgress,TurnTrack,seatingOrder} from "./GameStage";

afterEach(cleanup);
const players=[{id:"1",name:"Asha"},{id:"2",name:"Computer"},{id:"3",name:"Dev"}];
const state={players,current_turn:"2",state:"PLAYING",direction:1};
describe("illustrated game guidance",()=>{
  it("shows both directions in seating order, excluding bankrupt players",()=>{
    expect(seatingOrder(state).map(p=>p.id)).toEqual(["2","3","1"]);
    expect(seatingOrder({...state,direction:-1}).map(p=>p.id)).toEqual(["2","1","3"]);
    expect(seatingOrder({...state,bankrupt:["3"]}).map(p=>p.id)).toEqual(["2","1"]);
    expect(seatingOrder({...state,current_turn:"missing"})).toEqual(players);
  });
  it("identifies current and potential next seat without promising an extra turn",()=>{
    render(<TurnTrack state={state}/>);expect(screen.getByRole("region",{name:"Turn order"})).toBeTruthy();
    const details=screen.getByText("Turn flow").closest("details");expect(details.open).toBe(false);
    act(()=>{details.open=true;fireEvent(details,new Event("toggle"));});expect(details.open).toBe(true);
    expect(screen.getByText("Playing now")).toBeTruthy();expect(screen.getByText("Next in seating order")).toBeTruthy();expect(screen.getByText(/Actions, skips and auctions/)).toBeTruthy();
  });
  it("does not advertise a current or next turn after completion",()=>{
    render(<TurnTrack state={{...state,state:"FINISHED",winner_id:"1"}}/>);expect(screen.getByText("Champion")).toBeTruthy();expect(screen.queryByText("Playing now")).toBeNull();expect(screen.queryByText("Next in seating order")).toBeNull();
  });
  it("opponent backs use only public count and are capped at five",()=>{
    const view=render(<OpponentFan count={90} chaos/>);expect(view.container.querySelectorAll(".mp-fan-card")).toHaveLength(5);expect(view.container.firstChild).toHaveAttribute("aria-hidden","true");
    view.rerender(<OpponentFan count={0}/>);expect(view.container.querySelectorAll(".mp-fan-card")).toHaveLength(0);
  });
  it.each([0,1,4,5])("renders %i actual development slots",level=>{
    const {container}=render(<DevelopmentMeter level={level}/>);expect(screen.getByLabelText(`Development: ${level} of 5 buildings`)).toBeTruthy();expect(container.querySelectorAll(".is-built")).toHaveLength(level);
  });
  it("shows an explicit mortgage label rather than a colour-only state",()=>{render(<OwnershipSeal owner="Asha" seat={0} mortgaged/>);expect(screen.getByText("MORTGAGED DEED")).toBeTruthy();expect(screen.getByText("Asha")).toBeTruthy();});
  it("displays actual completed sequences with decorative progress graphics",()=>{const {container}=render(<TeamProgress team="0" completed={1} required={2}/>);expect(screen.getByText("Team 1 · 1/2 lines")).toBeTruthy();expect(container.querySelectorAll(".is-complete")).toHaveLength(1);});
  it("loads action-guide artwork only when its disclosure is opened",()=>{
    const {container}=render(<CardGuide chaos/>);expect(container.querySelectorAll(".mp-card-face")).toHaveLength(0);
    const details=container.querySelector("details");act(()=>{details.open=true;fireEvent(details,new Event("toggle"));});
    expect(screen.getByRole("heading",{name:"Swap Hands"})).toBeTruthy();expect(container.querySelectorAll(".mp-card-face")).toHaveLength(12);expect(screen.getByText(/Examples, not cards/)).toBeTruthy();
  });
  it.each(["property-empire","five-lines","color-clash","reverse-chaos"])("creates original decorative intro for %s",gameKey=>{
    const {container}=render(<EntryScene gameKey={gameKey}/>);expect(container.firstChild).toHaveAttribute("aria-hidden","true");expect(container.innerHTML).not.toMatch(/NaN|undefined/);
  });
  it("gives championship gradients unique IDs and keeps art decorative",()=>{
    const {container}=render(<><ChampionshipCrest/><ChampionshipCrest/></>);const ids=[...container.querySelectorAll("[id]")].map(n=>n.id);expect(new Set(ids).size).toBe(ids.length);expect(container.firstChild).toHaveAttribute("aria-hidden","true");
  });
});
