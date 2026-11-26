import {PixelEngine} from './puzzleEngines';
import {COLORS,line,rect} from './engine';
import {PIXEL_BY_ID,PIXEL_COLLECTION} from './pixelCollection';

export const PIXEL_PALETTE = ['#292b47',...COLORS.slice(0,4)];
let revision=0;
// Presentation-only decoration. Calls the original painting/scoring methods once.
export function enhancePixelEngine(m){
  if(m.pixelStudio)return m;
  m.pixelStudio=true;
  const reset=()=>{m.pixelRevision=++revision;m.paintFlashes=[];m.paintFeedback='Choose a numbered paint, then match its cells.';};
  reset();const load=m.load.bind(m);
  m.load=()=>{load();reset();};
  const paint=m.paintCell.bind(m);
  m.paintCell=i=>{
    const before=m.filled.size,wrong=m.mistakes;
    paint(i);
    if(m.filled.size>before){
      m.paintFlashes.push({i,time:m.time});m.paintFlashes=m.paintFlashes.slice(-12);
      m.paintFeedback=`Paint ${m.paint+1} placed · ${m.filled.size} of ${m.pattern.cells.length} cells complete`;
    }else if(m.mistakes>wrong)m.paintFeedback=`This cell needs paint ${m.pattern.cells[i]+1}. Select that number and try again.`;
  };
  const draw=m.draw.bind(m);
  m.draw=c=>{
    draw(c);const size=400/m.pattern.width,palette=m.pattern.palette||PIXEL_PALETTE;
    m.pattern.cells.forEach((v,i)=>{
      const x=40+i%m.pattern.width*size,y=100+Math.floor(i/m.pattern.width)*size;
      if(m.filled.has(i)&&(m.collectionId||m.complete))rect(c,x,y,m.complete?size:size-1,m.complete?size:size-1,palette[v],m.complete?0:1);
      if(!m.complete&&!m.filled.has(i)&&v===m.paint){c.strokeStyle='#96516b';c.lineWidth=1.5;c.strokeRect(x+2,y+2,size-5,size-5);}
    });
    if(!m.complete){const i=m.focus,x=40+i%m.pattern.width*size,y=100+Math.floor(i/m.pattern.width)*size;line(c,[[x+2,y+2],[x+size-3,y+2],[x+size-3,y+size-3],[x+2,y+size-3],[x+2,y+2]],'#ffffff',2);}
    if(!m.reducedMotion&&!m.complete)for(const flash of m.paintFlashes){const age=m.time-flash.time;if(age<0||age>.32)continue;c.save();c.globalAlpha=.45*(1-age/.32);const x=40+flash.i%m.pattern.width*size,y=100+Math.floor(flash.i/m.pattern.width)*size;rect(c,x,y,size-1,size-1,'#ffffff',1);c.restore();}
  };
  return m;
}

export class PixelCollectionEngine extends PixelEngine{
  constructor(id){super();if(typeof id==='string'&&!PIXEL_BY_ID[id])throw Error('Unknown collection pattern');this.practice=true;this.collectionId=typeof id==='string'?id:null;this.practicePattern=typeof id==='object'?id:null;this.level=this.collectionId?PIXEL_COLLECTION.findIndex(p=>p.id===id)+1:1;this.load();enhancePixelEngine(this);}
  load(){super.load();this.pattern=this.practicePattern||PIXEL_BY_ID[this.collectionId]||PIXEL_COLLECTION[0];this.complete=false;this.over=false;this.score=0;this.runSeconds=0;this.paintFlashes=[];
    this.remix={key:'pixel-art',uses:3,active:0,total:0,peak:0,reserve:null,held:false,highlight:[]};}
  paintCell(i){super.paintCell(i);this.score=0;}
  nextLevel(){throw Error('Collection selection uses its progression controller, not ranked levels');}
}

export function pixelStudioSnapshot(m){
  if(!m.pixelStudio)return null;
  return {revision:m.pixelRevision,practice:!!m.practice,collectionId:m.collectionId||null,name:m.pattern.name,tier:m.pattern.tier||(m.pattern.width>8?'Advanced':'Easy'),width:m.pattern.width,cells:m.pattern.cells,palette:m.pattern.palette||PIXEL_PALETTE,filled:m.filled.size,total:m.pattern.cells.length,selected:m.paint,focus:m.focus,needed:m.pattern.cells[m.focus]+1,corrections:m.mistakes,complete:m.complete,seconds:m.runSeconds||0,feedback:m.paintFeedback,remaining:PIXEL_PALETTE.map((_,v)=>m.pattern.cells.filter((p,i)=>p===v&&!m.filled.has(i)).length)};
}
