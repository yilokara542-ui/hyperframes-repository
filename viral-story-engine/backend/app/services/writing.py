"""Schreibt Skripte, bewertet und überarbeitet sie, teilt sie in Szenen."""
import logging

from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import brand
from ..errors import AppError, NotFound
from ..models import Character, CostEntry, Scene, Story
from ..providers import registry
from ..schemas import CharacterDraft, HookList, IdeaList, Judgement, SceneList, Script, StoryParams
from ..story import framework as fw
from ..story import quality
from . import config_store

log = logging.getLogger(__name__)
MAX_ROUNDS = 3
CHAR_FIELDS = tuple(CharacterDraft.model_fields)


class Writer:
    """Ein Sprachmodell samt Kostenerfassung für eine Geschichte."""

    def __init__(self, db: Session, story: Story | None, provider: str | None = None):
        self.db, self.story = db, story
        cfg = config_store.load(db)
        self.prices = cfg.prices
        self.llm = registry.get("llm", provider or ((story.options or {}).get("llm_provider") if story else None) or cfg.providers.llm)

    def ask(self, task: str, prompt: str, schema, **context):
        r = self.llm.generate(task, prompt, schema, context)
        if self.llm.paid:
            usd = r.tokens_in / 1e6 * self.prices.llm_input_per_mtok + r.tokens_out / 1e6 * self.prices.llm_output_per_mtok
            self.db.add(CostEntry(story_id=self.story.id if self.story else None, category="text", provider=self.llm.name, amount=usd, detail=f"{task}: {r.tokens_in} + {r.tokens_out} Tokens"))
            self.db.commit()  # Kosten sind entstanden, auch wenn ein späterer Schritt scheitert
        return r.data


def params_of(s: Story) -> StoryParams:
    return StoryParams(idea=s.idea, genre=s.genre, length_s=s.length_s, tension=s.tension, structure=s.structure, perspective=s.perspective, language=s.language)


def library(db: Session, exclude: Story | None = None) -> list[dict]:
    out = []
    for s in db.scalars(select(Story)):
        if not (s.script or {}).get("beats") or (exclude and (s.id == exclude.id or (exclude.series_id and s.series_id == exclude.series_id) or s.relation in ("kopie", "abtest") and exclude.id == s.parent_id or exclude.relation in ("kopie", "abtest") and s.id == exclude.parent_id)):
            continue
        out.append({"id": s.id, "title": s.title, "text": fw.script_text(s.script), "pattern": s.script.get("pattern", "")})
    return out


def ideas(db: Session, p: StoryParams, count: int) -> list[dict]:
    lib = library(db)
    w = Writer(db, None)
    res: IdeaList = w.ask("ideas", fw.ideas_prompt(p, count, lib), IdeaList, params=p, count=count)
    out = []
    for i in res.ideas[:count]:
        d = i.model_dump()
        d["check"] = quality.originality(f"{i.hook} {i.concept} {i.twist}", i.pattern, lib)
        out.append(d)
    return out


def _characters(db: Session, story: Story) -> list[Character]:
    ids = (story.script or {}).get("character_ids", [])
    found = {c.id: c for c in db.scalars(select(Character).where(Character.id.in_(ids)))} if ids else {}
    return [found[i] for i in ids if i in found]


def as_dict(c: Character) -> dict:
    return {f: getattr(c, f) for f in CHAR_FIELDS}


def adopt_characters(db: Session, story: Story, drafts: list[dict], fixed: list[Character]) -> list[str]:
    """Bestehende Figuren bleiben unverändert, neue werden angelegt."""
    known = {c.name.lower(): c for c in fixed}
    ids = []
    for d in drafts[:6]:
        c = known.get(d["name"].lower()) or db.scalars(select(Character).where(Character.name == d["name"], Character.face == d["face"], Character.clothing == d["clothing"])).first()
        if c is not None:
            known[c.name.lower()] = c
        else:
            limits = {k: Character.__table__.c[k].type.length for k in CHAR_FIELDS if getattr(Character.__table__.c[k].type, "length", None)}
            c = Character(**{k: (v[: limits[k]] if k in limits else v) for k, v in d.items() if k in CHAR_FIELDS})
            db.add(c)
            db.flush()
            known[c.name.lower()] = c
        ids.append(c.id)
    return list(dict.fromkeys([*ids, *(c.id for c in fixed if c.id not in ids)]))


