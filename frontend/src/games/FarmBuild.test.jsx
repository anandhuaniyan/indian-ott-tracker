// @vitest-environment jsdom
import React from 'react';
import {it,expect,vi,afterEach} from 'vitest';
import {render,screen,fireEvent,cleanup} from '@testing-library/react';
import FarmBuild from './FarmBuild';

const ranked=vi.hoisted(()=>({begin:vi.fn(),finish:vi.fn()}));
vi.mock('./GameLayout',()=>({GameLayout:({children})=><div>{children}</div>,useGameRun:()=>({score:0,best:0,leaders:[],...ranked})}));
vi.mock('./ArcadeGame',()=>({default:({gameKey})=><div data-testid="arcade" data-game={gameKey}>Existing arcade editions</div>}));
afterEach(()=>{cleanup();vi.clearAllMocks();});

it('opens the Farmstead contract gallery by default without starting a ranked run',()=>{
 render(<FarmBuild/>);
 expect(screen.getByRole('heading',{name:'Grow something worth sharing.'})).toBeVisible();
 expect(screen.getAllByRole('button',{name:'Start contract'})).toHaveLength(8);
 expect(screen.queryByTestId('arcade')).toBeNull();
 expect(ranked.begin).not.toHaveBeenCalled();expect(ranked.finish).not.toHaveBeenCalled();
});

it('keeps the existing arcade editions accessible and can return to Farmstead',()=>{
 const view=render(<FarmBuild/>);
 fireEvent.click(screen.getByRole('button',{name:'Classic / Remix / Daily'}));
 expect(screen.getByTestId('arcade')).toHaveAttribute('data-game','farm-build');
 fireEvent.click(screen.getByRole('button',{name:'Explore Farmstead · 8 local contracts'}));
 expect(screen.getAllByRole('button',{name:'Start contract'})).toHaveLength(8);
 fireEvent.click(screen.getByRole('button',{name:'Classic / Remix / Daily'}));
 view.unmount();render(<FarmBuild/>);
 expect(screen.queryByTestId('arcade')).toBeNull();
 expect(screen.getAllByRole('button',{name:'Start contract'})).toHaveLength(8);
});
