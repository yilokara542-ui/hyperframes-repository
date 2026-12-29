import re
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, File, Query, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from .. import serialize as out
from ..db import get_db
from ..errors import AppError, Conflict, CostConfirm, NotFound
from ..models import Asset, Character, Job, Scene, Story, Template, now
from ..providers import registry
from ..schemas import AbTestRequest, IdeaRequest, ImproveRequest, ProduceRequest, ScenePatch, StoryCreate, StoryOptions, StoryPatch, VariantRequest
from ..services import experiments, jobs, production, storage, uploads, writing

router = APIRouter(prefix="/api", tags=["Geschichten"])
DB = Annotated[Session, Depends(get_db)]


def _story(db: Session, story_id: str) -> Story:
    return writing.require_story(db, story_id)


def _idle(db: Session, story_id: str) -> None:
    if db.scalar(select(Job.id).where(Job.story_id == story_id, Job.status.in_(jobs.ACTIVE))):
        raise Conflict("Für diese Geschichte läuft gerade ein Auftrag.", "Warte, bis er fertig ist, oder brich ihn ab.")


def _scene(db: Session, story_id: str, scene_id: str) -> Scene:
    sc = db.get(Scene, scene_id)
    if not sc or sc.story_id != story_id:
        raise NotFound("Diese Szene gibt es nicht.")
    return sc


def _full(db: Session, s: Story) -> dict:
    db.flush()
    return out.story(s, db.get(Asset, s.video_id) if s.video_id else None)


@router.post("/ideas")
def ideas(body: IdeaRequest, db: DB):
    return out.job(jobs.start(db, "ideen", params=body.model_dump(exclude={"count"}), count=body.count))


@router.get("/stories")
def list_stories(db: DB, q: str = "", genre: str = "", status: str = "", limit: int = Query(200, le=500)):
    stmt = select(Story).order_by(Story.updated_at.desc()).limit(limit)
    if q:
        like = "%" + re.sub(r"([%_\\])", r"\\\1", q) + "%"
        stmt = stmt.where(or_(Story.title.ilike(like, escape="\\"), Story.description.ilike(like, escape="\\")))
    if genre:
        stmt = stmt.where(Story.genre == genre)
    if status:
        stmt = stmt.where(Story.status == status)
    return [out.story_row(s) for s in db.scalars(stmt)]


@router.post("/stories", status_code=201)
def create(body: StoryCreate, db: DB):
    known = set(db.scalars(select(Character.id).where(Character.id.in_(body.character_ids)))) if body.character_ids else set()
    s = Story(title=body.title or (body.idea[:60] if body.idea else "Neue Geschichte"), description=body.concept, **body.model_dump(include={"idea", "genre", "length_s", "tension", "structure", "perspective", "language"}), options=StoryOptions().model_dump())
    s.script = {"title": body.title, "hook": body.hook, "concept": body.concept, "twist": body.twist, "pattern": body.pattern, "character_ids": [i for i in body.character_ids if i in known]}
    if body.template_id and not db.get(Template, body.template_id):
        raise NotFound("Diese Vorlage gibt es nicht.")
    db.add(s)
    return _full(db, s)


@router.get("/stories/{story_id}")
def read(story_id: str, db: DB):
    return _full(db, _story(db, story_id))


@router.patch("/stories/{story_id}")
def patch(story_id: str, body: StoryPatch, db: DB):
    _idle(db, story_id)
    s = _story(db, story_id)
    if body.title is not None:
        s.title = body.title
    if body.description is not None:
        s.description = body.description
    if body.options is not None:
        for kind in ("llm", "image", "video", "tts"):
            if name := getattr(body.options, f"{kind}_provider"):
                registry.resolve(kind, name)
        extra = {k: v for k, v in (s.options or {}).items() if k.startswith("thumbnail_")}
        s.options = {**extra, **body.options.model_dump()}
        s.approved_at = None
    if body.beats is not None:
        if not body.beats or not any(b.text.strip() for b in body.beats):
            raise AppError("Das Skript darf nicht leer sein.")
        s.script = {**s.script, "beats": [b.model_dump() for b in body.beats if b.text.strip()]}
        s.scenes.clear()
        s.status, s.approved_at = "skript", None
        writing.rescore(db, s)
    return _full(db, s)


@router.delete("/stories/{story_id}", status_code=204)
def delete(story_id: str, db: DB):
    _idle(db, story_id)
    db.delete(_story(db, story_id))
    db.flush()
    storage.cleanup(db)


@router.post("/stories/{story_id}/write")
def write(story_id: str, db: DB, split: bool = False):
    _story(db, story_id)
    return out.job(jobs.start(db, "skript", story_id, split=split))


@router.post("/stories/{story_id}/improve")
def improve(story_id: str, body: ImproveRequest, db: DB):
    _story(db, story_id)
    return out.job(jobs.start(db, "verbessern", story_id, **body.model_dump()))


@router.post("/stories/{story_id}/split")
def split(story_id: str, db: DB):
    _story(db, story_id)
    return out.job(jobs.start(db, "szenen", story_id))


@router.get("/stories/{story_id}/costs")
def costs(story_id: str, db: DB):
    return production.estimate(db, _story(db, story_id))


def _confirm(db: Session, s: Story, accept: float | None) -> float | None:
    """Kostenpflichtige Läufe brauchen eine ausdrückliche Bestätigung."""
    e = production.estimate(db, s)
    if e["total"] > 0 and accept is None:
        raise CostConfirm(e["total"])
    return accept


@router.post("/stories/{story_id}/produce")
def produce(story_id: str, body: ProduceRequest, db: DB):
    s = _story(db, story_id)
    accept = None if body.mode == "vorschau" else _confirm(db, s, body.accept_cost)
    return out.job(jobs.start(db, "produktion", story_id, mode=body.mode, accept_cost=accept, auto=body.mode == "final"))


