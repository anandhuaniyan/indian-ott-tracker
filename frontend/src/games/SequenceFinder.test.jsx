// @vitest-environment jsdom
import React from "react";
import {render,screen,fireEvent,cleanup} from "@testing-library/react";
import {afterEach,describe,it,expect,vi} from "vitest";
import {MemoryRouter} from "react-router-dom";
import {SequenceBoard,SequenceLobby} from "./SequenceFinder";
import {newSequence,tickSequence,soloPublicState} from "./sequenceFinderEngine";
afterEach(cleanup);
function active(){let s=newSequence("Easy",0);s=tickSequence(s,s.deadline);s=tickSequence(s,s.deadline);return soloPublicState(s,s.started_at);}
describe("Sequence Finder view",()=>{
  it("does not put hidden values in rendered faces or accessible labels",()=>{
    render(<SequenceBoard state={active()} onTap={()=>{}}/>);
    expect(document.querySelectorAll('.sf-face').length).toBe(6);
    expect([...document.querySelectorAll('.sf-face')].every(n=>n.textContent==='')).toBe(true);
    expect(screen.getAllByRole('button').every(n=>n.getAttribute('aria-label').includes('face down'))).toBe(true);
  });
  it("only sends one tap while waiting; pointer cancellation and error allow recovery",()=>{
    const tap=vi.fn(),s=active();const view=render(<SequenceBoard state={s} onTap={tap}/>);const cards=screen.getAllByRole('button');
    fireEvent.click(cards[0]);fireEvent.click(cards[1]);expect(tap).toHaveBeenCalledTimes(1);
    view.rerender(<SequenceBoard state={s} onTap={tap} requestError="Stale action"/>);fireEvent.click(cards[1]);expect(tap).toHaveBeenCalledTimes(2);
  });
  it("blocks inactive, preview and movement phases with native disabled semantics",()=>{
    const tap=vi.fn();for(const phase of ['PREVIEW','COUNTDOWN','MOVING','REVEAL']){const view=render(<SequenceBoard state={{...active(),phase}} onTap={tap}/>);expect(screen.getAllByRole('button').every(b=>b.disabled)).toBe(true);view.unmount();}
    render(<SequenceBoard state={{...active(),current_turn:'other'}} onTap={tap}/>);expect(screen.getAllByRole('button').every(b=>b.disabled)).toBe(true);
  });
  it("renders authorized preview and removes values after hiding",()=>{
    const s=newSequence('Easy',0),view=render(<SequenceBoard state={soloPublicState(s,0)} onTap={()=>{}}/>);
    expect(document.querySelector('.sf-face').textContent).not.toBe('');view.rerender(<SequenceBoard state={active()} onTap={()=>{}}/>);expect([...document.querySelectorAll('.sf-face')].every(n=>n.textContent==='')).toBe(true);
  });
  it("keyboard arrows focus an available card",()=>{render(<SequenceBoard state={active()} onTap={()=>{}}/>);const cards=screen.getAllByRole('button');cards[0].focus();fireEvent.keyDown(cards[0],{key:'ArrowRight'});expect(document.activeElement).toBe(cards[1]);});
  it("pointer cancellation prevents a ghost click; the next deliberate gesture works",()=>{const tap=vi.fn();render(<SequenceBoard state={active()} onTap={tap}/>);const b=screen.getAllByRole('button')[0];fireEvent.pointerDown(b);fireEvent.pointerCancel(b);fireEvent.click(b,{detail:1});expect(tap).not.toHaveBeenCalled();fireEvent.pointerDown(b);fireEvent.click(b,{detail:1});expect(tap).toHaveBeenCalledTimes(1);});
  it("keeps DOM identity/order stable when slots move so transforms animate",()=>{const state=active(),view=render(<SequenceBoard state={state} onTap={()=>{}}/>);const before=[...document.querySelectorAll('.sf-position')];view.rerender(<SequenceBoard state={{...state,phase:'MOVING',cards:state.cards.map((c,i)=>({...c,slot:i===0?6:c.slot}))}} onTap={()=>{}}/>);const after=[...document.querySelectorAll('.sf-position')];expect(after).toEqual(before);expect(after[0].getAttribute('data-slot')).toBe('6');});
  it("ready and four-seat UI guards preserve server actions",()=>{const state={you:'1',host_id:'1',options:{difficulty:'Easy'},players:[{id:'1',name:'One',ready:false},{id:'2',name:'Two',ready:false}]},send=vi.fn();render(<MemoryRouter><SequenceLobby state={state} mp={{sendAction:send}}/></MemoryRouter>);expect(screen.getByRole('button',{name:'Start sequence'})).toBeDisabled();fireEvent.click(screen.getByRole('button',{name:'Ready to play'}));expect(send).toHaveBeenCalledWith('TOGGLE_READY');});
});
