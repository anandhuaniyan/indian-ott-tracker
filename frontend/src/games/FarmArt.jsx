import React,{memo,useId} from 'react';

// Original vector artwork. No remote assets, SVG filters, or per-frame JavaScript.
export const CropArt=memo(function CropArt({crop,stage=3}){
 const id=useId().replaceAll(':','');
 const colors=[['#ffeb99','#c5953f'],['#ffbd69','#cb612d'],['#ffe796','#cf9a31'],['#ff9da4','#b73f57']][crop];
 return <svg className={`farm-crop-art farm-stage-${stage}`} viewBox="0 0 120 100" aria-hidden="true" focusable="false">
  <defs><linearGradient id={id} x2=".8" y2="1"><stop stopColor={colors[0]}/><stop offset="1" stopColor={colors[1]}/></linearGradient></defs>
  <ellipse cx="60" cy="87" rx="39" ry="7" fill="#231d15" opacity=".25"/>
  {stage===0?<g><ellipse cx="60" cy="82" rx="8" ry="4" fill="#d5b575"/><path d="M60 81V69Q46 60 44 70Q47 79 60 76Q74 63 78 70Q75 79 60 77" fill="#90bd6b" stroke="#466a39" strokeWidth="2"/></g>:<g className="farm-crop-body">
   <path d="M60 84V28" stroke="#53733b" strokeWidth="5" strokeLinecap="round"/>
   <path d="M60 69Q26 47 23 63Q34 80 60 75M60 54Q91 31 95 47Q84 64 60 63" fill="#6c9a4d" stroke="#3e652f" strokeWidth="2"/>
   {stage>1&&(crop===0?<g fill={`url(#${id})`} stroke="#a27830" strokeWidth="1.5">{[0,1,2,3,4,5].map(i=><ellipse key={i} cx={i%2?67:53} cy={23+i*7} rx="7" ry="10" transform={`rotate(${i%2?30:-30} ${i%2?67:53} ${23+i*7})`}/>)}</g>:crop===1?<g><path d="M44 43Q60 33 76 43L60 86Z" fill={`url(#${id})`} stroke="#99532c" strokeWidth="2"/><path d="M46 50L58 52M54 65L67 63" stroke="#bb652f" strokeWidth="2"/><path d="M60 42Q35 6 39 26Q39 37 60 42Q59 8 66 14Q74 26 60 42Q86 12 83 29Q80 37 60 42" fill="#83ac55" stroke="#416d32" strokeWidth="2"/></g>:crop===2?<g><ellipse cx="60" cy="46" rx="15" ry="28" fill={`url(#${id})`} stroke="#a47c34" strokeWidth="2"/>{[31,40,49,58].map(y=><path key={y} d={`M49 ${y}H71`} stroke="#bf902d" strokeWidth="2"/>)}<path d="M58 78Q22 52 31 39Q54 57 58 78M62 78Q93 47 88 35Q68 51 62 78" fill="#75964a" stroke="#46642d" strokeWidth="2"/></g>:<g><path d="M36 44Q60 24 84 44Q82 69 60 82Q38 68 36 44Z" fill={`url(#${id})`} stroke="#96384a" strokeWidth="2"/><path d="M38 41L51 30L61 38L71 30L82 42L66 47L60 41L51 48Z" fill="#7b9d45" stroke="#4a6b30" strokeWidth="2"/>{[[48,49],[66,52],[55,61],[70,64],[59,72]].map(([x,y])=><ellipse key={`${x}-${y}`} cx={x} cy={y} rx="1.7" ry="2.8" fill="#ffe5a1"/>)}</g>)}
  </g>}
 </svg>;
});
export function FarmIcon({kind}){
 const paths={water:'M12 3C9 8 5 11 5 15a7 7 0 0 0 14 0c0-4-4-7-7-12ZM8 15q0 4 4 4',coin:'M20 12a8 8 0 1 1-16 0 8 8 0 0 1 16 0ZM14 8h-3a2 2 0 0 0 0 4h2a2 2 0 0 1 0 4h-3M12 6v12',sun:'M16 12a4 4 0 1 1-8 0 4 4 0 0 1 8 0ZM12 2v2M12 20v2M2 12h2M20 12h2M5 5l2 2M17 17l2 2M5 19l2-2M17 7l2-2',leaf:'M5 19C0 5 12 3 20 4c0 9-3 17-15 15ZM5 19l10-10',check:'m5 12 4 4L19 6'};
 return <svg className="farm-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d={paths[kind]||paths.leaf} fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round"/></svg>;
}
export function FarmScenery({irrigation}){
 return <svg className="farm-landscape" viewBox="0 0 600 155" aria-hidden="true" focusable="false">
  <path d="M0 61Q100 0 204 55Q314-20 450 42Q520 14 600 50V155H0Z" fill="#628866"/><path d="M0 80Q132 25 270 78Q390 20 600 69V155H0Z" fill="#83a06b"/><circle cx="448" cy="30" r="20" fill="#ffde90"/><path d="M0 130Q155 112 287 140T600 131V155H0Z" fill="#668454"/>
  <g stroke="#3d613f" strokeWidth="3"><path d="M62 116V73M505 119V66"/><g fill="#355d42"><circle cx="61" cy="66" r="29"/><circle cx="82" cy="75" r="18"/><circle cx="506" cy="63" r="26"/><circle cx="524" cy="78" r="21"/></g><g fill="#597c4c" stroke="none"><circle cx="52" cy="58" r="17"/><circle cx="496" cy="53" r="16"/></g></g>
  <ellipse cx="401" cy="127" rx="66" ry="15" fill="#457c85" stroke="#b1bea0" strokeWidth="5"/><path d="M369 123q12-6 23 0m9 7q17-5 36-1" fill="none" stroke="#a5d2cd" strokeWidth="2"/>
  <g><path d="M132 49H278V121H132Z" fill="#ba7050" stroke="#764b3d" strokeWidth="3"/><path d="M118 52L205 10L293 52Z" fill="#53594d" stroke="#354c40" strokeWidth="4"/><path d="M133 47L205 17L277 47" fill="none" stroke="#909374" strokeWidth="3"/><path d="M186 73h38v48h-38Z" fill="#694d3c" stroke="#f1d2a0" strokeWidth="3"/><path d="M189 77l31 41m0-41-31 41" stroke="#e7c392" strokeWidth="2"/><path d="M150 65h21v22h-21Zm90 0h21v22h-21Z" fill="#d9be85" stroke="#78543f" strokeWidth="3"/><rect x="188" y="42" width="35" height="16" rx="3" fill="#edd4a2"/></g>
  <g stroke="#dbcd9e" strokeWidth="4"><path d="M15 133H329M15 143H329"/>{[20,58,96,134,172,210,248,286,324].map(x=><path key={x} d={`M${x} 123v29`}/>)}</g>
  {irrigation&&<g><path d="M340 120v-19h40v19m-20-19V87" stroke="#b7d6c8" strokeWidth="4" fill="none"/><path d="M350 87h20" stroke="#cbdbe4" strokeWidth="5"/><circle cx="360" cy="94" r="4" fill="#71b6cf"/></g>}
 </svg>;
}
