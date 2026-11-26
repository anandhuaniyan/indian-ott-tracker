import pytest
from pydantic import ValidationError
from app.api.v1.readers_corner import CinematicScene, EventInput

def test_scene_rejects_unbounded_frames_and_overlapping_channels():
    with pytest.raises(ValidationError): CinematicScene(columns=1,rows=1,frames=8)
    with pytest.raises(ValidationError): CinematicScene(cues=[{'asset_id':2,'channel':'impact'},{'asset_id':3,'channel':'impact'}])
    with pytest.raises(ValidationError): CinematicScene(cues=[{'asset_id':2,'at':12,'duration':8}])
    with pytest.raises(ValidationError): EventInput(passage_id='p',type='jump-scare',scene={})

def test_scene_accepts_bounded_recorded_spatial_layers_and_preserves_legacy_config():
    event=EventInput(passage_id='p',type='jump-scare',cinematic=True,asset_id=2,visual_asset_id=3,scene={'mobile_asset_id':4,'cues':[{'asset_id':2,'channel':'spatial','x':-3,'endX':2,'reverb':True}]})
    assert event.scene.frames==8 and event.scene.cues[0].endX==2
    assert EventInput(passage_id='p',type='scene').scene is None


def test_corner_watcher_requires_matching_authored_trigger_and_bounded_config():
    from app.api.v1.readers_corner import CornerWatcher
    watcher = dict(appearance_passage_id='before', trigger_passage_id='reveal', close_asset_id=6)
    event = EventInput(passage_id='reveal', type='corner_watcher', cinematic=True, asset_id=2, visual_asset_id=5, watcher=watcher)
    assert event.watcher.reduced_motion == 'still-corner' and event.watcher.replay_policy == 'once'
    assert CornerWatcher(**watcher, replay_policy='manual-only').replay_policy == 'manual-only'
    with pytest.raises(ValidationError): EventInput(passage_id='other', type='corner_watcher', cinematic=True, asset_id=2, visual_asset_id=5, watcher=watcher)
    with pytest.raises(ValidationError): EventInput(passage_id='reveal', type='corner_watcher')
    with pytest.raises(ValidationError): CornerWatcher(**watcher, size=400)
    with pytest.raises(ValidationError): CornerWatcher(**watcher, hold=12)
