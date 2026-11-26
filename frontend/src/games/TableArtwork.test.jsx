// @vitest-environment jsdom
import React from "react";
import {cleanup,render} from "@testing-library/react";
import {afterEach,describe,expect,it} from "vitest";
import {CardFace,ChipArt,DeckArt,DistrictScene,SuitedFace,SuitGlyph,TokenSculpture} from "./TableArtwork";
import {identifyCards} from "./useHandMotion";
import {tokenKeyframes} from "./TableMotion";

afterEach(cleanup);
describe("original tabletop artwork",()=>{
  it("uses ivory faces, readable mirrored indices and colour names without changing card values",()=>{
    const {container}=render(<CardFace card={{color:"Red",value:"9"}}/>);
    expect(container.querySelector(".mp-card-paper")).toHaveAttribute("fill","#fff9ec");
    expect(container.querySelector(".mp-card-numeral")).toHaveTextContent("9");
    expect([...container.querySelectorAll(".mp-card-indices text")].map(n=>n.textContent)).toEqual(["9","9"]);
    expect(container.querySelector(".mp-card-action-label")).toHaveTextContent("RED");
  });
  it.each(["Draw Two","Wild Draw Four","NO-U","Shield","Mirror"])("retains the %s action caption on classic faces",value=>{
    const {container}=render(<CardFace card={{color:"Wild",value}}/>);
    expect([...container.querySelectorAll(".mp-card-action-label")].map(n=>n.textContent).join(" ")).toBe(value.toUpperCase());
  });
  it("renders each action, colour, suit and location without external assets or duplicate definitions",()=>{
    const values=["0","9","Skip","Reverse","Draw Two","Wild","Wild Draw Four","Power Reverse","Reverse Draw Two","Shield","Mirror","Swap Hands","NO-U"];
    const {container}=render(<>{["Red","Blue","Green","Yellow","Wild"].flatMap(color=>values.map(value=><CardFace key={`${color}-${value}`} card={{color,value}}/>))}<DeckArt/><DeckArt chaos/>{["Hearts","Clubs","Diamonds","Spades"].map(suit=><SuitGlyph key={suit} suit={suit}/>)}{["property","transport","utility","tax","jail","go_jail","event","free","start"].map(type=><DistrictScene key={type} type={type} level={5} variant={3}/>)}{[0,1,2].map(team=><ChipArt key={team} team={team}/>)}{[0,1,2,3,4,5].map(seat=><TokenSculpture key={seat} seat={seat}/>)}</>);
    expect(container.querySelectorAll("image,script,[style]")).toHaveLength(0);
    expect(container.innerHTML).not.toMatch(/NaN|undefined/);
    const definitions=[...container.querySelectorAll("[id]")].map(node=>node.id);
    expect(new Set(definitions).size).toBe(definitions.length);
    for(const node of container.querySelectorAll("[fill]")) {
      const reference=node.getAttribute("fill").match(/^url\(#(.+)\)$/)?.[1];
      if(reference) expect([...node.closest("svg").querySelectorAll("[id]")].some(def=>def.id===reference)).toBe(true);
    }
    for(const svg of container.children) {expect(svg.getAttribute("aria-hidden")).toBe("true");expect(svg.getAttribute("focusable")).toBe("false");}
  });
  it.each([2,3,4,5,6,7,8,9,10])("draws %i pips rather than a generic icon",value=>{
    const {container}=render(<SuitedFace card={{value:String(value),suit:"Hearts"}}/>);
    expect(container.querySelectorAll(".mp-suit-glyph")).toHaveLength(value+2); // mirrored corners plus face pips
    expect(container.querySelector(".is-red")).not.toBeNull();
  });
  it.each([["two-eyed","PLACE ANYWHERE"],["one-eyed","REMOVE CHIP"]])("makes %s jack action recognisable",(special,label)=>{
    const {container}=render(<SuitedFace card={{value:"J",suit:"Spades",special}}/>);
    expect(container.textContent).toContain(label);
  });
  it("clamps location development and preserves team zero",()=>{
    const {container}=render(<><DistrictScene level={99}/><DistrictScene level={-1}/><ChipArt team={0}/></>);
    expect(container.querySelector(".mp-building-level-5")).not.toBeNull();expect(container.querySelector(".mp-building-level-0")).not.toBeNull();
    expect(container.querySelector(".mp-chip-art").textContent).toBe("1");
  });
});
describe("stable hand identities and movement paths",()=>{
  const red={color:"Red",value:"5"},blue={color:"Blue",value:"2"};
  it("keeps faces stable on removal while retaining authoritative server indices",()=>{
    const before=identifyCards([red,blue]),after=identifyCards([blue]);
    expect(after[0].key).toBe(before[1].key);expect(after[0].index).toBe(0);
    const duplicates=identifyCards([red,blue,red]);expect(new Set(duplicates.map(c=>c.key)).size).toBe(3);
    expect(duplicates.map(c=>c.index)).toEqual([0,1,2]);
  });
  it("hops smoothly but always starts and ends on actual board centres",()=>{
    const frames=tokenKeyframes([[10,40],[50,40],[50,80]]);
    expect(frames[0]).toEqual({transform:"translate(10px, 40px)",offset:0});expect(frames.at(-1)).toEqual({transform:"translate(50px, 80px)",offset:1});
    expect(frames.map(f=>f.offset)).toEqual([0,.25,.5,.75,1]);expect(frames[1].transform).toContain("30px, 33px");
    expect(tokenKeyframes([[1,2],[3,4]])).toHaveLength(3);
  });
});
