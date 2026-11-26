// @vitest-environment jsdom
import {it,expect,vi,afterEach} from 'vitest';
import {watcherPlacement} from './CornerWatcher';
import {SceneMachine,defaultPreferences} from './sceneEngine';
import {HorrorTimeline} from './horrorTimeline';
const prefs={...defaultPreferences,horrorMode:true,jumpScares:true,sound:true};
const event={id:1,type:'corner_watcher',passage_id:'p3',cinematic:true,asset_id:2,visual_asset_id:5,intensity:.8,watcher:{appearance_passage_id:'p1',trigger_passage_id:'p3',close_asset_id:6,appearance_delay:.2,stare_duration:3,hold:.55,exit:'cut'}};
const chapter={passages:Array.from({length:6},(_,i)=>({id:`p${i}`})),events:[event],atmosphere:{}};
afterEach(()=>vi.useRealTimers());
it('arms a corner once before the reveal, survives ordinary progression and consumes only its authored trigger',()=>{
 const machine=new SceneMachine(chapter);
 expect(machine.reach(1,{preferences:prefs,at:1000}).watcher).toBe(event);
 expect(machine.reach(2,{preferences:prefs,at:3000}).watcher).toBeNull();
 expect(machine.reach(3,{preferences:prefs,at:5000}).event).toBe(event);
 machine.reach(2,{preferences:prefs,at:6000});expect(machine.reach(3,{preferences:prefs,at:7000}).event).toBeNull();
 machine.replay();machine.reach(0,{preferences:prefs,at:8000});expect(machine.reach(1,{preferences:prefs,at:9000}).watcher).toBe(event);
});
it('suppresses plain mode, opt-outs, restoration, fast skips and a stopped watcher',()=>{
 for(const p of [{...prefs,theme:'plain'},{...prefs,horrorMode:false},{...prefs,jumpScares:false}])expect(new SceneMachine(chapter).reach(1,{preferences:p}).watcher).toBeNull();
 expect(new SceneMachine(chapter).reach(1,{preferences:prefs,restoring:true}).watcher).toBeNull();
 const machine=new SceneMachine(chapter);machine.reach(0,{preferences:prefs,at:100});expect(machine.reach(4,{preferences:prefs,fast:true,at:200}).event).toBeNull();
 const manual=new SceneMachine({...chapter,events:[{...event,watcher:{...event.watcher,replay_policy:'manual-only'}}]});expect(manual.reach(1,{preferences:prefs}).watcher).toBeNull();expect(manual.reach(3,{preferences:prefs,at:3000}).event).toBeNull();
 const stopped=new SceneMachine(chapter);stopped.reach(1,{preferences:prefs});stopped.stopWatchers();expect(stopped.reach(3,{preferences:prefs,at:3000}).event).toBeNull();
});
it('does not trigger from elapsed stare time during actual reading, and shares the audio/visual reveal clock',async()=>{
 vi.useFakeTimers();const audio={enabled:true,context:{currentTime:10},sources:new Map(),load:vi.fn().mockResolvedValue({}),play:vi.fn().mockResolvedValue(true),duckBackground:vi.fn(),stop:vi.fn()},notify=vi.fn();
 const timeline=new HorrorTimeline(audio,notify);timeline.image=vi.fn(id=>Promise.resolve(`/asset/${id}`));
 await timeline.start(event,prefs);await vi.advanceTimersByTimeAsync(20000);
 expect(timeline.active).toBe(true);expect(audio.play).not.toHaveBeenCalled();
 await timeline.triggerWatcher(event);const sequence=notify.mock.calls.at(-1)[0];
 expect(sequence.watcherPhase).toBe('scare');expect(audio.play.mock.calls[0][0]).toBe('horror');
 expect(audio.play.mock.calls[0][2].startAt).toBeCloseTo(10+(sequence.reveal-performance.now())/1000,2);
 await vi.advanceTimersByTimeAsync(1000);expect(timeline.active).toBe(false);expect(notify).toHaveBeenLastCalledWith(null);
});
it('the explicit complete preview uses the same watcher trigger and cancellation removes future scare',async()=>{
 vi.useFakeTimers();const audio={enabled:false,sources:new Map(),duckBackground:vi.fn()},notify=vi.fn(),timeline=new HorrorTimeline(audio,notify);timeline.image=vi.fn().mockResolvedValue('/asset');
 const trigger=vi.spyOn(timeline,'triggerWatcher');await timeline.start(event,{...prefs,sound:false},{demo:true});await vi.advanceTimersByTimeAsync(3300);expect(trigger).toHaveBeenCalledWith(event);
 timeline.cancel();await timeline.start(event,{...prefs,sound:false},{demo:true});timeline.cancel('Stopped by reader');await vi.advanceTimersByTimeAsync(5000);expect(trigger).toHaveBeenCalledTimes(1);
});
it('places the corner outside the prose gutter or inside the protected narrow-screen title slot',()=>{
 const desktop=watcherPlacement({width:1440,height:900,prose:{left:360,right:1080},toolbar:{top:0},size:112,corner:'bottom-right'});expect(desktop.left).toBeGreaterThan(1080);expect(desktop.top+desktop.height).toBeLessThan(900);
 const mobile=watcherPlacement({width:390,height:844,prose:{left:16,right:374},toolbar:{top:0},size:112,corner:'bottom-right'});expect(mobile.corner).toBe('top-right-slot');expect(mobile.top+mobile.height).toBeLessThan(104);
});
