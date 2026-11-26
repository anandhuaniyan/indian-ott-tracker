// @vitest-environment jsdom
import React from "react";
import {act, cleanup, render} from "@testing-library/react";
import {afterEach, describe, expect, it, vi} from "vitest";
import FittedBoard, {boardScale} from "./FittedBoard";
afterEach(()=>{cleanup();vi.restoreAllMocks();vi.unstubAllGlobals();});
describe("whole-board fitting",()=>{
  it.each([320,360,375,390,412,430])("fits artwork and all forty tiles at viewport %i",viewport=>{
    const available=viewport-74, scale=boardScale(available,780);
    expect(780*scale).toBeCloseTo(available);
    expect(scale).toBeGreaterThan(0);expect(scale).toBeLessThan(1);
  });
  it("remeasures on orientation/container resize without replacing the board",()=>{
    let width=246, notify, disconnected=vi.fn();
    vi.spyOn(HTMLElement.prototype,"clientWidth","get").mockImplementation(()=>width);
    vi.stubGlobal("ResizeObserver",class {constructor(callback){notify=callback;}observe(){}disconnect(){disconnected();}});
    const view=render(<FittedBoard><div className="mp-estate-board"><button>Tile</button></div></FittedBoard>);
    const board=view.container.querySelector(".mp-estate-board");
    expect(board.style.transform).toBe(`scale(${246/780})`);
    width=650;act(()=>notify());expect(board.style.transform).toBe(`scale(${650/780})`);
    expect(view.container.querySelector(".mp-estate-board")).toBe(board);
    view.rerender(<FittedBoard zoom><div className="mp-estate-board"><button>Tile</button></div></FittedBoard>);
    expect(board.style.width).toBe("1040px");expect(board.style.transform).toBe("scale(1)");
    expect(view.container.querySelector(".mp-fitted-scroll")).toHaveClass("is-enlarged");
    view.unmount();expect(disconnected).toHaveBeenCalledOnce();
  });
});
