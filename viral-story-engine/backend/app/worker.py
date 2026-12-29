from celery import Celery

from .config import get_settings
from .logs import setup

setup()
s = get_settings()
celery = Celery("vse", broker=s.redis_url)
celery.conf.update(
    task_ignore_result=True,
    task_acks_late=True,  # stirbt ein Worker, wird der Auftrag neu verteilt; fertige Teile kommen aus dem Zwischenspeicher
    task_reject_on_worker_lost=True,
    worker_prefetch_multiplier=1,
    broker_transport_options={"visibility_timeout": 6 * 3600},
    broker_connection_retry_on_startup=True,
)


@celery.task(name="vse.run_job")
def run_job(job_id: str) -> None:
    from .services.jobs import execute

    execute(job_id)
