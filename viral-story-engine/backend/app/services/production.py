"""Vom Szenenplan zum Video: Referenzen, Bilder, Stimme, Zeitplan, Animation, Ton, Untertitel, Schnitt.

Jeder Schritt hat einen Schlüssel aus seinen Eingaben. Ist das Ergebnis schon da, wird nichts neu erzeugt und nichts bezahlt.
"""
import zlib
from dataclasses import dataclass, field
from pathlib import Path

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .. import brand
from ..errors import AppError
from ..media import compose, dsp, mix, subtitles, thumbnail
from ..models import Asset, Character, CostEntry, Scene, Story
from ..providers import registry
from ..providers.base import ClipRequest
from ..schemas import StoryOptions
from ..story import framework as fw
from . import config_store, storage

FPS = 30
SIZE = {"final": (1080, 1920), "vorschau": (540, 960)}
LEAD, TAIL = 0.12, {"hook": 0.18, "twist": 0.55, "payoff": 0.35, "cliffhanger": 0.35}
SPEECH = {"langsam": 0.93, "normal": 1.0, "schnell": 1.08}
TOKENS = {"write": (9000, 14000), "split": (6000, 8000)}  # grobe Erfahrungswerte für die Schätzung


@dataclass
class Setup:
    """Anbieter und Einstellungen für einen Durchlauf."""

    opt: StoryOptions
    image: str
    video: str
    tts: str
    prices: object
    voices: object
    style: str
    limit: float
    spent: float = 0.0


def setup(db: Session, story: Story, mode: str = "final") -> Setup:
    cfg, o = config_store.load(db), StoryOptions.model_validate(story.options or {})
    pick = lambda kind, own, common: registry.resolve(kind, own or (common if common != "auto" else None))  # noqa: E731
    s = Setup(o, pick("image", o.image_provider, cfg.providers.image), pick("video", o.video_provider, cfg.providers.video), pick("tts", o.tts_provider, cfg.providers.tts), cfg.prices, cfg.voices, cfg.brand_style, cfg.max_cost_per_video)
    if mode == "vorschau":
        s.video = "local"
    return s


def paid(kind: str, name: str) -> bool:
    return registry.PROVIDERS[kind][name].paid


def pay(db: Session, story: Story, s: Setup, category: str, provider: str, amount: float, detail: str) -> None:
    db.add(CostEntry(story_id=story.id, category=category, provider=provider, amount=amount, detail=detail[:200]))
    s.spent += amount
    db.commit()  # Kosten sofort festhalten


def check_budget(s: Setup, nxt: float) -> None:
    if s.spent + nxt > s.limit + 1e-9:
        raise AppError(f"Die Kostengrenze von {s.limit:.2f} $ ist erreicht.", f"Bisher ausgegeben: {s.spent:.2f} $. Fertige Teile bleiben erhalten. Bestätige eine höhere Grenze, um weiterzumachen.")


# ------------------------------------------------------------------ Schlüssel
def _model(kind: str, name: str) -> str:
    from ..config import get_settings

    c = get_settings()
    return {"openai": f"{c.openai_image_model}/{c.openai_image_quality}", "runway": c.runway_model, "elevenlabs": c.elevenlabs_model}.get(name, "1")


def cast(db: Session, sc: Scene) -> list[Character]:
    return [c for c in (db.get(Character, i) for i in sc.character_ids or []) if c]


def image_key(db: Session, sc: Scene, provider: str, style: str) -> str:
    refs = [c.reference_id for c in cast(db, sc) if c.reference_id] if paid("image", provider) else []
    return storage.key("image", provider, _model("image", provider), sc.number, sc.image_prompt or brand.image_prompt(sc, cast(db, sc), style), refs, (sc.speech or {}).get("image_seed", 0))


def voice_args(story: Story, sc: Scene, s: Setup) -> dict:
    sp = sc.speech or {}
    speed = max(0.7, min(1.2, s.opt.speed * SPEECH.get(sp.get("speed"), 1.0)))
    vid = getattr(s.voices, story.language).get(s.opt.voice, "") if s.tts == "elevenlabs" else ""
    return dict(language=story.language, preset=s.opt.voice, voice_id=vid, speed=round(speed, 3), tone=sp.get("tone", "ruhig"))


