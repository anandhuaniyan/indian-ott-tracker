export const SNAKE_STORAGE='otttracker.snake.challenges.v1';
const cells=(x,y,n,dx=1,dy=0)=>Array.from({length:n},(_,i)=>(y+i*dy)*16+x+i*dx);
export const SNAKE_ARENAS=[
 {id:'classic',name:'Classic Grid',difficulty:'Beginner',accent:'#c8e89a',floor:'#b8ca91',walls:[],motif:'grid',description:'Open training floor. Learn the rhythm of a growing serpent.'},
 {id:'neon',name:'Neon Circuit',difficulty:'Intermediate',accent:'#6ee7ed',floor:'#142e39',walls:[...cells(6,5,6,0,1),...cells(10,5,3,0,1)],motif:'circuit',description:'Circuit rails divide the centre; wide outer lanes reward planning.'},
 {id:'garden',name:'Garden Maze',difficulty:'Intermediate',accent:'#bce5a4',floor:'#284436',walls:[...cells(6,5,4),...cells(6,6,6,0,1),...cells(7,11,3)],motif:'hedge',description:'Living hedges form a sheltered courtyard and narrow entrances.'},
 {id:'industrial',name:'Industrial Zone',difficulty:'Advanced',accent:'#ffce83',floor:'#303a45',walls:[...cells(7,10,4),...cells(7,11,4),...cells(7,12,4)],motif:'steel',patrol:cells(6,6,5),description:'Riveted machinery and a clockwork patrol. Cross only after its warning.'},
 {id:'frost',name:'Frost Grid',difficulty:'Advanced',accent:'#c3e9ff',floor:'#25495d',walls:[...cells(6,4,4,1,1),...cells(6,11,4)],motif:'ice',description:'Faceted ice barriers frame a fast precision course. Normal steering physics.'},
 {id:'void',name:'Void Arena',difficulty:'Expert',accent:'#d7bdff',floor:'#24213e',walls:[...cells(6,10,4),...cells(6,11,4)],motif:'void',patrol:cells(6,6,5),portals:[141,45],description:'Paired A portals preserve heading; a warned patrol guards the inner orbit.'},
];
const ring='RRRRUUUUULLLLLLLLLLDDDDDDDDDDRRRRRRRRRRUUUUU';
const orbit='RRRRRRDDDDDDDDDDLLLLLLLLLLLLUUUUUUUUUURRRRRRRRRR';
const challenge=(id,title,arena,difficulty,description,goal,options={})=>({id,title,arena,difficulty,description,objective:description,goal,failureCondition:'Wall, self, barrier or unshielded patrol collision; time limit. Star expiry and route limits apply where specified.',par:18,limit:60,speed:.22,foodSteps:[4,9,14,19,24,29,34],foodTypes:['normal'],solution:arena==='void'?orbit:ring,mechanics:['food','walls'],...options});
export const SNAKE_CHALLENGES=[
 challenge('first-growth','First Growth','classic','Beginner','Reach length 10. Keep the outer lane clear.',{length:10}),
 challenge('hungry-run','Hungry Run','classic','Beginner','Collect 5 foods on a full lap.',{foods:5},{foodSteps:[4,14,24,34,40],par:11}),
 challenge('quick-bite','Quick Bite','classic','Beginner','Collect 4 foods within 9 seconds.',{foods:4},{foodSteps:[4,9,19,29],limit:9,par:7}),
 challenge('clean-path','Clean Path','neon','Beginner','Earn 200 unranked points around the circuit rails.',{score:200},{foodSteps:[4,14,24,34]}),
 challenge('golden-hunt','Golden Hunt','neon','Intermediate','Collect 3 stars before their 8-second lifetimes expire.',{gold:3},{foodSteps:[4,14,24],foodTypes:['gold'],mechanics:['gold','walls']}),
 challenge('narrow-passage','Narrow Passage','garden','Intermediate','Collect 5 foods through the inner hedge passage.',{foods:5},{solution:'DDLLUUUURRRRDDDDDDDLLLLLLLLUUUUUUUUUURRRRRRRRRRDDDDD',foodSteps:[2,4,8,12,19],par:5}),
 challenge('combo-keeper','Combo Keeper','neon','Intermediate','Build a ×4 combo: each diamond within 3 seconds.',{combo:4},{foodSteps:[4,9,14,19],foodTypes:['combo'],mechanics:['combo','walls'],par:5}),
 challenge('shield-runner','Shield Runner','industrial','Intermediate','Collect 4 foods with your shield still unused.',{foods:4,retainShield:true},{shield:30,foodSteps:[4,14,24,34],foodTypes:['shield','normal','normal','normal'],mechanics:['shield','hazard','walls']}),
 challenge('portal-circuit','Portal Circuit','void','Advanced','Use both A gates and collect 4 foods.',{foods:4,portals:2},{foodSteps:[6,16,28,47],mechanics:['portal','hazard','walls']}),
 challenge('hazard-watch','Hazard Watch','industrial','Advanced','Survive the clockwork patrol for 12 seconds.',{survive:12},{limit:30,solution:ring+'UUUUULLLLLLLLLLDDDDDDDDDDRRRRRRRRRRUUUUU',foodSteps:[4,24],mechanics:['hazard','walls'],par:12}),
 challenge('speed-trial','Speed Trial','frost','Advanced','Reach length 9 at a fast starting pace.',{length:9},{speed:.14,foodSteps:[4,9,14,19,24,29],par:5}),
 challenge('arena-sweep','Arena Sweep','garden','Advanced','Sweep 6 marked foods around the courtyard in order.',{foods:6},{foodSteps:[4,9,19,29,34,39],par:10}),
 challenge('void-runner','Void Runner','void','Expert','Survive 10 seconds in the portal orbit.',{survive:10,portals:1},{speed:.17,solution:orbit+'RRDDDDLLLLLLLLLLLLUUUUUUUUUURRRRRRRRRR',foodSteps:[6,28],limit:25,mechanics:['portal','hazard','walls'],par:10}),
 challenge('perfect-route','Perfect Route','frost','Expert','Collect 4 foods in at most 34 moves and 6 seconds.',{foods:4,maxMoves:34},{speed:.16,foodSteps:[4,14,24,34],limit:6,par:5.5}),
 challenge('apex-serpent','Apex Serpent','void','Expert','Use both gates, collect 2 stars and a slow-time pickup.',{gold:2,portals:2,slowPickups:1},{speed:.15,foodSteps:[6,16,28,47],foodTypes:['gold','slow','combo','gold'],shield:25,par:10,mechanics:['portal','hazard','gold','slow','combo','shield','walls']}),
];
export const SNAKE_KEY_DIR={R:'right',U:'up',L:'left',D:'down'};
export function routeCells(challenge){let cell=137;const arena=SNAKE_ARENAS.find(a=>a.id===challenge.arena);return [...challenge.solution].map(d=>{const [dx,dy]={R:[1,0],L:[-1,0],U:[0,-1],D:[0,1]}[d];cell+=dx+dy*16;if(arena.portals?.includes(cell))cell=arena.portals.find(p=>p!==cell);return cell;});}
export function readSnakeProgress(storage){try{const value=JSON.parse((storage??globalThis.localStorage)?.getItem(SNAKE_STORAGE)||'null');if(value?.version!==1)return {version:1,completed:{}};const completed={};for(const c of SNAKE_CHALLENGES){const r=value.completed?.[c.id];if(r&&Number.isFinite(r.seconds)&&r.seconds>=0&&Number.isInteger(r.medal)&&r.medal>=1&&r.medal<=3&&Number.isFinite(r.score)&&r.score>=0)completed[c.id]={seconds:r.seconds,score:r.score,medal:r.medal};}return {version:1,completed};}catch{return {version:1,completed:{}};}}
export function saveSnakeProgress(progress,storage){try{(storage??globalThis.localStorage).setItem(SNAKE_STORAGE,JSON.stringify(progress));return true;}catch{return false;}}
export function snakeUnlocked(index,progress){return index===0||!!progress.completed[SNAKE_CHALLENGES[index-1]?.id];}
export function recordSnakeCompletion(progress,m){const medal=m.time<=m.challenge.par+1e-7?3:m.time<=m.challenge.par*1.4+1e-7?2:1,old=progress.completed[m.challenge.id];return {version:1,completed:{...progress.completed,[m.challenge.id]:{seconds:Math.min(old?.seconds??Infinity,m.time),score:Math.max(old?.score??0,m.score),medal:Math.max(old?.medal??0,medal)}}};}
