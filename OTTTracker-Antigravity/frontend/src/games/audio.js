// Synthesized, optional feedback: no downloads, autoplay or background music.
export function playCue(ctx, cue = "score") {
  if (ctx?.state !== "running") return;
  const notes = {
    score: [520, 780],
    ability: [330, 660, 990],
    medal: [523, 659, 784, 1046],
    complete: [392, 523, 659, 784],
    over: [330, 262, 196],
  }[cue] || [520];
  notes.forEach((frequency, i) => {
    const oscillator = ctx.createOscillator(),
      gain = ctx.createGain();
    const at = ctx.currentTime + i * 0.07;
    oscillator.type = cue === "over" ? "triangle" : "sine";
    oscillator.frequency.setValueAtTime(frequency, at);
    gain.gain.setValueAtTime(0.0001, at);
    gain.gain.exponentialRampToValueAtTime(0.03, at + 0.008);
    gain.gain.exponentialRampToValueAtTime(0.0001, at + 0.16);
    oscillator.connect(gain);
    gain.connect(ctx.destination);
    oscillator.start(at);
    oscillator.stop(at + 0.17);
    oscillator.onended = () => {
      oscillator.disconnect();
      gain.disconnect();
    };
  });
}