def rate(w: Writer, p: StoryParams, script: dict, part: int) -> dict:
    issues = quality.check_rules(script, p, part)
    j: Judgement = w.ask("judge", fw.judge_prompt(p, script, part), Judgement, params=p, script=script, part=part)
    scores = j.scores.model_dump()
    return {"scores": scores, "total": quality.total_score(scores, issues), "issues": issues, "problems": j.problems, "strengths": j.strengths, "judge": w.llm.name}


def write(db: Session, story: Story, progress, brief: dict | None = None) -> None:
    """Skript schreiben, bewerten und unter 75 Punkten bis zu dreimal überarbeiten. Die beste Fassung gewinnt."""
    p, w = params_of(story), Writer(db, story)
    brief = brief or {k: story.script.get(k, "") for k in ("title", "hook", "concept", "twist", "pattern", "aufgabe", "ausgangslage", "twist_der_vorlage_vermeiden")}
    fixed = _characters(db, story)
    previous = [fw.script_text(s.script) for s in db.scalars(select(Story).where(Story.series_id == story.series_id, Story.part < story.part, Story.relation.not_in(("kopie", "variante", "abtest"))).order_by(Story.part))] if story.series_id and story.part > 1 else []
    progress(8, "Skript wird geschrieben")
    chars = [as_dict(c) for c in fixed]
    script = w.ask("script", fw.script_prompt(p, brief, chars, story.part, previous), Script, params=p, brief=brief, characters=chars, part=story.part).model_dump()
    _improve_until_good(db, story, w, p, script, progress, fixed)


def _improve_until_good(db, story, w, p, script, progress, fixed, focus="gesamt", note="", first_round=0) -> None:
    lib, best, history = library(db, story), None, []
    for i in range(first_round, MAX_ROUNDS + 1):
        progress(25 + i * 16, "Geschichte wird bewertet")
        score = rate(w, p, script, story.part)
        orig = quality.originality(fw.script_text(script), script.get("pattern", ""), lib)
        history.append(score["total"])
        rank = (orig["ok"], score["total"] >= quality.THRESHOLD and not score["issues"], score["total"])
        if best is None or rank > best[0]:
            best = (rank, script, score, orig)
        if (rank[0] or not w.llm.paid) and rank[1] or i == MAX_ROUNDS or (not w.llm.paid and len(history) > 1):
            break
        progress(33 + i * 16, f"{score['total']} Punkte: Geschichte wird überarbeitet")
        todo = [*score["issues"], *orig["warnings"], *score["problems"]][:8]
        script = w.ask("revise", fw.revise_prompt(p, script, todo, story.part, focus, note), Script, params=p, script=script, focus=focus, part=story.part).model_dump()
    _, script, score, orig = best
    script["character_ids"] = adopt_characters(db, story, script.pop("characters", []), fixed)
    score["history"], score["passed"] = history, score["total"] >= quality.THRESHOLD
    story.script, story.score, story.originality = script, score, orig
    story.title, story.description, story.status = script["title"][:200] or story.title, script["description"], "skript"
    story.scenes.clear()
    db.flush()


def improve(db: Session, story: Story, progress, focus: str, note: str) -> None:
    if not (story.script or {}).get("beats"):
        raise AppError("Es gibt noch kein Skript.", "Klicke zuerst auf „Skript schreiben“.")
    p, w = params_of(story), Writer(db, story)
    fixed = _characters(db, story)
    base = {**story.script, "characters": [as_dict(c) for c in fixed]}
    base.pop("character_ids", None)
    progress(10, "Schwächen werden behoben")
    todo = [*(story.score or {}).get("issues", []), *(story.score or {}).get("problems", [])][:8]
    script = w.ask("revise", fw.revise_prompt(p, base, todo, story.part, focus, note), Script, params=p, script=base, focus=focus, part=story.part).model_dump()
    _improve_until_good(db, story, w, p, script, progress, fixed, focus, note, first_round=1)


