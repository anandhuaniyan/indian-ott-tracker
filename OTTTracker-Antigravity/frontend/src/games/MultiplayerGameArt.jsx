import React, { useId } from "react";

export const MULTIPLAYER_ART_KEYS = new Set([
  "property-empire", "five-lines", "color-clash", "reverse-chaos",
]);

// Original catalogue artwork. IDs are instance-local so favourites/hero copies
// cannot accidentally resolve another SVG's gradients or clipping path.
export default function MultiplayerGameArt({ gameKey }) {
  const id = `table-art-${useId().replace(/[^a-zA-Z0-9_-]/g, "")}`;
  const paint = (name) => `url(#${id}-${name})`;
  const chaos = gameKey === "reverse-chaos";
  const property = gameKey === "property-empire";
  const five = gameKey === "five-lines";
  const glow = property ? "#e6b85d" : five ? "#7dc9fa" : chaos ? "#bf92ff" : "#6be1ad";
  const colors = chaos ? ["#556cd2", "#9454cf", "#dd657e"] : ["#d75465", "#e0b956", "#439d78"];
  const darkColors = chaos ? ["#202b65", "#462065", "#742b45"] : ["#752739", "#75602d", "#184b40"];
  const symbol = (kind) => {
    if (kind === "shield") return <path d="M0-22 19-14v16C19 16 0 26 0 26S-19 16-19 2v-16Z M-8 0l6 7L10-8" />;
    if (kind === "mirror") return <><path d="M-21-7h40l-10-10M21 8h-40l10 10" /><path d="M-3-25 3 25" opacity=".45" /></>;
    if (kind === "reverse") return <><path d="M-17-8a19 19 0 0 1 32-5l5 6M20-20v13H7M17 8a19 19 0 0 1-32 5l-5-6M-20 20V7h13" /></>;
    if (kind === "plus") return <path d="M-12-7v20M-22 3h20M7-10c19-12 27 5 8 16l-8 8h21" />;
    return <path d="M-14-20h29L-6 21" />;
  };
  const card = (index, kind) => (
    <g key={index} transform={`translate(${81 + index * 50} ${40 + (index === 1 ? 0 : 10)}) rotate(${(index - 1) * 19} 47 84)`}>
      <rect x="4" y="6" width="94" height="168" rx="13" fill="#000" opacity=".4" />
      <rect width="94" height="168" rx="13" fill={paint(`card-${index}`)} stroke="#eee5cf" strokeWidth="4" />
      <rect x="7" y="7" width="80" height="154" rx="8" fill="none" stroke="#fff" strokeOpacity=".28" />
      <path d="M7 38 87 9M7 70 87 41M7 102 87 73M7 134 87 105M25 161l62-24" stroke="#fff" strokeOpacity=".06" strokeWidth="10" />
      <ellipse cx="47" cy="84" rx="32" ry="46" transform="rotate(24 47 84)" fill="#071724" fillOpacity=".18" stroke="#fff2d4" strokeOpacity=".65" strokeWidth="2" />
      <g transform="translate(47 84)" stroke="#fff5dc" strokeWidth="5" fill="none" strokeLinecap="round" strokeLinejoin="round">{symbol(kind)}</g>
      <g transform="translate(17 21) scale(.23)" stroke="#fff5dc" strokeWidth="7" fill="none" strokeLinecap="round" strokeLinejoin="round">{symbol(kind)}</g>
      <g transform="translate(77 147) rotate(180) scale(.23)" stroke="#fff5dc" strokeWidth="7" fill="none" strokeLinecap="round" strokeLinejoin="round">{symbol(kind)}</g>
      <path d="M12 11h64" stroke="#fff" strokeOpacity=".5" strokeLinecap="round" />
    </g>
  );

  return <svg viewBox="0 0 330 265" role="presentation" aria-hidden="true" focusable="false" className={`multiplayer-game-art art-${gameKey}`} data-game-art={gameKey}>
    <defs>
      <radialGradient id={`${id}-backdrop`} cx=".5" cy=".44" r=".7">
        <stop stopColor={glow} stopOpacity=".3" />
        <stop offset="1" stopColor="#081322" />
      </radialGradient>
      <linearGradient id={`${id}-gold`} x2=".9" y2="1">
        <stop stopColor="#ffedb8" /><stop offset=".4" stopColor="#c99e54" /><stop offset=".7" stopColor="#73552e" /><stop offset="1" stopColor="#f1d18b" />
      </linearGradient>
      <linearGradient id={`${id}-felt`} x2="0" y2="1">
        <stop stopColor={chaos ? "#513570" : "#286e58"} /><stop offset="1" stopColor={chaos ? "#17152e" : "#0e2c29"} />
      </linearGradient>
      <linearGradient id={`${id}-ivory`} x2="1" y2="1"><stop stopColor="#fff7dc" /><stop offset="1" stopColor="#b4b89e" /></linearGradient>
      <linearGradient id={`${id}-wood`} x2="1" y2="1"><stop stopColor="#bb9060" /><stop offset=".5" stopColor="#473525" /><stop offset="1" stopColor="#cba477" /></linearGradient>
      <radialGradient id={`${id}-chip`} cx=".35" cy=".25"><stop stopColor="#a8e9ff" /><stop offset=".4" stopColor="#408fc0" /><stop offset="1" stopColor="#174a77" /></radialGradient>
      {colors.map((color, index) => <linearGradient key={index} id={`${id}-card-${index}`} x2=".9" y2="1"><stop stopColor={color} /><stop offset="1" stopColor={darkColors[index]} /></linearGradient>)}
      <clipPath id={`${id}-city`}><rect x="24" y="19" width="282" height="214" rx="22" /></clipPath>
    </defs>
    <rect width="330" height="265" fill={paint("backdrop")} />
    <ellipse cx="165" cy="230" rx="121" ry="16" fill="#000" opacity=".32" />
    {property ? <>
      <image href="/games/multiplayer/property-city-v2.png" x="24" y="19" width="282" height="214" preserveAspectRatio="xMidYMid slice" clipPath={paint("city")} />
      <rect x="24" y="19" width="282" height="214" rx="22" fill="none" stroke={paint("gold")} strokeWidth="2" />
      <path d="M42 217h244" stroke="#e3be77" strokeOpacity=".45" />
      <g transform="translate(48 165) rotate(-13 24 24)">
        <rect x="2" y="6" width="49" height="49" rx="10" fill="#000" opacity=".5" />
        <rect width="49" height="49" rx="10" fill={paint("ivory")} stroke="#fff0c5" />
        {[[13,13],[36,13],[24.5,24.5],[13,36],[36,36]].map(([x,y],i)=><circle key={i} cx={x} cy={y} r="3.8" fill="#263541" />)}
      </g>
      <g transform="translate(229 166) rotate(12 24 24)">
        <rect x="2" y="6" width="49" height="49" rx="10" fill="#000" opacity=".5" />
        <rect width="49" height="49" rx="10" fill={paint("ivory")} stroke="#fff0c5" />
        {[[13,13],[24.5,24.5],[36,36]].map(([x,y],i)=><circle key={i} cx={x} cy={y} r="3.8" fill="#263541" />)}
      </g>
      <g transform="translate(165 219)">
        <ellipse cy="7" rx="28" ry="9" fill="#000" opacity=".35" />
        <path d="M-24-7 0-24 24-7V12h-48Z" fill="#dfbb74" stroke="#fff0be" strokeWidth="2" />
        <path d="M-29-7 0-29 29-7M-6 12V-3H6v15" fill="none" stroke="#795b34" strokeWidth="4" strokeLinejoin="round" />
      </g>
    </> : five ? <>
      <g transform="translate(75 25) rotate(-9 94 98)">
        <rect x="3" y="8" width="188" height="202" rx="14" fill="#000" opacity=".4" />
        <rect width="188" height="202" rx="14" fill={paint("wood")} stroke={paint("gold")} strokeWidth="3" />
        <rect x="7" y="7" width="174" height="188" rx="8" fill="#19354c" />
        {Array.from({length:25},(_,i)=>{const x=12+(i%5)*33,y=17+Math.floor(i/5)*33;return <g key={i}><rect x={x} y={y} width="30" height="30" rx="3" fill={paint("ivory")} /><path d={`M${x+12} ${y+7}l5 5-5 5-5-5Z`} fill={i%2 ? "#814851" : "#385871"} opacity=".75" /></g>;})}
        <path d="M27 32 159 164" stroke={paint("gold")} strokeWidth="9" strokeLinecap="round" />
        {[0,1,2,3,4].map(i=><g key={i}><circle cx={27+i*33} cy={35+i*33} r="12.5" fill="#0c2237" /><circle cx={27+i*33} cy={32+i*33} r="12.5" fill={paint("chip")} stroke="#b0dcf0" strokeWidth="1.5" /><circle cx={27+i*33} cy={32+i*33} r="8.5" fill="none" stroke="#d0f3ff" strokeOpacity=".5" /><path d={`M${22+i*33} ${32+i*33}l3 3 7-7`} stroke="#e7f8ff" strokeWidth="2" fill="none" strokeLinecap="round" /></g>)}
      </g>
      <g transform="translate(42 151) rotate(-19 30 38)"><rect x="3" y="4" width="56" height="80" rx="7" fill="#000" opacity=".4" /><rect width="56" height="80" rx="7" fill={paint("ivory")} stroke="#fff4d0" strokeWidth="2" /><path d="M28 21c-15-17-27 8 0 26 27-18 15-43 0-26Z" fill="#ae4150" /><path d="M9 12h8M9 16h6M40 65h8M42 69h6" stroke="#ae4150" strokeWidth="2" /></g>
      <g transform="translate(259 203)"><circle cy="4" r="17" fill="#182c43" /><circle r="17" fill={paint("gold")} stroke="#ffedb1" /><path d="M0-10 9-6v7C9 8 0 13 0 13S-9 8-9 1v-7Z" fill="none" stroke="#6c4f2d" strokeWidth="2" /></g>
    </> : <>
      <ellipse cx="165" cy="166" rx="145" ry="69" fill="#11141c" stroke={paint("gold")} strokeWidth="5" />
      <ellipse cx="165" cy="160" rx="137" ry="63" fill={paint("felt")} stroke="#f6d898" strokeOpacity=".35" />
      <ellipse cx="165" cy="160" rx="117" ry="46" fill="none" stroke={glow} strokeOpacity=".22" strokeDasharray="3 5" />
      {chaos && <g fill="none" stroke={glow} strokeLinecap="round"><path d="M42 111C64 14 238 5 286 102M284 149c-33 98-181 113-238 28" strokeWidth="2" strokeOpacity=".6" /><path d="m279 89 7 13 6-15M52 188l-6-11-5 13" strokeWidth="3" /></g>}
      {(chaos ? ["mirror", "shield", "reverse"] : ["seven", "plus", "reverse"]).map((kind,index)=>card(index,kind))}
      <g transform="translate(165 225)"><circle cy="3" r="21" fill="#000" opacity=".4" /><circle r="21" fill="#16262d" stroke={paint("gold")} strokeWidth="2" /><g transform="scale(.52)" fill="none" stroke="#edcf91" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round">{symbol(chaos ? "mirror" : "reverse")}</g></g>
      {[[47,49],[285,56],[39,202]].map(([x,y],i)=><path key={i} d={`M${x} ${y-5}v10M${x-5} ${y}h10`} stroke={glow} strokeWidth="1.5" opacity=".65" />)}
    </>}
  </svg>;
}
