// @vitest-environment jsdom
import React from "react";
import {afterEach,describe,expect,it,vi} from "vitest";
import {act,cleanup,fireEvent,render,screen,waitFor} from "@testing-library/react";
import Chess,{ChessBoard,fenPieces} from "./Chess";
vi.mock("./RoomGame",()=>({default:()=>null,Dialog:({title,children,onClose})=><div role="dialog" aria-label={title}>{children}<button onClick={onClose}>Cancel</button></div>}));
afterEach(()=>{cleanup();vi.unstubAllGlobals();});
function state(fen="4k3/8/8/8/8/8/4P3/4K3 w - - 0 1") {
  return {fen,action_sequence:1,you:"1",current_turn:"1",state:"PLAYING",colors:{1:"white",2:"black"},
    players:[{id:"1",name:"One"},{id:"2",name:"Two"}],clocks:{1:null,2:null},moves:[],legal_moves:["e2e3","e2e4"],rated:true};
}
describe("Chess board controls",()=>{
  it("keeps legal board targets without a move-action row or suggestion buttons",()=>{
    const sendAction=vi.fn();const {container}=render(<ChessBoard state={state()} mp={{sendAction,connected:true}}/>);
    fireEvent.click(screen.getByRole("button",{name:"e2, white pawn"}));
    expect(screen.queryByRole("button",{name:/^Move to /})).not.toBeInTheDocument();
    expect(screen.queryByRole("button",{name:"Cancel selection"})).not.toBeInTheDocument();
    expect(container.querySelector('.chess-destinations')).toBeNull();
    expect(screen.getByRole("combobox",{name:"Board finish"})).toHaveValue("classic");
    expect(screen.getByRole("button",{name:"e4, empty, legal target"})).toHaveClass("legal");
    fireEvent.click(screen.getByRole("button",{name:"e4, empty, legal target"}));
    expect(sendAction).toHaveBeenCalledExactlyOnceWith("MOVE",{from:"e2",to:"e4",promotion:""});
  });
  it("clears selection with Escape or tapping the selected piece",()=>{
    render(<ChessBoard state={state()} mp={{sendAction:vi.fn(),connected:true}}/>);
    const pawn=screen.getByRole("button",{name:"e2, white pawn"});
    fireEvent.click(pawn);fireEvent.keyDown(pawn,{key:"Escape"});
    expect(pawn).toHaveAttribute("aria-pressed","false");
    fireEvent.click(pawn);fireEvent.click(pawn);
    expect(pawn).toHaveAttribute("aria-pressed","false");
  });
  it("moves a dragged piece directly to a legal board square",()=>{
    vi.stubGlobal("PointerEvent",MouseEvent);
    const sendAction=vi.fn();render(<ChessBoard state={state()} mp={{sendAction,connected:true}}/>);
    const pawn=screen.getByRole("button",{name:"e2, white pawn"}),target=screen.getByRole("button",{name:"e4, empty"});
    const previous=document.elementFromPoint;
    document.elementFromPoint=vi.fn(()=>target);
    fireEvent.pointerDown(pawn,{button:0,clientX:100,clientY:300});
    fireEvent.pointerMove(pawn,{clientX:100,clientY:200});
    fireEvent.pointerUp(pawn,{clientX:100,clientY:200});
    expect(sendAction).toHaveBeenCalledExactlyOnceWith("MOVE",{from:"e2",to:"e4",promotion:""});
    if(previous)document.elementFromPoint=previous;else delete document.elementFromPoint;
  });
  it("replays finished games without submitting moves",()=>{
    const sendAction=vi.fn();const value={...state("4k3/8/8/8/4P3/8/8/4K3 b - - 0 1"),state:"FINISHED",root_fen:state().fen,moves:[{from:"e2",to:"e4",piece:"P",san:"e4"}]};
    render(<ChessBoard state={value} mp={{sendAction,connected:true}}/>);
    fireEvent.click(screen.getByRole("button",{name:"View previous chess move"}));
    fireEvent.click(screen.getByRole("button",{name:"e2, white pawn"}));
    expect(sendAction).not.toHaveBeenCalled();
    fireEvent.click(screen.getByRole("button",{name:"View next chess move"}));
    expect(screen.getByRole("button",{name:"e4, white pawn"})).toBeInTheDocument();
  });
  it("parses board coordinates and requires a legal selected move",()=>{
    expect(fenPieces(state().fen).e2).toBe("P");
    const sendAction=vi.fn();render(<ChessBoard state={state()} mp={{sendAction,connected:true}}/>);
    fireEvent.click(screen.getByRole("button",{name:"e2, white pawn"}));
    fireEvent.click(screen.getByRole("button",{name:"e5, empty"}));
    expect(sendAction).not.toHaveBeenCalled();
    expect(screen.getByRole("button",{name:"e2, white pawn"})).toHaveAttribute("aria-pressed","true");
    fireEvent.click(screen.getByRole("button",{name:"e4, empty, legal target"}));
    expect(sendAction).toHaveBeenCalledWith("MOVE",{from:"e2",to:"e4",promotion:""});
  });
  it("promotion requires an explicit choice outside the board",()=>{
    const value={...state("7k/P7/8/8/8/8/8/7K w - - 0 1"),legal_moves:["a7a8q","a7a8r","a7a8b","a7a8n"]};
    const sendAction=vi.fn();render(<ChessBoard state={value} mp={{sendAction,connected:true}}/>);
    fireEvent.click(screen.getByRole("button",{name:"a7, white pawn"}));
    fireEvent.click(screen.getByRole("button",{name:"a8, empty, legal target"}));
    expect(sendAction).not.toHaveBeenCalled();
    expect(screen.getByRole("dialog",{name:"Choose promotion"})).toBeVisible();
    fireEvent.click(screen.getByRole("button",{name:"Promote to knight"}));
    expect(sendAction).toHaveBeenCalledWith("MOVE",{from:"a7",to:"a8",promotion:"n"});
  });
  it("keyboard navigation focuses the adjacent visible square",()=>{
    render(<ChessBoard state={state()} mp={{sendAction:vi.fn(),connected:true}}/>);
    const square=screen.getByRole("button",{name:"a8, empty"});square.focus();
    fireEvent.keyDown(square,{key:"ArrowRight"});
    expect(screen.getByRole("button",{name:"b8, empty"})).toHaveFocus();
  });
  it("keeps a promotion dismissible while gameplay is disconnected",()=>{
    const value={...state("7k/P7/8/8/8/8/8/7K w - - 0 1"),legal_moves:["a7a8q"]};
    const sendAction=vi.fn();
    const {rerender}=render(<fieldset><ChessBoard state={value} mp={{sendAction,connected:true}}/></fieldset>);
    fireEvent.click(screen.getByRole("button",{name:"a7, white pawn"}));
    fireEvent.click(screen.getByRole("button",{name:"a8, empty, legal target"}));
    rerender(<fieldset disabled><ChessBoard state={value} mp={{sendAction,connected:false}}/></fieldset>);
    expect(screen.getByRole("button",{name:"Promote to queen"})).toBeDisabled();
    expect(screen.getByRole("button",{name:"Cancel"})).not.toBeDisabled();
    fireEvent.click(screen.getByRole("button",{name:"Cancel"}));
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
    expect(sendAction).not.toHaveBeenCalled();
  });
  it("direct board taps cannot submit a move during disconnect",()=>{
    const sendAction=vi.fn(),value=state();const {rerender}=render(<ChessBoard state={value} mp={{sendAction,connected:true}}/>);
    fireEvent.click(screen.getByRole("button",{name:"e2, white pawn"}));
    rerender(<ChessBoard state={value} mp={{sendAction,connected:false}}/>);
    fireEvent.click(screen.getByRole("button",{name:"e4, empty, legal target"}));
    expect(sendAction).not.toHaveBeenCalled();expect(screen.getByText("Reconnecting")).toBeVisible();
  });
  it("retains the same piece DOM node for an authoritative move from a custom root",()=>{
    const value={...state(),root_fen:state().fen,match_token:"first"};
    const {container,rerender}=render(<ChessBoard state={value} mp={{sendAction:vi.fn(),connected:true}}/>);
    const pawn=container.querySelector('[data-chess-piece="e2"]');
    rerender(<ChessBoard state={{...value,fen:"4k3/8/8/8/4P3/8/8/4K3 b - - 0 1",action_sequence:2,moves:[{from:"e2",to:"e4",piece:"P",san:"e4"}],current_turn:"2"}} mp={{sendAction:vi.fn(),connected:true}}/>);
    expect(container.querySelector('[data-chess-piece="e4"]')).toBe(pawn);
    expect(container.querySelector('.chess-pieces')).toHaveAttribute('data-motion','travel');
    fireEvent.click(screen.getByRole("button",{name:"Flip board"}));
    expect(container.querySelector('.chess-pieces')).toHaveAttribute('data-motion','instant');
  });
  it("does not animate a reconnect jump or replay a stale capture",()=>{
    const value={...state(),root_fen:state().fen,match_token:"first"};
    const {container,rerender}=render(<ChessBoard state={value} mp={{sendAction:vi.fn(),connected:false}}/>);
    rerender(<ChessBoard state={{...value,fen:"8/4k3/8/8/4P3/8/8/4K3 w - - 0 2",moves:[{from:"e2",to:"e4"},{from:"e8",to:"e7",captured_piece:"P",captured_square:"e7"}],action_sequence:3}} mp={{sendAction:vi.fn(),connected:true}}/>);
    expect(container.querySelector('.chess-pieces')).toHaveAttribute('data-motion','instant');
    expect(container.querySelector('.chess-captured')).toBeNull();
  });
  it("announces check, finished reason and winner without inventing results",()=>{
    const value={...state(),check:true};const {rerender}=render(<ChessBoard state={value} mp={{sendAction:vi.fn(),connected:true}}/>);
    expect(screen.getByText("One must answer the check.")).toBeVisible();
    rerender(<ChessBoard state={{...value,state:"FINISHED",winner_id:"2",result_reason:"checkmate"}} mp={{sendAction:vi.fn(),connected:true}}/>);
    expect(screen.getByText("Checkmate")).toBeVisible();expect(screen.getByText("Two wins · checkmate")).toBeVisible();
  });
});