def voice_key(story: Story, sc: Scene, s: Setup) -> str:
    return storage.key("voice", s.tts, _model("tts", s.tts), sc.voice_over.strip(), voice_args(story, sc, s), (sc.speech or {}).get("voice_seed", 0))


def clip_key(sc: Scene, image: Asset, provider: str, seconds: float, size: tuple[int, int]) -> str:
    return storage.key("clip", provider, _model("video", provider), image.id, sc.animation, round(seconds, 2) if provider == "local" else registry.PROVIDERS["video"][provider].name, size if provider == "local" else 0, (sc.speech or {}).get("clip_seed", 0))


# ------------------------------------------------------------------ Kosten
def estimate(db: Session, story: Story) -> dict:
    """Voraussichtliche Kosten der fehlenden Teile. Bereits erzeugte Teile kosten nichts mehr."""
    s, p = setup(db, story), config_store.load(db).prices
    scenes, notes = list(story.scenes), []
    llm = registry.resolve("llm", s.opt.llm_provider or (lambda c: None if c == "auto" else c)(config_store.load(db).providers.llm))
    steps = [k for k, need in (("write", not (story.script or {}).get("beats")), ("split", not scenes)) if need]
    text = sum(TOKENS[k][0] / 1e6 * p.llm_input_per_mtok + TOKENS[k][1] / 1e6 * p.llm_output_per_mtok for k in steps) if paid("llm", llm) else 0.0
    if scenes:
        images = [sc for sc in scenes if not (sc.locked and storage.get(db, sc.image_id)) and not storage.cached(db, image_key(db, sc, s.image, s.style))] if paid("image", s.image) else []
        chars = {c.id for sc in images for c in cast(db, sc) if not storage.get(db, c.reference_id)}
        n_img, chars_tts = len(images) + len(chars), sum(len(sc.voice_over) for sc in scenes if sc.voice_over.strip() and not storage.cached(db, voice_key(story, sc, s)))
        sec = 0.0
        if paid("video", s.video):
            model = registry.PROVIDERS["video"][s.video]
            for sc in scenes:
                img, own = storage.cached(db, image_key(db, sc, s.image, s.style)) or (storage.get(db, sc.image_id) if sc.locked else None), storage.get(db, sc.clip_id)
                if not (own and own.provider == "upload") and not (img and storage.cached(db, clip_key(sc, img, s.video, sc.end - sc.start, SIZE["final"]))):
                    sec += model.billed_seconds(_ModelOnly(_model("video", s.video)), sc.end - sc.start)
        reused = len(scenes) - len(images) if paid("image", s.image) else 0
        if reused:
            notes.append(f"{reused} von {len(scenes)} Bildern sind schon da und werden wiederverwendet")
    else:
        n = round(story.length_s / 6.5)
        n_img, sec = (n + 2 if paid("image", s.image) else 0), (n * 6.0 if paid("video", s.video) else 0)
        chars_tts = fw.target_words(story.length_s, story.language) * 6
        notes.append(f"Schätzung mit rund {n} Szenen; genauer, sobald die Szenen stehen")
    out = {"text": text, "images": n_img * p.image, "animation": sec * p.video_second, "voice": chars_tts / 1000 * p.tts_per_1k_chars if paid("tts", s.tts) else 0.0}
    actual = {k: float(v) for k, v in db.execute(select(CostEntry.category, func.sum(CostEntry.amount)).where(CostEntry.story_id == story.id).group_by(CostEntry.category))}
    return {
        "estimate": {k: round(v, 3) for k, v in out.items()}, "total": round(sum(out.values()), 3), "limit": s.limit, "notes": notes,
        "actual": {"text": round(actual.get("text", 0), 3), "images": round(actual.get("bild", 0), 3), "animation": round(actual.get("video", 0), 3), "voice": round(actual.get("stimme", 0), 3)}, "actual_total": round(sum(actual.values()), 3),
        "providers": {"llm": registry.LABEL["llm", llm], "image": registry.LABEL["image", s.image], "video": registry.LABEL["video", s.video], "tts": registry.LABEL["tts", s.tts]},
        "counts": {"images": n_img, "video_seconds": round(sec, 1), "voice_chars": chars_tts},
    }


