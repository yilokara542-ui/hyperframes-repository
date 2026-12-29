import os
import tempfile

_dir = tempfile.mkdtemp(prefix="vse-test-")
os.environ.update(DATABASE_URL=os.environ.get("TEST_DATABASE_URL", f"sqlite:///{_dir}/test.db"), MEDIA_DIR=f"{_dir}/media", JOB_BACKEND="thread", TTS_PROVIDER="mock", LLM_PROVIDER="mock", IMAGE_PROVIDER="mock", VIDEO_PROVIDER="local")
for k in ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "RUNWAY_API_KEY", "ELEVENLABS_API_KEY", "TIKTOK_ACCESS_TOKEN", "APP_API_TOKEN"):
    os.environ[k] = ""

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.config import Settings, get_settings  # noqa: E402

Settings.model_config["env_file"] = None  # die echte .env darf Tests nie beeinflussen
from app.db import Base, engine, session_scope  # noqa: E402
from app.main import app  # noqa: E402
from app.providers import image_mock  # noqa: E402
from app.services import jobs, production  # noqa: E402


@pytest.fixture(autouse=True)
def _env(monkeypatch):
    """Frische Datenbank, Aufträge laufen sofort, Videos sind winzig."""
    get_settings.cache_clear()
    Base.metadata.drop_all(engine())
    Base.metadata.create_all(engine())
    monkeypatch.setattr(jobs, "dispatch", jobs.execute)
    monkeypatch.setitem(production.SIZE, "final", (108, 192))
    monkeypatch.setitem(production.SIZE, "vorschau", (54, 96))
    monkeypatch.setattr(image_mock, "WIDTH", 270)
    monkeypatch.setattr(image_mock, "HEIGHT", 480)
    yield
    get_settings.cache_clear()


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture
def db():
    with session_scope() as s:
        yield s


@pytest.fixture
def config(monkeypatch):
    """Umgebungsvariablen für einen Test setzen."""

    def put(**kw):
        for k, v in kw.items():
            monkeypatch.setenv(k, str(v))
        get_settings.cache_clear()

    return put


@pytest.fixture
def make(client):
    """Legt eine Geschichte mit Skript und Szenen an."""

    def go(**kw):
        s = client.post("/api/stories", json={"genre": "mystery", "length_s": 30, **kw}).json()
        r = client.post(f"/api/stories/{s['id']}/write?split=true").json()
        s = client.get(f"/api/stories/{s['id']}").json()
        assert s["scenes"], r
        return s

    return go


def job(client, r):
    assert r.status_code == 200, r.text
    j = client.get(f"/api/jobs/{r.json()['id']}").json()
    assert j["status"] == "fertig", j
    return j
