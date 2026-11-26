"""Separate manual-only Celery application. Normal worker/beat never includes it.

A future approved one-shot consumer must consume ONLY QUEUE. No schedules,
no automatic queue creation and no imports of scheduled task modules.
"""
import os
from uuid import UUID
from celery import Celery
from kombu import Queue
from app.config.settings import settings
from app.database.session import SessionLocal

QUEUE = 'ott.manual-discovery-pilot'
TASK = 'movies.manual_discovery_pilot'
pilot_app = Celery('ott_manual_discovery_pilot', broker=settings.REDIS_URL)
pilot_app.conf.update(
    task_queues=(Queue(QUEUE),), task_default_queue=QUEUE,
    task_routes={TASK: {'queue': QUEUE}}, task_create_missing_queues=False,
    beat_schedule={}, imports=(), include=(), task_ignore_result=True,
    task_serializer='json', accept_content=['json'], worker_prefetch_multiplier=1,
    task_acks_late=False, task_reject_on_worker_lost=False,
)

@pilot_app.task(bind=True, shared=False, name=TASK, soft_time_limit=330, time_limit=360, max_retries=0)
def manual_discovery_pilot(self, *, movie_ids, run_id, languages=('ta',), dry_run=True):
    """Reject generic worker/direct/eager/beat execution before opening a DB."""
    delivery=self.request.delivery_info or {}
    if (self.request.called_directly or self.request.is_eager
        or delivery.get('routing_key')!=QUEUE):
        return {'status':'REJECTED_EXECUTION_PATH'}
    if os.environ.get('OTT_MANUAL_DISCOVERY_PILOT_ENABLED','false')!='true':
        return {'status':'DISABLED'}
    if type(dry_run) is not bool:raise ValueError('Boolean dry_run required')
    if str(UUID(run_id))!=run_id:raise ValueError('Canonical run UUID required')
    from app.services.manual_discovery_pilot import run_manual_pilot
    db=SessionLocal()
    try:
        return run_manual_pilot(db,movie_ids=movie_ids,run_id=run_id,
                                languages=languages,dry_run=dry_run)
    finally:db.close()

