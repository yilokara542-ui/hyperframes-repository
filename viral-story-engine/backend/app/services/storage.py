"""Mediendateien: Ablage, Zwischenspeicher über cache_key, Aufräumen."""
import hashlib
import json
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import get_settings
from ..errors import NotFound
from ..models import Asset, Character, Scene, Story, new_id

MIME = {".png": "image/png", ".jpg": "image/jpeg", ".mp4": "video/mp4", ".wav": "audio/wav"}


def key(*parts) -> str:
    return hashlib.sha256(json.dumps(parts, sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()


def path_of(a: Asset) -> Path:
    return get_settings().media_dir / a.path


def new_path(folder: str, suffix: str) -> Path:
    d = get_settings().media_dir / folder
    d.mkdir(parents=True, exist_ok=True)
    return d / f"{new_id()}{suffix}"


def get(db: Session, asset_id: str | None) -> Asset | None:
    a = db.get(Asset, asset_id) if asset_id else None
    return a if a and path_of(a).exists() else None


def require(db: Session, asset_id: str | None) -> Asset:
    a = get(db, asset_id)
    if not a:
        raise NotFound("Diese Datei gibt es nicht mehr.", "Bitte neu erzeugen.")
    return a


def cached(db: Session, cache_key: str) -> Asset | None:
    for a in db.scalars(select(Asset).where(Asset.cache_key == cache_key).order_by(Asset.created_at.desc())):
        if path_of(a).exists():
            return a
    return None


def register(db: Session, file: Path, kind: str, provider: str = "", cache_key: str = "", license: str = "", meta: dict | None = None) -> Asset:
    a = Asset(kind=kind, path=str(file.relative_to(get_settings().media_dir)), mime=MIME[file.suffix], provider=provider, cache_key=cache_key, license=license, meta=meta or {})
    db.add(a)
    db.flush()
    return a


def in_use(db: Session) -> set[str]:
    used: set[str] = set()
    for row in db.execute(select(Story.video_id, Story.preview_id, Story.thumbnail_id)):
        used |= {x for x in row if x}
    for row in db.execute(select(Scene.image_id, Scene.clip_id, Scene.voice_id)):
        used |= {x for x in row if x}
    used |= {x for x in db.scalars(select(Character.reference_id)) if x}
    used |= {o["music_asset_id"] for o in db.scalars(select(Story.options)) if o and o.get("music_asset_id")}
    return used


def cleanup(db: Session) -> dict:
    """Löscht Dateien, die nirgends mehr verwendet werden. Eigene Musik und Geräusche bleiben."""
    used, n, size = in_use(db), 0, 0
    for a in db.scalars(select(Asset)).all():
        if a.id in used or a.kind in ("sound", "music"):
            continue
        p = path_of(a)
        if p.exists():
            size += p.stat().st_size
            p.unlink()
        db.delete(a)
        n += 1
    return {"files": n, "megabytes": round(size / 1e6, 1)}
