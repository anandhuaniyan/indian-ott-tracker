"""Editorial cinematic map for the supplied manuscript; no rewritten prose."""
from pathlib import Path
from app.models.reader import ReaderNovel, ReaderChapter, ReaderCinematicEvent
from app.services.reader import parse_manuscript, write_revision, passages, publish

MANUSCRIPT = Path(__file__).resolve().parents[2] / "content/readers/hollow-crown.md"
# Exact manuscript fragments. One-shots are restrained; no jump scares assigned by default.
DESIGN = [
    ("night-insects", ["mist"], [
        ('Then a woman\'s voice whispered', "suspense", "whisper", ["shadows"]),
        ('In its reflection stood a pale woman', "reveal", "drone", ["silhouette"]),
        ('Shapes emerged from between the trees', "appearance", "footsteps", ["fog"]),
        ('something enormous looked down', "chapter-ending", "drone", ["eyes"])]),
    ("forest", ["fog"], [
        ('Something rose between the statues.', "reveal", "drone", ["particles"]),
        ('Vaereth touched Eryndra', "transformation", "music", ["glow"]),
        ('A terrible scream echoed', "suspense", "scream", ["shadows"]),
        ('The first of the Seven has awakened.', "chapter-ending", "footsteps", ["mist"])]),
    ("haunted-building", ["dust"], [
        ('Above it floated a crown', "ritual", "drone", ["symbols"]),
        ('The crown began turning.', "transformation", "metallic-impact", ["glow"]),
        ('The pale woman from Eryndra\'s dreams.', "reveal", "whisper", ["silhouette"]),
        ('I was the one who helped kill her.', "chapter-ending", "heartbeat", ["shadows"])]),
    ("underground-chamber", ["mist"], [
        ('Someone was knocking from the other side.', "suspense", "metallic-impact", ["shadows"]),
        ('In his place stood a creature', "appearance", "drone", ["silhouette"]),
        ('Suddenly, Eryndra remembered dying.', "reveal", "heartbeat", ["particles"]),
        ('His eyes had turned completely black.', "chapter-ending", "impact", ["eyes"])]),
    ("wind", ["dust"], [
        ('Something moved beneath his skin.', "suspense", "breathing", ["shadows"]),
        ('It was the absence of creation itself.', "reveal", "drone", ["blackout"]),
        ('RETURN THE CROWN OR THE WORLD WILL BE UNMADE.', "ritual", "metallic-impact", ["symbols"]),
        ('something had frightened them.', "chapter-ending", "heartbeat", ["mist"])]),
    ("cave", ["dust"], [
        ('Its eyes moved.', "reveal", "impact", ["eyes"]),
        ('Beyond the door, something breathed.', "suspense", "breathing", ["shadows"]),
        ('A black hand pressed against the stone', "appearance", "drone", ["silhouette"]),
        ('Do not leave us here.', "chapter-ending", "whisper", ["fog"])]),
    ("wind", ["dust"], [
        ('The Celestial Sovereign of Fire had arrived.', "appearance", "impact", ["glow"]),
        ('Then they turned silver.', "transformation", "music", ["particles"]),
        ('The god\'s wings shattered.', "reveal", "metallic-impact", ["symbols"]),
        ('It was built to keep us from getting out.', "chapter-ending", "drone", ["shadows"])]),
    ("silence", ["mist"], [
        ('Aevyra waited beneath a dead tree.', "scene", "music", ["silhouette"]),
        ('I\'m your replacement.', "reveal", "heartbeat", ["shadows"]),
        ('The battlefield began crumbling.', "transformation", "drone", ["dust"]),
        ('Then her form scattered into silver dust.', "chapter-ending", "music", ["particles"])]),
    ("thunderstorm", ["rain"], [
        ('The moon shattered.', "reveal", "thunder", ["lightning"]),
        ('She placed the Hollow Crown upon her head.', "ritual", "drone", ["symbols"]),
        ('And shattered it.', "transformation", "metallic-impact", ["glow"]),
        ('Her heartbeat was fading.', "chapter-ending", "heartbeat", ["mist"])]),
    ("forest", ["particles"], [
        ('You were worth every century.', "scene", "music", ["glow"]),
        ('a single fragment of the Hollow Crown remained.', "scene", "drone", ["shadows"]),
        ('a thousand doors appeared in the darkness.', "ritual", "whisper", ["symbols"]),
        ('And at its centre burned a single golden eye.', "chapter-ending", "drone", ["eyes"])]),
]

def import_flagship(db, author="OTTTracker Originals"):
    if db.query(ReaderNovel).filter_by(slug="the-hollow-crown").first():
        raise ValueError("Flagship already exists; use the revision-aware admin importer to update it")
    parsed = parse_manuscript(MANUSCRIPT.read_text(encoding="utf-8"))
    if len(parsed) != 10: raise ValueError("Expected all ten original chapters")
    novel = ReaderNovel(title="The Hollow Crown", slug="the-hollow-crown", author=author,
        description="Book One: The Kingdom Beneath the Moon. Some crowns are forged to rule kingdoms. Others are forged to imprison gods.",
        genres=["Fantasy", "Horror", "Mystery"], completed=True, featured=True)
    db.add(novel); db.flush()
    coverage = []
    for item, (environment, visuals, anchors) in zip(parsed, DESIGN):
        chapter = ReaderChapter(novel_id=novel.id, position=item["position"], draft_version=0)
        db.add(chapter); db.flush()
        rev = write_revision(db, chapter, item["title"], item["passages"], {"environment": environment, "visuals": visuals, "music": True, "musicTone": [110,130.81,98,87.31,73.42,82.41,146.83,174.61,65.41,196][chapter.position-1]})
        records = passages(db, rev)
        events = [(records[0], "scene", None, visuals)]
        for fragment, kind, sound, visual in anchors:
            matches = [p for p in records if fragment in p.content]
            if len(matches) != 1: raise ValueError(f"Anchor must resolve once: chapter {chapter.position}: {fragment}")
            events.append((matches[0], kind, sound, visual))
        mapped = []
        for passage, kind, sound, visual in events:
            persistent = kind == "scene"
            config = {"environment": "underground-chamber" if chapter.position == 10 and "fragment" in passage.content else environment if persistent else None,
                "visuals": visual, "sound": sound, "channel": "music" if sound == "music" else "voices" if sound == "whisper" else "suspense" if kind == "suspense" else "effects",
                "intensity": 0.3, "duration": 6 if kind == "chapter-ending" else 4, "fade": 1.5, "delay": 0.3, "priority": 2,
                "replay": "scene" if persistent else "once", "persistent": persistent,
                "asset_id": None, "visual_asset_id": None}
            db.add(ReaderCinematicEvent(revision_id=rev.id, passage_id=passage.stable_id, event_type=kind, config=config))
            mapped.append({"passage_id": passage.stable_id, "position": passage.position, "passage": passage.content, "type": kind, **config,
                "media": "Original Web Audio procedural texture; CSS atmosphere", "transition": "Crossfade persistent channels; restrained one-shot; fade overlay behind text"})
        coverage.append({"chapter": chapter.position, "title": rev.title, "passage_count": len(records), "content_hash": rev.content_hash, "atmosphere": rev.atmosphere, "events": mapped})
    db.flush()
    return novel, coverage
