import io
import subprocess

from conftest import job
from PIL import Image

from app.models import Job


def test_full_workflow_from_idea_to_export(client):
    p = {"genre": "mystery", "length_s": 30, "idea": "Du bist nachts allein im Zug. Jemand schreibt, er sitzt neben dir. Der Platz ist leer."}
    ideas = job(client, client.post("/api/ideas", json=p))["result"]["ideas"]
    assert len(ideas) == 5
    s = client.post("/api/stories", json={**p, **{k: ideas[0][k] for k in ("title", "hook", "concept", "twist", "pattern")}}).json()
    job(client, client.post(f"/api/stories/{s['id']}/write?split=true"))
    s = client.get(f"/api/stories/{s['id']}").json()
    assert s["score"] >= 75 and s["score_detail"]["passed"] and s["script"]["beats"][0]["text"].startswith("Du bist nachts allein im Zug")
    spoken = " ".join(x["voice_over"] for x in s["scenes"])
    assert spoken == " ".join(b["text"] for b in s["script"]["beats"])  # kein Satz geht verloren
    assert client.get(f"/api/stories/{s['id']}/export").status_code == 409  # erst freigeben
    r = job(client, client.post(f"/api/stories/{s['id']}/produce", json={"mode": "final"}))
    s = client.get(f"/api/stories/{s['id']}").json()
    assert s["status"] == "fertig" and s["video"] and s["thumbnail"] and r["result"]["spent"] == 0
    assert "Platzhalterbilder" in s["test_media"]
    ends = [x["end"] for x in s["scenes"]]
    assert [x["start"] for x in s["scenes"]] == [0, *ends[:-1]]
    assert client.post(f"/api/stories/{s['id']}/approve").json()["approved"]
    v = client.get(f"/api/stories/{s['id']}/export")
    assert v.status_code == 200 and v.headers["content-type"] == "video/mp4"
    pr = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name", "-of", "csv=p=0", "-"], input=v.content, capture_output=True)
    assert pr.stdout.split() == [b"h264", b"aac"]
    d = client.get("/api/dashboard").json()
    assert d["videos"] == 1 and d["avg_length"] > 10


def test_second_render_reuses_everything(client, make, monkeypatch):
    from app.providers.image_mock import MockImage
    from app.providers.tts import MockTTS
    from app.providers.video_local import LocalVideo

    s = make()
    job(client, client.post(f"/api/stories/{s['id']}/produce", json={"mode": "final"}))
    calls = []
    for c, m in ((MockImage, "generate"), (MockTTS, "speak"), (LocalVideo, "animate")):
        old = getattr(c, m)
        monkeypatch.setattr(c, m, lambda self, *a, _o=old, _n=m, **k: (calls.append(_n), _o(self, *a, **k))[1])
    job(client, client.post(f"/api/stories/{s['id']}/produce", json={"mode": "final"}))
    assert calls == []
    sc = s["scenes"][2]
    client.patch(f"/api/stories/{s['id']}/scenes/{sc['id']}", json={"voice_over": "Ein ganz neuer Satz."})
    job(client, client.post(f"/api/stories/{s['id']}/produce", json={"mode": "final"}))
    assert calls == ["speak", "animate"]  # nur diese Stimme und ihr neu getakteter Clip


def test_edit_revokes_approval_and_script_edit_resets_scenes(client, make):
    s = make()
    job(client, client.post(f"/api/stories/{s['id']}/produce", json={"mode": "final"}))
    client.post(f"/api/stories/{s['id']}/approve")
    sc = s["scenes"][0]
    r = client.patch(f"/api/stories/{s['id']}/scenes/{sc['id']}", json={"lighting": "red alarm light"}).json()
    assert not r["approved"] and "red alarm light" in r["scenes"][0]["image_prompt"]
    beats = s["script"]["beats"]
    beats[0]["text"] = "Stell dir vor, es ist dunkel."
    r = client.patch(f"/api/stories/{s['id']}", json={"beats": beats}).json()
    assert r["scenes"] == [] and r["score_detail"]["stale"] and any("Vorrede" in i for i in r["score_detail"]["issues"])


def test_characters_reach_every_prompt(client, make):
    s = make()
    cid = next(i for x in s["scenes"] for i in x["character_ids"])
    c = next(x for x in client.get("/api/characters").json() if x["id"] == cid)
    c = {k: v for k, v in c.items() if k not in ("id", "created_at", "reference")}
    client.put(f"/api/characters/{cid}", json={**c, "hair_color": "silver white"})
    s = client.get(f"/api/stories/{s['id']}").json()
    assert all(("silver white" in x["image_prompt"]) == (cid in x["character_ids"]) for x in s["scenes"])
    assert client.delete(f"/api/characters/{cid}").status_code == 409


def test_series_variant_copy_and_abtests(client, make):
    s = make(structure="zweiteiler")
    r = client.post(f"/api/stories/{s['id']}/continue").json()
    two = client.get(f"/api/stories/{r['story_id']}").json()
    assert two["part"] == 2 and two["script"]["beats"][-1]["section"] == "payoff" and two["scenes"]
    assert client.post(f"/api/stories/{two['id']}/continue").status_code == 400
    v = client.post(f"/api/stories/{s['id']}/variant", json={"genre": "scifi"}).json()
    var = client.get(f"/api/stories/{v['story_id']}").json()
    assert var["genre"] == "scifi" and var["scenes"] and var["script"]["beats"] != s["script"]["beats"]
    assert client.post(f"/api/stories/{s['id']}/duplicate").json()["scenes"][0]["voice_over"] == s["scenes"][0]["voice_over"]
    for kind, n in (("hook", 2), ("anfang", 1), ("untertitel", 1), ("vorschaubild", 1), ("tempo", 2)):
        ids = job(client, client.post(f"/api/stories/{s['id']}/abtest", json={"kind": kind}))["result"]["story_ids"]
        assert len(ids) == n, kind
    assert len(client.get(f"/api/stories/{s['id']}/compare").json()) == 8


