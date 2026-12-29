"""Alle Hintergrundaufträge. Jede Funktion bekommt den Fortschrittsmelder und die Geschichten-ID."""
from ..db import session_scope
from ..errors import NotFound
from ..models import Character, Scene
from ..schemas import StoryParams
from . import experiments, production, storage, writing
from .jobs import handler


@handler("ideen")
def _ideas(progress, story_id, params: dict, count: int) -> dict:
    progress(20, "Ideen werden entwickelt")
    with session_scope() as db:
        return {"ideas": writing.ideas(db, StoryParams.model_validate(params), count)}


@handler("skript")
def _write(progress, story_id, brief: dict | None = None, split: bool = False) -> dict:
    with session_scope() as db:
        s = writing.require_story(db, story_id)
        writing.write(db, s, progress, brief)
        db.commit()
        if split:
            writing.split(db, s, progress)
        return {"score": s.score.get("total")}


@handler("verbessern")
def _improve(progress, story_id, focus: str, note: str = "") -> dict:
    with session_scope() as db:
        s = writing.require_story(db, story_id)
        writing.improve(db, s, progress, focus, note)
        return {"score": s.score.get("total")}


@handler("szenen")
def _split(progress, story_id) -> dict:
    with session_scope() as db:
        s = writing.require_story(db, story_id)
        writing.split(db, s, progress)
        return {"scenes": len(s.scenes)}


@handler("produktion")
def _produce(progress, story_id, mode: str = "final", accept_cost: float | None = None, auto: bool = False) -> dict:
    with session_scope() as db:
        s = writing.require_story(db, story_id)
        if auto and not (s.script or {}).get("beats"):
            writing.write(db, s, progress)
            db.commit()
        if auto and not s.scenes:
            writing.split(db, s, progress)
            db.commit()
        return production.produce(db, s, progress, mode, accept_cost)


@handler("szene")
def _scene(progress, story_id, scene_id: str, what: str, accept_cost: float | None = None, again: bool = True) -> dict:
    """Bild, Stimme oder Animation einer einzelnen Szene neu erzeugen."""
    with session_scope() as db:
        s = writing.require_story(db, story_id)
        sc = db.get(Scene, scene_id)
        if not sc or sc.story_id != s.id:
            raise NotFound("Diese Szene gibt es nicht.")
        st = production.setup(db, s)
        st.limit = accept_cost if accept_cost is not None else st.limit
        if again:
            k = {"bild": "image_seed", "stimme": "voice_seed", "animation": "clip_seed"}[what]
            sc.speech = {**(sc.speech or {}), k: (sc.speech or {}).get(k, 0) + 1}
        if what == "bild":
            sc.locked = False
            progress(20, "Bild wird erzeugt")
            a = production.make_image(db, s, sc, st)
        elif what == "stimme":
            progress(20, "Stimme wird erzeugt")
            a = production.make_voice(db, s, sc, st)
            production.timeline(s)
        else:
            if again:
                sc.clip_id = None
            progress(10, "Bild wird vorbereitet")
            img = production.make_image(db, s, sc, st)
            a = production.make_clip(db, s, sc, img, st, production.SIZE["final"], progress.part(20, 98, "Szene wird animiert"))
        return {"asset_id": a.id if a else None, "spent": round(st.spent, 3)}


@handler("referenz")
def _reference(progress, story_id, character_id: str) -> dict:
    with session_scope() as db:
        c = db.get(Character, character_id)
        if not c:
            raise NotFound("Diese Figur gibt es nicht.")
        from ..models import Story

        st = production.setup(db, Story(options={}, language="de"))
        progress(20, f"Referenzbild für {c.name}")
        return {"asset_id": production.make_reference(db, c, st, None, force=True).id}


@handler("variante")
def _variant(progress, story_id, target_id: str) -> dict:
    with session_scope() as db:
        src, new = writing.require_story(db, story_id), writing.require_story(db, target_id)
        experiments.fill_variant(db, src, new, progress)
        return {"story_id": new.id}


@handler("abtest")
def _abtest(progress, story_id, kind: str) -> dict:
    with session_scope() as db:
        return {"story_ids": experiments.ab_test(db, writing.require_story(db, story_id), kind, progress)}


@handler("aufraeumen")
def _cleanup(progress, story_id) -> dict:
    with session_scope() as db:
        return storage.cleanup(db)
