// @vitest-environment jsdom
import React from "react";
import {render, cleanup, screen} from "@testing-library/react";
import {afterEach, describe, expect, it} from "vitest";
import {PrintedCenter, PrintedSpace, printedEdge} from "./PrintedBoard";

afterEach(cleanup);
describe("classic printed board",()=>{
  it("prints short transport labels while retaining the authoritative full name",()=>{
    render(<PrintedSpace space={{name:"New Delhi Railway Station",short_name:"New Delhi RS",type:"transport",price:200}} index={15}/>);
    expect(screen.getByText("New Delhi RS").title).toBe("New Delhi Railway Station");
    expect(screen.getByText("$200")).toBeTruthy();
  });
  it("keeps the forty-space clockwise route with nine faces per edge and four corners",()=>{
    const edges=Array.from({length:40},(_,i)=>printedEdge(i));
    for(const edge of ["bottom","left","top","right"]) expect(edges.filter(e=>e===edge)).toHaveLength(9);
    expect(edges.filter(e=>e==="corner")).toHaveLength(4);
    expect([0,10,20,30].map(printedEdge)).toEqual(Array(4).fill("corner"));
    expect([1,11,21,31].map(printedEdge)).toEqual(["bottom","left","top","right"]);
  });
  it("prints property names and actual prices with an inward colour band",()=>{
    const view=render(<PrintedSpace space={{name:"Old Town",type:"property",price:60}} index={1}/>);
    expect(screen.getByText("Old Town")).toBeTruthy();expect(screen.getByText("$60")).toBeTruthy();
    expect(view.container.querySelector(".mp-district-bar")).toBeTruthy();
    expect(view.container.querySelector(".mp-printed-icon")).toBeNull();
  });
  it.each(["transport","utility","event","tax","go","jail","go_jail","free"])("uses original decorative vector art for %s",type=>{
    const view=render(<PrintedSpace space={{name:type==="event"?"Chance":"Special space",type,amount:200}} index={type==="go"?0:12}/>);
    expect(view.container.querySelector("svg[aria-hidden='true']")).toBeTruthy();
    expect(view.container.querySelector("svg").children.length).toBeGreaterThan(0);
    expect(view.container.querySelector(".mp-district-bar")).toBeNull();
  });
  it("prints the actual tax and the start reward",()=>{
    render(<><PrintedSpace space={{name:"Luxury Tax",type:"tax",amount:100}} index={38}/><PrintedSpace space={{name:"Start",type:"go"}} index={0}/></>);
    expect(screen.getByText("PAY $100")).toBeTruthy();expect(screen.getByText("COLLECT $200")).toBeTruthy();
  });
  it("keeps visible development on the colour band, with a landmark at five buildings",()=>{
    const view=render(<PrintedSpace space={{name:"Slums",type:"property",price:60}} index={1} buildings={3}/>);
    expect(view.container.querySelectorAll('.mp-board-building')).toHaveLength(3);
    view.rerender(<PrintedSpace space={{name:"Slums",type:"property",price:60}} index={1} buildings={5}/>);
    expect(view.container.querySelectorAll('.mp-board-building')).toHaveLength(1);
    expect(view.container.querySelector('.mp-board-building.is-landmark')).toBeTruthy();
  });
  it("keeps our branding and decorative event decks out of the action controls",()=>{
    const view=render(<PrintedCenter/>);
    expect(screen.getByRole("heading").textContent).toBe("PROPERTYEMPIRE");
    expect(view.container.querySelectorAll(".mp-printed-deck[aria-hidden='true']")).toHaveLength(2);
    expect(screen.queryByRole("button")).toBeNull();expect(view.container.querySelector("img")).toBeNull();
  });
});
