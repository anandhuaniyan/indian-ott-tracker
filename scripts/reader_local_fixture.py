"""Build an isolated SQLite preview and verify the supplied original manuscript.

Never uses settings.DATABASE_URL; refuses any non-SQLite URL or existing DB file.
"""
import argparse
import hashlib
import json
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
import app.models
from app.database.base import Base
from app.services.reader import parse_manuscript, passages, revision, publish, novel_payload, chapter_payload
from app.services.reader_flagship import MANUSCRIPT, import_flagship

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    folder = Path(args.output).resolve(); folder.mkdir(parents=True, exist_ok=True)
    database = folder / "reader-preview.sqlite"
    if database.exists(): raise SystemExit("Preview database already exists; choose a fresh output folder")
    engine = create_engine(f"sqlite:///{database.as_posix()}")
    Base.metadata.create_all(engine)
    parsed = parse_manuscript(MANUSCRIPT.read_text(encoding="utf-8"))
    with Session(engine) as db:
        novel, coverage = import_flagship(db)
        publish(db, novel); db.commit()
        payload = novel_payload(db, novel)
        chapters = [chapter_payload(db, novel, db.get(app.models.ReaderChapter, c["id"])) for c in payload["chapters"]]
        for original, saved in zip(parsed, chapters):
            assert original["title"] == saved["title"]
            assert original["passages"] == [p["content"] for p in saved["passages"]]
        assert len(chapters) == 10
        report = {"source_sha256": hashlib.sha256(MANUSCRIPT.read_bytes()).hexdigest(), "chapters_verified": 10,
            "paragraphs_verified": sum(len(c["passages"]) for c in chapters), "events": sum(len(c["events"]) for c in chapters), "coverage": coverage}
        (folder / "manuscript-verification.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        (folder / "fixture.json").write_text(json.dumps({"novel": payload, "chapters": chapters}, ensure_ascii=False), encoding="utf-8")
        print(json.dumps({k:v for k,v in report.items() if k != "coverage"}))
    engine.dispose()

if __name__ == "__main__": main()
