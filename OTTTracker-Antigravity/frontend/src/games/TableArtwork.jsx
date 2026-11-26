import React, {useId} from "react";

// Original, code-native tabletop artwork. All numbers and rules remain in HTML
// accessible names; these illustrations are deliberately decorative.
export function SuitGlyph({suit,className=""}) {
  const paths={Hearts:"M16 28C12 24 2 17 2 10 2 1 13 0 16 8 19 0 30 1 30 10 30 17 20 24 16 28Z",Diamonds:"M16 2 29 16 16 30 3 16Z",Clubs:"M12 19C0 24-1 10 10 11 3-3 29-3 22 11 33 10 32 24 20 19L23 30H9Z",Spades:"M16 1C11 8 1 12 2 20 3 27 12 27 15 21L10 31H22L17 21C20 27 29 27 30 20 31 12 21 8 16 1Z"};
  return <svg className={`mp-suit-glyph ${className}`} viewBox="0 0 32 32" aria-hidden="true" focusable="false"><path d={paths[suit] || paths.Spades} fill="currentColor"/></svg>;
}

function ActionSeal({value}) {
  if(value.includes("Shield")) return <><path d="m60 57 27 11v21c0 21-27 35-27 35S33 110 33 89V68Z" fill="currentColor"/><path d="m47 89 9 10 18-25" stroke="#132335" strokeWidth="6" fill="none"/></>;
  if(value==="Mirror") return <><path d="M34 62h21v59H34ZM65 62h21v59H65Z" fill="currentColor"/><path d="m37 80 12-12m23 43 9-10" stroke="#152b42" strokeWidth="3"/><path d="M22 92h8m60 0h8" stroke="currentColor" strokeWidth="3"/></>;
  if(value==="Swap Hands") return <><path d="M29 78h60L76 63M91 106H31l13 15M88 78 76 91M32 106l12-13" fill="none" stroke="currentColor" strokeWidth="7" strokeLinecap="round" strokeLinejoin="round"/><path d="M38 49h27v15M80 139H53v-15" stroke="currentColor" strokeWidth="2" fill="none" opacity=".45"/></>;
  if(value.includes("Skip")) return <><circle cx="60" cy="91" r="27" fill="none" stroke="currentColor" strokeWidth="7"/><path d="m42 72 37 38" stroke="currentColor" strokeWidth="7"/></>;
  if(value.includes("Reverse")||value==="NO-U") return <><path d="M34 83a27 27 0 0 1 46-15l8 9M88 60v18H70M86 99a27 27 0 0 1-46 15l-8-9M32 122v-18h18" fill="none" stroke="currentColor" strokeWidth="6" strokeLinecap="round" strokeLinejoin="round"/>{value.includes("Draw")&&<text x="60" y="100" textAnchor="middle" fontSize="19" fontWeight="900" fill="currentColor">+2</text>}</>;
  if(value.includes("Draw")) return <><rect x="37" y="66" width="39" height="48" rx="5" fill="none" stroke="currentColor" strokeWidth="4" transform="rotate(-12 57 90)"/><rect x="47" y="68" width="39" height="48" rx="5" fill="currentColor"/><text x="66" y="99" textAnchor="middle" fontSize="24" fontWeight="900" fill="#142839">{value.includes("Four")?"+4":"+2"}</text></>;
  return <><path d="m60 56 9 26 28 9-28 10-9 26-9-26-28-10 28-9Z" fill="currentColor"/><path d="M60 44v7m0 79v7M14 91h7m78 0h7" stroke="currentColor" strokeWidth="2"/></>;
}

