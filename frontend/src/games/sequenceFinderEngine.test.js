// @vitest-environment jsdom
import {describe,it,expect} from "vitest";
import {newSequence,tickSequence,tapSequence,soloPublicState,sequenceScore,SEQUENCE_DIFFICULTIES} from "./sequenceFinderEngine";
const activate=s=>{s=tickSequence(s,s.deadline);expect(s.phase).toBe("COUNTDOWN");s=tickSequence(s,s.deadline);return s;};
describe("Sequence Finder practice engine",()=>{
  for(const difficulty of Object.keys(SEQUENCE_DIFFICULTIES)){
    it(`${difficulty} preview, hide, correct sequence and completion`,()=>{
      let s=newSequence(difficulty,0,()=>.4);expect(new Set(s.cards.map(c=>c.value)).size).toBe(s.cards.length);
      expect(soloPublicState(s,0).cards.every(c=>c.value!==undefined)).toBe(true);
      expect(tapSequence(s,s.cards[0].id,0)).toBe(s);s=activate(s);const start=s.started_at;
      expect(soloPublicState(s,start).cards.every(c=>c.value===undefined)).toBe(true);
      for(let v=1;v<=s.cards.length;v++){s=tapSequence(s,s.cards.find(c=>c.value===v).id,start+v*.01);}
      expect(s.phase).toBe("COMPLETE");expect(s.longest).toBe(s.cards.length);expect(sequenceScore(s)).toBeGreaterThan(0);
    });
    it(`${difficulty} mistake reveals and follows documented reset`,()=>{
      let s=activate(newSequence(difficulty,0));s=tapSequence(s,s.cards.find(c=>c.value===1).id,s.started_at+.01);
      s=tapSequence(s,s.cards.find(c=>c.value===3).id,s.started_at+.02);expect(s.phase).toBe("REVEAL");expect(s.mistakes).toBe(1);
      expect(soloPublicState(s,s.deadline-.01).cards.every(c=>c.value!==undefined)).toBe(true);
      s=tickSequence(s,s.deadline,()=>.3);expect(s.expected).toBe(SEQUENCE_DIFFICULTIES[difficulty].reset?1:2);
      while(s.phase==="MOVING"){const id=s.cards[0].id;expect(tapSequence(s,id,s.deadline-.01)).toBe(s);s=tickSequence(s,s.deadline,()=>.3);}
      expect(s.phase).toBe("ACTIVE");
    });
  }
  it("moves an identity to an empty adjacent slot without overlap, out-of-board or stale taps",()=>{
    let s=activate(newSequence("Expert",0));
    for(let i=0;i<50;i++){const before=s.cards.map(c=>({...c}));s=tickSequence(s,s.next_motion,()=>.4);expect(s.phase).toBe("MOVING");const m=s.movement;
      expect(before.some(c=>c.slot===m.to)).toBe(false);expect(Math.abs(m.to%4-m.from%4)+Math.abs(Math.floor(m.to/4)-Math.floor(m.from/4))).toBe(1);
      expect(new Set(s.cards.map(c=>c.slot)).size).toBe(s.cards.length);expect(s.cards.every(c=>c.slot>=0&&c.slot<24)).toBe(true);
      expect(tapSequence(s,m.card_id,s.deadline-.01)).toBe(s);s=tickSequence(s,s.deadline);}
  });
  it("repeated correct card and malformed taps do not advance",()=>{let s=activate(newSequence("Easy",0));const id=s.cards.find(c=>c.value===1).id;s=tapSequence(s,id,s.started_at);expect(tapSequence(s,id,s.started_at)).toBe(s);expect(tapSequence(s,"fake",s.started_at)).toBe(s);});
  it("completion-only score bands cannot let Easy dominate a harder tier",()=>{
    let previousMax=0;
    for(const difficulty of Object.keys(SEQUENCE_DIFFICULTIES)){
      let s=newSequence(difficulty,0);expect(sequenceScore(s)).toBe(0);s={...s,phase:"COMPLETE",started_at:10,completed_at:10,mistakes:0};
      const max=sequenceScore(s),min=sequenceScore({...s,mistakes:9999,completed_at:100000});expect(min).toBeGreaterThan(previousMax);previousMax=max;
    }
  });
});
