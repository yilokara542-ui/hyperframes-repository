"""Eigene Dateien: prüfen, begrenzen und in ein sicheres Format umwandeln."""
import tempfile
from pathlib import Path

from fastapi import UploadFile
from PIL import Image, UnidentifiedImageError
from sqlalchemy.orm import Session

from ..errors import AppError
from ..media.dsp import SR
from ..media.ffmpeg import probe_seconds, run
from ..models import Asset
from ..providers.image_openai import fit_vertical
from . import storage

LIMIT = {"bild": 25, "clip": 200, "ton": 60}  # Megabyte
Image.MAX_IMAGE_PIXELS = 60_000_000


def _spool(file: UploadFile, kind: str, folder: str) -> Path:
    size, p = 0, Path(folder) / "upload"
    with open(p, "wb") as f:
        while part := file.file.read(1 << 20):
            size += len(part)
            if size > LIMIT[kind] << 20:
                raise AppError(f"Die Datei ist zu groß. Erlaubt sind {LIMIT[kind]} MB.")
            f.write(part)
    if not size:
        raise AppError("Die Datei ist leer.")
    return p


def image(db: Session, file: UploadFile, folder: str) -> Asset:
    with tempfile.TemporaryDirectory() as d:
        p = _spool(file, "bild", d)
        try:
            img = Image.open(p)
            img.load()
        except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as e:
            raise AppError("Das ist kein lesbares Bild.", "Erlaubt sind PNG, JPG und WebP.") from e
        f = storage.new_path(folder, ".png")
        fit_vertical(img).save(f, "PNG")
    return storage.register(db, f, "image", "upload")


# Nur lokale Dateien lesen: verhindert, dass eine präparierte Datei Netzadressen nachlädt
SAFE = ["-protocol_whitelist", "file,pipe"]


def clip(db: Session, file: UploadFile, folder: str) -> Asset:
    with tempfile.TemporaryDirectory() as d:
        p = _spool(file, "clip", d)
        try:
            sec = probe_seconds(p)
        except AppError as e:
            raise AppError("Das ist kein lesbares Video.", "Erlaubt sind MP4, MOV und WebM.") from e
        if sec > 60:
            raise AppError("Der Clip ist zu lang. Erlaubt sind 60 Sekunden.")
        f = storage.new_path(folder, ".mp4")
        run([*SAFE, "-i", str(p), "-an", "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30", "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", str(f)], "Das Einlesen des Clips")
    return storage.register(db, f, "clip", "upload", meta={"seconds": sec})


def audio(db: Session, file: UploadFile, kind: str, name: str, license: str, replaces: str = "") -> Asset:
    if len(license.strip()) < 3:
        raise AppError("Bitte trage die Lizenz ein.", "Zum Beispiel: „Eigene Aufnahme“ oder „Artlist, Rechnung 1234“.")
    with tempfile.TemporaryDirectory() as d:
        p = _spool(file, "ton", d)
        f = storage.new_path("ton", ".wav")
        try:
            run([*SAFE, "-i", str(p), "-vn", "-ac", "1", "-ar", str(SR), "-c:a", "pcm_s16le", "-t", "300", str(f)], "Das Einlesen")
            sec = probe_seconds(f)
        except AppError as e:
            f.unlink(missing_ok=True)
            raise AppError("Das ist keine lesbare Audiodatei.", "Erlaubt sind MP3, WAV, M4A und OGG.") from e
    return storage.register(db, f, kind, "upload", license=license.strip()[:300], meta={"name": name[:120], "seconds": round(sec, 1), "replaces": replaces})
