"""Hintergrundaufträge mit Fortschritt und Abbruch. Läuft über Celery oder, ohne Redis, in Threads."""
import logging
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from ..config import get_settings
from ..db import session_scope
from ..errors import AppError, Conflict, JobCancelled
from ..models import Job, Story

log = logging.getLogger(__name__)
ACTIVE = ("wartet", "läuft")
HANDLERS: dict[str, Callable] = {}
_pool: ThreadPoolExecutor | None = None


def handler(kind: str):
    def deco(f):
        HANDLERS[kind] = f
        return f

    return deco


class Progress:
    """Meldet Fortschritt in eigener Transaktion, damit die Oberfläche ihn sofort sieht."""

    def __init__(self, job_id: str):
        self.job_id, self.last = job_id, (-1, "")

    def __call__(self, percent: float, message: str = "") -> None:
        p = int(max(0, min(99, percent)))
        with session_scope() as db:
            job = db.get(Job, self.job_id)
            if job is None or job.cancel:
                raise JobCancelled
            if (p, message) != self.last:
                job.progress, job.message = p, (message or job.message)[:300]
                self.last = (p, message)

    def part(self, a: float, b: float, message: str) -> Callable[[float], None]:
        return lambda x: self(a + (b - a) * max(0.0, min(1.0, x)), message)


def start(db: Session, kind: str, story_id: str | None = None, /, **params) -> Job:
    if story_id:
        db.execute(select(Story.id).where(Story.id == story_id).with_for_update())  # verhindert zwei gleichzeitige Starts
        if db.scalar(select(Job.id).where(Job.story_id == story_id, Job.status.in_(ACTIVE))):
            raise Conflict("Für diese Geschichte läuft bereits ein Auftrag.", "Warte, bis er fertig ist, oder brich ihn ab.")
    job = Job(kind=kind, story_id=story_id, params=params)
    db.add(job)
    db.commit()  # der Worker muss den Auftrag sehen können
    try:
        dispatch(job.id)
    except Exception as e:
        job.status, job.error, job.hint = "fehler", "Die Auftragsverarbeitung ist nicht erreichbar.", "Läuft Redis und der Worker? Siehe README, Abschnitt Fehlerhilfe."
        db.commit()
        log.exception("Auftrag %s konnte nicht übergeben werden", job.id)
        raise AppError(job.error, job.hint) from e
    return job


def dispatch(job_id: str) -> None:
    global _pool
    if get_settings().job_backend == "celery":
        from ..worker import run_job

        run_job.apply_async(args=[job_id], retry=False)
        return
    if _pool is None:
        _pool = ThreadPoolExecutor(2, thread_name_prefix="vse")
    _pool.submit(execute, job_id)


def execute(job_id: str) -> None:
    from . import tasks  # noqa: F401  registriert die Handler

    with session_scope() as db:
        job = db.get(Job, job_id)
        if job is None or job.status not in ACTIVE:
            return
        if job.cancel:
            job.status, job.message = "abgebrochen", "Abgebrochen"
            return
        job.status, job.message = "läuft", "Wird gestartet"
        kind, story_id, params = job.kind, job.story_id, dict(job.params)
    log.info("Auftrag %s (%s) startet", job_id, kind)
    status, error, hint, result = "fertig", "", "", {}
    try:
        result = HANDLERS[kind](Progress(job_id), story_id, **params) or {}
    except JobCancelled:
        status = "abgebrochen"
    except AppError as e:
        status, error, hint = "fehler", e.message, e.hint
        log.warning("Auftrag %s: %s (%s)", job_id, e.message, e.hint)
    except Exception:
        status, error, hint = "fehler", "Ein unerwarteter Fehler ist aufgetreten.", f"Auftrag {job_id}. Details stehen im Protokoll des Workers."
        log.exception("Auftrag %s ist abgestürzt", job_id)
    with session_scope() as db:
        job = db.get(Job, job_id)
        if job is None:
            return
        job.status, job.error, job.hint, job.result = status, error, hint, result
        job.message = {"fertig": "Fertig", "abgebrochen": "Abgebrochen", "fehler": error}[status][:300]
        if status == "fertig":
            job.progress = 100


def recover() -> None:
    """Nach einem Neustart im Thread-Betrieb können alte Aufträge nicht mehr laufen."""
    if get_settings().job_backend != "thread":
        return
    with session_scope() as db:
        db.execute(update(Job).where(Job.status.in_(ACTIVE)).values(status="fehler", error="Durch einen Neustart unterbrochen.", hint="Starte den Auftrag noch einmal. Fertige Teile werden wiederverwendet.", message="Unterbrochen"))
