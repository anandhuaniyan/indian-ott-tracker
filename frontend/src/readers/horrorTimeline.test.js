// @vitest-environment jsdom
import {afterEach,beforeEach,expect,it,vi} from 'vitest';
import {HorrorTimeline} from './horrorTimeline';
import {creatureFrames,edgeFrames} from './CinematicOverlay';
import {defaultPreferences,SceneMachine} from './sceneEngine';
const event={id:'queen',passage_id:'p1',type:'jump-scare',cinematic:true,enabled:true,asset_id:2,visual_asset_id:1,buildup:1,duration:2.6,entranceDuration:.12,exitDuration:.6,intensity:.85};
const prefs={...defaultPreferences,horrorMode:true,jumpScares:true,sound:true};
const audio=()=>({enabled:true,context:{currentTime:10},sources:new Map(),load:vi.fn().mockResolvedValue({}),play:vi.fn().mockResolvedValue(true),duckBackground:vi.fn(),stop:vi.fn()});
beforeEach(()=>vi.useFakeTimers());afterEach(()=>vi.useRealTimers());
it('requires both opt-ins and ignores disabled events without changing the original scene',()=>{
 const chapter={atmosphere:{environment:'forest'},passages:[{id:'p0'},{id:'p1'}],events:[event]};
 for(const p of [defaultPreferences,{...prefs,horrorMode:false},{...prefs,jumpScares:false},{...prefs,theme:'plain'}])expect(new SceneMachine(chapter).reach(1,{preferences:p}).event).toBeNull();
 expect(new SceneMachine(chapter).reach(1,{preferences:prefs}).event.id).toBe('queen');
 expect(new SceneMachine({...chapter,events:[{...event,enabled:false}]}).reach(1,{preferences:prefs}).event).toBeNull();
});
it('uses one clock for recorded playback and reveal, then restores background and removes the overlay',async()=>{
 const a=audio(),notify=vi.fn(),timeline=new HorrorTimeline(a,notify);timeline.image=vi.fn().mockResolvedValue('/queen.png');
 await timeline.start(event,prefs);const sequence=notify.mock.calls.find(([value])=>value)?.[0];
 expect(sequence.reveal-sequence.start).toBe(1000);
 expect(a.play.mock.calls[0][2]).toMatchObject({horror:true,recordedOnly:true,startAt:expect.any(Number)});
 expect(a.play.mock.calls[0][2].startAt).toBeCloseTo(11.08,1);
 expect(a.duckBackground).toHaveBeenCalledWith(.15);
 await vi.advanceTimersByTimeAsync(4500);expect(a.duckBackground).toHaveBeenLastCalledWith(1);expect(notify).toHaveBeenLastCalledWith(null);
 timeline.destroy();
});
it('cancels asset loading on navigation without a delayed recording or overlay',async()=>{
 const a=audio(),notify=vi.fn(),timeline=new HorrorTimeline(a,notify);let release;
 timeline.image=()=>new Promise(resolve=>release=resolve);
 const pending=timeline.start(event,prefs);timeline.cancel();release('/queen.png');await pending;
 expect(a.play).not.toHaveBeenCalled();expect(notify.mock.calls.every(([value])=>value===null)).toBe(true);
});
it('does not synthesize a replacement scare when the recorded asset is missing',async()=>{
 const a=audio(),notify=vi.fn(),timeline=new HorrorTimeline(a,notify);timeline.image=vi.fn().mockResolvedValue('/queen.png');a.load.mockRejectedValue(new Error('404'));
 await timeline.start(event,prefs);expect(a.play).not.toHaveBeenCalled();expect(notify.mock.calls.some(([,message])=>message?.includes('unavailable'))).toBe(true);
});
it('allows silent horror and completely removes movement in reduced motion',async()=>{
 const a=audio(),notify=vi.fn(),timeline=new HorrorTimeline(a,notify);timeline.image=vi.fn().mockResolvedValue('/queen.png');
 await timeline.start(event,{...prefs,sound:false,reducedMotion:true});expect(a.play).not.toHaveBeenCalled();
 const sequence=notify.mock.calls.find(([value])=>value)?.[0];
 expect(new Set(creatureFrames(sequence,true).map(frame=>frame.transform)).size).toBe(1);
 timeline.destroy();
});

it('reports actual image/audio failure and distinguishes completion from cancellation',async()=>{
 const diagnostic=vi.fn(),a=audio(),timeline=new HorrorTimeline(a,vi.fn(),{onDiagnostic:diagnostic});
 timeline.image=vi.fn().mockRejectedValue(new Error('Image 404'));
 await timeline.start(event,prefs);expect(diagnostic).toHaveBeenCalledWith({ghost:'Failed',event:'Skipped',reason:'Image 404'});
 timeline.image.mockResolvedValue('/queen.png');a.load.mockRejectedValue(new Error('Audio 404'));
 await timeline.start(event,prefs);expect(diagnostic).toHaveBeenCalledWith({sound:'Failed',event:'Skipped',reason:'Audio 404'});
 a.load.mockResolvedValue({});await timeline.start(event,prefs);
 expect(diagnostic).toHaveBeenCalledWith({event:'Triggered',sound:'Ready',reason:''});
 timeline.cancel('Document visibility changed');expect(diagnostic).toHaveBeenLastCalledWith({event:'Skipped',reason:'Document visibility changed'});
 await timeline.start(event,prefs);await vi.advanceTimersByTimeAsync(4500);
 expect(diagnostic).toHaveBeenLastCalledWith({event:'Completed',reason:''});timeline.destroy();
});

it('keeps edge hands stationary in reduced motion and preserves animation offsets',()=>{
 const sequence={start:0,reveal:80,end:3280,reducedMotion:true};
 const frames=edgeFrames(sequence);expect(new Set(frames.map(frame=>frame.transform))).toEqual(new Set(['none']));
 expect(frames.map(frame=>frame.offset)).toEqual([...frames.map(frame=>frame.offset)].sort((a,b)=>a-b));
 expect(frames.at(-1).opacity).toBe(0);
});

it('cuts edge hands straight to full opacity at the recorded reveal without creeping',()=>{
 const frames=edgeFrames({start:0,reveal:80,end:980,reducedMotion:false});
 expect(frames[1].offset).toBe(frames[2].offset);
 expect(frames[1].opacity).toBe(0);expect(frames[2].opacity).toBe(1);
 expect(new Set(frames.map(frame=>frame.transform))).toEqual(new Set(['scale(1)']));
});
