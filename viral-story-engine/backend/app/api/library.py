"""Figuren, Vorlagen, Stimmen, Töne, Dateien, Aufträge, Statistik, Einstellungen, Übersicht."""
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, File, Form, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .. import serialize as out
from ..db import get_db
from ..errors import AppError, Conflict, CostConfirm, NotFound
from ..media import dsp
from ..models import Asset, Character, CostEntry, Job, Scene, Story, Template, VideoStat
from ..providers import registry
from ..schemas import GENRES, AppSettings, CharacterIn, Sound, StatIn, TemplateIn
from ..services import analytics, config_store, jobs, production, storage, uploads

router = APIRouter(prefix="/api")
DB = Annotated[Session, Depends(get_db)]


def _get(db: Session, model, id_: str, name: str):
    x = db.get(model, id_)
    if not x:
        raise NotFound(f"{name} gibt es nicht.")
    return x


@router.get("/health")
def health(db: DB):
    db.execute(select(1))
    return {"ok": True}


# ------------------------------------------------------------------ Übersicht
@router.get("/dashboard")
def dashboard(db: DB):
    st = dict(db.execute(select(Story.status, func.count()).group_by(Story.status)).all())
    made = db.scalars(select(Story).where(Story.video_id.is_not(None))).all()
    costs = dict(db.execute(select(CostEntry.category, func.sum(CostEntry.amount)).group_by(CostEntry.category)).all())
    genres = db.execute(select(VideoStat.genre, func.count(), func.avg(VideoStat.views)).where(VideoStat.genre != "").group_by(VideoStat.genre).order_by(func.avg(VideoStat.views).desc())).all()
    return {
        "videos": len(made), "stories": db.scalar(select(func.count()).select_from(Story)), "scripts_done": sum(v for k, v in st.items() if k != "entwurf"), "status": st,
        "avg_length": round(sum(s.duration_s or 0 for s in made) / len(made), 1) if made else None,
        "costs": {k: round(float(v), 2) for k, v in costs.items()}, "cost_total": round(sum(float(v) for v in costs.values()), 2),
        "recent": [out.story_row(s) for s in db.scalars(select(Story).order_by(Story.updated_at.desc()).limit(6))],
        "jobs": [out.job(j) for j in db.scalars(select(Job).where(Job.status.in_(jobs.ACTIVE)).order_by(Job.created_at))],
        "formats": [{"genre": GENRES.get(g, g), "count": n, "views": round(float(v or 0))} for g, n, v in genres[:5]],
    }


# ------------------------------------------------------------------ Aufträge
@router.get("/jobs")
def list_jobs(db: DB, story_id: str = "", active: bool = False):
    q = select(Job).order_by(Job.created_at.desc()).limit(50)
    if story_id:
        q = q.where(Job.story_id == story_id)
    if active:
        q = q.where(Job.status.in_(jobs.ACTIVE))
    return [out.job(j) for j in db.scalars(q)]


@router.get("/jobs/{job_id}")
def read_job(job_id: str, db: DB):
    return out.job(_get(db, Job, job_id, "Diesen Auftrag"))


@router.post("/jobs/{job_id}/cancel")
def cancel_job(job_id: str, db: DB):
    j = _get(db, Job, job_id, "Diesen Auftrag")
    if j.status in jobs.ACTIVE:
        j.cancel = True
        if j.status == "wartet":
            j.status, j.message = "abgebrochen", "Abgebrochen"
        else:
            j.message = "Wird abgebrochen"
    db.flush()
    return out.job(j)


# ------------------------------------------------------------------ Figuren
@router.get("/characters")
def characters(db: DB):
    return [out.character(c) for c in db.scalars(select(Character).order_by(Character.created_at.desc()))]


@router.post("/characters", status_code=201)
def add_character(body: CharacterIn, db: DB):
    c = Character(**body.model_dump())
    db.add(c)
    db.flush()
    return out.character(c)


@router.put("/characters/{cid}")
def edit_character(cid: str, body: CharacterIn, db: DB):
    from ..services.writing import refresh_prompt

    c = _get(db, Character, cid, "Diese Figur")
    for k, v in body.model_dump().items():
        setattr(c, k, v)
    db.flush()
    for sc in db.scalars(select(Scene)):  # neue Beschreibung wirkt sofort in allen Bild-Prompts
        if cid in (sc.character_ids or []):
            refresh_prompt(db, sc)
    return out.character(c)


@router.delete("/characters/{cid}", status_code=204)
def delete_character(cid: str, db: DB):
    c = _get(db, Character, cid, "Diese Figur")
    n = sum(1 for ids in db.scalars(select(Scene.character_ids)) if cid in (ids or []))
    if n:
        raise Conflict(f"Diese Figur kommt noch in {n} Szenen vor.", "Entferne sie zuerst aus den Szenen.")
    db.delete(c)


@router.post("/characters/{cid}/reference")
def reference(cid: str, db: DB, accept_cost: float | None = None):
    _get(db, Character, cid, "Diese Figur")
    st = production.setup(db, Story(options={}, language="de"))
    if production.paid("image", st.image) and accept_cost is None:
        raise CostConfirm(st.prices.image)
    return out.job(jobs.start(db, "referenz", character_id=cid))


@router.post("/characters/{cid}/upload")
def upload_reference(cid: str, db: DB, file: Annotated[UploadFile, File()]):
    c = _get(db, Character, cid, "Diese Figur")
    c.reference_id = uploads.image(db, file, "referenzen").id
    return out.character(c)


