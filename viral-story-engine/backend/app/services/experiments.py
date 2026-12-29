"""Kopien, eigenständige Varianten, Fortsetzungen und A/B-Tests."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..errors import AppError
from ..models import Scene, Story, VideoStat
from ..schemas import StoryOptions
from ..story import framework as fw
from . import writing

COPY = ("description", "idea", "genre", "language", "length_s", "tension", "structure", "perspective")
SCENE_COPY = [c.name for c in Scene.__table__.c if c.name not in ("id", "story_id", "created_at", "updated_at")]


def copy(db: Session, s: Story, relation: str = "kopie", label: str = "Kopie", with_scenes: bool = True) -> Story:
    n = Story(**{k: getattr(s, k) for k in COPY}, title=f"{s.title} ({label})"[:200], options=dict(s.options or {}), parent_id=s.id, relation=relation, variant_label=label[:80])
    n.script, n.score, n.originality, n.duration_s = dict(s.script or {}), dict(s.score or {}), dict(s.originality or {}), s.duration_s
    if with_scenes:
        for sc in s.scenes:
            n.scenes.append(Scene(**{k: getattr(sc, k) for k in SCENE_COPY}))
    n.status = "szenen" if n.scenes else "skript" if n.script.get("beats") else "entwurf"
    db.add(n)
    db.flush()
    return n


def new_variant(db: Session, s: Story, genre: str) -> Story:
    n = Story(title=f"{s.title} – {fw.GENRES[genre]}"[:200], idea="", genre=genre, language=s.language, length_s=s.length_s, tension=s.tension, structure="einzel", perspective=s.perspective, options=dict(s.options or {}), parent_id=s.id, relation="variante", variant_label=fw.GENRES[genre])
    db.add(n)
    db.flush()
    return n


def fill_variant(db: Session, src: Story, new: Story, progress) -> None:
    brief = fw.variant_brief({"idea": src.idea, "description": src.description, "pattern": (src.script or {}).get("pattern", "")}, new.genre)
    writing.write(db, new, progress, brief)
    db.commit()
    writing.split(db, new, progress)


def continue_series(db: Session, s: Story) -> Story:
    total = fw.PARTS[s.structure]
    if total == 1:
        raise AppError("Diese Geschichte ist abgeschlossen.", "Wähle beim Anlegen Zweiteiler, Dreiteiler oder Serie.")
    if not (s.script or {}).get("beats"):
        raise AppError("Dieser Teil hat noch kein Skript.")
    if total and s.part >= total:
        raise AppError("Das war schon der letzte Teil.")
    s.series_id = s.series_id or s.id
    if db.scalar(select(Story.id).where(Story.series_id == s.series_id, Story.part == s.part + 1, Story.relation == "fortsetzung")):
        raise AppError(f"Teil {s.part + 1} gibt es schon.")
    n = Story(**{k: getattr(s, k) for k in COPY if k != "description"}, title=f"{s.title.split(' – Teil')[0]} – Teil {s.part + 1}"[:200], options=dict(s.options or {}), series_id=s.series_id, part=s.part + 1, parent_id=s.id, relation="fortsetzung")
    n.script = {"character_ids": s.script.get("character_ids", []), "title": s.title.split(" – Teil")[0], "pattern": ""}
    db.add(n)
    db.flush()
    return n


def ab_test(db: Session, s: Story, kind: str, progress) -> list[str]:
    """Legt Fassungen an, die sich nur in einem Merkmal unterscheiden. Bilder und Stimme werden wiederverwendet."""
    if not s.scenes:
        raise AppError("Für einen A/B-Test braucht die Geschichte fertige Szenen.")
    out: list[Story] = []
    if kind == "hook":
        progress(20, "Neue Hooks werden geschrieben")
        for i, h in enumerate(writing.hooks(db, s)):
            n = copy(db, s, "abtest", f"Hook {'BC'[i]}")
            hooks = [sc for sc in n.scenes if sc.section == "hook"] or [n.scenes[0]]
            hooks[0].voice_over = h
            for sc in hooks[1:]:
                n.scenes.remove(sc)
            n.script = {**n.script, "beats": [{"section": "hook", "text": h}, *[b for b in n.script["beats"] if b["section"] != "hook"]]}
            writing.rescore(db, n)
            out.append(n)
    elif kind == "anfang":
        n = copy(db, s, "abtest", "Anfang B", with_scenes=False)
        db.commit()
        writing.improve(db, n, progress, "hook", "Schreibe hook und setup komplett neu mit einem anderen Einstieg in dieselbe Handlung. Ab der ersten escalation bleibt der Text gleich.")
        db.commit()
        writing.split(db, n, progress)
        out.append(n)
    elif kind == "untertitel":
        n = copy(db, s, "abtest", "Untertitel B")
        o = StoryOptions.model_validate(n.options)
        st = o.subtitle_style
        o.subtitle_style = st.model_copy(update={"max_words": 1 if st.max_words > 1 else 4, "size": min(120, st.size + 18) if st.max_words > 1 else 66, "position": 0.5 if st.position > 0.55 else 0.66})
        n.options = {**n.options, **o.model_dump()}
        out.append(n)
    elif kind == "vorschaubild":
        k = next((i for i, sc in enumerate(s.scenes) if sc.section == "twist"), len(s.scenes) // 2)
        n = copy(db, s, "abtest", "Vorschaubild B")
        n.options = {**(n.options or {}), "thumbnail_scene": k, "thumbnail_layout": "oben", "thumbnail_text": fw.sentences(s.script["beats"][0]["text"])[0][:80]}
        out.append(n)
    else:
        base = StoryOptions.model_validate(s.options or {}).speed
        for label, f in (("Tempo langsamer", 0.92), ("Tempo schneller", 1.1)):
            n = copy(db, s, "abtest", label)
            n.options = {**(n.options or {}), "speed": round(max(0.7, min(1.2, base * f)), 2)}
            out.append(n)
    for n in out:  # gleicher Titel, der Unterschied steht im Etikett
        n.title = f"{s.title} ({n.variant_label})"[:200]
    db.flush()
    return [n.id for n in out]


def compare(db: Session, s: Story) -> list[dict]:
    """Alle Fassungen eines A/B-Tests mit eingetragenen Statistiken."""
    root = s.parent_id if s.relation == "abtest" and s.parent_id else s.id
    rows = db.scalars(select(Story).where((Story.id == root) | ((Story.parent_id == root) & (Story.relation == "abtest"))).order_by(Story.created_at)).all()
    out = []
    for r in rows:
        st = db.scalars(select(VideoStat).where(VideoStat.story_id == r.id).order_by(VideoStat.updated_at.desc())).first()
        out.append({"id": r.id, "label": r.variant_label if r.relation == "abtest" else "Original (A)", "status": r.status, "video_id": r.video_id, "thumbnail_id": r.thumbnail_id, "stats": {k: getattr(st, k) for k in ("views", "likes", "shares", "saves", "completion_rate", "retention_3s", "avg_watch_s")} if st else None})
    return out
