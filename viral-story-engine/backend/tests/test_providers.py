"""Prüft die echten Anfragen an die Anbieter gegen nachgebaute Antworten. Es entstehen keine Kosten."""
import base64
import io
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import httpx
import pytest
from conftest import job
from PIL import Image

from app.errors import NotConfigured, ProviderError
from app.media import dsp
from app.providers import http, registry, video_runway
from app.providers.base import ClipRequest
from app.schemas import HookList

PNG = (lambda b: (Image.new("RGB", (1024, 1536), (20, 60, 70)).save(b, "PNG"), b.getvalue())[1])(io.BytesIO())


@pytest.fixture
def web(monkeypatch):
    """Fängt HTTP-Anfragen ab. routes: Liste aus (Methode, Teil der Adresse, Antwort)."""
    seen, routes = [], []

    def fake(method, url, **kw):
        seen.append({"method": method, "url": url, **kw})
        for m, part, answer in routes:
            if m == method and part in url:
                r = answer(kw) if callable(answer) else answer
                return httpx.Response(r[0], json=r[1], request=httpx.Request(method, url))
        raise AssertionError(f"Unerwartete Anfrage {method} {url}")

    monkeypatch.setattr(http.httpx, "request", fake)
    monkeypatch.setattr(http.time, "sleep", lambda s: None)
    return seen, routes


def test_missing_keys_give_clear_hint():
    for kind, name, env in (("llm", "anthropic", "ANTHROPIC_API_KEY"), ("image", "openai", "OPENAI_API_KEY"), ("video", "runway", "RUNWAY_API_KEY"), ("tts", "elevenlabs", "ELEVENLABS_API_KEY")):
        with pytest.raises(NotConfigured) as e:
            registry.get(kind, name)
        assert env in e.value.hint


def test_openai_with_and_without_references(web, config, tmp_path):
    seen, routes = web
    config(OPENAI_API_KEY="k")
    routes += [("POST", "/images/generations", (200, {"data": [{"b64_json": base64.b64encode(PNG).decode()}]})), ("POST", "/images/edits", (200, {"data": [{"b64_json": base64.b64encode(PNG).decode()}]}))]
    p = registry.get("image", "openai")
    p.generate("ein Bild", tmp_path / "a.png", [], {})
    assert seen[0]["json"]["size"] == "1024x1536" and Image.open(tmp_path / "a.png").size == (1080, 1920)
    p.generate("ein Bild", tmp_path / "b.png", [tmp_path / "a.png"], {})
    assert seen[1]["files"][0][0] == "image[]" and "identical" in seen[1]["data"]["prompt"]


def test_retry_on_overload_but_not_on_bad_key(web, config, tmp_path):
    seen, routes = web
    config(OPENAI_API_KEY="k")
    codes = iter([(429, {}), (200, {"data": [{"b64_json": base64.b64encode(PNG).decode()}]})])
    routes.append(("POST", "/images/generations", lambda kw: next(codes)))
    registry.get("image", "openai").generate("x", tmp_path / "a.png", [], {})
    assert len(seen) == 2
    routes[:] = [("POST", "/images/generations", (401, {"error": {"message": "bad"}}))]
    with pytest.raises(ProviderError) as e:
        registry.get("image", "openai").generate("x", tmp_path / "a.png", [], {})
    assert "Schlüssel" in e.value.hint and len(seen) == 3


def test_elevenlabs_words_and_settings(web, config, tmp_path):
    import subprocess

    seen, routes = web
    config(ELEVENLABS_API_KEY="k")
    dsp.write_wav(tmp_path / "t.wav", 0.3 * dsp.fade(dsp.sound("wind", 1)[0]))
    subprocess.run(["ffmpeg", "-v", "error", "-i", str(tmp_path / "t.wav"), str(tmp_path / "t.mp3")], check=True)
    chars = list("Hallo du.")
    routes.append(("POST", "/with-timestamps", (200, {"audio_base64": base64.b64encode((tmp_path / "t.mp3").read_bytes()).decode(), "alignment": {"characters": chars, "character_start_times_seconds": [i * 0.1 for i in range(9)], "character_end_times_seconds": [i * 0.1 + 0.1 for i in range(9)]}})))
    r = registry.get("tts", "elevenlabs").speak("Hallo du.", tmp_path / "o.wav", "de", "dramatisch", "VOICE", 1.5, "panisch", "davor", "")
    assert [w["text"] for w in r.words] == ["Hallo", "du."] and r.cost_chars == 9
    b = seen[0]["json"]
    assert "/v1/text-to-speech/VOICE/" in seen[0]["url"] and b["voice_settings"]["speed"] == 1.2 and b["previous_text"] == "davor" and "next_text" not in b
    with pytest.raises(NotConfigured):
        registry.get("tts", "elevenlabs").speak("x", tmp_path / "o.wav", "de", "mann", "", 1, "ruhig", "", "")