# ------------------------------------------------------------------ Vorlagen
@router.get("/templates")
def templates(db: DB):
    return [{"id": t.id, "name": t.name, "description": t.description, "params": t.params, "builtin": t.builtin} for t in db.scalars(select(Template).order_by(Template.builtin.desc(), Template.created_at))]


@router.post("/templates", status_code=201)
def add_template(body: TemplateIn, db: DB):
    t = Template(name=body.name, description=body.description, params=body.params.model_dump())
    db.add(t)
    db.flush()
    return {"id": t.id}


@router.delete("/templates/{tid}", status_code=204)
def delete_template(tid: str, db: DB):
    t = _get(db, Template, tid, "Diese Vorlage")
    if t.builtin:
        raise AppError("Mitgelieferte Vorlagen können nicht gelöscht werden.")
    db.delete(t)


# ------------------------------------------------------------------ Stimmen und Töne
@router.get("/voices")
def voices(db: DB):
    """Stimmen aus dem eigenen ElevenLabs-Konto."""
    return registry.get("tts", "elevenlabs").voices()


@router.get("/sounds")
def sounds(db: DB):
    own = [out.asset(a) for a in db.scalars(select(Asset).where(Asset.kind.in_(("sound", "music"))).order_by(Asset.created_at.desc()))]
    return {"kinds": list(Sound.__args__), "moods": [*dsp.MOODS, "stille"], "license": dsp.LICENSE, "own": own}


@router.get("/sounds/preview/{kind}")
def sound_preview(kind: str):
    """Hörprobe eines selbst erzeugten Geräuschs oder einer Musikstimmung."""
    if kind not in Sound.__args__ and kind not in dsp.MOODS:
        raise NotFound("Dieses Geräusch gibt es nicht.")
    from ..config import get_settings

    d = get_settings().media_dir / "hoerproben"
    d.mkdir(parents=True, exist_ok=True)
    f = d / f"{kind}-v1.wav"
    if not f.exists():
        x = dsp.music([(0, 9, kind)], 9) * 0.5 if kind in dsp.MOODS else (lambda r: r[0] * min(0.9, r[1] * 1.6))(dsp.sound(kind, 4))
        tmp = f.with_suffix(".tmp")
        dsp.write_wav(tmp, x)
        tmp.replace(f)
    return FileResponse(f, media_type="audio/wav")


@router.post("/sounds", status_code=201)
def add_sound(db: DB, file: Annotated[UploadFile, File()], kind: Annotated[Literal["sound", "music"], Form()], name: Annotated[str, Form()], license: Annotated[str, Form()], replaces: Annotated[str, Form()] = ""):
    if kind == "sound" and replaces not in Sound.__args__:
        raise AppError("Wähle aus, welches Geräusch ersetzt werden soll.")
    return out.asset(uploads.audio(db, file, kind, name, license, replaces if kind == "sound" else ""))


@router.delete("/sounds/{aid}", status_code=204)
def delete_sound(aid: str, db: DB):
    a = _get(db, Asset, aid, "Diese Datei")
    if a.kind not in ("sound", "music"):
        raise AppError("Das ist kein eigener Ton.")
    storage.path_of(a).unlink(missing_ok=True)
    db.delete(a)


@router.get("/assets/{aid}/file")
def file(aid: str, db: DB):
    a = storage.require(db, aid)
    return FileResponse(storage.path_of(a), media_type=a.mime, headers={"Cache-Control": "private, max-age=31536000, immutable"})


@router.post("/cleanup")
def cleanup(db: DB):
    if db.scalar(select(Job.id).where(Job.status.in_(jobs.ACTIVE))):
        raise Conflict("Es läuft noch ein Auftrag.", "Räume auf, wenn alle Aufträge fertig sind.")
    return storage.cleanup(db)


# ------------------------------------------------------------------ Statistik
@router.get("/stats")
def stats(db: DB):
    return {"videos": [out.stat(v) for v in db.scalars(select(VideoStat).order_by(VideoStat.created_at.desc()))], "report": analytics.report(db)}


def _fill(db: Session, v: VideoStat, body: StatIn) -> dict:
    for k, x in body.model_dump().items():
        setattr(v, k, x)
    if body.story_id:
        analytics.link(v, _get(db, Story, body.story_id, "Diese Geschichte"))
    db.add(v)
    db.flush()
    return out.stat(v)


@router.post("/stats", status_code=201)
def add_stat(body: StatIn, db: DB):
    return _fill(db, VideoStat(), body)


@router.put("/stats/{vid}")
def edit_stat(vid: str, body: StatIn, db: DB):
    return _fill(db, _get(db, VideoStat, vid, "Diesen Eintrag"), body)


@router.delete("/stats/{vid}", status_code=204)
def delete_stat(vid: str, db: DB):
    db.delete(_get(db, VideoStat, vid, "Diesen Eintrag"))


@router.post("/stats/import/csv")
def import_csv(db: DB, file: Annotated[UploadFile, File()]):
    raw = file.file.read((5 << 20) + 1)
    if len(raw) > 5 << 20:
        raise AppError("Die Datei ist zu groß. Erlaubt sind 5 MB.")
    return analytics.import_csv(db, raw)


@router.post("/stats/import/tiktok")
def import_tiktok(db: DB):
    return analytics.import_tiktok(db)


# ------------------------------------------------------------------ Einstellungen
@router.get("/settings")
def read_settings(db: DB):
    return {"settings": config_store.load(db).model_dump(), "integrations": registry.status()}


@router.put("/settings")
def write_settings(body: AppSettings, db: DB):
    for kind, name in body.providers.model_dump().items():
        if name != "auto":
            registry.resolve(kind, name)
    return config_store.save(db, body).model_dump()
