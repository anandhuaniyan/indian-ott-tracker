// @vitest-environment jsdom
import { describe, expect, it } from 'vitest';
import { SceneMachine, defaultPreferences, normalizePreferences } from './sceneEngine';
const chapter={atmosphere:{environment:'forest',visuals:['fog']},passages:Array.from({length:10},(_,i)=>({id:`p${i}`})),events:[
  {id:'scene',passage_id:'p3',type:'scene',persistent:true,environment:'cave',visuals:['dust']},
  {id:'reveal',passage_id:'p4',type:'reveal',sound:'whisper',replay:'once'},
  {id:'scare',passage_id:'p6',type:'jump-scare',sound:'impact'},
]};
describe('passage scene state machine',()=>{
  it('triggers once on normal forward reading and preserves the reached scene',()=>{
    const m=new SceneMachine(chapter);m.reach(0,{at:0,restoring:true});m.reach(3,{at:1500});
    expect(m.reach(4,{at:3000}).event.id).toBe('reveal');expect(m.scene.environment).toBe('cave');
    expect(m.reach(4,{at:3500})).toBeNull();m.reach(5,{at:4000});expect(m.reach(4,{at:5000}).event).toBeNull();
    m.reach(3,{at:6000});expect(m.reach(4,{at:7000}).event).toBeNull();
  });
  it('fast jumps skip obsolete one-shots and reverse restores the prior environment',()=>{
    const m=new SceneMachine(chapter);m.reach(0,{at:0});const jump=m.reach(7,{at:100,fast:true});
    expect(jump.skipped).toBe(true);expect(jump.event).toBeNull();expect(jump.scene.environment).toBe('cave');
    expect(m.reach(2,{at:1000}).scene.environment).toBe('forest');
    expect(m.reach(4,{at:3000}).event).toBeNull();
  });
  it('bookmark restoration initializes a scene without replaying a reveal',()=>{
    const m=new SceneMachine(chapter);const restored=m.reach(4,{restoring:true});
    expect(restored.scene.environment).toBe('cave');expect(restored.event).toBeNull();
  });
  it('jump scares are explicitly opt-in, and plain mode suppresses one-shots',()=>{
    const m=new SceneMachine(chapter);expect(m.reach(6,{preferences:defaultPreferences}).event).toBeNull();
    const other=new SceneMachine(chapter);expect(other.reach(6,{preferences:{...defaultPreferences,jumpScares:true}}).event.id).toBe('scare');
    const plain=new SceneMachine(chapter);expect(plain.reach(4,{preferences:{...defaultPreferences,theme:'plain'}}).event).toBeNull();
  });
  it('suspends hidden tabs and clears all events when disposed or replaced',()=>{
    const m=new SceneMachine(chapter);m.reach(3);m.suspend();expect(m.reach(4)).toBeNull();
    expect(m.resume(defaultPreferences).scene.environment).toBe('cave');m.destroy();expect(m.reach(4)).toBeNull();
    expect(new SceneMachine(chapter).reach(4).event.id).toBe('reveal');
  });
  it('rejects malformed stored preferences and clamps extreme settings',()=>{
    expect(normalizePreferences({theme:'<script>',fontSize:99,intensity:-3,sound:'yes'})).toMatchObject({theme:'cinematic',fontSize:32,intensity:0,sound:false});
  });
});

it('session replay permits a new forward event after returning through it without firing in reverse',()=>{
 const m=new SceneMachine(chapter);m.reach(4,{at:1000});m.reach(5,{at:2000});m.replay();
 expect(m.reach(4,{at:3000}).event).toBeNull();m.reach(3,{at:4000});expect(m.reach(4,{at:5000}).event.id).toBe('reveal');
});
