"""Add disposable test accounts ONLY to a verified reader-preview.sqlite fixture."""
import argparse
from datetime import datetime, timezone
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from app.models.community_rating import User
from app.core.user_auth import hash_password

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--folder',required=True);args=parser.parse_args()
    folder=Path(args.folder).resolve();file=folder/'reader-preview.sqlite'
    if not file.is_file() or not (folder/'manuscript-verification.json').is_file():raise SystemExit('Expected a verified isolated preview fixture')
    engine=create_engine(f'sqlite:///{file.as_posix()}')
    with Session(engine) as db:
        for name,role in [('admin','ADMIN'),('reader','USER')]:
            email=f'{name}@reader-preview.invalid'
            if db.query(User).filter_by(email=email).first():continue
            db.add(User(email=email,password_hash=hash_password('Local-reader-preview-2026!'),display_name='Preview '+name,role=role,is_active=True,email_verified_at=datetime.now(timezone.utc)))
        db.commit()
    engine.dispose();print('Disposable local preview accounts created; no production database used.')

if __name__=='__main__':main()
