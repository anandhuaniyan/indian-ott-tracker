// @vitest-environment jsdom
import React from "react";
import {act,cleanup,fireEvent,render} from "@testing-library/react";
import {afterEach,beforeEach,describe,expect,it,vi} from "vitest";
import {CardCues,CardJourney,flightPath} from "./CardJourney";
const mock=vi.hoisted(()=>({motion:{enabled:true,flights:[]}}));
vi.mock("./TableMotion",()=>({useTableMotion:()=>mock.motion}));
const base={you:"1",room_code:"ABC234",action_sequence:1,hand:[{color:"Red",value:"4"}]};
const item={kind:"play",playerId:"2",card:{color:"Blue",value:"8"},id:"2:0",revision:2};
let animations;
beforeEach(()=>{animations=[];mock.motion={enabled:true,flights:[]};Element.prototype.animate=vi.fn((frames,options)=>{const animation={cancel:vi.fn(),frames,options,onfinish:null};animations.push(animation);return animation;});});
afterEach(()=>{cleanup();delete Element.prototype.animate;});
function Scene({state=base}){return <div className="mp-root"><button data-player-id="1"/><button data-player-id="2"/><button data-motion-deck=""/><div data-motion-discard=""/><div data-motion-hand=""><button data-card-key="red"/></div><CardJourney state={state}/></div>;}
describe("bounded native card travel",()=>{
  it("keeps a reflected penalty or challenge visible instead of replacing it with draw counts",()=>{
    mock.motion={enabled:true,flights:[],notices:[{id:"1",kind:"reflect",label:"NO-U · REFLECTED"},{id:"2",kind:"draw",label:"+2 CARDS"}]};
    const view=render(<CardCues/>);expect(view.container).toHaveTextContent("NO-U · REFLECTED");
    mock.motion={...mock.motion,notices:[{id:"3",kind:"challenge",label:"CHALLENGE WON"},{id:"4",kind:"draw",label:"+4 CARDS"}]};
    view.rerender(<CardCues/>);expect(view.container).toHaveTextContent("CHALLENGE WON");
  });
  it("produces actual endpoints and keeps offscreen travel inside the viewport",()=>{
    const plan=flightPath({x:20,y:-100},{x:900,y:2000},320,812);
    expect(plan.edge).toBe(true);expect(plan.frames[0].transform).toContain("translate(6px,8px)");expect(plan.frames.at(-1).transform).toContain("translate(242px,696px)");expect(flightPath(null,{x:1,y:1},320,812)).toBeNull();
  });
  it("does not replay a loaded table, and animates a confirmed remote public play",()=>{
    const view=render(<Scene/>);expect(animations).toHaveLength(0);mock.motion={enabled:true,flights:[item]};view.rerender(<Scene state={{...base,action_sequence:2}}/>);
    expect(view.container.querySelector('[data-flight-player="2"]')).toHaveAttribute("aria-hidden","true");expect(animations).toHaveLength(2);expect(animations[0].options.duration).toBe(720);expect(animations[1].frames[0].transform).toBe("rotateY(0deg)");
  });
  it("cancels on scrolling without replaying during subsequent provider updates",()=>{
    mock.motion={enabled:true,flights:[item]};const view=render(<Scene/>);expect(animations.length).toBe(2);
    act(()=>window.dispatchEvent(new Event("scroll")));expect(view.container.querySelector(".mp-travelling-card")).toBeNull();expect(animations[0].cancel).toHaveBeenCalledOnce();
    mock.motion={enabled:true,flights:[{...item}]};view.rerender(<Scene/>);expect(animations).toHaveLength(2);
  });
  it("cancels on resize, motion-off and unmount",()=>{
    mock.motion={enabled:true,flights:[item]};const view=render(<Scene/>);act(()=>window.dispatchEvent(new Event("resize")));expect(animations[0].cancel).toHaveBeenCalledOnce();
    mock.motion={enabled:true,flights:[{...item,id:"3:0",revision:3}]};view.rerender(<Scene state={{...base,action_sequence:3}}/>);const latest=animations.at(-2);
    mock.motion={enabled:false,flights:[]};view.rerender(<Scene state={{...base,action_sequence:3}}/>);expect(latest.cancel).toHaveBeenCalledOnce();view.unmount();
  });
  it("stagger deals and draw backs, without rendering another hand's face",()=>{
    mock.motion={enabled:true,flights:[0,1,2].map(i=>({kind:"deal",playerId:"2",round:i,id:`2:${i}`,revision:2}))};const view=render(<Scene/>);
    expect(view.container.querySelectorAll(".mp-flight-front")).toHaveLength(0);expect(animations.map(a=>a.options.delay)).toEqual([0,18,36]);
  });
  it("cleans native animations even if finish events never arrive",()=>{
    mock.motion={enabled:true,flights:[item]};const view=render(<Scene/>);view.unmount();expect(animations.every(a=>a.cancel.mock.calls.length===1)).toBe(true);expect(animations[0].onfinish).toBeNull();
  });
  it("captures input geometry without cancelling a keyboard/click action",()=>{
    const click=vi.fn(),view=render(<div className="mp-root"><button data-motion-deck="" onClick={click}/><div data-motion-discard=""/><div data-motion-hand=""/><CardJourney state={base}/></div>);fireEvent.click(view.container.querySelector("button"));expect(click).toHaveBeenCalledOnce();
  });
});
