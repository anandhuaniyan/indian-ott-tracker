// Original synthesized cues; no recordings, remote assets or engine evaluation.
export const CHESS_SOUND_KEY='ott.games.chess.sound.v1';
export async function resumeChessAudio(ctx,timeout=1200){
 let timer;
 try{
  await Promise.race([ctx.resume(),new Promise((_,reject)=>{timer=setTimeout(()=>reject(new Error('Audio unavailable')),timeout);})]);
  if(ctx.state!=='running')throw new Error('Audio unavailable');
 }finally{clearTimeout(timer);}
}
export function chessCue(previous,next){
 if(!previous||!next||previous.match_token!==next.match_token||previous.state==='LOBBY')return next?.state==='PLAYING'&&previous?.state==='LOBBY'?'start':null;
 if(previous.state!=='FINISHED'&&next.state==='FINISHED')return next.result_reason==='checkmate'?'checkmate':'end';
 const old=previous.moves||[],moves=next.moves||[];
 if(moves.length<=old.length||!old.every((m,i)=>JSON.stringify(m)===JSON.stringify(moves[i])))return null;
 const m=moves.at(-1);
 return /#$/.test(m.san||'')?'checkmate':/\+$/.test(m.san||'')?'check':m.promotion?'promotion':m.castling?'castle':m.captured_piece?'capture':'move';
}
export function playChessCue(ctx,cue){
 if(ctx?.state!=='running'||!cue)return;
 const notes={move:[240],capture:[190,285],check:[440,554],castle:[240,320],promotion:[330,440,660],start:[294,392],checkmate:[392,330,262],end:[330,262]}[cue];
 if(!notes)return;
 notes.forEach((hz,i)=>{
  const oscillator=ctx.createOscillator(),gain=ctx.createGain(),at=ctx.currentTime+i*.055;
  oscillator.type='sine';oscillator.frequency.setValueAtTime(hz,at);
  gain.gain.setValueAtTime(.0001,at);gain.gain.exponentialRampToValueAtTime(.025,at+.006);gain.gain.exponentialRampToValueAtTime(.0001,at+.1);
  oscillator.connect(gain);gain.connect(ctx.destination);oscillator.start(at);oscillator.stop(at+.11);
  oscillator.onended=()=>{oscillator.disconnect();gain.disconnect();};
 });
}
