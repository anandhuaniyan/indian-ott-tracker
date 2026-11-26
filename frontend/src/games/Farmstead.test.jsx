// @vitest-environment jsdom
import React from 'react';
import {it,expect,vi,afterEach} from 'vitest';
import {render,screen,fireEvent,cleanup} from '@testing-library/react';
const ranked=vi.hoisted(()=>({begin:vi.fn(),finish:vi.fn()}));
vi.mock('./GameLayout',()=>({GameLayout:({children})=><div>{children}</div>,useGameRun:()=>({score:0,best:0,leaders:[],...ranked})}));
afterEach(()=>{cleanup();vi.useRealTimers();vi.restoreAllMocks();});
import Farmstead from './Farmstead.jsx';
it('plays a complete contract, persists it, replays and advances without ranked submission',()=>{
 render(<Farmstead initialView="overview" onClassic={()=>{}}/>);
 fireEvent.click(screen.getAllByRole('button',{name:'Start contract'})[0]);
 for(let i=1;i<=3;i++)fireEvent.click(screen.getByRole('button',{name:`Plot ${i}: empty, plant selected seed`}));
 fireEvent.click(screen.getByRole('button',{name:'Advance day →'}));
 fireEvent.click(screen.getByRole('button',{name:'Advance day →'}));
 for(let i=1;i<=3;i++)fireEvent.click(screen.getByRole('button',{name:`Plot ${i}: Wheat, ready to harvest`}));
 expect(screen.getByText('Harvest worth celebrating')).toBeInTheDocument();
 expect(screen.getByRole('region',{name:'Harvest worth celebrating'})).toHaveAccessibleDescription(/Delivered in 3 days with 29 coins remaining/);
 expect(JSON.parse(localStorage.getItem('otttracker.farmstead.v1')).completed).toEqual(['farm-1']);
 fireEvent.click(screen.getByRole('button',{name:'Next contract →'}));
 expect(screen.getByRole('heading',{name:'Kitchen garden'})).toBeInTheDocument();
 fireEvent.click(screen.getByRole('button',{name:'Replay contract'}));
 expect(screen.getByText('Day 1/10')).toBeInTheDocument();
 expect(ranked.begin).not.toHaveBeenCalled();expect(ranked.finish).not.toHaveBeenCalled();
});
it('rapid commands and visual cleanup do not double-harvest or delay logic',()=>{
 const {unmount}=render(<Farmstead initialView="overview" onClassic={()=>{}}/>);fireEvent.click(screen.getAllByRole('button',{name:'Start contract'})[0]);
 fireEvent.click(screen.getByRole('button',{name:'Plot 1: empty, plant selected seed'}));
 fireEvent.click(screen.getByRole('button',{name:'Advance day →'}));fireEvent.click(screen.getByRole('button',{name:'Advance day →'}));
 fireEvent.click(screen.getByRole('button',{name:'Plot 1: Wheat, ready to harvest'}));expect(screen.getByText('23 coins')).toBeInTheDocument();expect(document.querySelector('.farm-harvest-ghost')).not.toBeNull();
 fireEvent.click(screen.getByRole('button',{name:'Plot 1: empty, plant selected seed'}));expect(screen.getByText('21 coins')).toBeInTheDocument();expect(document.querySelector('.farm-harvest-ghost')).toBeNull();
 const clear=vi.spyOn(globalThis,'clearTimeout');unmount();expect(clear).toHaveBeenCalled();
});
it('uses the compact seed picker and keeps storage errors playable',()=>{
 vi.spyOn(Storage.prototype,'setItem').mockImplementation(()=>{throw Error('blocked');});
 render(<Farmstead initialView="overview" onClassic={()=>{}}/>);fireEvent.click(screen.getAllByRole('button',{name:'Start contract'})[0]);
 const picker=screen.getByLabelText('Planting seed');fireEvent.change(picker,{target:{value:'1'}});expect(screen.getByRole('button',{name:/✓ Carrot/})).toHaveAttribute('aria-pressed','true');
 fireEvent.change(picker,{target:{value:'0'}});for(let i=1;i<=3;i++)fireEvent.click(screen.getByRole('button',{name:`Plot ${i}: empty, plant selected seed`}));
 fireEvent.click(screen.getByRole('button',{name:'Grow field →'}));fireEvent.click(screen.getByRole('button',{name:'Grow field →'}));for(let i=1;i<=3;i++)fireEvent.click(screen.getByRole('button',{name:`Plot ${i}: Wheat, ready to harvest`}));
 expect(screen.getByText('Storage unavailable: progress lasts for this visit.')).toBeInTheDocument();
});
it('gives each contract a description and distinguishes repeated action announcements',()=>{
 render(<Farmstead initialView="overview" onClassic={()=>{}}/>);
 expect(screen.getAllByRole('button',{name:'Start contract'})[0]).toHaveAccessibleDescription('First harvest');
 fireEvent.click(screen.getAllByRole('button',{name:'Start contract'})[0]);
 fireEvent.click(screen.getByRole('button',{name:'Plot 1: empty, plant selected seed'}));expect(screen.getByRole('status')).toHaveTextContent(/^Plot 1\./);
 fireEvent.click(screen.getByRole('button',{name:'Plot 2: empty, plant selected seed'}));expect(screen.getByRole('status')).toHaveTextContent(/^Plot 2\./);
 expect(screen.getByRole('status')).toHaveAttribute('aria-live','polite');
 fireEvent.click(screen.getByRole('button',{name:'Advance day →'}));expect(screen.getByRole('status')).toHaveTextContent(/^Day 2\./);
});