export function CardFace({card}) {
  const id=useId(), numeric=/^\d+$/.test(card.value), words=card.value.split(" ");
  const caption=words.length>2?[words.slice(0,-2).join(" "),words.slice(-2).join(" ")]:[card.value];
  return <svg className="mp-card-face" viewBox="0 0 120 180" aria-hidden="true" focusable="false">
    <defs><linearGradient id={`${id}-face`} x1="0" y1="0" x2="1" y2="1"><stop stopColor="var(--card-light)"/><stop offset=".45" stopColor="var(--card-base)"/><stop offset="1" stopColor="var(--card-dark)"/></linearGradient><linearGradient id={`${id}-foil`} x1="0" y1="0" x2="1" y2="1"><stop stopColor="#fff8dc"/><stop offset=".45" stopColor="#e9c879"/><stop offset=".7" stopColor="#aa773d"/><stop offset="1" stopColor="#ffe9ad"/></linearGradient></defs>
    <rect x="1" y="1" width="118" height="178" rx="13" fill="#e9e1cc"/>
    <rect className="mp-card-paper" x="5" y="5" width="110" height="170" rx="10" fill="#fff9ec"/>
    <rect x="9" y="9" width="102" height="162" rx="7" fill="none" stroke="#c4ab79" strokeWidth=".7"/>
    <rect className="mp-card-colour-field" x="23" y="36" width="74" height="109" rx="28" fill={`url(#${id}-face)`}/>
    <path d="M29 48v80M92 52v74" stroke="#fff" strokeWidth=".8" opacity=".18"/>
    <ellipse cx="60" cy="91" rx="32" ry="44" fill="#fff9ec"/>
    <ellipse cx="60" cy="91" rx="29" ry="41" fill="none" stroke={`url(#${id}-foil)`} strokeWidth=".8"/>
    {card.color==="Wild"&&<g opacity=".8"><path d="m60 43 42 48H60Z" fill="#3f9bd3"/><path d="m102 91-42 48V91Z" fill="#48b588"/><path d="m60 139-42-48h42Z" fill="#f1be4d"/><path d="m18 91 42-48v48Z" fill="#db6579"/></g>}
    <g fill="var(--card-dark)" color="var(--card-dark)" className="mp-card-face-symbol">{numeric?<text className="mp-card-numeral" x="60" y="113" textAnchor="middle" fontFamily="Georgia,serif" fontSize="70" fontWeight="700">{card.value}</text>:<ActionSeal value={card.value}/>}</g>
    <g className="mp-card-indices" fill="var(--card-dark)" fontFamily="Georgia,serif" fontWeight="700" fontSize={numeric?"22":"12"}><text x="14" y="29">{numeric?card.value:card.value.includes("Draw")?card.value.includes("Four")?"+4":"+2":card.value==="NO-U"?"NO-U":"✦"}</text><text x="14" y="29" transform="rotate(180 60 90)">{numeric?card.value:card.value.includes("Draw")?card.value.includes("Four")?"+4":"+2":card.value==="NO-U"?"NO-U":"✦"}</text></g>
    {caption.map((text,i)=><text className="mp-card-action-label" key={i} x="60" y={caption.length>1?155+i*9:160} textAnchor="middle" fill="var(--card-dark)" fontWeight="750" fontSize="8" letterSpacing=".5">{numeric?card.color.toUpperCase():text.toUpperCase()}</text>)}
  </svg>;
}

export function DeckArt({chaos=false}) {
  const id=useId();
  return <svg className="mp-deck-art" viewBox="0 0 120 180" aria-hidden="true" focusable="false"><defs><linearGradient id={`${id}-back`} x2="1" y2="1"><stop stopColor={chaos?"#534171":"#274c65"}/><stop offset="1" stopColor="#0a1527"/></linearGradient></defs><rect x="2" y="2" width="116" height="176" rx="12" fill="#e9ddbf"/><rect x="6" y="6" width="108" height="168" rx="9" fill={`url(#${id}-back)`}/><rect x="11" y="11" width="98" height="158" rx="6" fill="none" stroke="#d9be86"/><path d="M18 34 60 14l42 20M18 146l42 20 42-20M18 44 60 24l42 20M18 136l42 20 42-20" stroke="#d3b981" opacity=".5" fill="none"/>{[0,1,2,3,4].map(i=><path key={i} d={`M${20+i*16} 49v82M20 ${57+i*16}h80`} stroke="#9eacb8" strokeWidth=".5" opacity=".12"/>)}<path d="m60 45 39 45-39 45-39-45Z" fill="#0c1928" stroke="#e9cd92" strokeWidth="1.5"/><path d="m60 52 32 38-32 38-32-38Z" fill="none" stroke="#d0ab69" strokeWidth=".6"/><circle cx="60" cy="90" r="23" fill="none" stroke="#e6d1a4"/><path d={chaos?"M44 86q10-22 31-5m-1-12 2 13-13-1M76 94q-10 22-31 5m1 12-2-13 13 1":"m60 66 6 18 18 6-18 6-6 18-6-18-18-6 18-6Z"} fill={chaos?"none":"#e8cc94"} stroke="#e8cc94" strokeWidth="2.5"/><text x="60" y="153" fill="#f8e4bc" textAnchor="middle" fontSize="9" fontWeight="750" letterSpacing="3">OTT</text></svg>;
}

