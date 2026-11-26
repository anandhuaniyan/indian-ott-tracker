// @vitest-environment jsdom
import React from 'react';
import {cleanup,fireEvent,render,screen} from '@testing-library/react';
import {afterEach,expect,it,vi} from 'vitest';
import BoardCamera,{constrainCamera,zoomCamera,CAMERA_MAX} from './BoardCamera';
afterEach(()=>{cleanup();vi.unstubAllGlobals();});
it('clamps zoom and panning without losing any edge at fit',()=>{
  expect(constrainCamera({zoom:.1,x:100,y:-1000},320)).toEqual({zoom:1,x:0,y:0});
  expect(constrainCamera({zoom:99,x:100,y:-9999},320)).toEqual({zoom:CAMERA_MAX,x:0,y:-960});
});
it('retains the board coordinate under the pinch midpoint',()=>{
  const c={zoom:2,x:-100,y:-80},p={x:140,y:120};
  const next=zoomCamera(c,3,p,320);
  expect((p.x-c.x)/c.zoom).toBe((p.x-next.x)/next.zoom);
  expect((p.y-c.y)/c.zoom).toBe((p.y-next.y)/next.zoom);
});
it('keeps artwork in one transform and camera buttons outside it',()=>{
  render(<BoardCamera><div className="mp-estate-board"><button>Fort Kochi</button></div></BoardCamera>);
  const viewport=screen.getByRole('group',{name:'Interactive board camera'});
  fireEvent.click(screen.getByRole('button',{name:'Zoom in'}));
  expect(Number(viewport.dataset.zoom)).toBeGreaterThan(1);
  expect(viewport.querySelector('button').textContent).toBe('Fort Kochi');
  expect(viewport.contains(screen.getByRole('button',{name:'Fit board'}))).toBe(false);
  fireEvent.click(screen.getByRole('button',{name:'Pan right'}));expect(Number(viewport.dataset.x)).toBeLessThan(0);
  fireEvent.click(screen.getByRole('button',{name:'Fit board'}));expect(viewport.dataset.zoom).toBe('1');expect(viewport.dataset.x).toBe('0');
});
it('suspends following after manual input and allows explicit resumption',()=>{
  render(<BoardCamera><div/></BoardCamera>);
  fireEvent.click(screen.getByRole('button',{name:'Follow token'}));
  expect(screen.getByRole('button',{name:'Follow token'})).toHaveAttribute('aria-pressed','true');
  fireEvent.click(screen.getByRole('button',{name:'Zoom in'}));
  expect(screen.getByRole('button',{name:'Resume follow'})).toHaveAttribute('aria-pressed','false');
  fireEvent.click(screen.getByRole('button',{name:'Resume follow'}));
  expect(screen.getByRole('button',{name:'Follow token'})).toHaveAttribute('aria-pressed','true');
});
it('keyboard alternatives pan and reset without consuming tile keyboard actions',()=>{
  render(<BoardCamera><div><button>Fort Kochi</button></div></BoardCamera>);
  const view=screen.getByRole('group',{name:'Interactive board camera'});
  fireEvent.keyDown(view,{key:'+'});fireEvent.keyDown(view,{key:'ArrowRight'});expect(Number(view.dataset.x)).toBeLessThan(0);
  fireEvent.keyDown(view,{key:'Home'});expect(view.dataset.zoom).toBe('1');
});
function pointerSupport(){
  vi.stubGlobal('PointerEvent',class extends MouseEvent {constructor(type,options){super(type,options);Object.defineProperty(this,'pointerId',{value:options.pointerId});}});
}
it('suppresses drag clicks but accepts the next intentional tile tap',()=>{
  pointerSupport();const select=vi.fn();render(<BoardCamera><div><button onClick={select}>Fort Kochi</button></div></BoardCamera>);
  fireEvent.click(screen.getByRole('button',{name:'Zoom in'}));
  const view=screen.getByRole('group',{name:'Interactive board camera'}),tile=screen.getByRole('button',{name:'Fort Kochi'});
  fireEvent.pointerDown(tile,{pointerId:1,clientX:100,clientY:100,button:0});
  fireEvent.pointerMove(view,{pointerId:1,clientX:30,clientY:80,button:0});
  fireEvent.pointerUp(view,{pointerId:1,clientX:30,clientY:80,button:0});
  fireEvent.click(tile,{detail:1});expect(select).not.toHaveBeenCalled();
  fireEvent.pointerDown(tile,{pointerId:1,clientX:80,clientY:80,button:0});fireEvent.pointerUp(tile,{pointerId:1,clientX:80,clientY:80,button:0});
  fireEvent.click(tile,{detail:1});expect(select).toHaveBeenCalledTimes(1);
});
it('pinches using two pointers and safely clears cancelled gestures',()=>{
  pointerSupport();const select=vi.fn();render(<BoardCamera><div><button onClick={select}>Fort Kochi</button></div></BoardCamera>);
  const view=screen.getByRole('group',{name:'Interactive board camera'});
  fireEvent.pointerDown(view,{pointerId:1,clientX:80,clientY:100,button:0});fireEvent.pointerDown(view,{pointerId:2,clientX:160,clientY:100,button:0});
  fireEvent.pointerMove(view,{pointerId:2,clientX:230,clientY:100,button:0});expect(Number(view.dataset.zoom)).toBeGreaterThan(1);
  fireEvent.pointerCancel(view,{pointerId:1});fireEvent.pointerCancel(view,{pointerId:2});
  fireEvent.click(screen.getByRole('button',{name:'Fort Kochi'}),{detail:1});expect(select).not.toHaveBeenCalled();
  const before=view.dataset.zoom;fireEvent.pointerMove(view,{pointerId:2,clientX:300,clientY:100});expect(view.dataset.zoom).toBe(before);
});
it('ignores implicit capture loss from a child tile during an active pinch',()=>{
  pointerSupport();render(<BoardCamera><div><button>Fort Kochi</button></div></BoardCamera>);
  const view=screen.getByRole('group',{name:'Interactive board camera'}),tile=screen.getByRole('button',{name:'Fort Kochi'});
  fireEvent.pointerDown(tile,{pointerId:1,clientX:80,clientY:100,button:0});fireEvent.pointerDown(view,{pointerId:2,clientX:160,clientY:100,button:0});
  fireEvent.pointerMove(view,{pointerId:2,clientX:200,clientY:100,button:0});const first=Number(view.dataset.zoom);
  fireEvent(tile,new PointerEvent('lostpointercapture',{bubbles:true,pointerId:1}));
  fireEvent.pointerMove(view,{pointerId:2,clientX:250,clientY:100,button:0});expect(Number(view.dataset.zoom)).toBeGreaterThan(first);
});
it('zooms Ctrl-wheel around the pointer while ordinary wheel remains page input',()=>{
  render(<BoardCamera><div/></BoardCamera>);
  const view=screen.getByRole('group',{name:'Interactive board camera'});
  fireEvent.wheel(view,{deltaY:-100,clientX:100,clientY:100});expect(view.dataset.zoom).toBe('1');
  fireEvent.wheel(view,{ctrlKey:true,deltaY:-100,clientX:100,clientY:100});
  const zoom=Number(view.dataset.zoom);expect(zoom).toBeGreaterThan(1);
  expect((100-Number(view.dataset.x))/zoom).toBeCloseTo(100);
});
