// @vitest-environment jsdom
import React from 'react';
import {it,expect,vi,afterEach} from 'vitest';
import {render,screen,fireEvent,cleanup} from '@testing-library/react';
import {materialBalance,notationRows,PlayerPanel} from './ChessPremium';
import {ChessBoard} from './Chess';
import {START_FEN} from './ChessReview';
vi.mock('./RoomGame',()=>({default:()=>null,Dialog:({children})=><div role="dialog">{children}</div>}));
afterEach(cleanup);
const moves=[{from:'e2',to:'e4',piece:'P',san:'e4'},{from:'e7',to:'e5',piece:'p',san:'e5'}];
const state=()=>({root_fen:START_FEN,fen:'rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2',moves,action_sequence:3,match_token:'test',you:'1',current_turn:'1',state:'PLAYING',colors:{1:'white',2:'black'},players:[{id:'1',name:'You'},{id:'2',name:'Other',connected:false}],clocks:{1:300,2:270},legal_moves:['g1f3'],rated:true});
it('counts actual position material, including promotions, never king value',()=>{
 expect(materialBalance({a1:'K',a8:'k',a2:'P',b2:'N',h7:'p'})).toBe(3);
 expect(materialBalance({a8:'Q',e1:'K',e8:'k'})).toBe(9);
});
it('groups authoritative SAN into White/Black columns from a black custom root',()=>{
 const r=notationRows([{san:'Kd8'},{san:'Re7+'},{san:'Kc8'}],'4k3/8/8/8/8/8/8/4K3 b - - 0 12');
 expect(r[0]).toMatchObject({number:12,black:{san:'Kd8',ply:1}});expect(r[0].white).toBeUndefined();expect(r[1]).toMatchObject({number:13,white:{ply:2},black:{ply:3}});
});
it('uses the existing history viewer from notation and synchronizes Previous/Next',()=>{
 const sendAction=vi.fn();render(<ChessBoard state={state()} mp={{connected:true,sendAction}}/>);
 fireEvent.click(screen.getByRole('button',{name:'View move 1: e4'}));
 expect(screen.getByText('Move 1 / 2')).toBeVisible();expect(screen.getByRole('button',{name:'View move 1: e4'})).toHaveAttribute('aria-current','step');
 fireEvent.click(screen.getByRole('button',{name:'View next chess move'}));expect(screen.getByRole('button',{name:'View move 2: e5'})).toHaveAttribute('aria-current','step');expect(sendAction).not.toHaveBeenCalled();
});
it('orders opponent above and local player below the board without invented ratings',()=>{
 const {container}=render(<ChessBoard state={state()} mp={{connected:true,sendAction:vi.fn()}}/>);
 const top=screen.getByRole('region',{name:'Opponent player panel'}),bottom=screen.getByRole('region',{name:'Your player panel'}),board=container.querySelector('.chess-board');
 expect(top.compareDocumentPosition(board)&Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();expect(board.compareDocumentPosition(bottom)&Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
 expect(top).toHaveTextContent('Disconnected');expect(bottom).not.toHaveTextContent('1000');
});
it('shows captured vector pieces and material without an engine evaluation',()=>{
 const s=state();render(<PlayerPanel player={s.players[0]} state={s} mp={{connected:true}} pieces={{a1:'K',a8:'k',b1:'N'}} moves={[{captured_piece:'p'}]}/>);
 expect(screen.getByLabelText('White captured pawn').querySelector('svg[data-piece="p"]')).not.toBeNull();expect(screen.getByLabelText(/white material advantage 3/)).toBeVisible();
});
it('enters read-only review from finished game, not a new history system',()=>{
 const sendAction=vi.fn();render(<ChessBoard state={{...state(),state:'FINISHED',result_reason:'checkmate',winner_id:'1'}} mp={{connected:true,sendAction}}/>);
 fireEvent.click(screen.getByRole('button',{name:'Review game'}));expect(screen.getByText('Move 0 / 2')).toBeVisible();expect(sendAction).not.toHaveBeenCalled();
});
it('flip cancels selection and preserves real square identities',()=>{
 const {container}=render(<ChessBoard state={state()} mp={{connected:true,sendAction:vi.fn()}}/>);
 fireEvent.click(container.querySelector('[data-chess-square="g1"]'));fireEvent.click(screen.getByRole('button',{name:'Flip board'}));
 expect(container.querySelector('.chess-board')).toHaveAttribute('data-orientation','black');expect(container.querySelector('.selected')).toBeNull();expect(container.querySelector('[data-chess-square="g1"]')).toHaveAttribute('aria-label','g1, white knight');
});
it('allows the first real pointer click immediately after flip',()=>{
 const sendAction=vi.fn(),{container}=render(<ChessBoard state={state()} mp={{connected:true,sendAction}}/>);
 fireEvent.click(screen.getByRole('button',{name:'Flip board'}));
 fireEvent.click(container.querySelector('[data-chess-square="g1"]'),{detail:1});fireEvent.click(container.querySelector('[data-chess-square="f3"]'),{detail:1});
 expect(sendAction).toHaveBeenCalledExactlyOnceWith('MOVE',{from:'g1',to:'f3',promotion:''});
});
