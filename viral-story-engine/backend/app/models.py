"""Datenbankmodell. JSON-Felder halten verschachtelte Inhalte, nach denen nicht gefiltert wird."""
import uuid
from datetime import UTC, datetime

from sqlalchemy import JSON, Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base


def new_id() -> str:
    return uuid.uuid4().hex[:16]


def now() -> datetime:
    return datetime.now(UTC)


class Timed:
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now, index=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now, onupdate=now)


class Story(Base, Timed):
    __tablename__ = "stories"
    id: Mapped[str] = mapped_column(String(16), primary_key=True, default=new_id)
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(Text, default="")
    idea: Mapped[str] = mapped_column(Text, default="")
    genre: Mapped[str] = mapped_column(String(40), index=True)
    language: Mapped[str] = mapped_column(String(2), default="de")
    length_s: Mapped[int] = mapped_column(Integer, default=60)
    tension: Mapped[str] = mapped_column(String(12), default="hoch")
    structure: Mapped[str] = mapped_column(String(16), default="einzel")
    perspective: Mapped[str] = mapped_column(String(16), default="du")
    status: Mapped[str] = mapped_column(String(16), default="entwurf", index=True)  # entwurf, skript, szenen, produktion, fertig, freigegeben, fehler
    script: Mapped[dict] = mapped_column(JSON, default=dict)
    score: Mapped[dict] = mapped_column(JSON, default=dict)
    originality: Mapped[dict] = mapped_column(JSON, default=dict)
    options: Mapped[dict] = mapped_column(JSON, default=dict)  # Stimme, Untertitel, Musik, Anbieter
    series_id: Mapped[str | None] = mapped_column(String(16), index=True)
    part: Mapped[int] = mapped_column(Integer, default=1)
    parent_id: Mapped[str | None] = mapped_column(ForeignKey("stories.id", ondelete="SET NULL"))
    relation: Mapped[str] = mapped_column(String(16), default="")  # kopie, variante, abtest, fortsetzung
    variant_label: Mapped[str] = mapped_column(String(80), default="")
    video_id: Mapped[str | None] = mapped_column(String(16))
    preview_id: Mapped[str | None] = mapped_column(String(16))
    thumbnail_id: Mapped[str | None] = mapped_column(String(16))
    duration_s: Mapped[float | None] = mapped_column(Float)
    render_hash: Mapped[str] = mapped_column(String(64), default="")
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    scenes: Mapped[list["Scene"]] = relationship(back_populates="story", cascade="all, delete-orphan", order_by="Scene.number")


class Scene(Base, Timed):
    __tablename__ = "scenes"
    id: Mapped[str] = mapped_column(String(16), primary_key=True, default=new_id)
    story_id: Mapped[str] = mapped_column(ForeignKey("stories.id", ondelete="CASCADE"), index=True)
    number: Mapped[int] = mapped_column(Integer)
    start: Mapped[float] = mapped_column(Float, default=0)
    end: Mapped[float] = mapped_column(Float, default=0)
    section: Mapped[str] = mapped_column(String(16), default="")
    voice_over: Mapped[str] = mapped_column(Text, default="")
    action: Mapped[str] = mapped_column(Text, default="")
    image_description: Mapped[str] = mapped_column(Text, default="")
    camera: Mapped[str] = mapped_column(String(200), default="")
    character_ids: Mapped[list] = mapped_column(JSON, default=list)
    emotion: Mapped[str] = mapped_column(String(80), default="")
    lighting: Mapped[str] = mapped_column(String(200), default="")
    background: Mapped[str] = mapped_column(Text, default="")
    sounds: Mapped[list] = mapped_column(JSON, default=list)
    music_mood: Mapped[str] = mapped_column(String(20), default="spannung")
    animation: Mapped[dict] = mapped_column(JSON, default=dict)  # move, intensity, effects, instruction
    transition: Mapped[str] = mapped_column(String(16), default="schnitt")
    speech: Mapped[dict] = mapped_column(JSON, default=dict)  # speed, tone
    image_prompt: Mapped[str] = mapped_column(Text, default="")
    image_id: Mapped[str | None] = mapped_column(String(16))
    clip_id: Mapped[str | None] = mapped_column(String(16))
    voice_id: Mapped[str | None] = mapped_column(String(16))
    words: Mapped[list] = mapped_column(JSON, default=list)  # Wortzeiten relativ zum Szenenbeginn
    voice_seconds: Mapped[float | None] = mapped_column(Float)
    locked: Mapped[bool] = mapped_column(Boolean, default=False)  # selbst hochgeladenes Bild nicht überschreiben
    story: Mapped[Story] = relationship(back_populates="scenes")


