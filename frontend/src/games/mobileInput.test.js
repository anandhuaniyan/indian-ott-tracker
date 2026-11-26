// @vitest-environment jsdom
import {describe, it, expect} from "vitest";
import {canvasPoint, canvasResolution, DIRECT_GESTURE_GAMES, heldControl} from "./mobileInput";
import {BridgeEngine, SnakeEngine} from "./arcadeEngines";
import {PixelEngine} from "./puzzleEngines";

describe("mobile coordinates and controls", () => {
  it.each([320,360,375,390,412,430,812,768,1440])("maps resized %ipx playfields to the original world", width => {
    expect(canvasPoint({left:12,top:100,width,height:width*1.25},12+width/2,100+width*1.25/2)).toEqual({x:240,y:300});
    const resolution=canvasResolution(width,3);
    expect(resolution.width).toBe(width*2);
    expect(Math.abs(resolution.height-resolution.width*1.25)).toBeLessThanOrEqual(.5);
  });
  it("does not map a collapsed canvas",()=>expect(canvasPoint({width:0,height:0},0,0)).toBeNull());
  it("allows scrolling on tap-only games, retaining painting and aiming gestures",()=>{
    expect(DIRECT_GESTURE_GAMES.has("farm-build")).toBe(false);
    expect(DIRECT_GESTURE_GAMES.has("pixel-art")).toBe(true);
    expect(heldControl("movie-rush","left")).toBe("ArrowLeft");
    expect(heldControl("meteor-defender","fire")).toBe(" ");
    expect(heldControl("snake","left")).toBeNull();
  });
  it("cancels a bridge without committing a crossing",()=>{
    const engine=new BridgeEngine();engine.pointer("down");engine.update(.5);engine.pointer("cancel");
    expect(engine.holding).toBe(false);expect(engine.phase).toBe("grow");
  });
  it("discards interrupted snake swipes",()=>{
    const engine=new SnakeEngine();engine.pointer("down",10,10);engine.pointer("cancel");expect(engine.swipe).toBeNull();
  });
  it("provides a tap alternative to painting by dragging or keyboard",()=>{
    const engine=new PixelEngine();expect(engine.controls().map(c=>c.id)).toEqual(expect.arrayContaining(["ArrowUp","ArrowLeft","ArrowDown","ArrowRight"," "]));
    engine.action("ArrowRight");expect(engine.focus).toBe(1);
    engine.paint=engine.pattern.cells[1];engine.action(" ");expect(engine.filled.has(1)).toBe(true);
  });
});