class _ModelOnly:
    """Trägt nur den Modellnamen, damit billed_seconds ohne Zugangsdaten rechnen kann."""

    def __init__(self, model: str):
        self.model = model


# ------------------------------------------------------------------ Einzelschritte
def make_reference(db: Session, c: Character, s: Setup, story: Story | None, force: bool = False) -> Asset:
    prompt = brand.reference_prompt(c, s.style)
    k = storage.key("reference", s.image, _model("image", s.image), prompt)
    a = None if force else storage.cached(db, k)
    if a is None:
        cost = s.prices.image if paid("image", s.image) else 0
        check_budget(s, cost)
        f = storage.new_path("referenzen", ".png")
        registry.get("image", s.image).generate(prompt, f, [], {"portrait": True, "background": "plain", "camera": "portrait", "figures": 1})
        a = storage.register(db, f, "reference", s.image, k)
        if cost and story:
            pay(db, story, s, "bild", s.image, cost, f"Referenz {c.name}")
        elif cost:
            db.add(CostEntry(category="bild", provider=s.image, amount=cost, detail=f"Referenz {c.name}"))
    c.reference_id = a.id
    db.commit()
    return a


def make_image(db: Session, story: Story, sc: Scene, s: Setup) -> Asset:
    own = storage.get(db, sc.image_id)
    if sc.locked and own:
        return own
    if paid("image", s.image):
        for c in cast(db, sc):
            if not storage.get(db, c.reference_id):
                make_reference(db, c, s, story)
    k = image_key(db, sc, s.image, s.style)
    a = storage.cached(db, k)
    if a is None:
        cost = s.prices.image if paid("image", s.image) else 0
        check_budget(s, cost)
        refs = [storage.path_of(r) for r in (storage.get(db, c.reference_id) for c in cast(db, sc)) if r] if paid("image", s.image) else []
        f = storage.new_path(story.id, ".png")
        registry.get("image", s.image).generate(sc.image_prompt, f, refs, {"background": sc.background, "description": sc.image_description, "camera": sc.camera, "lighting": sc.lighting, "figures": len(sc.character_ids or []), "seed": f"{sc.number}/{(sc.speech or {}).get('image_seed', 0)}"})
        a = storage.register(db, f, "image", s.image, k)
        if cost:
            pay(db, story, s, "bild", s.image, cost, f"Szene {sc.number}")
    sc.image_id = a.id
    db.commit()
    return a


def make_voice(db: Session, story: Story, sc: Scene, s: Setup) -> Asset | None:
    if not sc.voice_over.strip():
        sc.voice_id, sc.words, sc.voice_seconds = None, [], None
        db.commit()
        return None
    k = voice_key(story, sc, s)
    a = storage.cached(db, k)
    if a is None:
        cost = len(sc.voice_over) / 1000 * s.prices.tts_per_1k_chars if paid("tts", s.tts) else 0
        check_budget(s, cost)
        order = story.scenes
        i = order.index(sc)
        f = storage.new_path(story.id, ".wav")
        r = registry.get("tts", s.tts).speak(sc.voice_over.strip(), f, before=" ".join(x.voice_over for x in order[:i]), after=" ".join(x.voice_over for x in order[i + 1 :]), **voice_args(story, sc, s))
        a = storage.register(db, f, "voice", s.tts, k, meta={"seconds": r.seconds, "words": r.words})
        if cost:
            pay(db, story, s, "stimme", s.tts, cost, f"Szene {sc.number}, {len(sc.voice_over)} Zeichen")
    sc.voice_id, sc.words, sc.voice_seconds = a.id, a.meta["words"], a.meta["seconds"]
    db.commit()
    return a


def timeline(story: Story) -> float:
    """Szenenlängen folgen der echten Stimme und liegen genau auf Einzelbildern."""
    t = 0
    for i, sc in enumerate(story.scenes):
        last = i == len(story.scenes) - 1
        guess = max(1.5, fw.word_count(sc.voice_over) / fw.WORDS_PER_MINUTE[story.language] * 60) if sc.voice_over.strip() else 1.5  # Stimme fehlt noch
        sec = (sc.voice_seconds or guess) + (0.03 if i == 0 else LEAD) + TAIL.get(sc.section, 0.15) + (1.1 if last else 0)
        n = max(round(1.0 * FPS), round(sec * FPS))
        sc.start, sc.end = round(t / FPS, 4), round((t + n) / FPS, 4)
        t += n
    story.duration_s = round(t / FPS, 2)
    return t / FPS