export function SuitedFace({card}) {
  const red=["Hearts","Diamonds"].includes(card.suit), pip=Number(card.value), isCourt=["J","Q","K"].includes(card.value);
  const pairs=ys=>ys.flatMap(y=>[[40,y],[80,y]]);
  const pips={2:[[60,56],[60,126]],3:[[60,56],[60,91],[60,126]],4:pairs([56,126]),5:[...pairs([56,126]),[60,91]],6:pairs([56,91,126]),7:[...pairs([56,91,126]),[60,73.5]],8:[...pairs([56,91,126]),[60,73.5],[60,108.5]],9:[...pairs([50,77,105,132]),[60,91]],10:[...pairs([50,77,105,132]),[60,64],[60,118]]};
  const points=pips[pip] || [[60,91]];
  return <svg className={`mp-suited-face${red?" is-red":""}`} viewBox="0 0 120 180" aria-hidden="true" focusable="false"><rect x="1" y="1" width="118" height="178" rx="10" fill="#fff8e7"/><rect x="6" y="6" width="108" height="168" rx="7" fill="none" stroke="#bfaa7f"/><path d="M20 34V20h15m50 0h15v14M20 146v14h15m50 0h15v-14" fill="none" stroke="#b89c68" strokeWidth="1"/><g fill="currentColor" fontWeight="800" fontFamily="Georgia,serif" fontSize="22"><text x="14" y="30">{card.value}</text><text x="106" y="151" textAnchor="end" transform="rotate(180 103 153)">{card.value}</text></g><svg x="14" y="35" width="15" height="15" viewBox="0 0 32 32"><SuitGlyph suit={card.suit}/></svg><svg x="91" y="132" width="15" height="15" viewBox="0 0 32 32" transform="rotate(180 98.5 139.5)"><SuitGlyph suit={card.suit}/></svg>{isCourt?<><path d="m60 44 36 47-36 47-36-47Z" fill="#e4d4ae" stroke="#a68650"/><path d="M38 88 34 68l17 9 9-17 9 17 17-9-4 20ZM41 94h38v11H41Z" fill="currentColor"/><circle cx="60" cy="120" r="5" fill="currentColor"/><path d="M46 51 60 37l14 14m-28 80 14 14 14-14" stroke="currentColor" fill="none" opacity=".6"/></>:points.map(([x,y],i)=><svg key={i} transform={y>91?`rotate(180 ${x} ${y})`:undefined} x={x-(card.value==="A"?23:11)} y={y-(card.value==="A"?23:11)} width={card.value==="A"?46:22} height={card.value==="A"?46:22} viewBox="0 0 32 32"><SuitGlyph suit={card.suit}/></svg>)}<text x="60" y="165" fill="currentColor" textAnchor="middle" fontSize="8" fontWeight="700" letterSpacing="1">{card.special==="two-eyed"?"PLACE ANYWHERE":card.special==="one-eyed"?"REMOVE CHIP":card.suit.toUpperCase()}</text></svg>;
}

export function ChipArt({team}) {
  const id=useId();
  return <svg className="mp-chip-art" viewBox="0 0 64 64" aria-hidden="true" focusable="false"><defs><radialGradient id={`${id}-chip`} cx=".3" cy=".2" r=".8"><stop stopColor="#fff" stopOpacity=".48"/><stop offset=".6" stopColor="var(--chip-colour)"/><stop offset="1" stopColor="#0a1830"/></radialGradient></defs><ellipse cx="32" cy="36" rx="29" ry="27" fill="#091529"/><circle cx="32" cy="30" r="28" fill={`url(#${id}-chip)`} stroke="#ede1bd" strokeWidth="2"/>{Array.from({length:12},(_,i)=><path key={i} d="M30 3h4v7h-4Z" fill="#f8efd6" opacity=".8" transform={`rotate(${i*30} 32 30)`}/>)}<circle cx="32" cy="30" r="19" fill="none" stroke="#fff" strokeOpacity=".6"/><circle cx="32" cy="30" r="16" fill="#0b1a2b" opacity=".22"/><path d="M16 24a17 17 0 0 1 24-9" fill="none" stroke="#fff" strokeWidth="2" opacity=".55"/><text x="32" y="38" textAnchor="middle" fill="#fff9df" fontWeight="900" fontSize="23">{Number(team)+1}</text></svg>;
}