@router.post("/stories/{story_id}/approve")
def approve(story_id: str, db: DB, value: bool = True):
    s = _story(db, story_id)
    if value and not storage.get(db, s.video_id):
        raise AppError("Es gibt noch kein fertiges Video.", "Rendere das Video zuerst.")
    s.approved_at, s.status = (now(), "freigegeben") if value else (None, "fertig" if s.video_id else s.status)
    return _full(db, s)


@router.get("/stories/{story_id}/export")
def export(story_id: str, db: DB, what: Literal["video", "vorschaubild", "text"] = "video"):
    s = _story(db, story_id)
    name = re.sub(r"[^\w-]+", "-", s.title, flags=re.ASCII).strip("-").lower() or "video"
    if what == "text":
        from fastapi.responses import PlainTextResponse

        return PlainTextResponse(f"{s.title}\n\n{s.description}\n\n" + " ".join(x.voice_over for x in s.scenes), headers={"Content-Disposition": f'attachment; filename="{name}.txt"'})
    if s.approved_at is None:
        raise Conflict("Das Video ist noch nicht freigegeben.", "Sieh es dir an und klicke auf „Freigeben“.")
    a = storage.require(db, s.video_id if what == "video" else s.thumbnail_id)
    p = storage.path_of(a)
    return FileResponse(p, media_type=a.mime, filename=name + p.suffix)


@router.post("/stories/{story_id}/duplicate", status_code=201)
def duplicate(story_id: str, db: DB):
    return _full(db, experiments.copy(db, _story(db, story_id)))


@router.post("/stories/{story_id}/continue")
def continue_(story_id: str, db: DB):
    n = experiments.continue_series(db, _story(db, story_id))
    db.commit()
    return {"story_id": n.id, "job": out.job(jobs.start(db, "skript", n.id, split=True))}


@router.post("/stories/{story_id}/variant")
def variant(story_id: str, body: VariantRequest, db: DB):
    s = _story(db, story_id)
    n = experiments.new_variant(db, s, body.genre)
    db.commit()
    return {"story_id": n.id, "job": out.job(jobs.start(db, "variante", story_id, target_id=n.id))}


@router.post("/stories/{story_id}/abtest")
def abtest(story_id: str, body: AbTestRequest, db: DB):
    _story(db, story_id)
    return out.job(jobs.start(db, "abtest", story_id, kind=body.kind))


@router.get("/stories/{story_id}/compare")
def compare(story_id: str, db: DB):
    return experiments.compare(db, _story(db, story_id))


# ------------------------------------------------------------------ Szenen
@router.patch("/stories/{story_id}/scenes/{scene_id}")
def patch_scene(story_id: str, scene_id: str, body: ScenePatch, db: DB):
    _idle(db, story_id)
    s, sc = _story(db, story_id), _scene(db, story_id, scene_id)
    data = body.model_dump(exclude_unset=True)
    if "speech" in data:
        data["speech"] = {**(sc.speech or {}), **{k: v for k, v in (data["speech"] or {}).items() if k in ("speed", "tone")}}
    if data.get("character_ids") is not None:
        data["character_ids"] = [i for i in data["character_ids"] if db.get(Character, i)]
    for k, v in data.items():
        if v is not None:
            setattr(sc, k, v)
    if {"image_description", "camera", "lighting", "background", "emotion", "character_ids", "action"} & data.keys():
        writing.refresh_prompt(db, sc)
    s.approved_at = None
    return _full(db, s)


@router.post("/stories/{story_id}/scenes/{scene_id}/{what}")
def redo(story_id: str, scene_id: str, what: Literal["bild", "stimme", "animation"], db: DB, accept_cost: float | None = None, again: bool = True):
    s, sc = _story(db, story_id), _scene(db, story_id, scene_id)
    st = production.setup(db, s)
    prov, kind = {"bild": (st.image, "image"), "stimme": (st.tts, "tts"), "animation": (st.video, "video")}[what]
    if production.paid(kind, prov) and accept_cost is None:
        p = st.prices
        cost = {"bild": p.image, "stimme": len(sc.voice_over) / 1000 * p.tts_per_1k_chars, "animation": registry.PROVIDERS["video"][st.video].billed_seconds(production._ModelOnly(production._model("video", st.video)), sc.end - sc.start) * p.video_second}[what]
        raise CostConfirm(cost)
    return out.job(jobs.start(db, "szene", story_id, scene_id=scene_id, what=what, accept_cost=accept_cost, again=again))


@router.post("/stories/{story_id}/scenes/{scene_id}/upload/{what}")
def upload(story_id: str, scene_id: str, what: Literal["bild", "clip"], db: DB, file: Annotated[UploadFile, File()]):
    """Eigenes Bild oder eigener Clip, etwa aus einem Werkzeug ohne API."""
    _idle(db, story_id)
    s, sc = _story(db, story_id), _scene(db, story_id, scene_id)
    if what == "bild":
        sc.image_id, sc.locked, sc.clip_id = uploads.image(db, file, s.id).id, True, None
    else:
        sc.clip_id = uploads.clip(db, file, s.id).id
    s.approved_at = None
    return _full(db, s)


@router.delete("/stories/{story_id}/scenes/{scene_id}/upload")
def drop_upload(story_id: str, scene_id: str, db: DB):
    _idle(db, story_id)
    s, sc = _story(db, story_id), _scene(db, story_id, scene_id)
    if sc.locked:
        sc.image_id, sc.locked = None, False
    sc.clip_id = None
    return _full(db, s)
