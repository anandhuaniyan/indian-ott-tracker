import {BLOCK_LEVELS} from './blockCampaignLevels.js';
export const BLOCK_PROGRESS_KEY='otttracker.block-key.campaign.v1';
export const BLOCK_DIRECTIONS={up:[0,-1],right:[1,0],down:[0,1],left:[-1,0]};
const keyBit={b:1,r:2,k:4},gateBit={B:1,R:2,K:4},arrow={'^':'up','>':'right','v':'down','<':'left'};
export const KEY_NAMES={b:'Blue circle',r:'Red triangle',k:'Gold hexagon'};
export function loadBlockLevel(level){
 const width=level.rows[0].length,cells=level.rows.join('').split('');
 if(level.rows.some(r=>r.length!==width)||cells.some(c=>!'#.@GbrkBRKspPT$^>v<*'.includes(c))||cells.filter(c=>c==='@').length!==1||cells.filter(c=>c==='G').length!==1)throw Error('Invalid chamber '+level.id);
 const player=cells.indexOf('@'),blocks=[];cells.forEach((c,i)=>{if(c==='$')blocks.push(i);});
 return {level,width,height:level.rows.length,cells,start:player,initialBlocks:blocks};
}
export function initialBlockState(board){return {player:board.start,blocks:[...board.initialBlocks],keys:0,collected:[],opened:[],toggle:false,rune:false,moves:0,complete:false,events:[],message:'Reach the exit. Undo and Restart are always available.'};}
const occupiedPlate=(board,state)=>board.cells.every((c,i)=>c!=='p'||state.blocks.includes(i)||state.player===i);
export function blockGateOpen(board,state,i){const c=board.cells[i];return gateBit[c]?state.opened.includes(i):c==='T'?state.toggle:c==='P'?occupiedPlate(board,state):true;}
export function moveBlock(board,state,direction){
 if(state.complete||!BLOCK_DIRECTIONS[direction])return state;
 const [dx,dy]=BLOCK_DIRECTIONS[direction],tile=board.cells[state.player];
 if(arrow[tile]&&arrow[tile]!==direction)return {...state,message:'One-way floor: follow the arrow.',events:[]};
 const neighbor=i=>{const x=i%board.width+dx,y=Math.floor(i/board.width)+dy;return x<0||x>=board.width||y<0||y>=board.height?-1:y*board.width+x;};
 const pass=i=>i>=0&&board.cells[i]!=='#'&&(!gateBit[board.cells[i]]||(state.keys&gateBit[board.cells[i]]))&&(board.cells[i]!=='T'||state.toggle)&&(board.cells[i]!=='P'||occupiedPlate(board,state));
 const target=neighbor(state.player);if(!pass(target))return {...state,message:target>=0&&gateBit[board.cells[target]]?'Find the matching shaped key first.':'Path blocked. Try another route, Undo or Restart.',events:[]};
 const blocks=[...state.blocks],events=[],at=blocks.indexOf(target);
 if(at>=0){const beyond=neighbor(target);if(!pass(beyond)||blocks.includes(beyond)||arrow[board.cells[target]]&&arrow[board.cells[target]]!==direction)return {...state,message:'The crate cannot move that way. Crates can be pushed, not pulled.',events:[]};blocks[at]=beyond;events.push({type:'push',from:target,to:beyond});}
 const next={...state,player:target,blocks,moves:state.moves+1,collected:[...state.collected],opened:[...state.opened],events,message:'Moved '+direction+'.'};
 // A plate cannot power a bridge after its occupant steps off to cross it.
 if((board.cells[target]==='P'||at>=0&&board.cells[blocks[at]]==='P')&&!occupiedPlate(board,next))return {...state,message:'Keep every ring plate occupied with a crate before crossing.',events:[]};
 const c=board.cells[target];
 if(keyBit[c]&&!next.collected.includes(target)){next.keys|=keyBit[c];next.collected.push(target);events.push({type:'key',at:target});next.message=KEY_NAMES[c]+' key collected.';}
 if(gateBit[c]&&!next.opened.includes(target)){next.opened.push(target);events.push({type:'gate',at:target});next.message='Matching gate unlocked.';}
 if(c==='s'){next.toggle=!next.toggle;events.push({type:'switch',at:target});next.message='Striped circuit '+(next.toggle?'open.':'closed.');}
 if(c==='*'&&!next.rune){next.rune=true;events.push({type:'rune',at:target});next.message='Optional rune collected.';}
 if(c==='G'){next.complete=true;events.push({type:'complete',at:target});next.message='Level complete.';}
 return next;
}
export function blockStateKey(s){return [s.player,s.blocks.join(','),s.keys,s.collected.join(','),s.opened.join(','),+s.toggle,+s.rune].join('|');}
// Bounded validator used by tests/tooling, never run in a browser render loop.
export function solveBlockLevel(board,{rune=false,maxStates=200000}={}){
 const first=initialBlockState(board),queue=[{s:first,path:''}],seen=new Set([blockStateKey(first)]);
 for(let head=0;head<queue.length;head++){
  const {s,path}=queue[head];if(s.complete&&(!rune||s.rune))return {path,states:seen.size};
  for(const [d,letter]of [['up','U'],['right','R'],['down','D'],['left','L']]){const n=moveBlock(board,s,d);if(n.moves===s.moves)continue;const k=blockStateKey(n);if(seen.has(k))continue;if(seen.size>=maxStates)throw Error('Validator state limit '+board.level.id);seen.add(k);queue.push({s:n,path:path+letter});}
 }return null;
}
export const blockStars=(moves,par)=>moves<=par?3:moves<=par+Math.max(3,Math.ceil(par*.25))?2:1;
export function sanitizeBlockProgress(raw){
 const clean={version:1,completed:{}};if(!raw||raw.version!==1||typeof raw.completed!=='object'||!raw.completed)return clean;
 for(const level of BLOCK_LEVELS){const v=raw.completed[level.id];if(v&&Number.isInteger(v.bestMoves)&&v.bestMoves>=1&&v.bestMoves<=100000&&Number.isInteger(v.stars)&&v.stars>=1&&v.stars<=3)clean.completed[level.id]={bestMoves:v.bestMoves,stars:v.stars,rune:v.rune===true};}return clean;
}
export function readBlockProgress(storage){try{return sanitizeBlockProgress(JSON.parse((storage??globalThis.localStorage).getItem(BLOCK_PROGRESS_KEY)));}catch{return sanitizeBlockProgress(null);}}
export function saveBlockProgress(progress){try{localStorage.setItem(BLOCK_PROGRESS_KEY,JSON.stringify(sanitizeBlockProgress(progress)));return true;}catch{return false;}}
export function blockUnlocked(index,progress){return index===0||!!progress.completed[BLOCK_LEVELS[index-1]?.id];}
export function recordBlockCompletion(progress,level,state,par){const old=progress.completed[level.id];return {...progress,completed:{...progress.completed,[level.id]:{bestMoves:Math.min(old?.bestMoves??Infinity,state.moves),stars:Math.max(old?.stars??0,blockStars(state.moves,par)),rune:!!old?.rune||state.rune}}};}