def lead(sc: Scene) -> float:
    return 0.03 if sc.number == 1 else LEAD


def make_clip(db: Session, story: Story, sc: Scene, image: Asset, s: Setup, size: tuple[int, int], on_progress=None) -> Asset:
    sec = sc.end - sc.start
    own = storage.get(db, sc.clip_id)
    if own and own.provider == "upload":
        return own
    k = clip_key(sc, image, s.video, sec, size)
    a = storage.cached(db, k)
    if a is None:
        prov = registry.get("video", s.video)
        cost = prov.billed_seconds(sec) * s.prices.video_second if prov.paid else 0
        check_budget(s, cost)
        an, f = sc.animation or {}, storage.new_path(story.id, ".mp4")
        r = prov.animate(ClipRequest(image=storage.path_of(image), target=f, seconds=sec, move=an.get("move", "zoom_rein"), intensity=an.get("intensity", "leicht"), effects=an.get("effects", []), instruction=an.get("instruction", ""), width=size[0], height=size[1], fps=FPS, seed=zlib.crc32(sc.id.encode()) % 9973, on_progress=on_progress))
        a = storage.register(db, f, "clip", s.video, k, meta=r.meta)
        if prov.paid:
            pay(db, story, s, "video", s.video, r.cost if r.cost is not None else cost, f"Szene {sc.number}, {r.billed_seconds:.0f} Sekunden")
    if size == SIZE["final"]:
        sc.clip_id = a.id
    db.commit()
    return a


@dataclass
class Tracks:
    clips: list = field(default_factory=list)
    audio: list = field(default_factory=list)
    words: list = field(default_factory=list)


def _own_sounds(db: Session) -> dict[str, Path]:
    return {a.meta["replaces"]: storage.path_of(a) for a in db.scalars(select(Asset).where(Asset.kind == "sound").order_by(Asset.created_at)) if a.meta.get("replaces") and storage.path_of(a).exists()}


