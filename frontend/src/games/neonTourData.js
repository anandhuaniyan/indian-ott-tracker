// Original authored track phrases. Bits 1/2/4 block left/centre/right.
// Collision rows are separated in distance; moving rows commit to the warned
// destination before contact. No solid row is allowed to close all three lanes.
const phrases = [
 ['single-left','Single blocker',[1,1,1]], ['single-centre','Centre trap',[2,2,2]],
 ['single-right','Single blocker',[4,4,4]], ['double-left','Double blocker',[3,3,3]],
 ['double-right','Double blocker',[6,6,6]], ['side-walls','Centre passage',[5,5,5]],
 ['alternator','Alternating edges',[1,4,1,4]], ['mirror-alternator','Alternating edges',[4,1,4,1]],
 ['opening-left','Opening gate',[3,1,0,4]], ['opening-right','Opening gate',[6,4,0,1]],
 ['closing-left','Closing gate',[0,1,3,2]], ['closing-right','Closing gate',[0,4,6,2]],
 ['stagger-east','Staggered walls',[1,2,4,6]], ['stagger-west','Staggered walls',[4,2,1,3]],
 ['zig-zag','Zig-zag',[3,6,3,6]], ['reverse-zig','Zig-zag',[6,3,6,3]],
 ['delayed-east','Delayed safe lane',[1,1,2,6]], ['delayed-west','Delayed safe lane',[4,4,2,3]],
 ['sweeper-east','Moving barrier',[1,2,4,2],'move'], ['sweeper-west','Moving barrier',[4,2,1,2],'move'],
 ['risk-east','Collectible risk',[2,1,2,4],'risk'], ['risk-west','Collectible risk',[2,4,2,1],'risk'],
 ['pulse-corridor','Pulse zone',[3,2,6,2],'pulse'], ['pulse-gate','Pulse zone',[5,1,5,4],'pulse'],
 ['centre-release','Centre trap',[5,2,0,3]], ['centre-return','Centre trap',[2,5,2,0]],
 ['split-open','Opening gate',[5,4,0,1,5]], ['split-close','Closing gate',[0,4,5,1,3]],
 ['ladder-east','Staggered walls',[1,3,2,6,4]], ['ladder-west','Staggered walls',[4,6,2,3,1]],
 ['sweep-gate','Moving gate',[3,2,6,4,5],'move'], ['sweep-open','Moving gate',[6,2,3,1,0],'move'],
 ['crystal-cove','Collectible risk',[1,5,4,2,1],'risk'], ['crystal-arc','Collectible risk',[4,5,1,2,4],'risk'],
 ['pulse-stairs','Pulse zone',[1,3,6,4,2],'pulse'], ['pulse-return','Pulse zone',[4,6,3,1,2],'pulse'],
 ['expert-weave','Expert mix',[3,5,6,2,1,4],'move'], ['expert-reflect','Expert mix',[6,5,3,2,4,1],'move'],
 ['final-east','Expert mix',[1,6,5,3,4,2],'risk'], ['final-west','Expert mix',[4,3,5,6,1,2],'pulse'],
];
export const NEON_PATTERNS = phrases.map(([id,name,masks,kind='static'],index)=>({
 id,name,category:name,tier:Math.min(4,1+Math.floor(index/10)),
 rows:masks.map((blocked,i)=>({blocked,move:kind==='move'&&blocked!==0&&i%2===1,
  pickup:kind==='risk'&&i%2===0?'crystal':kind==='pulse'?'orb':'shard'})),
}));
export const NEON_ZONES = [
 {id:'core',name:'Neon Core',accent:'#7debf5',secondary:'#c58bf6',sky:'#11132e',motif:'skyline',description:'City fins, illuminated rails and open arcade lanes.'},
 {id:'tunnel',name:'Cyber Tunnel',accent:'#a7b6ff',secondary:'#67e2d1',sky:'#0c152c',motif:'arches',description:'Nested structural arches and segmented tunnel ribs.'},
 {id:'district',name:'Pulse District',accent:'#ffb5de',secondary:'#f8d581',sky:'#23152c',motif:'billboards',description:'Signal towers, waveform signs and pulse pylons.'},
 {id:'plasma',name:'Plasma Highway',accent:'#ffc58d',secondary:'#f5a5ef',sky:'#231b27',motif:'conduits',description:'Suspended energy conduits and heat-sink road panels.'},
 {id:'storm',name:'Grid Storm',accent:'#c2ef94',secondary:'#92c7ff',sky:'#111f29',motif:'lattice',description:'Geometric lattice towers and grounded warning circuitry.'},
 {id:'midnight',name:'Midnight Circuit',accent:'#b9a6ff',secondary:'#8cf0ed',sky:'#101224',motif:'orbits',description:'Orbital rings, star clusters and precision circuit gates.'},
];
const task=(id,title,zone,difficulty,rows,speed,goal,extra={})=>({id,title,zone,difficulty,rows,speed,goal,
 gap:48,lead:72,limit:90,par:(72+48*(rows+1))/speed*1.15,
 objective:goal.text,failure:'Crash, time limit, or unmet objective at the finish line.',...extra});