class Character(Base, Timed):
    __tablename__ = "characters"
    id: Mapped[str] = mapped_column(String(16), primary_key=True, default=new_id)
    name: Mapped[str] = mapped_column(String(80), index=True)
    age: Mapped[str] = mapped_column(String(40), default="")
    gender: Mapped[str] = mapped_column(String(40), default="")
    face: Mapped[str] = mapped_column(Text, default="")
    hair_color: Mapped[str] = mapped_column(String(80), default="")
    hairstyle: Mapped[str] = mapped_column(String(120), default="")
    clothing: Mapped[str] = mapped_column(Text, default="")
    build: Mapped[str] = mapped_column(String(120), default="")
    features: Mapped[str] = mapped_column(Text, default="")
    personality: Mapped[str] = mapped_column(Text, default="")
    voice: Mapped[str] = mapped_column(String(80), default="")
    backstory: Mapped[str] = mapped_column(Text, default="")
    reference_id: Mapped[str | None] = mapped_column(String(16))


class Asset(Base):
    """Datei im Medienordner. cache_key verhindert doppelte, kostenpflichtige Erzeugung."""

    __tablename__ = "assets"
    id: Mapped[str] = mapped_column(String(16), primary_key=True, default=new_id)
    kind: Mapped[str] = mapped_column(String(16), index=True)  # image, clip, voice, video, preview, thumbnail, sound, reference
    path: Mapped[str] = mapped_column(String(300))
    mime: Mapped[str] = mapped_column(String(60))
    provider: Mapped[str] = mapped_column(String(40), default="")
    cache_key: Mapped[str] = mapped_column(String(64), default="", index=True)
    license: Mapped[str] = mapped_column(String(300), default="")
    meta: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class Job(Base, Timed):
    __tablename__ = "jobs"
    id: Mapped[str] = mapped_column(String(16), primary_key=True, default=new_id)
    kind: Mapped[str] = mapped_column(String(30))
    story_id: Mapped[str | None] = mapped_column(ForeignKey("stories.id", ondelete="CASCADE"), index=True)
    status: Mapped[str] = mapped_column(String(12), default="wartet", index=True)  # wartet, läuft, fertig, fehler, abgebrochen
    progress: Mapped[int] = mapped_column(Integer, default=0)
    message: Mapped[str] = mapped_column(String(300), default="Wartet auf Start")
    error: Mapped[str] = mapped_column(Text, default="")
    hint: Mapped[str] = mapped_column(Text, default="")
    params: Mapped[dict] = mapped_column(JSON, default=dict)
    result: Mapped[dict] = mapped_column(JSON, default=dict)
    cancel: Mapped[bool] = mapped_column(Boolean, default=False)


class CostEntry(Base):
    __tablename__ = "cost_entries"
    id: Mapped[str] = mapped_column(String(16), primary_key=True, default=new_id)
    story_id: Mapped[str | None] = mapped_column(ForeignKey("stories.id", ondelete="SET NULL"), index=True)
    category: Mapped[str] = mapped_column(String(12))  # text, bild, video, stimme
    provider: Mapped[str] = mapped_column(String(40))
    amount: Mapped[float] = mapped_column(Float, default=0)
    detail: Mapped[str] = mapped_column(String(200), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now, index=True)


class Template(Base, Timed):
    __tablename__ = "templates"
    id: Mapped[str] = mapped_column(String(16), primary_key=True, default=new_id)
    name: Mapped[str] = mapped_column(String(120))
    description: Mapped[str] = mapped_column(Text, default="")
    params: Mapped[dict] = mapped_column(JSON, default=dict)
    builtin: Mapped[bool] = mapped_column(Boolean, default=False)


class VideoStat(Base, Timed):
    __tablename__ = "video_stats"
    id: Mapped[str] = mapped_column(String(16), primary_key=True, default=new_id)
    story_id: Mapped[str | None] = mapped_column(ForeignKey("stories.id", ondelete="SET NULL"), index=True)
    external_id: Mapped[str] = mapped_column(String(80), default="", index=True)
    title: Mapped[str] = mapped_column(String(300))
    genre: Mapped[str] = mapped_column(String(40), default="")
    hook: Mapped[str] = mapped_column(Text, default="")
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    views: Mapped[int] = mapped_column(Integer, default=0)
    likes: Mapped[int] = mapped_column(Integer, default=0)
    comments: Mapped[int] = mapped_column(Integer, default=0)
    shares: Mapped[int] = mapped_column(Integer, default=0)
    saves: Mapped[int] = mapped_column(Integer, default=0)
    length_s: Mapped[float | None] = mapped_column(Float)
    avg_watch_s: Mapped[float | None] = mapped_column(Float)
    completion_rate: Mapped[float | None] = mapped_column(Float)  # Prozent 0–100
    retention_3s: Mapped[float | None] = mapped_column(Float)  # Prozent der Zuschauer nach 3 Sekunden
    new_followers: Mapped[int] = mapped_column(Integer, default=0)


class Setting(Base):
    """In der Oberfläche änderbare Einstellungen. Niemals Zugangsdaten."""

    __tablename__ = "settings"
    key: Mapped[str] = mapped_column(String(60), primary_key=True)
    value: Mapped[dict] = mapped_column(JSON, default=dict)