def test_runway_flow_and_reported_cost(web, config, tmp_path, monkeypatch):
    seen, routes = web
    config(RUNWAY_API_KEY="k")
    (tmp_path / "i.png").write_bytes(PNG)
    states = iter([{"status": "RUNNING"}, {"status": "SUCCEEDED", "output": ["https://x/y.mp4"], "cost": {"credits": 25}}])
    routes += [("POST", "/image_to_video", (200, {"id": "t1"})), ("GET", "/tasks/t1", lambda kw: (200, next(states)))]
    monkeypatch.setattr(video_runway.time, "sleep", lambda s: None)

    class Stream:
        def __enter__(self):
            return httpx.Response(200, content=b"mp4", request=httpx.Request("GET", "https://x"))

        def __exit__(self, *a):
            pass

    monkeypatch.setattr(video_runway.httpx, "stream", lambda *a, **k: Stream())
    r = registry.get("video", "runway").animate(ClipRequest(tmp_path / "i.png", tmp_path / "o.mp4", 6.2, "zoom_rein", "leicht", ["regen"], "she turns her head", 1080, 1920))
    b = seen[0]["json"]
    assert b["ratio"] == "720:1280" and b["duration"] == 7 and "rain" in b["promptText"] and seen[0]["headers"]["X-Runway-Version"] == "2024-11-06"
    assert r.cost == 0.25 and (tmp_path / "o.mp4").read_bytes() == b"mp4"


@pytest.fixture
def claude(monkeypatch, config):
    """Kleiner Server, der wie die Messages API streamt. So läuft das echte SDK mit."""
    requests, answers = [], []

    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            requests.append({"path": self.path, "headers": dict(self.headers), "body": json.loads(self.rfile.read(int(self.headers["Content-Length"])))})
            text, stop = answers.pop(0)
            ev = [("message_start", {"message": {"id": "m", "type": "message", "role": "assistant", "model": "x", "content": [], "stop_reason": None, "stop_sequence": None, "usage": {"input_tokens": 1000, "output_tokens": 1}}}), ("content_block_start", {"index": 0, "content_block": {"type": "text", "text": ""}}), ("content_block_delta", {"index": 0, "delta": {"type": "text_delta", "text": text}}), ("content_block_stop", {"index": 0}), ("message_delta", {"delta": {"stop_reason": stop, "stop_sequence": None}, "usage": {"output_tokens": 500}}), ("message_stop", {})]
            out = "".join(f"event: {n}\ndata: {json.dumps({'type': n, **d})}\n\n" for n, d in ev).encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Content-Length", str(len(out)))
            self.end_headers()
            self.wfile.write(out)

        def log_message(self, *a):
            pass

    srv = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    monkeypatch.setenv("ANTHROPIC_BASE_URL", f"http://127.0.0.1:{srv.server_port}")
    config(ANTHROPIC_API_KEY="k")
    yield requests, answers
    srv.shutdown()


def test_claude_request_and_retry_on_schema_failure(claude):
    requests, answers = claude
    answers += [("", "schema_enforcement_failed"), ('{"hooks": ["Eins.", "Zwei."]}', "end_turn")]
    r = registry.get("llm", "anthropic").generate("hooks", "Schreibe Hooks", HookList, {})
    assert r.data.hooks == ["Eins.", "Zwei."] and r.tokens_in == 2000 and r.tokens_out == 1000
    b = requests[0]["body"]
    assert b["model"] == "claude-opus-5-6" and b["output_config"]["format"]["type"] == "json_schema" and b["output_config"]["effort"] == "medium"
    assert b["fallbacks"] == "default" and "thinking" not in b and "temperature" not in b
    assert b["output_config"]["format"]["schema"]["additionalProperties"] is False


def test_claude_refusal_is_explained(claude):
    claude[1].append(("", "refusal"))
    with pytest.raises(ProviderError) as e:
        registry.get("llm", "anthropic").generate("hooks", "x", HookList, {})
    assert "abgelehnt" in e.value.message


def test_costs_need_confirmation_and_stop_at_limit(client, make, web, config):
    seen, routes = web
    s = make()
    config(OPENAI_API_KEY="k", IMAGE_PROVIDER="openai")
    routes += [("POST", "/images/", (200, {"data": [{"b64_json": base64.b64encode(PNG).decode()}]}))]
    e = client.get(f"/api/stories/{s['id']}/costs").json()
    n = len(s["scenes"]) + 2  # Szenenbilder plus zwei Figurenreferenzen
    assert e["counts"]["images"] == n and abs(e["total"] - n * 0.06) < 0.001
    assert client.post(f"/api/stories/{s['id']}/produce", json={}).status_code == 409 and not seen
    r = client.post(f"/api/stories/{s['id']}/produce", json={"accept_cost": 0.20}).json()
    j = client.get(f"/api/jobs/{r['id']}").json()
    assert j["status"] == "fehler" and "Kostengrenze" in j["error"] and len(seen) == 3
    job(client, client.post(f"/api/stories/{s['id']}/produce", json={"accept_cost": 5}))
    assert len(seen) == n  # die ersten drei Bilder wurden nicht noch einmal bezahlt
    e = client.get(f"/api/stories/{s['id']}/costs").json()
    assert e["total"] == 0 and abs(e["actual_total"] - n * 0.06) < 0.001


def test_preview_is_free_even_with_paid_providers(client, make, web, config):
    s = make()
    config(OPENAI_API_KEY="k", IMAGE_PROVIDER="openai", RUNWAY_API_KEY="k", VIDEO_PROVIDER="runway")
    job(client, client.post(f"/api/stories/{s['id']}/produce", json={"mode": "vorschau"}))
    assert web[0] == []
    assert client.get(f"/api/stories/{s['id']}").json()["scenes"][0]["image_id"] is None  # Platzhalter gelten nicht als fertig