describe("Chess profile lifecycle",()=>{
  it("does not start profile requests after a disposed leaderboard response",async()=>{
    let resolve;const fetch=vi.fn(()=>new Promise(r=>{resolve=r;}));vi.stubGlobal('fetch',fetch);
    const view=render(<Chess/>);view.unmount();
    await act(async()=>resolve({ok:true,json:async()=>({items:[]})}));
    expect(fetch).toHaveBeenCalledTimes(1);
  });
  it("does not start history after a disposed profile JSON response",async()=>{
    let resolve;const fetch=vi.fn().mockResolvedValueOnce({ok:true,json:async()=>({items:[]})}).mockResolvedValueOnce({ok:true,status:200,json:()=>new Promise(r=>{resolve=r;})});vi.stubGlobal('fetch',fetch);
    const view=render(<Chess/>);await waitFor(()=>expect(fetch).toHaveBeenCalledTimes(2));view.unmount();
    await act(async()=>resolve({rating:1000,games:0,wins:0,losses:0,draws:0}));expect(fetch).toHaveBeenCalledTimes(2);
  });
  it("still reports an unexpected non-aborted fetch failure",async()=>{
    vi.stubGlobal('fetch',vi.fn().mockRejectedValue(new TypeError('Synthetic network failure')));render(<Chess/>);
    expect(await screen.findByText('Synthetic network failure')).toBeVisible();
  });
});