def test_preview_and_single_scene(client, make):
    s = make()
    job(client, client.post(f"/api/stories/{s['id']}/produce", json={"mode": "vorschau"}))
    s = client.get(f"/api/stories/{s['id']}").json()
    assert s["preview"] and not s["video"] and s["status"] == "szenen"
    sc = s["scenes"][1]
    job(client, client.post(f"/api/stories/{s['id']}/scenes/{sc['id']}/bild"))
    new = client.get(f"/api/stories/{s['id']}").json()["scenes"][1]
    assert new["image_id"] != sc["image_id"]
    job(client, client.post(f"/api/stories/{s['id']}/scenes/{sc['id']}/animation"))
    client.patch(f"/api/stories/{s['id']}/scenes/{sc['id']}", json={"voice_over": "Kurz."})
    job(client, client.post(f"/api/stories/{s['id']}/scenes/{sc['id']}/stimme"))


def test_single_voice_sample_keeps_estimated_length(client, make):
    s = make()
    job(client, client.post(f"/api/stories/{s['id']}/scenes/{s['scenes'][0]['id']}/stimme"))
    assert abs(client.get(f"/api/stories/{s['id']}").json()["duration_s"] - s["duration_s"]) < 6


def test_own_image_is_kept(client, make):
    s = make()
    sc = s["scenes"][0]
    b = io.BytesIO()
    Image.new("RGB", (800, 600), (200, 30, 30)).save(b, "PNG")
    r = client.post(f"/api/stories/{s['id']}/scenes/{sc['id']}/upload/bild", files={"file": ("a.png", b.getvalue())}).json()
    mine = r["scenes"][0]["image_id"]
    job(client, client.post(f"/api/stories/{s['id']}/produce", json={"mode": "final"}))
    assert client.get(f"/api/stories/{s['id']}").json()["scenes"][0]["image_id"] == mine
    bad = client.post(f"/api/stories/{s['id']}/scenes/{sc['id']}/upload/bild", files={"file": ("a.png", b"nein")})
    assert bad.status_code == 400 and "kein lesbares Bild" in bad.json()["message"]


def test_busy_story_and_cancel(client, make, db):
    s = make()
    db.add(j := Job(kind="produktion", story_id=s["id"], status="läuft"))
    db.commit()
    assert client.post(f"/api/stories/{s['id']}/produce", json={}).status_code == 409
    assert client.patch(f"/api/stories/{s['id']}", json={"title": "X"}).status_code == 409
    client.post(f"/api/jobs/{j.id}/cancel")
    db.refresh(j)
    assert j.cancel


def test_cancelled_job_stops_and_restores_status(client, make, monkeypatch):
    from app.services import production

    s = make()
    old = production.make_image

    def cancel(db, story, *a):
        for j in client.get(f"/api/jobs?story_id={story.id}&active=true").json():
            client.post(f"/api/jobs/{j['id']}/cancel")
        return old(db, story, *a)

    monkeypatch.setattr(production, "make_image", cancel)
    r = client.post(f"/api/stories/{s['id']}/produce", json={}).json()
    assert client.get(f"/api/jobs/{r['id']}").json()["status"] == "abgebrochen"
    assert client.get(f"/api/stories/{s['id']}").json()["status"] == "szenen"


def test_delete_removes_files(client, make):
    from app.config import get_settings

    s = make()
    job(client, client.post(f"/api/stories/{s['id']}/produce", json={"mode": "final"}))
    folder = get_settings().media_dir / s["id"]
    assert list(folder.glob("*"))
    assert client.delete(f"/api/stories/{s['id']}").status_code == 204
    assert not list(folder.glob("*"))


def test_token_guard_and_validation(client, config):
    assert client.post("/api/stories", json={"length_s": 77}).status_code == 422
    assert client.get("/api/stories/gibtsnicht").json()["message"] == "Diese Geschichte gibt es nicht."
    config(APP_API_TOKEN="geheim")
    assert client.get("/api/stories").status_code == 401
    assert client.get("/api/stories", headers={"Authorization": "Bearer geheim"}).status_code == 200


def test_settings_never_expose_keys(client, config):
    config(OPENAI_API_KEY="sk-sehr-geheim")
    r = client.get("/api/settings")
    assert "sk-sehr-geheim" not in r.text
    assert next(x for x in r.json()["integrations"]["image"] if x["id"] == "openai")["ready"]
    s = r.json()["settings"]
    s["providers"]["video"] = "erfunden"
    assert client.put("/api/settings", json=s).status_code == 400


def test_sound_upload_needs_license(client):
    from app.media import dsp

    dsp.write_wav(p := __import__("pathlib").Path(__import__("tempfile").mkdtemp()) / "a.wav", dsp.sound("wind", 1)[0])
    f = {"file": ("a.wav", p.read_bytes())}
    assert client.post("/api/sounds", files=f, data={"kind": "music", "name": "A", "license": ""}).status_code in (400, 422)
    r = client.post("/api/sounds", files=f, data={"kind": "sound", "name": "Wind", "license": "Eigene Aufnahme", "replaces": "wind"})
    assert r.status_code == 201 and client.get("/api/sounds").json()["own"][0]["license"] == "Eigene Aufnahme"
