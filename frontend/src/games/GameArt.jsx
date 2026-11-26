import React from "react";
import MultiplayerGameArt, { MULTIPLAYER_ART_KEYS } from "./MultiplayerGameArt";
import ChessArt from "./ChessArt";
import SequenceFinderArt from "./SequenceFinderArt";
const palette = [
  "#ff94ac",
  "#87def4",
  "#ffce79",
  "#baa9f4",
  "#a6e1b1",
  "#f6b997",
];
const tiles = (rows, cols, fn) =>
  Array.from({ length: rows * cols }, (_, i) =>
    fn(i, i % cols, Math.floor(i / cols)),
  );
export default function GameArt({ game }) {
  if(game.key==="chess")return <ChessArt/>;
  if(game.key==="sequence-finder")return <SequenceFinderArt/>;
  if (MULTIPLAYER_ART_KEYS.has(game.key)) return <MultiplayerGameArt gameKey={game.key} />;
  const k = game.key,
    a = game.color;
  let art;
  if (k === "farm-build")
    art = (
      <>
        <path d="M38 148 151 82 267 146 151 214Z" fill="#7eaa76" />
        {tiles(2, 3, (i, x, y) => (
          <g
            key={i}
            transform={`translate(${83 + x * 44 - y * 18} ${130 + y * 30})`}
          >
            <path d="m0 0 30-15 26 15-30 16Z" fill="#916f50" />
            <path
              d="M25 0v-22m0 10-8-6m8 2 8-6"
              stroke="#e5ce83"
              strokeWidth="4"
            />
          </g>
        ))}
        <path d="M193 66v54l43 25V89Z" fill="#c87468" />
        <path d="m174 72 28-37 49 29-15 25Z" fill="#f2ce9e" />
      </>
    );
  else if (k === "bubble-shooter")
    art = (
      <>
        {tiles(4, 6, (i, x, y) => (
          <g key={i}>
            <circle
              cx={63 + x * 37 + (y % 2) * 18}
              cy={39 + y * 32}
              r="17"
              fill={palette[(x + Math.floor(y / 2)) % 4]}
            />
            <circle
              cx={58 + x * 37 + (y % 2) * 18}
              cy={33 + y * 32}
              r="4"
              fill="#ffffff77"
            />
          </g>
        ))}
        <path
          d="m154 226 43-66"
          stroke="#ffffff70"
          strokeWidth="3"
          strokeDasharray="4 9"
        />
        <circle cx="154" cy="226" r="17" fill={a} />
      </>
    );
  else if (k === "fruit-merge")
    art = (
      <>
        <path
          d="M62 45v182h202V45"
          fill="#fff3df09"
          stroke="#f9d4a477"
          strokeWidth="3"
        />
        {[25, 37, 24, 42, 29].map((r, i) => (
          <g key={i}>
            <circle
              cx={[92, 148, 208, 220, 111][i]}
              cy={[200, 190, 137, 197, 132][i]}
              r={r}
              fill={palette[i]}
            />
            <path
              d={`M${[92, 148, 208, 220, 111][i]} ${[200, 190, 137, 197, 132][i] - r}q-3-14 12-12`}
              fill="none"
              stroke="#cce8a8"
              strokeWidth="4"
            />
          </g>
        ))}
        <circle cx="175" cy="62" r="17" fill="#9caceb" />
      </>
    );
  else if (k === "color-sort")
    art = (
      <>
        {[0, 1, 2, 3].map((i) => (
          <g key={i} transform={`translate(${48 + i * 61} 57)`}>
            <path
              d="M0 0v139q0 16 16 16h10q16 0 16-16V0"
              fill="#ffffff09"
              stroke="#e5e5ff99"
              strokeWidth="3"
            />
            {[0, 1, 2, 3].map((j) => (
              <rect
                key={j}
                x="5"
                y={123 - j * 31}
                width="32"
                height="30"
                rx="3"
                fill={palette[(i + j) % 4]}
              />
            ))}
          </g>
        ))}
      </>
    );
  else if (k === "pixel-art")
    art = (
      <>
        {tiles(8, 8, (i, x, y) => (
          <rect
            key={i}
            x={72 + x * 23}
            y={36 + y * 23}
            width="22"
            height="22"
            fill={
              x === y || x === 7 - y
                ? "#f2adbb"
                : y > 2 && y < 6 && x > 1 && x < 6
                  ? "#ffd492"
                  : i % 7 === 0
                    ? "#b99edb"
                    : "#ffffff0c"
            }
          />
        ))}
      </>
    );
  else if (k === "block-key")
    art = (
      <>
        {tiles(3, 5, (i, x, y) => (
          <rect
            key={i}
            x={50 + x * 47}
            y={55 + y * 48}
            width="43"
            height="43"
            rx="7"
            fill={x === 2 ? "#645b74" : palette[(y + x) % 3]}
          />
        ))}
        <circle
          cx="140"
          cy="208"
          r="13"
          fill="none"
          stroke={a}
          strokeWidth="7"
        />
        <path d="M153 208h43v14m-13-14v10" stroke={a} strokeWidth="7" />
      </>
    );
  else if (k === "snake")
    art = (
      <>
        <rect x="44" y="30" width="242" height="208" rx="12" fill="#abc28d" />
        {tiles(8, 10, (i, x, y) => (
          <rect
            key={i}
            x={54 + x * 22}
            y={40 + y * 23}
            width="20"
            height="21"
            fill="#47653b10"
          />
        ))}
        <path
          d="M87 192v-48h93V76h44v44"
          stroke="#3c5b33"
          strokeWidth="18"
          fill="none"
          strokeLinejoin="round"
        />
        <circle cx="227" cy="112" r="3" fill="#e3ebc9" />
        <path d="m243 180 10-10 10 10-10 10Z" fill="#a3654e" />
      </>
    );
  else if (k === "neon-lane")
    art = (
      <>
        <circle cx="165" cy="80" r="45" fill="#c2749e50" />
        {[0, 1, 2, 3].map((i) => (
          <path
            key={i}
            d={`M${142 + i * 15} 108 ${i * 115 - 8} 256`}
            stroke={a}
            strokeOpacity=".4"
          />
        ))}
        {[0, 1, 2, 3, 4].map((i) => (
          <path
            key={i}
            d={`M${120 - i * 25} ${123 + i * 25}H${210 + i * 25}`}
            stroke="#bd7cf044"
          />
        ))}
        <path d="m155 220 14-50 15 50-15-10Z" fill={a} />
        <rect x="205" y="163" width="40" height="24" rx="4" fill="#e787ac" />
        <path d="m103 152 9-14 9 14-9 14Z" fill="#c4f0d9" />
      </>
    );
  else if (k === "tower-drop")
    art = (
      <>
        {tiles(8, 1, (i) => (
          <g key={i}>
            <path
              d={`m${72 + i * 5} ${221 - i * 23} 81-30 91 22-79 30Z`}
              fill={palette[i % 6]}
            />
            <path
              d={`m${72 + i * 5} ${221 - i * 23}v10l93 24v-10`}
              fill={palette[i % 6]}
              opacity=".65"
            />
          </g>
        ))}
      </>
    );
  else if (k === "orbit-escape")
    art = (
      <>
        <circle cx="165" cy="133" r="37" fill="#7273a2" />
        {[65, 102].map((r) => (
          <circle
            key={r}
            cx="165"
            cy="133"
            r={r}
            fill="none"
            stroke="#d0c9ff55"
            strokeWidth="2"
          />
        ))}
        <circle cx="112" cy="95" r="11" fill={a} />
        <path d="m262 139 13 22h-26Z" fill="#ff91ad" />
        <path d="m98 205 9-14 9 14-9 14Z" fill="#bdebd7" />
      </>
    );
  else if (k === "color-rush")
    art = (
      <>
        <rect x="64" y="43" width="206" height="42" rx="10" fill="#ffffff12" />
        <text x="167" y="70" fontSize="17" fill="#ecd3e7" textAnchor="middle">
          MATCH THE COLOR
        </text>
        <text
          x="165"
          y="153"
          fontSize="51"
          fill="#9cd6ed"
          fontWeight="800"
          textAnchor="middle"
        >
          ROSE
        </text>
        {[0, 1, 2].map((i) => (
          <rect
            key={i}
            x={64 + i * 72}
            y="186"
            width="61"
            height="29"
            rx="8"
            fill={palette[i]}
          />
        ))}
      </>
    );
  else if (k === "meteor-defender")
    art = (
      <>
        <circle cx="265" cy="67" r="27" fill="#6d738e" />
        {[0, 1, 2].map((i) => (
          <g key={i}>
            <path
              d={`m${75 + i * 63} 28-24 66`}
              stroke="#ffc98d66"
              strokeWidth="11"
            />
            <circle cx={51 + i * 63} cy="94" r={13 + i * 4} fill="#d59e89" />
          </g>
        ))}
        <path
          d="M165 217 123 137M166 205l24-83"
          stroke="#a2f1e0"
          strokeWidth="4"
        />
        <path d="m135 235 30-32 30 32Z" fill="#bacbda" />
      </>
    );
  else if (k === "bridge-runner")
    art = (
      <>
        <circle cx="256" cy="61" r="27" fill="#e1d3ae" />
        <path d="m0 197 77-112 83 112 47-72 125 110" fill="#759e9940" />
        <path d="M46 205h61v60H46zm176-30h66v90h-66" fill="#87b5a4" />
        <path
          d="M107 203h153"
          stroke="#f4cf8a"
          strokeWidth="8"
          transform="rotate(-28 107 203)"
        />
        <circle cx="85" cy="173" r="9" fill="#f6e4c5" />
        <path d="M85 183v18" stroke="#eb98a0" strokeWidth="12" />
      </>
    );
  else if (k === "memory-blitz")
    art = (
      <>
        {tiles(3, 3, (i, x, y) => (
          <g key={i}>
            <rect
              x={64 + x * 70}
              y={33 + y * 70}
              width="62"
              height="62"
              rx="13"
              fill={i === 1 || i === 5 ? "#d8c8ff" : "#666080"}
            />
            <text
              x={95 + x * 70}
              y={72 + y * 70}
              fontSize="20"
              textAnchor="middle"
              fill={i === 1 || i === 5 ? "#493667" : "#d4cde7"}
            >
              {i + 1}
            </text>
          </g>
        ))}
      </>
    );
  else if (k === "gravity-flip")
    art = (
      <>
        <path d="M30 60h275M30 210h275" stroke={a} strokeWidth="4" />
        <path
          d="m82 62 13 25 13-25m133 146 13-25 13 25"
          fill="none"
          stroke="#ffacc9"
          strokeWidth="5"
        />
        <path
          d="M130 190q40-30 35-92"
          fill="none"
          stroke="#a8e6dc55"
          strokeWidth="3"
          strokeDasharray="5 7"
        />
        <circle cx="164" cy="83" r="14" fill={a} />
      </>
    );
  else if (k === "number-merge-rush")
    art = (
      <>
        {tiles(3, 4, (i, x, y) => (
          <g key={i}>
            <rect
              x={48 + x * 60}
              y={66 + y * 58}
              width="54"
              height="52"
              rx="8"
              fill={palette[(i + x) % 5]}
            />
            <text
              x={75 + x * 60}
              y={100 + y * 58}
              fontSize="24"
              textAnchor="middle"
              fill="#303149"
            >
              {2 ** (1 + (i % 4))}
            </text>
          </g>
        ))}
      </>
    );
  else if (k === "laser-maze")
    art = (
      <>
        {tiles(5, 7, (i, x, y) => (
          <rect
            key={i}
            x={42 + x * 36}
            y={40 + y * 37}
            width="33"
            height="34"
            rx="4"
            fill={
              x === 0 || x === 6 || y === 0 || y === 4 || (y === 2 && x < 4)
                ? "#69617c"
                : "#191e35"
            }
          />
        ))}
        <path d="M80 95h173M155 168h98" stroke="#f897c2" strokeWidth="4" />
        <circle cx="98" cy="167" r="11" fill="#c9d7ff" />
        <path d="m233 128 9-12 9 12-9 12Z" fill="#a7e5cc" />
      </>
    );
  else if (k === "movie-rush")
    art = (
      <>
        <path d="M77 128h66l-9 83H86Z" fill="#f49daf" />
        {[0, 1, 2].map((i) => (
          <path
            key={i}
            d={`M${91 + i * 18} 132v69`}
            stroke="#ffe2b2"
            strokeWidth="8"
          />
        ))}
        {[0, 1, 2, 3, 4].map((i) => (
          <circle
            key={i}
            cx={85 + i * 12}
            cy={119 + (i % 2) * 8}
            r="12"
            fill="#ffe0a0"
          />
        ))}
        <circle cx="214" cy="89" r="39" fill="#e5c88d" />
        {[0, 1, 2, 3].map((i) => (
          <circle
            key={i}
            cx={214 + Math.cos((i * Math.PI) / 2) * 24}
            cy={89 + Math.sin((i * Math.PI) / 2) * 24}
            r="9"
            fill="#373147"
          />
        ))}
        <path d="m208 180 32 11-12 33-32-11Z" fill="#d091ad" />
      </>
    );
  else
    art = (
      <>
        <rect x="65" y="110" width="200" height="110" rx="8" fill="#1e293b" />
        <rect x="75" y="125" width="180" height="85" rx="4" fill="#0f172a" />
        <path d="M150 145 L190 167 L150 190 Z" fill="#f59e0b" />
        <rect x="60" y="80" width="210" height="26" rx="4" fill="#334155" />
        {[0, 1, 2, 3, 4].map((i) => (
          <path
            key={i}
            d={`M${80 + i * 38} 80 L${98 + i * 38} 80 L${84 + i * 38} 106 L${66 + i * 38} 106 Z`}
            fill="#fbbf24"
          />
        ))}
        <circle cx="250" cy="75" r="26" fill="#1e293b" stroke="#f59e0b" strokeWidth="3" />
        {[0, 1, 2, 3].map((i) => (
          <circle
            key={i}
            cx={250 + Math.cos((i * Math.PI) / 2) * 14}
            cy={75 + Math.sin((i * Math.PI) / 2) * 14}
            r="4.5"
            fill="#fbbf24"
          />
        ))}
      </>
    );
  return (
    <svg viewBox="0 0 330 265" role="presentation" aria-hidden="true">
      <defs>
        <linearGradient id={"shine-" + k} x1="0" y1="0" x2="1" y2="1">
          <stop stopColor="#ffffff" stopOpacity=".14" />
          <stop offset=".5" stopColor="#ffffff" stopOpacity="0" />
        </linearGradient>
        <radialGradient id={"art-" + k}>
          <stop stopColor={a} stopOpacity=".18" />
          <stop offset="1" stopColor={a} stopOpacity="0" />
        </radialGradient>
      </defs>
      <rect width="330" height="265" fill={"url(#art-" + k + ")"} />
      <g stroke={a} opacity=".09" fill="none">
        {[45, 80, 115].map((r) => (
          <circle key={r} cx="165" cy="133" r={r} />
        ))}
        <path d="M0 133h330M165 0v265" />
      </g>
      <ellipse
        cx="165"
        cy="233"
        rx="110"
        ry="12"
        fill="#000000"
        opacity=".18"
      />
      {art}
      <rect width="330" height="265" fill={"url(#shine-" + k + ")"} />
    </svg>
  );
}