def produce(db: Session, story: Story, progress, mode: str = "final", accept_cost: float | None = None) -> dict:
    """Erzeugt alle fehlenden Teile und schneidet das Video."""
    if not story.scenes:
        raise AppError("Es gibt noch keine Szenen.", "Klicke zuerst auf „In Szenen aufteilen“.")
    s, size, preview = setup(db, story, mode), SIZE[mode], mode == "vorschau"
    if accept_cost is not None:
        s.limit = accept_cost
    if preview:  # Vorschau kostet nie etwas: vorhandene Teile nutzen, Fehlendes kostenlos ersetzen
        s.limit = 0.0
    scenes = list(story.scenes)
    before, story.status = story.status, "produktion"
    db.commit()
    try:
        tr = Tracks()
        images: list[Asset] = []
        free = Setup(**{**s.__dict__, "image": "mock", "tts": registry.resolve("tts", None) if not paid("tts", registry.resolve("tts", None)) else _free_tts()}) if preview else s
        saved = {sc.id: (sc.image_id, sc.voice_id, sc.words, sc.voice_seconds) for sc in scenes}
        for i, sc in enumerate(scenes):
            progress(2 + 38 * i / len(scenes), f"Bild {i + 1} von {len(scenes)}")
            have = storage.get(db, sc.image_id) or (storage.cached(db, image_key(db, sc, s.image, s.style)) if preview else None)
            images.append(have if preview and have else make_image(db, story, sc, free if preview else s))
        for i, sc in enumerate(scenes):
            progress(40 + 12 * i / len(scenes), f"Stimme {i + 1} von {len(scenes)}")
            use = free if preview and paid("tts", s.tts) and not storage.cached(db, voice_key(story, sc, s)) else s
            make_voice(db, story, sc, use)
        total = timeline(story)
        db.commit()
        for i, sc in enumerate(scenes):
            a, b = 52 + 28 * i / len(scenes), 52 + 28 * (i + 1) / len(scenes)
            clip = storage.get(db, sc.clip_id) if preview and storage.get(db, sc.clip_id) and storage.get(db, sc.clip_id).provider != "local" else make_clip(db, story, sc, images[i], s, size, progress.part(a, b, f"Animation {i + 1} von {len(scenes)}"))
            tr.clips.append(compose.ClipIn(storage.path_of(clip), sc.end - sc.start, sc.transition))
            v = storage.get(db, sc.voice_id)
            tr.audio.append(mix.SceneAudio(sc.start, sc.end, storage.path_of(v) if v else None, list(sc.sounds or []), sc.music_mood, lead(sc)))
            tr.words += [{"text": w["text"], "start": sc.start + lead(sc) + w["start"], "end": sc.start + lead(sc) + w["end"]} for w in sc.words or []]
        progress(81, "Ton wird gemischt")
        wav, ass = storage.new_path("tmp", ".wav"), storage.new_path("tmp", ".ass")
        target = storage.new_path(story.id, ".mp4")
        try:
            music = storage.get(db, s.opt.music_asset_id)
            mix.mix(tr.audio, total, wav, music=s.opt.music, music_volume=s.opt.music_volume, sounds=s.opt.sounds, own_music=storage.path_of(music) if music else None, own_sounds=_own_sounds(db), seed=zlib.crc32(story.id.encode()) % 9973)
            if s.opt.subtitles and tr.words:
                subtitles.build(tr.words, s.opt.subtitle_style.model_dump(), ass, total)
            progress(84, "Video wird geschnitten")
            compose.compose(tr.clips, wav, ass if ass.exists() else None, target, *size, FPS, preview, progress.part(84, 97, "Video wird geschnitten"))
        except BaseException:
            target.unlink(missing_ok=True)
            raise
        finally:
            wav.unlink(missing_ok=True)
            ass.unlink(missing_ok=True)
        progress(98, "Vorschaubild wird erstellt")
        video = storage.register(db, target, "preview" if preview else "video", "vse", meta={"seconds": total, "test_media": sorted({registry.LABEL.get((k, a.provider), "") for k, a in [("image", x) for x in images] + [("tts", storage.get(db, sc.voice_id)) for sc in scenes if storage.get(db, sc.voice_id)] if a.provider in ("mock", "espeak")} - {""})})
        if preview:
            story.preview_id, story.status = video.id, before if before != "produktion" else "szenen"
            for sc in scenes:  # Ersatzmedien der Vorschau nicht als fertige Produktion ausgeben
                img, voice, words, sec = saved[sc.id]
                if paid("image", s.image):
                    sc.image_id = img
                if paid("tts", s.tts) and voice != sc.voice_id and storage.get(db, sc.voice_id).provider != s.tts:
                    sc.voice_id, sc.words, sc.voice_seconds = voice, words, sec
        else:
            story.video_id, story.approved_at, story.status = video.id, None, "fertig"
            make_thumbnail(db, story, images)
        return {"asset_id": video.id, "seconds": round(total, 1), "spent": round(s.spent, 3)}
    except BaseException:
        db.rollback()
        story.status = before if before != "produktion" else "szenen"
        db.commit()
        raise


def _free_tts() -> str:
    import shutil

    return "espeak" if shutil.which("espeak-ng") else "mock"


def make_thumbnail(db: Session, story: Story, images: list[Asset] | None = None) -> None:
    o = story.options or {}
    scenes = list(story.scenes)
    i = min(len(scenes) - 1, int(o.get("thumbnail_scene", 0)))
    img = images[i] if images else storage.get(db, scenes[i].image_id)
    if not img:
        return
    f = storage.new_path(story.id, ".jpg")
    thumbnail.make(storage.path_of(img), o.get("thumbnail_text") or story.title, f, o.get("thumbnail_layout", "unten"))
    story.thumbnail_id = storage.register(db, f, "thumbnail", "vse").id


def voice_sample(db: Session, story: Story, scene: Scene | None = None) -> Asset | None:
    """Hörprobe einer Szene, ohne Video."""
    s = setup(db, story)
    sc = scene or next((x for x in story.scenes if x.voice_over.strip()), None)
    if sc is None:
        raise AppError("Es gibt noch keinen Sprechertext.")
    a = make_voice(db, story, sc, s)
    timeline(story)
    return a


__all__ = ["dsp", "estimate", "make_clip", "make_image", "make_reference", "make_voice", "produce", "setup", "timeline"]
