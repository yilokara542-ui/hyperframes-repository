"""Kostenlose Animation auf dem eigenen Rechner: Kamera und Umgebungseffekte. Figuren selbst bewegen sich hier nicht."""
import cv2

from ..errors import AppError
from ..media.ffmpeg import VideoPipe
from ..media.motion import Effects, camera, render_frame
from .base import ClipRequest, ClipResult, VideoProvider


class LocalVideo(VideoProvider):
    name = "local"
    paid = False

    def animate(self, r: ClipRequest) -> ClipResult:
        img = cv2.imread(str(r.image))
        if img is None:
            raise AppError("Das Szenenbild konnte nicht gelesen werden.", "Bitte das Bild neu generieren.")
        n = max(1, round(r.seconds * r.fps))
        fx = Effects(r.effects, r.width, r.height, r.seed)
        with VideoPipe(r.target, r.width, r.height, r.fps, crf=16) as out:
            for i in range(n):
                t = i / max(1, n - 1)
                out.write(fx.apply(render_frame(img, r.width, r.height, camera(r.move, r.intensity, t, r.seconds, r.seed)), i / r.fps, t))
                if r.on_progress and i % 15 == 0:
                    r.on_progress(i / n)
        return ClipResult()
