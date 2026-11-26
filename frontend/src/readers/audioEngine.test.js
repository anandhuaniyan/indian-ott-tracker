// @vitest-environment jsdom
import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import { ReaderAudio } from './audioEngine';
const param=()=>({value:0,setTargetAtTime:vi.fn(),cancelScheduledValues:vi.fn()});
const node=()=>({connect:vi.fn(),disconnect:vi.fn(),start:vi.fn(),stop:vi.fn(),gain:param(),frequency:param(),threshold:param(),ratio:param()});
class AudioContextFake {
  constructor(){this.state='suspended';this.currentTime=0;this.sampleRate=1000;this.destination={};}
  async resume(){this.state='running';}async suspend(){this.state='suspended';}async close(){this.state='closed';}
  createGain(){return node();}createDynamicsCompressor(){return node();}createOscillator(){return node();}createBufferSource(){return {...node(),loop:false};}
  createBuffer(channels,length){const data=new Float32Array(length);return {length,numberOfChannels:channels,getChannelData:()=>data};}async decodeAudioData(){return {};}
}
beforeEach(()=>{vi.useFakeTimers();vi.stubGlobal('AudioContext',AudioContextFake);});
afterEach(()=>{vi.useRealTimers();vi.unstubAllGlobals();});
it('unlocks once, caps independent channels, crossfades and destroys all sources',async()=>{
  const audio=new ReaderAudio();expect(await audio.unlock()).toBe(true);audio.configure({sound:true,theme:'cinematic',effectsVolume:99});
  for(const channel of ['ambience','music','suspense','effects','voices'])await audio.play(channel,'drone',{loop:true});
  expect(audio.sources.size).toBe(5);expect(audio.volume('effects')).toBeLessThan(.34);
  await audio.play('effects','impact');expect(audio.retiring.size).toBe(1);
  await vi.advanceTimersByTimeAsync(1200);expect(audio.retiring.size).toBe(0);
  const context=audio.context;audio.destroy();expect(audio.sources.size).toBe(0);expect(context.state).toBe('closed');
});
it('handles blocked audio without repeated permission attempts',async()=>{
  const onBlocked=vi.fn();vi.stubGlobal('AudioContext',class extends AudioContextFake{async resume(){throw new Error('Blocked');}});
  const audio=new ReaderAudio({onBlocked});expect(await audio.unlock()).toBe(false);expect(onBlocked).toHaveBeenCalledOnce();expect(await audio.play('effects','impact')).toBe(false);audio.destroy();
});
it('keeps music and ambience off across scenes without silencing a horror recording',async()=>{
 const audio=new ReaderAudio();await audio.unlock();audio.configure({sound:true,theme:'cinematic',bgmEnabled:true,ambienceEnabled:true});
 const scene={environment:'forest',music:true};audio.scene(scene);expect(audio.sources.has('music')).toBe(true);
 audio.buffers.set(2,{});await audio.play('effects',null,{asset_id:2,horror:true,recordedOnly:true});const effect=audio.sources.get('effects');
 audio.configure({sound:true,theme:'cinematic',bgmEnabled:false,ambienceEnabled:false});expect(audio.sources.has('music')).toBe(false);expect(audio.sources.has('ambience')).toBe(false);expect(audio.sources.get('effects')).toBe(effect);
 audio.scene({...scene,environment:'rain'});expect(audio.sources.has('music')).toBe(false);expect(audio.sources.has('ambience')).toBe(false);
 await audio.play('effects',null,{asset_id:2,horror:true,recordedOnly:true});expect(audio.sources.has('effects')).toBe(true);
 audio.configure({sound:true,theme:'cinematic',bgmEnabled:true,ambienceEnabled:false});expect(audio.sources.has('music')).toBe(true);expect(audio.sources.has('ambience')).toBe(false);audio.destroy();
});
it('keeps horror recordings independently bounded and never substitutes a missing recording',async()=>{
  vi.stubGlobal('fetch',vi.fn().mockResolvedValue({ok:false}));
  const audio=new ReaderAudio();await audio.unlock();audio.configure({sound:true,theme:'cinematic',horrorVolume:.2,effectsVolume:.6});
  expect(await audio.play('effects',null,{asset_id:404,horror:true,recordedOnly:true})).toBe(false);
  expect(audio.sources.size).toBe(0);
  audio.buffers.set(2,{});await audio.play('effects',null,{asset_id:2,horror:true,recordedOnly:true,startAt:2});
  expect(audio.sources.get('effects').source.start).toHaveBeenCalledWith(2);
  expect(audio.trackVolume('effects',{horror:true})).toBeCloseTo(.11);
  audio.destroy();
});
it('uses a safe procedural fallback for missing media and limits nearby preloads',async()=>{
  const fetch=vi.fn().mockResolvedValue({ok:false});vi.stubGlobal('fetch',fetch);
  const audio=new ReaderAudio();await audio.unlock();audio.configure({sound:true,theme:'cinematic'});
  expect(await audio.play('voices','whisper',{asset_id:404})).toBe(true);expect(audio.sources.size).toBe(1);
  await audio.preload([1,2,3,4,5]);expect(fetch).toHaveBeenCalledTimes(4);audio.destroy();
});
it('suspends background audio and enforces priority without stacking',async()=>{
  const audio=new ReaderAudio();await audio.unlock();await audio.play('effects','impact',{priority:5});
  expect(await audio.play('effects','impact',{priority:1})).toBe(false);expect(audio.sources.size).toBe(1);
  await audio.suspend();expect(audio.sources.size).toBe(0);expect(audio.context.state).toBe('suspended');await audio.resume();expect(audio.context.state).toBe('running');audio.destroy();
});
it('gives flagship environments distinct bounded sound signatures',async()=>{
  vi.spyOn(Math,'random').mockReturnValue(.7);
  const audio=new ReaderAudio();await audio.unlock();
  const names=['night-insects','forest','wind','rain','thunderstorm','haunted-building','underground-chamber','cave','whisper','scream','impact','metallic-impact'];
  const signatures=names.map(name=>{
    const samples=audio.texture(name,'ambience').buffer.getChannelData(0);
    expect([...samples].every(value=>Number.isFinite(value)&&Math.abs(value)<=.600001)).toBe(true);
    return Array.from(samples.slice(0,100)).join(',');
  });
  expect(new Set(signatures).size).toBe(names.length);
  expect(audio.texture('thunder','effects').buffer.length).toBe(audio.context.sampleRate*4);
  audio.destroy();
});
it('restores the chapter score after a passage music cue and keeps event intensity on preference changes',async()=>{
  const audio=new ReaderAudio();await audio.unlock();
  const preferences={sound:true,theme:'cinematic',musicVolume:.3,effectsVolume:.3};audio.configure(preferences);
  audio.scene({environment:'silence',music:true,musicTone:174.61});
  await audio.play('music','music',{duration:4,intensity:.3});
  const track=audio.sources.get('music');audio.configure({...preferences,musicVolume:.4});
  expect(track.gain.gain.setTargetAtTime).toHaveBeenLastCalledWith(audio.volume('music')*.3,0,.1);
  await vi.advanceTimersByTimeAsync(4100);
  expect(audio.sources.get('music').source.loop).toBe(true);
  audio.destroy();
});

it('does not cut an active horror recording when the following passage changes atmosphere',async()=>{
 const audio=new ReaderAudio();await audio.unlock();audio.configure({sound:true,theme:'cinematic',bgmEnabled:false,ambienceEnabled:false});audio.buffers.set(2,{});
 await audio.play('effects',null,{asset_id:2,horror:true,recordedOnly:true});const track=audio.sources.get('effects');
 audio.scene({environment:'rain'});expect(audio.sources.get('effects')).toBe(track);expect(track.source.stop).not.toHaveBeenCalled();audio.destroy();
});
