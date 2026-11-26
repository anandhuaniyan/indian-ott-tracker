// @vitest-environment jsdom
import React from "react";
import {act,cleanup,render} from "@testing-library/react";
import {afterEach,beforeEach,describe,expect,it,vi} from "vitest";
import {TableMotionProvider} from "./TableMotion";
import {useHandMotion} from "./useHandMotion";

const state={room_code:"LOCAL",state:"PLAYING",you:"1",turns:1,action_sequence:1,players:[],history:[]};
let animations,animate,media;
function Hand({keys}) {
  const ref=useHandMotion(keys.join("|"));
  return <div ref={ref}>{keys.map(key=><button key={key} data-card-key={key}>{key}</button>)}</div>;
}
const show=(keys,extra={})=><TableMotionProvider state={state} connected effects {...extra}><Hand keys={keys}/></TableMotionProvider>;
beforeEach(()=>{
  animations=[];animate=vi.fn(()=>{const animation={cancel:vi.fn()};animations.push(animation);return animation;});
  vi.spyOn(Element.prototype,"getBoundingClientRect").mockImplementation(function(){const left=[...this.parentElement.children].indexOf(this)*100;return {left,top:0,width:90,height:135};});
  Element.prototype.animate=animate;
  media={matches:false,addEventListener:vi.fn(),removeEventListener:vi.fn()};vi.stubGlobal("matchMedia",()=>media);
});
afterEach(()=>{cleanup();vi.restoreAllMocks();vi.unstubAllGlobals();delete Element.prototype.animate;});
describe("cancellable hand rearrangement",()=>{
  it("rebases after orientation changes and hand scrolling without stale flights",()=>{
    const view=render(show(["red","blue"]));view.rerender(show(["blue","red"]));
    act(()=>window.dispatchEvent(new Event("resize")));
    expect(animations.every(a=>a.cancel.mock.calls.length===1)).toBe(true);
    act(()=>view.container.firstChild.dispatchEvent(new Event("scroll",{bubbles:true})));
    view.rerender(show(["red","blue"]));expect(animate.mock.calls[2][0][0].transform).toBe("translate(100px,0px)");
    view.unmount();expect(animations.every(a=>a.cancel.mock.calls.length===1)).toBe(true);
  });
  it("does not animate a loaded hand; sorting animates existing faces in place",()=>{
    const view=render(show(["red","blue"]));expect(animate).not.toHaveBeenCalled();
    view.rerender(show(["blue","red"]));expect(animate).toHaveBeenCalledTimes(2);
    expect(animate.mock.calls[0][0][0].transform).toBe("translate(100px,0px)");expect(animate.mock.calls[0][1].duration).toBe(320);
    expect(view.container.querySelectorAll("[style]")).toHaveLength(0);
    view.unmount();expect(animations.every(a=>a.cancel.mock.calls.length===1)).toBe(true);
  });
  it("lifts newly drawn cards without delaying the actual control",()=>{
    const view=render(show(["red"]));view.rerender(show(["red","blue"]));
    expect(animate).toHaveBeenCalledOnce();expect(animate.mock.calls[0][1].duration).toBe(380);
    expect(view.container.querySelector('[data-card-key="blue"]').disabled).toBe(false);
  });
  it("cancels on motion-off, does not replay on enable, and honours disconnect",()=>{
    const view=render(show(["red"]));view.rerender(show(["red","blue"]));view.rerender(show(["red","blue"],{effects:false}));
    expect(animations[0].cancel).toHaveBeenCalledOnce();view.rerender(show(["red","blue"]));expect(animate).toHaveBeenCalledOnce();
    view.rerender(show(["red","blue","yellow"],{connected:false}));expect(animate).toHaveBeenCalledOnce();
  });
  it("responds to OS reduced motion and cancels a running rearrangement",()=>{
    const view=render(show(["red"]));view.rerender(show(["red","blue"]));media.matches=true;act(()=>media.addEventListener.mock.calls[0][1]());
    expect(animations[0].cancel).toHaveBeenCalledOnce();view.rerender(show(["red","blue","yellow"]));expect(animate).toHaveBeenCalledOnce();
  });
});
