"""Wandelt Datenbankzeilen in Antworten für die Oberfläche um."""
from .models import Asset, Character, Job, Scene, Story, VideoStat

url = lambda i: f"/api/assets/{i}/file" if i else None  # noqa: E731


def story_row(s: Story) -> dict:
    return {"id": s.id, "title": s.title, "description": s.description, "genre": s.genre, "language": s.language, "length_s": s.length_s, "duration_s": s.duration_s, "status": s.status, "score": (s.score or {}).get("total"), "part": s.part, "series_id": s.series_id, "structure": s.structure, "relation": s.relation, "variant_label": s.variant_label, "parent_id": s.parent_id, "thumbnail": url(s.thumbnail_id), "video": url(s.video_id), "approved": s.approved_at is not None, "created_at": s.created_at, "updated_at": s.updated_at}


def scene(s: Scene) -> dict:
    keys = ("id", "number", "start", "end", "section", "voice_over", "action", "image_description", "camera", "character_ids", "emotion", "lighting", "background", "sounds", "music_mood", "transition", "image_prompt", "voice_seconds", "locked", "image_id", "clip_id", "voice_id")
    return {k: getattr(s, k) for k in keys} | {"animation": s.animation or {}, "speech": {"speed": "normal", "tone": "ruhig"} | (s.speech or {}), "image": url(s.image_id), "clip": url(s.clip_id), "voice": url(s.voice_id)}


def story(s: Story, video: Asset | None = None) -> dict:
    return story_row(s) | {"idea": s.idea, "tension": s.tension, "perspective": s.perspective, "script": s.script or {}, "score_detail": s.score or {}, "originality": s.originality or {}, "options": s.options or {}, "preview": url(s.preview_id), "approved_at": s.approved_at, "scenes": [scene(x) for x in s.scenes], "test_media": (video.meta or {}).get("test_media", []) if video else []}


def character(c: Character) -> dict:
    keys = ("id", "name", "age", "gender", "face", "hair_color", "hairstyle", "clothing", "build", "features", "personality", "voice", "backstory", "created_at")
    return {k: getattr(c, k) for k in keys} | {"reference": url(c.reference_id)}


def job(j: Job) -> dict:
    return {k: getattr(j, k) for k in ("id", "kind", "story_id", "status", "progress", "message", "error", "hint", "result", "created_at", "updated_at")} | {"scene_id": (j.params or {}).get("scene_id"), "character_id": (j.params or {}).get("character_id")}


def stat(v: VideoStat) -> dict:
    return {c.name: getattr(v, c.name) for c in VideoStat.__table__.c}


def asset(a: Asset) -> dict:
    return {"id": a.id, "kind": a.kind, "url": url(a.id), "license": a.license, "meta": a.meta or {}, "created_at": a.created_at}
