// Authored, deterministic trajectories. A full-cycle alignment window is measured
// at 120Hz by validateTowerPattern; no random wind or random failure is used.
export const TOWER_ENVIRONMENTS = [
 {id:'dawn',name:'City Dawn',material:'concrete',accent:'#ffc58c',sky:['#24283f','#b37d78'],motif:'sun'},
 {id:'neon',name:'Neon Night',material:'glass',accent:'#7ce7ee',sky:['#11172f','#393059'],motif:'signs'},
 {id:'skyline',name:'Skyline',material:'frost',accent:'#c5eafa',sky:['#344d71','#adc8d9'],motif:'clouds'},
 {id:'industrial',name:'Industrial Heights',material:'steel',accent:'#ffd077',sky:['#252c37','#6e6558'],motif:'cranes'},
 {id:'storm',name:'Storm Front',material:'concrete',accent:'#c0bbff',sky:['#212539','#5f6383'],motif:'rain'},
 {id:'orbital',name:'Orbital Platform',material:'energy',accent:'#adf0d2',sky:['#0c142a','#30445c'],motif:'rings'},
];
const p=(id,name,tier,profile,amplitude,period,phase=0)=>({id,name,tier,profile,amplitude,period,phase});
export const TOWER_PATTERNS = [
 p('slow-rail','Slow rail',1,'triangle',75,9),p('return-rail','Return rail',1,'triangle',90,10,.5),
 p('sunrise-arc','Sunrise arc',1,'sine',85,10),p('long-glide','Long glide',1,'sine',120,12,.25),
 p('short-glide','Short glide',1,'sine',65,8,.5),p('gentle-ease','Gentle ease',1,'ease',95,11),
 p('centre-rest','Centre rest',1,'hold',85,11),p('dawn-return','Dawn return',1,'ease',100,12,.5),
 p('steady-sweep','Steady sweep',2,'triangle',115,9),p('reverse-sweep','Reverse sweep',2,'triangle',105,8,.5),
 p('wide-arc','Wide arc',2,'sine',125,10),p('low-orbit','Low orbit',2,'sine',95,8,.25),
 p('pause-left','Pause left',2,'hold',115,10),p('pause-right','Pause right',2,'hold',115,10,.5),
 p('ease-through','Ease through',2,'ease',120,10),p('ease-return','Ease return',2,'ease',115,10,.5),
 p('double-phase','Double phase',3,'harmonic',100,11),p('counter-phase','Counter phase',3,'harmonic',105,12,.5),
 p('wind-arc','Wind arc',3,'sine',120,9,.1),p('wind-return','Wind return',3,'sine',120,9,.6),
 p('steel-rail','Steel rail',3,'triangle',130,8),p('steel-return','Steel return',3,'triangle',130,8,.5),
 p('storm-hold','Storm hold',3,'hold',125,11,.15),p('storm-ease','Storm ease',3,'ease',130,11,.2),
 p('expert-wave','Expert wave',4,'harmonic',125,12,.2),p('expert-return','Expert return',4,'harmonic',125,12,.7),
 p('orbital-pass','Orbital pass',4,'sine',135,10,.35),p('precision-rail','Precision rail',4,'triangle',130,7,.1),
 p('final-ease','Final ease',4,'ease',135,11,.1),p('final-hold','Final hold',4,'hold',130,11,.35),
];
export function towerWave(pattern,seconds){const u=((seconds/pattern.period+pattern.phase)%1+1)%1;
 if(pattern.profile==='triangle')return 1-4*Math.abs(u-.5);
 if(pattern.profile==='ease')return Math.sin(2*Math.PI*u)*(.8+.2*Math.abs(Math.sin(2*Math.PI*u)));
 if(pattern.profile==='hold'){const v=(u<.5?u:u-.5)*2;const q=Math.min(1,Math.max(0,(v-.12)/.76));return (u<.5?-1:1)*Math.cos(Math.PI*q);}
 if(pattern.profile==='harmonic')return (Math.sin(2*Math.PI*u)+.16*Math.sin(4*Math.PI*u))/1.16;
 return Math.sin(2*Math.PI*u);
}
export function validateTowerPattern(pattern){
 if(!pattern||!['triangle','sine','ease','hold','harmonic'].includes(pattern.profile)||![pattern.amplitude,pattern.period,pattern.phase].every(Number.isFinite)||pattern.amplitude<40||pattern.amplitude>135||pattern.period<7||pattern.period>14)return {valid:false,reason:'invalid authored trajectory'};
 let speed=0,window=0,best=0,prior=towerWave(pattern,0)*pattern.amplitude;
 for(let i=1;i<=Math.ceil(pattern.period*120);i++){const x=towerWave(pattern,i/120)*pattern.amplitude;speed=Math.max(speed,Math.abs(x-prior)*120);prior=x;if(Math.abs(x)<=9){window+=1/120;best=Math.max(best,window);}else window=0;}
 return {valid:speed<=100&&best>=.18,maxSpeed:speed,perfectWindow:best};
}
const task=(id,title,zone,difficulty,floors,patterns,objective,extra={})=>({id,title,zone,difficulty,floors,patterns,objective,par:floors*5+3,limit:floors*12+12,initialWidth:210,wind:0,types:['standard'],...extra});
export const TOWER_STAGES=[
 task('tour-01','First Floor','dawn',1,6,['slow-rail','sunrise-arc'],'Build six floors. Learn release, fall and settle.'),
 task('tour-02','Clean Stack','dawn',1,8,['return-rail','gentle-ease'],'Build eight floors with at least three perfect drops.',{perfect:3}),
 task('tour-03','Faster Hands','neon',2,9,['steady-sweep','reverse-sweep'],'Build nine floors through steady alternating passes.'),
 task('tour-04','Narrow Margin','neon',2,9,['low-orbit','ease-through'],'Build nine floors on a narrow foundation.',{initialWidth:120}),
 task('tour-05','Skyline Rise','skyline',2,14,['wide-arc','pause-left'],'Reach fourteen floors; keep the active block in view.'),
 task('tour-06','Wind Lesson','skyline',3,10,['wind-arc','wind-return'],'Build ten floors in forecast wind.',{wind:14,windDrops:10}),
 task('tour-07','Heavy Drop','industrial',3,10,['steel-rail','steel-return'],'Land five heavy blocks.',{types:['heavy','standard'],heavy:5}),
 task('tour-08','Precision Run','industrial',3,12,['ease-return','double-phase'],'Make a perfect streak of four.',{streak:4}),
 task('tour-09','Storm Builder','storm',3,12,['storm-hold','storm-ease'],'Build twelve storm floors with no risky landings.',{wind:-12,noRisk:true}),
 task('tour-10','High Velocity','storm',4,14,['precision-rail','expert-wave'],'Build fourteen floors through expert trajectories.'),
 task('tour-11','Mixed Materials','orbital',4,16,['counter-phase','orbital-pass'],'Build sixteen floors with four block types.',{wind:10,types:['heavy','light','narrow','lock']}),
 task('tour-12','Final Spire','orbital',4,24,['expert-return','final-ease','final-hold'],'Build twenty-four floors with six perfect drops and a four-drop streak.',{wind:-14,types:['standard','heavy','light','lock'],perfect:6,streak:4}),
];
export const TOWER_CHALLENGES=[
 task('challenge-01','Ten Floors','dawn',1,10,['slow-rail'],'Build ten floors.'),
 task('challenge-02','Triple Perfect','dawn',1,6,['short-glide'],'Make three perfect drops.',{perfect:3}),
 task('challenge-03','Sky Mark','skyline',2,18,['long-glide','dawn-return'],'Reach eighteen floors.'),
 task('challenge-04','Solid Foundations','industrial',2,10,['steady-sweep'],'Build ten floors without a risky landing.',{noRisk:true}),
 task('challenge-05','Thin Line','neon',2,10,['low-orbit','ease-through'],'Build ten narrow floors.',{initialWidth:110,types:['narrow']}),
 task('challenge-06','Wind Reader','skyline',3,10,['wind-arc'],'Land ten wind-affected drops.',{wind:16,windDrops:10}),
 task('challenge-07','Against the Clock','neon',2,10,['reverse-sweep'],'Build ten floors inside fifty-five seconds.',{limit:55,par:42}),
 task('challenge-08','Steel Five','industrial',3,8,['steel-rail'],'Land at least five heavy blocks.',{types:['heavy'],heavy:5}),
 task('challenge-09','Perfect Chain','orbital',3,8,['double-phase'],'Maintain a perfect streak of five.',{streak:5}),
 task('challenge-10','Safe Hands','dawn',2,12,['centre-rest','pause-right'],'Build twelve floors without losing width below 100.',{minWidth:100}),
 task('challenge-11','Velocity Architect','storm',4,14,['precision-rail','expert-wave'],'Clear fourteen expert passes.'),
 task('challenge-12','Only Perfect','neon',3,8,['ease-return'],'Make every landing perfect.',{onlyPerfect:true}),
 task('challenge-13','Storm Survey','storm',3,12,['storm-hold','storm-ease'],'Land twelve wind-affected blocks without risk.',{wind:-16,windDrops:12,noRisk:true}),
 task('challenge-14','Material Gauntlet','industrial',4,16,['counter-phase','orbital-pass'],'Build sixteen mixed-material floors.',{types:['heavy','light','narrow','wide','lock'],wind:12}),
 task('challenge-15','Master Architect','orbital',4,24,['expert-return','final-ease','final-hold'],'Build twenty-four floors with eight perfect drops, streak five and no risk.',{types:['heavy','light','narrow','lock'],wind:-14,perfect:8,streak:5,noRisk:true}),
];
export const TOWER_TASKS=[...TOWER_STAGES,...TOWER_CHALLENGES];
export const TOWER_PROGRESS_KEY='otttracker.tower-drop.progress.v1';
const empty=()=>({version:1,completed:{}});
export function readTowerProgress(){try{const p=JSON.parse(localStorage.getItem(TOWER_PROGRESS_KEY));if(p?.version!==1||!p.completed||typeof p.completed!=='object')return empty();const result=empty();for(const t of TOWER_TASKS){const d=p.completed[t.id];if(d&&Number.isFinite(d.seconds)&&d.seconds>=0&&Number.isFinite(d.score)&&d.score>=0&&Number.isInteger(d.stars)&&d.stars>=1&&d.stars<=3)result.completed[t.id]={seconds:d.seconds,score:d.score,stars:d.stars};}return result;}catch{return empty();}}
export function saveTowerProgress(p){try{localStorage.setItem(TOWER_PROGRESS_KEY,JSON.stringify(p));return true;}catch{return false;}}
export function towerUnlocked(t,p){const list=t.id.startsWith('tour')?TOWER_STAGES:TOWER_CHALLENGES,index=list.indexOf(t);return index===0||!!p.completed[t.id]||!!p.completed[list[index-1]?.id];}
export function recordTowerProgress(p,m){if(!m.complete)return p;const old=p.completed[m.task.id],stars=m.time<=m.task.par?3:m.time<=m.task.par*1.4?2:1;return {version:1,completed:{...p.completed,[m.task.id]:{seconds:Math.min(old?.seconds??Infinity,m.time),score:Math.max(old?.score??0,m.score),stars:Math.max(old?.stars??0,stars)}}};}
