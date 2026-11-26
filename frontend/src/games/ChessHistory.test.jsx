// @vitest-environment jsdom
import React from 'react';
import {afterEach,expect,it,vi} from 'vitest';
import {render,screen,fireEvent,cleanup,act} from '@testing-library/react';
import {ChessBoard} from './Chess';
import {START_FEN,replayPieces,ReviewControls} from './ChessReview';
vi.mock('./RoomGame',()=>({default:()=>null,Dialog:({children})=><div role="dialog">{children}</div>}));
afterEach(()=>{cleanup();vi.unstubAllGlobals();vi.useRealTimers();});
const moves=[{from:'e2',to:'e4',piece:'P',san:'e4'},{from:'e7',to:'e5',piece:'p',san:'e5'}];
const base=()=>({root_fen:START_FEN,fen:'rnbqkbnr/pppp1ppp/8/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 0 2',moves,action_sequence:3,match_token:'test',you:'1',current_turn:'1',state:'PLAYING',colors:{1:'white',2:'black'},players:[{id:'1',name:'You'},{id:'2',name:'Other'}],clocks:{1:300,2:270},server_now:42,legal_moves:['g1f3'],rated:true});
const prev=()=>screen.getByRole('button',{name:'View previous chess move'}),next=()=>screen.getByRole('button',{name:'View next chess move'});
const square=name=>document.querySelector(`[data-chess-square="${name}"]`);
it('bounds initial Previous/Next and offers no replacement move suggestions',()=>{
 render(<ChessBoard state={{...base(),fen:START_FEN,moves:[]}} mp={{connected:true,sendAction:vi.fn()}}/>);
 expect(prev()).toBeDisabled();expect(next()).toBeDisabled();
 expect(screen.queryByRole('button',{name:/^Move to /})).toBeNull();expect(screen.queryByRole('button',{name:'Cancel selection'})).toBeNull();
});
it.each([false,true])('browses human/AI history without moves, AI actions or state/clock changes (AI=%s)',ai=>{
 const value=base();if(ai){value.rated=false;value.players[1].is_bot=true;}
 const original=JSON.stringify(value),sendAction=vi.fn();
 render(<ChessBoard state={value} mp={{connected:true,sendAction}}/>);
 expect(next()).toBeDisabled();fireEvent.click(prev());
 expect(square('e7')).toHaveAttribute('aria-label','e7, black pawn');expect(square('e4')).toHaveAttribute('aria-label','e4, white pawn');
 fireEvent.click(prev());expect(prev()).toBeDisabled();expect(square('e2')).toHaveAttribute('aria-label','e2, white pawn');
 fireEvent.click(square('g1'));fireEvent.click(square('f3'));fireEvent.keyDown(square('g1'),{key:'Enter'});fireEvent.click(square('g1'),{detail:0});
 expect(square('g1')).toHaveAttribute('aria-pressed','false');expect(document.querySelector('.chess-target')).toBeNull();expect(sendAction).not.toHaveBeenCalled();
 expect(screen.getByLabelText('white clock')).toHaveTextContent('5:00');expect(screen.getByLabelText('black clock')).toHaveTextContent('4:30');
 expect(JSON.stringify(value)).toBe(original);
 fireEvent.click(next());fireEvent.click(next());expect(next()).toBeDisabled();expect(document.querySelector('.chess-board')).toHaveAttribute('data-history','false');
 fireEvent.click(square('g1'));fireEvent.click(square('f3'));expect(sendAction).toHaveBeenCalledExactlyOnceWith('MOVE',{from:'g1',to:'f3',promotion:''});
});
it('blocks pointer drag in history, cancels selections and restores direct play with Return to live',()=>{
 vi.stubGlobal('PointerEvent',MouseEvent);const sendAction=vi.fn();render(<ChessBoard state={base()} mp={{connected:true,sendAction}}/>);
 fireEvent.click(square('g1'));fireEvent.click(prev());const piece=square('g1');
 fireEvent.pointerDown(piece,{button:0,clientX:100,clientY:300});fireEvent.pointerMove(piece,{clientX:120,clientY:200});fireEvent.pointerUp(piece,{clientX:120,clientY:200});
 expect(document.querySelector('[data-drag-ghost]')).toBeNull();expect(sendAction).not.toHaveBeenCalled();
 fireEvent.click(screen.getByRole('button',{name:'Return to current chess position'}));fireEvent.click(square('g1'));fireEvent.click(square('f3'));
 expect(sendAction).toHaveBeenCalledExactlyOnceWith('MOVE',{from:'g1',to:'f3',promotion:''});
});
it('keeps the viewed position on incoming moves, updates totals and retains history after completion',()=>{
 const sendAction=vi.fn(),value=base(),view=render(<ChessBoard state={value} mp={{connected:true,sendAction}}/>);
 fireEvent.click(prev());expect(document.querySelector('.chess-board')).toHaveAttribute('data-history','true');
 const third={from:'g1',to:'f3',piece:'N',san:'Nf3'},updated={...value,action_sequence:4,moves:[...moves,third],fen:'rnbqkbnr/pppp1ppp/8/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R b KQkq - 1 2',current_turn:'2'};
 view.rerender(<ChessBoard state={updated} mp={{connected:true,sendAction}}/>);
 expect(screen.getByText('Move 1 / 3')).toBeVisible();expect(screen.getByText('New move available')).toBeVisible();expect(square('g1')).toHaveAttribute('aria-label','g1, white knight');
 view.rerender(<ChessBoard state={{...updated,state:'FINISHED',result_reason:'resignation'}} mp={{connected:true,sendAction}}/>);
 expect(screen.getByText('Move 1 / 3')).toBeVisible();fireEvent.click(next());fireEvent.click(next());
 expect(square('f3')).toHaveAttribute('aria-label','f3, white knight');expect(next()).toBeDisabled();expect(sendAction).not.toHaveBeenCalled();
});
it('preserves history through reconnect but resets for a new match',()=>{
 const value=base(),sendAction=vi.fn(),view=render(<ChessBoard state={value} mp={{connected:true,sendAction}}/>);fireEvent.click(prev());
 view.rerender(<ChessBoard state={value} mp={{connected:false,sendAction}}/>);view.rerender(<ChessBoard state={value} mp={{connected:true,sendAction}}/>);expect(screen.getByText('Move 1 / 2')).toBeVisible();
 view.rerender(<ChessBoard state={{...value,match_token:'new'}} mp={{connected:true,sendAction}}/>);expect(next()).toBeDisabled();expect(sendAction).not.toHaveBeenCalled();
});
it('keeps the live clock ticking rather than resetting it when browsing',()=>{
 vi.useFakeTimers();let now=0;const clock=vi.spyOn(performance,'now').mockImplementation(()=>now);
 const value=base(),sendAction=vi.fn();render(<ChessBoard state={value} mp={{connected:true,sendAction}}/>);
 act(()=>{now=1000;vi.advanceTimersByTime(1000);});expect(screen.getByLabelText('white clock')).toHaveTextContent('4:59');
 fireEvent.click(prev());act(()=>{now=2000;vi.advanceTimersByTime(1000);});expect(screen.getByLabelText('white clock')).toHaveTextContent('4:58');
 expect(value.clocks).toEqual({1:300,2:270});expect(sendAction).not.toHaveBeenCalled();clock.mockRestore();
});
it.each(['checkmate','stalemate','resignation','agreement'])('supports finished %s review without submissions',reason=>{
 const sendAction=vi.fn();render(<ChessBoard state={{...base(),state:'FINISHED',result_reason:reason}} mp={{connected:true,sendAction}}/>);
 fireEvent.click(prev());fireEvent.click(prev());expect(prev()).toBeDisabled();fireEvent.click(next());fireEvent.click(next());expect(next()).toBeDisabled();expect(sendAction).not.toHaveBeenCalled();
});
it('uses recorded SAN for historical check and exposes move metadata',()=>{
 const value={...base(),root_fen:'4k3/8/8/8/8/8/4R3/4K3 w - - 0 1',fen:'3k4/4R3/8/8/8/8/8/4K3 w - - 1 2',moves:[{from:'e2',to:'e7',piece:'R',san:'Re7+'},{from:'e8',to:'d8',piece:'k',san:'Kd8'}]};
 render(<ChessBoard state={value} mp={{connected:true,sendAction:vi.fn()}}/>);fireEvent.click(prev());expect(square('e8')).toHaveClass('in-check');expect(screen.getByText(/1\. Re7\+ · White · e2–e7/)).toBeVisible();
});
it.each([
 [{e4:'P',d5:'p'},[{from:'e4',to:'d5',piece:'P',captured_piece:'p',captured_square:'d5'}],{d5:'P'}],
 [{e1:'K',a1:'R'},[{from:'e1',to:'c1',castling:true}],{c1:'K',d1:'R'}],
 [{e8:'k',h8:'r'},[{from:'e8',to:'g8',castling:true}],{g8:'k',f8:'r'}],
 [{e5:'P',d5:'p'},[{from:'e5',to:'d6',en_passant:true,captured_square:'d5'}],{d6:'P'}],
 [{e4:'p',d4:'P'},[{from:'e4',to:'d3',en_passant:true,captured_square:'d4'}],{d3:'p'}],
 [{a7:'P'},[{from:'a7',to:'a8',promotion:5}],{a8:'Q'}],
 [{a2:'p',b1:'R'},[{from:'a2',to:'b1',promotion:2,captured_square:'b1'}],{b1:'n'}],
])('reconstructs recorded special moves without mutating inputs', (initial,events,expected)=>{
 const frozen=JSON.stringify({initial,events});expect(replayPieces(initial,events,1)).toEqual(expected);expect(replayPieces(initial,events,0)).toEqual(initial);expect(JSON.stringify({initial,events})).toBe(frozen);
});
it('shows correct side and move number from a black-to-move custom root',()=>{
 render(<ReviewControls moves={[{from:'e8',to:'d8',san:'Kd8'}]} ply={null} rootFen="4k3/8/8/8/8/8/8/4K3 b - - 0 12" onChange={vi.fn()}/>);
 expect(screen.getByText('12… Kd8 · Black · e8–d8')).toBeVisible();
});
