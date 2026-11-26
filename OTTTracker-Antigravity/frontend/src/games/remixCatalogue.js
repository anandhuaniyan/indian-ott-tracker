export const REMIX = {
  "farm-build": {
    title: "Market day",
    power: "Rain shower",
    detail:
      "Start with all nine plots. Rain doubles growth for 12 seconds. Deliver increasingly varied orders.",
    goal: "Harvest crops",
    targets: [12, 24, 40],
    metric: (m) => m.harvests,
    uses: 3,
  },
  "bubble-shooter": {
    title: "Deep reef",
    power: "Color swap",
    detail:
      "Start at reef 3 with four colors. Cycle the loaded bubble to the next color still on the board.",
    goal: "Pop bubbles",
    targets: [20, 60, 120],
    metric: (m) => m.remix.total,
    uses: 5,
  },
  "fruit-merge": {
    title: "Orchard reserve",
    power: "Hold fruit",
    detail:
      "Store the current fruit and swap it back later. Hold once between drops; plan the next merge.",
    goal: "Largest fruit tier",
    targets: [4, 6, 9],
    metric: (m) => Math.max(0, ...m.fruits.map((f) => f.level + 1)),
    uses: Infinity,
  },
  "color-sort": {
    title: "Alchemist lab",
    power: "Reveal a pour",
    detail:
      "Begin with five colors. Reveal a legal pour when you need a fresh angle; it is a hint, not a full solution.",
    goal: "Levels solved",
    targets: [1, 3, 5],
    metric: (m) => m.level - 3 + (m.complete ? 1 : 0),
    uses: 3,
  },
  "pixel-art": {
    title: "Studio collection",
    power: "Flood paint",
    detail:
      "Start with detailed 16×16 artwork. Fill one connected region of the selected paint in a single move.",
    goal: "Cells painted",
    targets: [64, 160, 256],
    metric: (m) => m.remix.total + m.filled.size,
    uses: 3,
  },
  "block-key": {
    title: "Vault expedition",
    power: "Survey chamber",
    detail:
      "Explore the larger third chamber. Highlight the biggest accessible group before spending a move.",
    goal: "Keys collected",
    targets: [2, 6, 10],
    metric: (m) => m.remix.total + m.keys,
    uses: 3,
  },
  snake: {
    title: "Precision garden",
    power: "Focus time",
    detail:
      "Classic walls and self-collision remain. Three focus charges slow movement for four seconds to plan tight turns.",
    goal: "Apples eaten",
    targets: [5, 15, 30],
    metric: (m) => m.body.length - 3,
    uses: 3,
  },
  "neon-lane": {
    title: "Midnight circuit",
    power: "Pulse clear",
    detail:
      "Start at higher speed. A pulse clears barriers already on the track, but leaves energy gems to collect.",
    goal: "Energy collected",
    targets: [8, 20, 40],
    metric: (m) => m.remix.total,
    uses: 3,
  },
  "tower-drop": {
    title: "Architect mode",
    power: "Stabilize",
    detail:
      "A narrower foundation tests your timing. Stabilize slows the moving floor for four seconds.",
    goal: "Floors built",
    targets: [10, 25, 50],
    metric: (m) => m.stack.length - 1,
    uses: 3,
  },
  "orbit-escape": {
    title: "Binary system",
    power: "Repulsor",
    detail:
      "Begin with staggered orbital hazards. Repel the next hazards already in orbit without removing crystals.",
    goal: "Crystals collected",
    targets: [6, 15, 30],
    metric: (m) => m.remix.total,
    uses: 3,
  },
  "movie-rush": {
    title: "Premiere night",
    power: "Ticket magnet",
    detail:
      "A three-act premiere with director goals, golden tickets, guards and intermission upgrades. Press E for a six-second ticket magnet; bombs are never attracted.",
    goal: "Best catch streak",
    targets: [5, 12, 25],
    metric: (m) => m.combo,
    uses: 3,
  },
  "meteor-defender": {
    title: "Orbital siege",
    power: "Shockwave",
    detail:
      "Defend three sectors through nine waves and three bosses. Switch focus/spread cannons with 1/2. Shockwave clears smaller threats and interrupts boss attacks, but awards no free points.",
    goal: "Meteors shot down",
    targets: [10, 30, 60],
    metric: (m) => m.kills ?? m.score / 50,
    uses: 3,
  },
  "bridge-runner": {
    title: "Surveyor trail",
    power: "Survey line",
    detail:
      "Cross narrower platforms. Survey projects your bridge landing point for the current crossing.",
    goal: "Successful crossings",
    targets: [5, 12, 25],
    metric: (m) => m.remix.total,
    uses: 3,
  },
  "gravity-flip": {
    title: "Reactor run",
    power: "Phase burst",
    detail:
      "Moving hazards enter from the start. Phase burst clears approaching hazards, without awarding points.",
    goal: "Hazards passed",
    targets: [8, 20, 40],
    metric: (m) => m.score / 50,
    uses: 3,
  },
  "color-rush": {
    title: "Mind shift",
    power: "Time capsule",
    detail:
      "Start with conflicting words and inks. Restore the current question timer when you need to refocus.",
    goal: "Correct answers",
    targets: [8, 20, 40],
    metric: (m) => m.round - 8,
    uses: 3,
  },
  "memory-blitz": {
    title: "Neural matrix",
    power: "Replay pattern",
    detail:
      "Start on a nine-pad board. Replay the sequence from the beginning; your current input progress resets.",
    goal: "Patterns mastered",
    targets: [2, 5, 10],
    metric: (m) => m.round - 6 + (m.complete ? 1 : 0),
    uses: 3,
  },
  "number-merge-rush": {
    title: "Fusion reactor",
    power: "Reserve tile",
    detail:
      "Hold one number for a later chain. Swap once between drops; the drop timer keeps running.",
    goal: "Largest tile",
    targets: [32, 128, 512],
    metric: (m) => Math.max(0, ...m.columns.flat()),
    uses: Infinity,
  },
  "laser-maze": {
    title: "Ghost protocol",
    power: "EMP pulse",
    detail:
      "Start in a 9×9 facility. An EMP suspends every laser for three seconds while you move and collect cores.",
    goal: "Cores recovered",
    targets: [3, 9, 15],
    metric: (m) => m.remix.total + 3 - m.cores.size,
    uses: 3,
  },
  "cine-guess": {
    title: "Director's cut",
    power: "Insider reel",
    detail:
      "A cinematic power that eliminates two wrong film choices from the marquee.",
    goal: "Films deciphered",
    targets: [1, 3, 5],
    metric: (m) => m.solved,
    uses: 2,
  },
};
