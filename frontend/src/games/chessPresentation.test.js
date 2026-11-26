// @vitest-environment jsdom
import {describe,it,expect} from "vitest";
import {pieceIdentities,continuousFrame,resultTitle,pieceTransform} from "./chessPresentation";

describe("Display-only Chess movement continuity",()=>{
  it("preserves identities from a nonstandard root through captures and promotion",()=>{
    const initial={a7:"P",b8:"r",g3:"N"};
    const first=pieceIdentities(initial,[]),next=pieceIdentities(initial,[{from:"a7",to:"b8",captured_square:"b8",promotion:2},{from:"g3",to:"f5"}]);
    expect(next.b8).toBe(first.a7);expect(next.f5).toBe(first.g3);expect(Object.values(next)).not.toContain(first.b8);
    expect(initial).toEqual({a7:"P",b8:"r",g3:"N"});
  });
  it("keeps both castling pieces and removes the en-passant captured identity",()=>{
    const initial={e1:"K",h1:"R",e5:"P",d5:"p"},ids=pieceIdentities(initial);
    const next=pieceIdentities(initial,[{from:"e1",to:"g1",castling:true},{from:"e5",to:"d6",en_passant:true,captured_square:"d5"}]);
    expect(next).toEqual({g1:ids.e1,f1:ids.h1,d6:ids.e5});
  });
  const move={from:"e2",to:"e4"},base={connected:true,match:"one",root:"start",black:false,reviewing:false,moves:[]};
  it("animates a single authoritative move and keeps clock refreshes continuous",()=>{
    expect(continuousFrame(base,{...base,moves:[move]})).toBe(true);
    expect(continuousFrame({...base,moves:[move]},{...base,moves:[move]})).toBe(true);
  });
  it.each([
    ["initial load",null,base],
    ["disconnect",base,{...base,connected:false}],
    ["reconnect",{...base,connected:false},{...base,moves:[move]}],
    ["missed moves",base,{...base,moves:[move,{from:"e7",to:"e5"}]}],
    ["flip",base,{...base,black:true}],
    ["new room/match",base,{...base,match:"two"}],
    ["changed root",base,{...base,root:"custom"}],
    ["resized geometry",{...base,geometry:"34:34"},{...base,geometry:"42.75:42.75"}],
    ["enter replay",base,{...base,reviewing:true}],
    ["leave replay",{...base,reviewing:true},base],
    ["replaced history",{...base,moves:[move]},{...base,moves:[{from:"d2",to:"d4"}]}],
  ])("does not fabricate travel on %s",(_,previous,next)=>expect(continuousFrame(previous,next)).toBe(false));
  it.each([['checkmate','Checkmate'],['stalemate','Stalemate'],['resignation','Resignation'],['timeout','Time expired'],['agreement','Draw agreed']])("labels authoritative %s",(reason,title)=>expect(resultTitle(reason)).toBe(title));
  it("uses fractional BOARD cells rather than rounded piece sizes in both orientations",()=>{
    const cell={width:42.75,height:42.75};
    expect(pieceTransform('h1',false,cell)).toBe('translate(299.25px,299.25px)');
    expect(pieceTransform('h1',true,cell)).toBe('translate(0px,0px)');
    expect(pieceTransform('e4',false,cell)).toBe('translate(171px,171px)');
  });
});
