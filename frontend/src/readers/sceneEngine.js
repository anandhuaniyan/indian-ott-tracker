export const defaultPreferences = {
  theme: "cinematic", fontSize: 20, lineHeight: 1.85, width: 720, sound: false,
  ambienceVolume: 0.3, effectsVolume: 0.3, musicVolume: 0.15, bgmEnabled:true, ambienceEnabled:true,
  intensity: 0.4, jumpScares: false, horrorMode: false, horrorVolume: 0.3, spatialVolume:.2, voicesVolume:.25, impactVolume:.3, flashing: false, reducedMotion: false,
};

export function normalizePreferences(value = {}) {
  const result = { ...defaultPreferences };
  for (const key of ["sound", "jumpScares", "horrorMode", "flashing", "reducedMotion", "bgmEnabled", "ambienceEnabled"]) if (typeof value[key] === "boolean") result[key] = value[key];
  if (["light", "dark", "cinematic", "plain"].includes(value.theme)) result.theme = value.theme;
  for (const [key, min, max] of [["fontSize",16,32],["lineHeight",1.4,2.4],["width",480,920],["ambienceVolume",0,0.6],["effectsVolume",0,0.6],["musicVolume",0,0.6],["intensity",0,1]]) {
    if (Number.isFinite(value[key])) result[key] = Math.min(max, Math.max(min, value[key]));
  }
  result.fontSize = Math.round(result.fontSize); result.width = Math.round(result.width);
  if(Number.isFinite(value.horrorVolume))result.horrorVolume=Math.max(0,Math.min(.6,value.horrorVolume));
  for(const key of ["spatialVolume","voicesVolume","impactVolume"])if(Number.isFinite(value[key]))result[key]=Math.max(0,Math.min(.6,value[key]));
  return result;
}

export class SceneMachine {
  constructor(chapter, notify = () => {}) {
    this.chapter = chapter; this.notify = notify; this.active = -1; this.lastAt = 0;
    this.played = new Set(); this.watched = new Set(); this.phase = "idle"; this.sequence = 0;
    this.indexes = new Map(chapter.passages.map((p,i) => [p.id,i]));
    this.events = chapter.events.filter(e => e.enabled!==false && this.indexes.has(e.passage_id)).sort((a,b) => this.indexes.get(a.passage_id)-this.indexes.get(b.passage_id) || (a.priority||0)-(b.priority||0));
    this.scene = chapter.atmosphere || { environment: "silence", visuals: [] };
  }
  reach(index, { at = performance.now(), restoring = false, fast = false, preferences = defaultPreferences } = {}) {
    if (["suspended", "disposed"].includes(this.phase) || index < 0 || index >= this.chapter.passages.length) return null;
    const previous = this.active;
    if (previous === index && !restoring) return null;
    const reverse = previous >= 0 && index < previous;
    const jumped = fast || (previous >= 0 && Math.abs(index-previous)>2 && at-this.lastAt < 700);
    let scene = { ...this.chapter.atmosphere };
    for (const event of this.events) {
      if (this.indexes.get(event.passage_id)>index) break;
      if (event.persistent || event.type === "scene") {
        scene = { ...scene, ...(event.environment ? { environment: event.environment } : {}), visuals: event.visuals || scene.visuals, sound: event.sound, channel: event.channel, asset_id: event.asset_id, visual_asset_id: event.visual_asset_id, fade: event.fade };
      }
    }
    if (jumped && previous >= 0) for (const event of this.events) {
      const i = this.indexes.get(event.passage_id);
      if (i >= Math.min(previous,index) && i <= Math.max(previous,index) && !event.persistent) this.played.add(event.id);
    }
    const candidates = this.events.filter(e => this.indexes.get(e.passage_id)===index && !e.persistent && e.type!=="scene" && !this.played.has(e.id));
    const allowed = preferences.theme!=="plain" && preferences.horrorMode && preferences.jumpScares && preferences.intensity>0;
    const watcher = !reverse && !jumped && !restoring && allowed ? this.events.find(e=>e.type==='corner_watcher' && e.watcher.replay_policy!=='manual-only' && !this.watched.has(e.id) && !this.played.has(e.id) && this.indexes.get(e.watcher.appearance_passage_id)<=index && index<this.indexes.get(e.passage_id)) || null : null;
    if(watcher)this.watched.add(watcher.id);
    const oneShots = !reverse && !jumped && !restoring && preferences.theme!=="plain" ? candidates.filter(e => e.watcher?.replay_policy!=='manual-only' && (!e.cinematic || (preferences.horrorMode && preferences.intensity>0)) && (!['jump-scare','corner_watcher'].includes(e.type) || preferences.jumpScares)) : [];
    const event = oneShots.sort((a,b) => (b.priority||0)-(a.priority||0))[0] || null;
    if(!reverse)for (const candidate of candidates) this.played.add(candidate.id);
    this.active = index; this.lastAt = at; this.scene = scene; this.phase = "transition";
    const target=this.events.find(e=>e.cinematic && this.indexes.get(e.passage_id)===index);
    const skipReason=target&&!event?(target.watcher?.replay_policy==='manual-only'?'Watcher is configured for explicit previews only':restoring?'Saved-position restoration suppresses one-shot events':jumped?'Fast scroll skipped passages':reverse?'Reverse scrolling':preferences.theme==='plain'?'Plain theme disables cinematics':!preferences.horrorMode?'Cinematic horror mode is disabled':!preferences.jumpScares?'Jump scares are disabled':preferences.intensity<=0?'Cinematic intensity is zero':'Event has already been consumed by the replay guard'):null;
    const frame = { previousIndex:previous, skipReason, scene, event, watcher, index, phase: this.phase, sequence: ++this.sequence, direction: reverse ? "backward" : "forward", skipped: jumped };
    this.notify(frame); this.phase = "active"; return frame;
  }
  stopWatchers(){for(const id of this.watched)this.played.add(id);}
  replay(){this.played.clear();this.watched.clear();}
  suspend() { this.phase = "suspended"; }
  resume(preferences) { this.phase = "idle"; return this.reach(Math.max(0,this.active), { restoring:true, preferences }); }
  destroy() { this.phase = "disposed"; this.notify = () => {}; this.played.clear(); }
}
