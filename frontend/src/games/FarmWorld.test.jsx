// @vitest-environment jsdom
import React from 'react';
import {it,expect,vi,afterEach} from 'vitest';
import {render,screen,fireEvent,cleanup,act} from '@testing-library/react';
import FarmWorld from './FarmWorld.jsx';
import {freshFarm} from './farmstead.js';
import {FARM_BEDS,FARM_START,FARM_DESTINATIONS,WORLD,farmPath,walkable} from './farmWorld';
afterEach(()=>{cleanup();vi.useRealTimers();});
it('all nine beds are reachable without crossing obstacles',()=>{
 for(const bed of FARM_BEDS){const path=farmPath(FARM_START,bed.stand);expect(path.length).toBeGreaterThan(0);let prev=FARM_START;for(const p of path){expect(walkable(p)).toBe(true);expect(Math.abs(prev.x-p.x)+Math.abs(prev.y-p.y)).toBe(1);prev=p;}expect(prev).toEqual(bed.stand);}
 expect(farmPath(FARM_START,{x:3,y:2})).toBeNull();expect(walkable({x:0,y:0})).toBe(false);
});
it('walks before working exactly once and preserves the chosen seed',()=>{
 vi.useFakeTimers();const work=vi.fn();const {rerender}=render(<FarmWorld state={freshFarm(0)} crop={1} onWork={work}/>);
 fireEvent.click(screen.getByRole('button',{name:'Walk to bed 1: plant Carrot'}));expect(work).not.toHaveBeenCalled();
 rerender(<FarmWorld state={freshFarm(0)} crop={2} onWork={work}/>);
 act(()=>vi.advanceTimersByTime(5000));expect(work).toHaveBeenCalledExactlyOnceWith(0,1);expect(vi.getTimerCount()).toBe(0);
});
it('manual movement, stop and unmount cancel pending work',()=>{
 vi.useFakeTimers();const work=vi.fn();const {unmount}=render(<FarmWorld state={freshFarm(0)} crop={0} onWork={work}/>);
 const bed=()=>screen.getByRole('button',{name:'Walk to bed 9: plant Wheat'});
 fireEvent.click(bed());fireEvent.click(screen.getByRole('button',{name:'Move farmer right'}));act(()=>vi.advanceTimersByTime(5000));expect(work).not.toHaveBeenCalled();
 fireEvent.click(bed());fireEvent.click(screen.getByRole('button',{name:'Stop walking'}));act(()=>vi.advanceTimersByTime(5000));expect(work).not.toHaveBeenCalled();
 fireEvent.click(bed());unmount();expect(vi.getTimerCount()).toBe(0);
});
it('superseding destinations never work the old bed; zoom and keyboard remain usable',()=>{
 vi.useFakeTimers();const work=vi.fn();render(<FarmWorld state={freshFarm(0)} crop={0} onWork={work}/>);
 fireEvent.click(screen.getByRole('button',{name:'Walk to bed 9: plant Wheat'}));fireEvent.click(screen.getByRole('button',{name:'Walk to bed 1: plant Wheat'}));act(()=>vi.advanceTimersByTime(5000));expect(work).toHaveBeenCalledExactlyOnceWith(0,0);
 fireEvent.click(screen.getByRole('button',{name:'Fit farm'}));expect(screen.getByRole('button',{name:'Enlarge farm'})).toHaveAttribute('aria-pressed','false');
 fireEvent.click(screen.getByRole('button',{name:'Enlarge farm'}));expect(screen.getByRole('button',{name:'Fit farm'})).toHaveAttribute('aria-pressed','true');
 fireEvent.keyDown(screen.getByRole('group',{name:/Walkable farm/}),{key:'e'});expect(work).toHaveBeenCalledTimes(2);
});
it('expands traversal range and reaches all four places without changing farm economics',()=>{
 expect(WORLD.cols*WORLD.rows).toBeGreaterThan(20*18*2.5);
 for(const d of FARM_DESTINATIONS){const route=farmPath(FARM_START,d.position);expect(route).not.toBeNull();expect(route.every(walkable)).toBe(true);}
 expect(walkable({x:27,y:5})).toBe(false);expect(walkable({x:34,y:10})).toBe(false);
 expect(walkable({x:4,y:20})).toBe(false);expect(walkable({x:25,y:10})).toBe(false);expect(walkable({x:11,y:2})).toBe(false);
 vi.useFakeTimers();const work=vi.fn();render(<FarmWorld state={freshFarm(0)} crop={0} onWork={work}/>);
 fireEvent.click(screen.getByRole('button',{name:'Village market'}));act(()=>vi.advanceTimersByTime(10000));expect(document.querySelector('.farm-world')).toHaveAttribute('data-farmer-x','27');expect(work).not.toHaveBeenCalled();
 fireEvent.click(screen.getByRole('button',{name:'Orchard walk'}));act(()=>vi.advanceTimersByTime(10000));expect(document.querySelector('.farm-world')).toHaveAttribute('data-farmer-y','21');expect(work).not.toHaveBeenCalled();expect(vi.getTimerCount()).toBe(0);
});
it('buyer collection is visual only, pausable and reflects the existing harvest reward',()=>{
 const work=vi.fn();const {rerender}=render(<FarmWorld state={freshFarm(0)} crop={0} onWork={work}/>);
 expect(document.querySelector('.fv-visitors')).toHaveAttribute('data-phase','arriving');fireEvent.click(screen.getByRole('button',{name:'Pause visitors'}));expect(document.querySelector('.fv-visitors')).toHaveClass('fv-paused');
 rerender(<FarmWorld state={freshFarm(0)} crop={0} onWork={work} effect={{id:1,type:'harvest',reward:5,plot:0}}/>);
 expect(document.querySelector('.fv-visitors')).toHaveAttribute('data-phase','collecting');expect(screen.getByText('Buyers collect your harvest. +5 coins already added.')).toBeInTheDocument();expect(work).not.toHaveBeenCalled();
});
it('hidden pages and completed contracts cancel walking without delayed work',()=>{
 vi.useFakeTimers();const work=vi.fn();const {rerender}=render(<FarmWorld state={freshFarm(0)} crop={0} onWork={work}/>);
 fireEvent.click(screen.getByRole('button',{name:'Walk to bed 9: plant Wheat'}));
 const hidden=vi.spyOn(document,'hidden','get').mockReturnValue(true);fireEvent(document,new Event('visibilitychange'));act(()=>vi.advanceTimersByTime(5000));expect(work).not.toHaveBeenCalled();hidden.mockRestore();
 fireEvent.click(screen.getByRole('button',{name:'Walk to bed 9: plant Wheat'}));rerender(<FarmWorld state={{...freshFarm(0),over:true}} crop={0} onWork={work}/>);act(()=>vi.advanceTimersByTime(5000));expect(work).not.toHaveBeenCalled();expect(vi.getTimerCount()).toBe(0);
});
