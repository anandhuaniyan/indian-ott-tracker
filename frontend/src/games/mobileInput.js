export const DIRECT_GESTURE_GAMES = new Set(["snake", "pixel-art", "movie-rush", "meteor-defender", "bridge-runner", "bubble-shooter", "fruit-merge"]);
export const MOBILE_HINTS = {
  "movie-rush":"Hold the movement buttons or drag on the playfield.",
  "meteor-defender":"Aim on the playfield or use the aim buttons. Classic: hold Fire. Campaign: toggle Auto fire.",
  "snake":"Swipe the playfield or tap the direction buttons.",
  "pixel-art":"Tap or drag to paint, or use Move and Paint selected cell. When zoomed, turn Pan on to move the artwork and off to paint.",
  "bridge-runner":"Hold to grow the bridge; release to cross. A cancelled gesture stops growth without crossing.",
};

export function canvasPoint(rect, clientX, clientY) {
  if (!rect.width || !rect.height) return null;
  return {x: (clientX - rect.left) * 480 / rect.width, y: (clientY - rect.top) * 600 / rect.height};
}

export function canvasResolution(width, dpr = 1) {
  const pixelWidth = Math.max(1, Math.round(width * Math.min(2, dpr)));
  return {width: pixelWidth, height: Math.round(pixelWidth * 600 / 480)};
}

export function heldControl(game, id) {
  if (["movie-rush", "meteor-defender"].includes(game))
    return {left: "ArrowLeft", right: "ArrowRight", up: "ArrowUp", down: "ArrowDown", fire: " "}[id];
  return null;
}
