"""Manual allowlisted identity repair; never register on the scheduled worker.

No new movies, dates, scores, OTT or media writes. Owns its Session transaction;
the shared advisory lock is held through commit/rollback and checkpoint save.
"""
from datetime import datetime,timedelta,timezone
import hashlib,json,logging
from uuid import UUID
import re
from sqlalchemy import func,or_,text
from app.models.movie import Movie
from app.models.movie_metadata import ExternalId
from app.models.operations import OperationState
from app.services.languages import LANGUAGE_CONFIG,normalize_language_code
from app.services.movie_reconciliation import BoundedClient,reconciliation_lock



class IdentityConflict(ValueError):
    pass

def run_manual_pilot(db, *, movie_ids, run_id, client=None, languages=('ta',), dry_run=True, now=None):
    if db.in_transaction():raise ValueError('A fresh session is required')
    if not isinstance(movie_ids,(list,tuple)) or any(type(x) is not int or x<=0 for x in movie_ids):
        raise ValueError('Positive integer movie allowlist required')
    if len(movie_ids)>10 or len(set(movie_ids))!=len(movie_ids):raise ValueError('At most ten unique approved IDs')
    if str(UUID(run_id))!=run_id:raise ValueError('Canonical run UUID required')
    maximum=len(movie_ids)
    approved=tuple(sorted(movie_ids))
    allowed={x.code for x in LANGUAGE_CONFIG if x.enabled}
    languages=tuple(sorted({normalize_language_code(x) for x in languages}))
    if not languages or not set(languages)<=allowed:raise ValueError('Unsupported language scope')
    now=now or datetime.now(timezone.utc)
    scope=hashlib.sha256(json.dumps([approved,languages]).encode()).hexdigest()
    name='movies.manual_pilot:'+run_id
    if not approved:return {'status':'NOOP','decisions':[],'run_id':run_id}
    log=logging.getLogger(__name__)
    log.info('manual_pilot run_id=%s ids=%s languages=%s dry_run=%s',run_id,approved,languages,dry_run)
    if client is None:
        client=BoundedClient(maximum=maximum*2)
        client.request_delay=max(0.25,client.request_delay)
    decisions=[];snapshots=[];cursor=0;commit_started=False
    def checkpoint(status,cursor,details):
        # Initial admission already rejected existing runs. An audit appearing
        # since then must cause a uniqueness failure, never an UPDATE.
        state=OperationState(name=name,cursor=cursor,processed_count=0)
        db.add(state)
        state.cursor=cursor;state.status=status
        state.details={**details,'scope':scope,'approved_movie_ids':list(approved),'languages':list(languages),'run_id':run_id}
        if status=='COMPLETE':
            state.last_success_at=now;state.processed_count=(state.processed_count or 0)+len(snapshots)
        else:state.last_failure_at=now
    with reconciliation_lock(db) as acquired:
        if not acquired:return {'status':'ALREADY_RUNNING','decisions':[]}
        try:
            state=db.query(OperationState).filter_by(name=name).first()
            if state:
                if (state.details or {}).get('scope')!=scope:raise IdentityConflict('Run scope changed')
                db.rollback();return {'status':'ALREADY_RECORDED','decisions':[],'run_id':run_id}
            selected=db.query(Movie).filter(Movie.id.in_(approved)).order_by(Movie.id).all()
            if tuple(m.id for m in selected)!=approved:raise IdentityConflict('Approved movie missing')
            if any(m.tmdb_id is None or (m.original_language and m.original_language not in languages) for m in selected):
                raise IdentityConflict('Unverified identity or local language outside scope')
            rows=[m for m in selected if not m.original_language or not m.original_title
                  or not db.query(ExternalId).filter(ExternalId.movie_id==m.id,
                      func.lower(ExternalId.provider)=='imdb').first()]
            if not rows:
                db.rollback();return {'status':'NOOP','decisions':[],'run_id':run_id}
            fields=('id','tmdb_id','title','original_title','original_language')
            snapshots=[{k:getattr(m,k) for k in fields} for m in rows]
            db.rollback()  # No row/table locks or DB transaction across HTTP.
            plans=[]
            for movie in snapshots:
                if movie['id'] not in approved:raise IdentityConflict('Unapproved movie')
                ident=movie['tmdb_id']
                p=client.get(f'/movie/{ident}',append_to_response='external_ids,credits')
                if type(p.get('id')) is not int or p['id']!=ident or p.get('adult') or p.get('video') or p.get('media_type') not in (None,'movie') or 'first_air_date' in p:
                    raise IdentityConflict('Provider movie identity/type conflict')
                language=normalize_language_code(p.get('original_language'))
                if language not in languages or (movie['original_language'] and movie['original_language']!=language):
                    raise IdentityConflict('Original language conflict')
                names={str(p.get(k) or '').strip().casefold() for k in ('title','original_title')}-{''}
                if str(movie['title'] or '').strip().casefold() not in names:raise IdentityConflict('Title mismatch')
                if isinstance(p.get('runtime'),int) and 0<p['runtime']<40:raise IdentityConflict('Short feature excluded')
                external_imdb=(p.get('external_ids') or {}).get('imdb_id')
                if external_imdb and p.get('imdb_id') and external_imdb!=p['imdb_id']:
                    raise IdentityConflict('Conflicting provider IMDb fields')
                imdb=external_imdb or p.get('imdb_id')
                if imdb:
                    if not isinstance(imdb,str) or not re.fullmatch(r'tt\d{5,12}',imdb):raise IdentityConflict('Invalid IMDb identifier')
                    found=client.get(f'/find/{imdb}',external_source='imdb_id')
                    if [x.get('id') for x in found.get('movie_results',[])]!=[ident]:raise IdentityConflict('IMDb reverse lookup conflict')
                elif not any(x.get('id') and x.get('job')=='Director' for x in (p.get('credits') or {}).get('crew',[])):
                    raise IdentityConflict('Insufficient corroborating identity')
                changes={}
                if not movie['original_language']:changes['original_language']=language
                if not movie['original_title'] and p.get('original_title'):changes['original_title']=p['original_title']
                plans.append((movie,changes,imdb))
            # Protect case-insensitive ownership checks against *all* writers,
            # including older code not participating in the advisory lock.
            # This lock is NOWAIT and held only during local checks/writes.
            if not dry_run and db.get_bind().dialect.name=='postgresql':
                db.execute(text("SET LOCAL lock_timeout='2s'"))
                db.execute(text("SET LOCAL statement_timeout='20s'"))
                db.execute(text('LOCK TABLE external_ids IN SHARE ROW EXCLUSIVE MODE NOWAIT'))
            for before,changes,imdb in plans:
                movie=(db.query(Movie).filter_by(id=before['id']).with_for_update(nowait=True).one()) if not dry_run else db.query(Movie).filter_by(id=before['id']).one()
                if {k:getattr(movie,k) for k in before}!=before:raise IdentityConflict('Movie changed during provider lookup')
                existing=db.query(ExternalId).filter(ExternalId.movie_id==movie.id,func.lower(ExternalId.provider)=='imdb').all()
                if imdb:
                    owner=db.query(ExternalId).filter(func.lower(ExternalId.provider)=='imdb',ExternalId.external_id==imdb,ExternalId.movie_id!=movie.id).first()
                    if owner or any(x.external_id!=imdb for x in existing):raise IdentityConflict('IMDb ownership conflict')
                if not changes and not (imdb and not existing):continue
                inserted=None
                if not dry_run:
                    for field,value in changes.items():setattr(movie,field,value)
                    if imdb and not existing:
                        inserted=ExternalId(movie_id=movie.id,provider='imdb',external_id=imdb)
                        db.add(inserted)
                    db.flush()
                decisions.append({'movie_id':movie.id,'before':{k:before[k] for k in changes},'fields':changes,'imdb_insert':bool(imdb and not existing),'inserted_external_id':inserted.id if inserted is not None else None})
            if not decisions:
                db.rollback();return {'status':'NOOP','decisions':[],'run_id':run_id}
            next_cursor=snapshots[-1]['id'] if snapshots else 0
            if dry_run:db.rollback()
            else:
                checkpoint('COMPLETE',next_cursor,{'decisions':decisions})
                # Flush BOTH inserts before COMMIT so an audit insertion failure
                # rolls back the identity as well. Never journal failure separately.
                db.flush()
                commit_started=True
                db.commit()  # Still inside reconciliation_lock.
            log.info('manual_pilot run_id=%s status=COMPLETE count=%s dry_run=%s',run_id,len(decisions),dry_run)
            return {'status':'COMPLETE','run_id':run_id,'dry_run':dry_run,'decisions':decisions}
        except BaseException as exc:
            try:
                db.rollback()  # Identity AND success audit share this transaction.
            except Exception:
                db.invalidate()  # A broken connection must never be reused.
            if not isinstance(exc,Exception):
                raise  # Roll back cancellation, then preserve interrupt semantics.
            # A lost COMMIT acknowledgement cannot establish whether the server
            # committed. Do not misreport zero writes or automatically retry it.
            status='UNKNOWN' if commit_started else 'STOPPED'
            log.warning('manual_pilot run_id=%s status=%s reason=%s',run_id,status,type(exc).__name__)
            return {'status':status,'dry_run':dry_run,'decisions':[],'reason':type(exc).__name__,'run_id':run_id}
