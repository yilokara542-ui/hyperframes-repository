import subprocess

import cv2
import numpy as np
import pytest

from app.errors import AppError
from app.media import compose, dsp, mix, subtitles
from app.media.motion import Effects, camera, render_frame
from app.providers.tts import even_words
from app.schemas import Effect, Move, Sound


def words(n, step=0.4):
    return [{"text": f"Wort{i}", "start": i * step, "end": i * step + 0.3} for i in range(n)]


def test_subtitles_split_and_never_overlap(tmp_path):
    w = even_words("Du bist allein im Zug. Dann summt dein Handy, und der Platz neben dir ist leer.", 0, 6)
    cues = subtitles.build(w, {"max_words": 3}, tmp_path / "a.ass", 6.5)
    assert " ".join(c["text"] for c in cues) == "Du bist allein im Zug. Dann summt dein Handy, und der Platz neben dir ist leer."
    assert all(a["end"] <= b["start"] + 1e-6 for a, b in zip(cues, cues[1:]))
    assert max(len(c["text"].split()) for c in cues) <= 3


def test_subtitles_cannot_inject_ass_commands(tmp_path):
    subtitles.build([{"text": r"{\pos(0,0)}Hallo", "start": 0, "end": 1}], {}, tmp_path / "a.ass", 1)
    assert r"{\pos(0,0)}Hallo" not in (tmp_path / "a.ass").read_text()


@pytest.mark.parametrize("move", Move.__args__)
def test_camera_never_shows_border(move):
    img = np.full((192, 108, 3), 200, np.uint8)
    for t in (0, 0.5, 1):
        assert render_frame(img, 108, 192, camera(move, "stark", t, 4, 3)).min() >= 198


def test_effects_change_the_image_and_are_repeatable():
    f = np.full((192, 108, 3), 60, np.uint8)
    for e in Effect.__args__:
        frames = [Effects([e], 108, 192, 5).apply(f.copy(), s, s / 4) for s in (0.3, *np.linspace(0.5, 2.4, 14))]
        assert any(np.abs(x.astype(int) - 60).max() > 3 for x in frames), e
        assert np.array_equal(frames[0], Effects([e], 108, 192, 5).apply(f.copy(), 0.3, 0.075))


@pytest.mark.parametrize("kind", Sound.__args__)
def test_every_sound_is_audible_and_clean(kind):
    x, gain = dsp.sound(kind, 3)
    assert np.isfinite(x).all() and np.abs(x).max() > 0.05 and 0 < gain < 1


def test_music_is_ducked_under_voice(tmp_path):
    v = np.zeros(dsp.SR * 4)
    v[dsp.SR : dsp.SR * 2] = 0.4 * np.sin(2 * np.pi * 200 * dsp.t_(1))
    env = dsp.duck(v)
    assert env[int(1.6 * dsp.SR)] < 0.4 and env[int(0.8 * dsp.SR)] > 0.95 and env[-1] > 0.9


def test_mix_length_and_level(tmp_path):
    dsp.write_wav(tmp_path / "v.wav", 0.3 * np.sin(2 * np.pi * 200 * dsp.t_(1)))
    mix.mix([mix.SceneAudio(0, 2, tmp_path / "v.wav", ["regen", "handy"], "spannung"), mix.SceneAudio(2, 3.5, None, [], "stille")], 3.5, tmp_path / "m.wav", music=True, music_volume=0.5, sounds=True)
    import wave

    with wave.open(str(tmp_path / "m.wav")) as f:
        assert f.getnchannels() == 2 and abs(f.getnframes() / dsp.SR - 3.5) < 0.01


def test_short_clip_is_stretched_to_scene_length(tmp_path):
    src = tmp_path / "c.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=s=120x160:r=24:d=1", str(src)], check=True)
    out = list(compose.frames(src, 75, 30, 108, 192))
    assert len(out) == 75 and out[0].shape == (192, 108, 3)


def test_broken_clip_gives_clear_error(tmp_path):
    (tmp_path / "x.mp4").write_bytes(b"kein video")
    with pytest.raises(AppError):
        list(compose.frames(tmp_path / "x.mp4", 10, 30, 108, 192))


def test_transition_through_black(tmp_path):
    clips = []
    for i, v in enumerate((200, 90)):
        p = tmp_path / f"{i}.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"color=c=0x{v:02x}{v:02x}{v:02x}:s=108x192:r=30:d=1", str(p)], check=True)
        clips.append(compose.ClipIn(p, 1, "schwarz"))
    dsp.write_wav(tmp_path / "a.wav", 0.1 * np.sin(2 * np.pi * 300 * dsp.t_(2)))
    compose.compose(clips, tmp_path / "a.wav", None, tmp_path / "o.mp4", 108, 192, 30, True)
    cap, m = cv2.VideoCapture(str(tmp_path / "o.mp4")), []
    while (r := cap.read())[0]:
        m.append(r[1].mean())
    assert len(m) == 60 and m[10] > 180 and min(m[30:46]) < 40 and 80 < m[-1] < 100
