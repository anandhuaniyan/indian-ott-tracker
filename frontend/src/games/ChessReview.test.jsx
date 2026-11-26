// @vitest-environment jsdom
import React from "react";
import {afterEach,expect,it,vi} from "vitest";
import {cleanup,fireEvent,render,screen} from "@testing-library/react";
import {replayPieces,ReviewControls} from "./ChessReview";
afterEach(cleanup);
it("replays castling, en passant, capture and promotion without changing input",()=>{
 const initial={e1:"K",h1:"R",e5:"P",d5:"p",a7:"P",b8:"r"};
 const moves=[{from:"e1",to:"g1",castling:true},{from:"e5",to:"d6",en_passant:true},{from:"a7",to:"b8",promotion:2,captured_square:"b8"}];
 expect(replayPieces(initial,moves,3)).toEqual({g1:"K",f1:"R",d6:"P",b8:"N"});
 expect(initial.h1).toBe("R");
 expect(replayPieces(initial,moves,0)).toEqual(initial);
});
it("review navigation is bounded and final returns to live display",()=>{
 const change=vi.fn();render(<ReviewControls moves={[{san:"e4"}]} ply={0} onChange={change}/>);
 expect(screen.getByRole("button",{name:"View previous chess move"})).toBeDisabled();
 fireEvent.click(screen.getByRole("button",{name:"View next chess move"}));expect(change).toHaveBeenLastCalledWith(1);
 fireEvent.click(screen.getByRole("button",{name:"Return to current chess position"}));expect(change).toHaveBeenLastCalledWith(null);
});