export const NEON_STAGES = [
 task('tour-01','First Light','core','Beginner',8,32,{distance:480,text:'Cross the finish line. Learn one-lane steering.'},{patterns:['single-left','single-right']}),
 task('tour-02','Rail School','core','Beginner',10,34,{shards:6,text:'Collect 6 shards and finish.'},{patterns:['single-centre','single-left']}),
 task('tour-03','Alternating Current','tunnel','Beginner',12,36,{distance:600,text:'Read the alternating edges and finish.'},{patterns:['alternator','opening-left']}),
 task('tour-04','Crystal Windows','tunnel','Intermediate',14,38,{crystals:3,text:'Collect 3 core crystals and finish.'},{patterns:['risk-east','risk-west']}),
 task('tour-05','Pulse District','district','Intermediate',14,40,{streak:4,text:'Reach a ×4 pickup streak and finish.'},{patterns:['pulse-gate','centre-release']}),
 task('tour-06','Sweeper Signals','district','Intermediate',16,42,{moving:3,text:'Pass 3 warned moving barriers and finish.'},{patterns:['sweeper-east','sweeper-west']}),
 task('tour-07','Shield Workshop','plasma','Advanced',16,44,{shieldUses:1,text:'Use one shield on a striped barrier and finish.'},{patterns:['double-left','stagger-east'],shieldPickup:true}),
 task('tour-08','Slow the Signal','plasma','Advanced',18,46,{pulse:1,text:'Charge with 3 orbs; activate Slow Pulse near a barrier and finish.'},{patterns:['pulse-corridor','pulse-stairs'],pulse:true}),
 task('tour-09','Velocity Window','storm','Advanced',18,58,{distance:960,text:'Finish the faster track with readable gaps.'},{patterns:['ladder-east','split-open']}),
 task('tour-10','Storm Choreography','storm','Advanced',20,56,{moving:4,text:'Pass 4 moving barriers and finish.'},{patterns:['sweep-gate','expert-reflect']}),
 task('tour-11','Core Choices','midnight','Expert',22,60,{crystals:5,text:'Collect 5 crystals through expert route choices.'},{patterns:['crystal-cove','crystal-arc']}),
 task('tour-12','Final Circuit','midnight','Expert',24,62,{crystals:2,streak:4,pulse:1,text:'Finish with 2 crystals, ×4 streak and one timed Slow Pulse.'},{patterns:['expert-weave','final-west','crystal-arc'],pulse:true,shieldPickup:true,slowPickup:true}),
];
export const NEON_CHALLENGES = [
 task('mission-01','500 Metres','core','Beginner',10,34,{distance:500,text:'Travel at least 500 metres and finish.'},{patterns:['single-left','single-right']}),
 task('mission-02','Shard Collector','core','Beginner',24,36,{shards:20,text:'Collect 20 shards before the finish line.'},{patterns:['alternator','opening-right']}),
 task('mission-03','Clean Signal','tunnel','Beginner',12,38,{missed:0,text:'Finish without missing a pickup.'},{patterns:['double-left','double-right']}),
 task('mission-04','Four on the Floor','district','Intermediate',14,40,{streak:4,text:'Reach a ×4 streak and finish.'},{patterns:['pulse-gate','closing-left']}),
 task('mission-05','Outside Line','core','Intermediate',18,38,{noCentre:true,seconds:20,text:'Avoid the centre lane for 20 seconds, then finish.'},{patterns:['single-centre','single-right'],startLane:0,outerOnly:true}),
 task('mission-06','Orb Relay','district','Intermediate',16,42,{orbs:5,text:'Collect 5 Pulse Orbs and finish.'},{patterns:['pulse-corridor','pulse-gate']}),
 task('mission-07','Sweep Reader','tunnel','Advanced',18,44,{moving:5,text:'Pass 5 moving barriers and finish.'},{patterns:['sweeper-east','sweeper-west']}),
 task('mission-08','Untouched Shield','plasma','Intermediate',14,42,{shieldIntact:true,text:'Pick up a shield and finish without consuming it.'},{patterns:['opening-left','closing-right'],shieldPickup:true}),
 task('mission-09','Pulse Timing','district','Advanced',18,46,{pulse:1,text:'Activate Slow Pulse with a barrier within 50m and finish.'},{patterns:['pulse-corridor','pulse-return'],pulse:true}),
 task('mission-10','Rare Cargo','midnight','Advanced',18,48,{crystals:5,text:'Collect 5 rare core crystals and finish.'},{patterns:['risk-east','risk-west']}),
 task('mission-11','Expert Velocity','storm','Expert',20,64,{distance:1000,text:'Reach 1000m at expert pace and finish.'},{patterns:['expert-weave','ladder-west']}),
 task('mission-12','Three Switches','core','Advanced',12,42,{switches:3,text:'Finish with at most 3 lane switches.'},{patterns:['single-centre','single-right'],outerOnly:true,startLane:0}),
 task('mission-13','Gate Gauntlet','storm','Expert',22,60,{moving:6,text:'Pass 6 moving gates and finish.'},{patterns:['sweep-gate','expert-reflect']}),
 task('mission-14','Under the Lights','plasma','Expert',20,58,{underPar:true,text:'Reach the finish line at or below par time.'},{patterns:['zig-zag','split-open']}),
 task('mission-15','Master Circuit','midnight','Expert',26,64,{crystals:3,streak:5,pulse:1,moving:4,text:'Finish with 3 crystals, ×5 streak, 4 movers and a timed Slow Pulse.'},{patterns:['expert-weave','pulse-stairs','crystal-arc'],pulse:true,shieldPickup:true,slowPickup:true}),
];
export const NEON_TASKS=[...NEON_STAGES,...NEON_CHALLENGES];
export const NEON_STORAGE='otttracker.neon-lane.progress.v1';
export function readNeonProgress(storage){try{const raw=JSON.parse((storage??globalThis.localStorage)?.getItem(NEON_STORAGE)||'null');const completed={};if(raw?.version!==1)return {version:1,completed};for(const t of NEON_TASKS){const r=raw.completed?.[t.id];if(r&&Number.isFinite(r.seconds)&&r.seconds>=0&&Number.isFinite(r.score)&&r.score>=0&&Number.isInteger(r.stars)&&r.stars>=1&&r.stars<=3)completed[t.id]={seconds:r.seconds,score:r.score,stars:r.stars};}return {version:1,completed};}catch{return {version:1,completed:{}};}}
export function saveNeonProgress(p,storage){try{(storage??globalThis.localStorage).setItem(NEON_STORAGE,JSON.stringify(p));return true;}catch{return false;}}
export function neonUnlocked(task,p){const list=task.id.startsWith('tour')?NEON_STAGES:NEON_CHALLENGES,i=list.indexOf(task);return i===0||!!p.completed[list[i-1]?.id];}
export function recordNeonProgress(p,m){const old=p.completed[m.task.id],stars=m.time<=m.task.par+1e-7?3:m.time<=m.task.par*1.4?2:1;return {version:1,completed:{...p.completed,[m.task.id]:{seconds:Math.min(old?.seconds??Infinity,m.time),score:Math.max(old?.score??0,m.score),stars:Math.max(old?.stars??0,stars)}}};}
