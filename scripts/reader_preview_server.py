"""Loopback-only full-stack preview using an explicitly selected SQLite fixture.

Existing OTTTracker authentication endpoints and guards are reused. No admin bypass.
No worker/beat, Docker, production database or Redis connection is started.
"""
import argparse
from pathlib import Path

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--folder',required=True)
    parser.add_argument('--port',type=int,default=8766)
    args=parser.parse_args()
    folder=Path(args.folder).resolve()
    dbfile=folder/'reader-preview.sqlite';dist=folder/'dist'
    if not dbfile.is_file() or not (dist/'index.html').is_file():raise SystemExit('Build and seed the isolated preview first')
    from app.config.settings import settings
    settings.ENVIRONMENT='test'
    settings.REDIS_URL='redis://127.0.0.1:1/15'
    settings.DATABASE_URL=f'sqlite:///{dbfile.as_posix()}'
    settings.REPORT_ISSUE_UPLOAD_ROOT=str(folder/'private_uploads'/'report_issues')
    settings.FRONTEND_ORIGINS=f'http://127.0.0.1:{args.port}'
    settings.SITE_URL=f'http://127.0.0.1:{args.port}'
    from fastapi import FastAPI, Depends, Request, HTTPException
    from fastapi.responses import FileResponse
    from fastapi.staticfiles import StaticFiles
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session
    from app.database.connection import get_db
    from app.api.v1.readers_corner import router,admin_router,account_router
    from app.api.v1.auth import router as auth_router
    from app.api.v1.render import router as render_router
    engine=create_engine(settings.DATABASE_URL,connect_args={'check_same_thread':False})
    def local_db():
        with Session(engine) as db:yield db
    app=FastAPI(title='Reader’s Corner isolated local preview')
    app.dependency_overrides[get_db]=local_db
    # Asset-only local art revision; leave all database records and production routes intact.
    natural_ghost=Path(__file__).resolve().parents[1]/'content'/'readers'/'horror'/'thorn-queen-natural-v2.png'
    if args.port==8768 and folder==Path('output/readers-horror-20261011/preview').resolve() and natural_ghost.is_file():
        @app.get('/api/v1/readers-corner/assets/1')
        def natural_ghost_preview():
            return FileResponse(natural_ghost.with_name('screen-edge-hands.png'),media_type='image/png',headers={'Cache-Control':'no-store'})
        @app.get('/local-reader-art/shadow.png')
        def passing_shadow_preview():
            return FileResponse(natural_ghost,media_type='image/png',headers={'Cache-Control':'no-store'})
    for feature in [router,admin_router,account_router,auth_router,render_router]:app.include_router(feature)
    app.mount('/assets',StaticFiles(directory=dist/'assets'),name='preview-assets')
    app.mount('/readers',StaticFiles(directory=dist/'readers'),name='reader-covers')
    @app.get('/api/local-reader-diagnostics')
    def diagnostics():
        import hashlib
        return {'kind':'isolated-reader-preview', 'port':args.port, 'build':hashlib.sha256((dist/'index.html').read_bytes()).hexdigest()[:12]}
    @app.get('/{path:path}')
    def spa(path:str):
        if path.startswith('api/'):raise HTTPException(404,'Preview API not available')
        file=dist/path
        if file.is_file() and file.resolve().is_relative_to(dist):return FileResponse(file)
        return FileResponse(dist/'index.html',headers={'Cache-Control':'no-store'})
    import uvicorn
    uvicorn.run(app,host='127.0.0.1',port=args.port,log_level='warning')

if __name__=='__main__':main()
