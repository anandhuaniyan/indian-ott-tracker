// @vitest-environment jsdom
import {it,expect,vi} from 'vitest';
import {chessCue,playChessCue,resumeChessAudio} from './chessAudio';
const base={state:'PLAYING',match_token:'x',moves:[]};
it.each([['move',{}],['capture',{captured_piece:'p'}],['castle',{castling:true}],['promotion',{promotion:5}],['check',{san:'Re7+'}],['checkmate',{san:'Qa8#'}]])('classifies the %s event from authoritative moves',(kind,move)=>{expect(chessCue(base,{...base,moves:[move]})).toBe(kind);});
it('never replays old history or unrelated matches and recognizes start/end',()=>{
 expect(chessCue(null,base)).toBeNull();expect(chessCue(base,{...base,match_token:'new',moves:[{}]})).toBeNull();expect(chessCue({...base,moves:[{}]},base)).toBeNull();
 expect(chessCue({...base,state:'LOBBY'},base)).toBe('start');expect(chessCue(base,{...base,state:'FINISHED',result_reason:'resignation'})).toBe('end');
});
it('does not play in a suspended context; original short nodes clean up',()=>{
 const ctx={state:'suspended',createOscillator:vi.fn()};playChessCue(ctx,'move');expect(ctx.createOscillator).not.toHaveBeenCalled();
 const oscillator={frequency:{setValueAtTime:vi.fn()},connect:vi.fn(),start:vi.fn(),stop:vi.fn(),disconnect:vi.fn()},gain={gain:{setValueAtTime:vi.fn(),exponentialRampToValueAtTime:vi.fn()},connect:vi.fn(),disconnect:vi.fn()};
 Object.assign(ctx,{state:'running',currentTime:0,createOscillator:vi.fn(()=>oscillator),createGain:vi.fn(()=>gain)});playChessCue(ctx,'move');expect(oscillator.stop).toHaveBeenCalledWith(.11);oscillator.onended();expect(gain.disconnect).toHaveBeenCalled();
});
it('fails closed on an unavailable audio device instead of leaving activation pending',async()=>{
 vi.useFakeTimers();try{
  const promise=resumeChessAudio({state:'suspended',resume:()=>new Promise(()=>{})},100);
  const rejected=expect(promise).rejects.toThrow('Audio unavailable');await vi.advanceTimersByTimeAsync(100);await rejected;expect(vi.getTimerCount()).toBe(0);
 }finally{vi.useRealTimers();}
});