export function TokenSculpture({seat=0}) {
  const id=useId(), index=((seat%6)+6)%6;
  const shapes=["M19 45V25l13-11 13 11v20ZM26 45V32h12v13", "m32 11 15 13-5 22H22l-5-22ZM17 24h30M32 11v35", "M21 45V25h22v20ZM18 24l3-13 8 8 3-12 3 12 8-8 3 13Z", "m32 10 17 18-17 20-17-20ZM24 28h16M32 20v16", "M18 45V23l14-12 14 12v22ZM25 24v14m7-14v14m7-14v14", "M24 45V17l8-6 8 6v28ZM25 25h14m-14 8h14M22 18h20"];
  return <svg className="mp-token-art" viewBox="0 0 64 64" aria-hidden="true" focusable="false"><defs><linearGradient id={`${id}-metal`} x2="1" y2="1"><stop stopColor="#fff4ce"/><stop offset=".25" stopColor="currentColor"/><stop offset=".6" stopColor="currentColor"/><stop offset="1" stopColor="#223249"/></linearGradient></defs><ellipse cx="32" cy="54" rx="25" ry="6" fill="#061326" opacity=".45"/><path d="M11 45v6c0 9 42 9 42 0v-6Z" fill="currentColor" stroke="#142536"/><ellipse cx="32" cy="45" rx="21" ry="7" fill={`url(#${id}-metal)`} stroke="#fff3cf" strokeOpacity=".6"/><path d={shapes[index]} fill={`url(#${id}-metal)`} stroke="#19314a" strokeWidth="1.7" strokeLinejoin="round"/><path d="M23 21v18M36 19v12" stroke="#fff8dc" strokeOpacity=".5" strokeWidth="1.3"/><ellipse cx="32" cy="48" rx="17" ry="4" fill="none" stroke="#fff" strokeOpacity=".35"/></svg>;
}

function Building({x,y,height=30,width=18,kind="tower"}) {
  return <g transform={`translate(${x} ${y})`}><path d={`M0 0 ${width} 9 ${width*2} 0 ${width} -9Z`} fill="#061a2c" opacity=".3" transform="translate(2 3)"/><path d={`M0 0V${-height}l${width} 9v${height}Z`} fill="var(--building-front)"/><path d={`M${width} 9V${9-height}l${width} -9v${height}Z`} fill="var(--building-side)"/><path d={`M0 ${-height} ${width} ${-height-9} ${width*2} ${-height} ${width} ${9-height}Z`} fill="var(--building-roof)" stroke="#ffffff50" strokeWidth=".6"/>{kind==="house"?<path d={`M-2 ${-height} ${width} ${-height-18} ${width*2+2} ${-height} ${width} ${10-height}Z`} fill="var(--district)" stroke="#ffffff50" strokeWidth=".6"/>:<path d={`M4 ${-height} ${width} ${-height-6} ${width*2-4} ${-height} ${width} ${5-height}Z`} fill="#81c8da" opacity=".65"/>}{Array.from({length:Math.max(1,Math.floor(height/12))},(_,i)=><g key={i} fill="#ffdfa0"><path d={`M4 ${-height+7+i*11}l4 2v5l-4-2Zm8 4 3 1v5l-3-1Z`}/><path d={`M${width+4} ${-height+10+i*11}l5-3v5l-5 3Z`} opacity=".7"/></g>)}<path d={`M${width} 9V${9-height}`} stroke="#fff" opacity=".4"/></g>;
}

