// The reading line descends near the ending without adding blank story padding.
export function readingLine(height, remaining) {
  return Math.min(height*.3,220)+Math.max(0,1-Math.max(0,remaining)/(height*.5))*height*.5;
}

export function passageScrollTop(absoluteTop,height,scrollHeight) {
  const maximum=Math.max(0,scrollHeight-height),base=Math.min(height*.3,220);
  const regular=absoluteTop-base;
  const ending=(absoluteTop-base-height*.5+maximum)/2;
  return Math.max(0,Math.min(maximum,maximum-regular<height*.5?ending:regular));
}