def rescore(db: Session, story: Story) -> None:
    """Nach Handänderungen: Regeln und Originalität sofort neu prüfen; das KI-Urteil bleibt und wird als veraltet markiert."""
    p = params_of(story)
    issues = quality.check_rules(story.script, p, story.part)
    old = dict(story.score or {})
    if old.get("scores"):
        old.update(issues=issues, total=quality.total_score(old["scores"], issues), stale=True)
        old["passed"] = old["total"] >= quality.THRESHOLD
        story.score = old
    story.originality = quality.originality(fw.script_text(story.script), story.script.get("pattern", ""), library(db, story))


def repair_ranges(ranges: list[tuple[int, int]], n: int) -> list[tuple[int, int]]:
    """Macht aus Satzbereichen eine lückenlose, überschneidungsfreie Folge 1..n."""
    out, nxt = [], 1
    for _, last in ranges:
        if nxt > n:
            break
        last = max(nxt, min(last, n))
        out.append((nxt, last))
        nxt = last + 1
    if not out:
        return [(1, n)]
    out[-1] = (out[-1][0], n)
    return out


def split(db: Session, story: Story, progress) -> None:
    beats = (story.script or {}).get("beats")
    if not beats:
        raise AppError("Es gibt noch kein Skript.", "Klicke zuerst auf „Skript schreiben“.")
    p, w = params_of(story), Writer(db, story)
    chars = _characters(db, story)
    sents, sections = [], []
    for b in beats:
        for s in fw.sentences(b["text"]):
            sents.append(s)
            sections.append(b["section"])
    progress(55, "Skript wird in Szenen zerlegt")
    names = [c.name for c in chars]
    data: SceneList = w.ask("scenes", fw.scenes_prompt(p, story.script, sents, names), SceneList, params=p, sentences=sents, sections=sections, names=names)
    if not data.scenes:
        raise AppError("Das Skript konnte nicht in Szenen zerlegt werden.", "Bitte noch einmal versuchen.")
    style, by_name = config_store.load(db).brand_style, {c.name.lower(): c for c in chars}
    story.scenes.clear()
    db.flush()
    t, wps = 0.0, fw.WORDS_PER_MINUTE[p.language] / 60
    for i, (d, (a, b)) in enumerate(zip(data.scenes, repair_ranges([(x.first_sentence, x.last_sentence) for x in data.scenes], len(sents)))):
        text = " ".join(sents[a - 1 : b])
        cast = [by_name[n.lower()] for n in d.characters if n.lower() in by_name]
        sec = max(1.5, fw.word_count(text) / wps + 0.35)
        sc = Scene(number=i + 1, start=round(t, 2), end=round(t + sec, 2), section=sections[a - 1], voice_over=text, action=d.action, image_description=d.image_description, camera=d.camera[:200], character_ids=[c.id for c in cast], emotion=d.emotion[:80], lighting=d.lighting[:200], background=d.background, sounds=list(d.sounds), music_mood=d.music_mood, animation=d.animation.model_dump(), transition=d.transition, speech={"speed": d.speech_speed, "tone": d.speech_tone})
        sc.image_prompt = brand.image_prompt(sc, cast, style)
        story.scenes.append(sc)
        t += sec
    story.duration_s, story.status = round(t, 1), "szenen"
    db.flush()


def refresh_prompt(db: Session, sc: Scene) -> None:
    cast = [c for c in (db.get(Character, i) for i in sc.character_ids) if c]
    sc.image_prompt = brand.image_prompt(sc, cast, config_store.load(db).brand_style)


def hooks(db: Session, story: Story, count: int = 2) -> list[str]:
    p = params_of(story)
    return Writer(db, story).ask("hooks", fw.hooks_prompt(p, story.script, count), HookList, params=p, script=story.script, count=count).hooks[:count]


def require_story(db: Session, story_id: str) -> Story:
    s = db.get(Story, story_id)
    if not s:
        raise NotFound("Diese Geschichte gibt es nicht.")
    return s