export function DistrictScene({type="property",level=0,variant=0}) {
  const height=24+(Math.abs(variant)%4)*7, built=Math.max(0,Math.min(5,Number(level)||0));
  let scene;
  if(type==="property") scene=<><Building x={30} y={62} height={built===5?55:height} width={19} kind={built===5?"tower":"house"}/><Building x={68} y={57} height={built===5?40:height+9} width={17}/>{built>0&&built<5&&Array.from({length:built},(_,i)=><Building key={i} x={17+i*20} y={79} height={12} width={8} kind="house"/>)}<path d="M84 28v-6l11-6v6Z" fill="#e5ce84"/></>;
  else if(type==="transport") scene=<><path d="m20 57 61-30 24 13-61 30Z" fill="#243d53"/><path d="m26 57 55-27M36 63l55-27" stroke="#c9d5dc" strokeWidth="2"/>{[0,1,2,3,4].map(i=><path key={i} d={`m${29+i*11} ${58-i*5.3} 7 4`} stroke="#8b7766" strokeWidth="3"/>)}<Building x={35} y={53} width={22} height={26}/><path d="m40 32 18 8 18-9v14l-18 9-18-8Z" fill="#75c2d1"/><path d="m45 38 7 3m12 1 7-3" stroke="#eff7ee" strokeWidth="3"/></>;
  else if(type==="utility") scene=<><Building x={24} y={61} width={21} height={26}/><Building x={73} y={57} width={12} height={41}/><path d="m57 19-19 29h14l-4 23 25-33H58Z" fill="#ffdc7c" stroke="#af7b34" strokeWidth="1.5"/><path d="M86 13V4m0 0h14" fill="none" stroke="#739cb4" strokeWidth="4"/></>;
  else if(type==="jail"||type==="go_jail") scene=<><Building x={26} y={65} width={27} height={39}/><path d="m36 33 32 15v25l-32-15Z" fill="#1b3144"/>{[0,1,2,3,4].map(i=><path key={i} d={`M${40+i*6} ${35+i*2.9}v23`} stroke="#a9bdc7" strokeWidth="2"/>)}<path d="m70 48 21-11v25L70 73Z" fill="#617589"/><path d="M76 46v17m7-21v17" stroke="#c7d8db" strokeWidth="2"/></>;
  else if(type==="tax") scene=<><Building x={24} y={65} width={28} height={33}/><path d="m20 30 35-29 37 26-34 18Z" fill="#d3bd8c" stroke="#ffe7b6"/>{[0,1,2,3].map(i=><path key={i} d={`M${30+i*10} ${41+i*4.8}v22`} stroke="#f7e7c0" strokeWidth="5"/>)}<path d="m22 69 34 16 41-21" fill="none" stroke="#e1c58c" strokeWidth="5"/></>;
  else if(type==="event") scene=<><Building x={36} y={66} width={23} height={34}/><path d="m32 35 26-14 27 13-26 13Z" fill="#ead39c"/><path d="m35 34 24 1 20-2-20 11Z" fill="#b59661"/><path d="M59 47v28" stroke="#fde9b7" strokeWidth="3"/><path d="m93 12 3 8 8 3-8 3-3 8-3-8-8-3 8-3Z" fill="#f5dd9f"/></>;
  else if(type==="free") scene=<><path d="m25 62 44-22 31 16-44 22Z" fill="#8aad79"/><path d="M40 60v-22m38 21V34" stroke="#78634b" strokeWidth="5"/><path d="m23 39 17-26 17 26-17 8Zm36-4 19-28 19 28-19 10Z" fill="#3e8166"/><path d="m23 34 17-14 17 14-17 9Zm36-4 19-16 19 16-19 9Z" fill="#71af79"/><path d="m48 65 12 6 10-5" stroke="#d5c4a0" strokeWidth="4" fill="none"/></>;
  else scene=<><path d="m27 60 43-22 32 16-43 22Z" fill="#315b58"/><path d="m36 53 18 9 25-13M54 62l-2-11m2 11 13-1" fill="none" stroke="#efd590" strokeWidth="4"/><path d="M70 39V7m0 0 26 10-12 7-14-6" fill="#e5be72" stroke="#b8ced3" strokeWidth="2"/><path d="m71 9 10 4v6l-10-4" fill="#fff3c9"/></>;
  return <svg className={`mp-district-art mp-building-level-${built}`} viewBox="0 0 128 96" aria-hidden="true" focusable="false"><ellipse cx="64" cy="79" rx="53" ry="10" fill="#031629" opacity=".25"/><path d="m7 61 57-29 57 29v8L64 98 7 69Z" fill="#1c394b"/><path d="m7 61 57-29 57 29-57 29Z" fill="#719b96" stroke="#b9d7c8" strokeWidth=".7"/><path d="m11 63 53 26 53-26M64 89v7" stroke="#a1c7b9" strokeWidth=".6" opacity=".65"/>{scene}<path d="m12 64 9-4 12 6-9 4Z" fill="#508c69"/><circle cx="24" cy="62" r="5" fill="#77b27f"/></svg>;
}
