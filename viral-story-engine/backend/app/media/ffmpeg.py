import subprocess
from pathlib import Path

from ..errors import AppError


def run(args: list[str], what: str) -> None:
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", *args], capture_output=True, text=True)
    if r.returncode:
        raise AppError(f"{what} ist fehlgeschlagen.", r.stderr.strip()[-300:])


def probe_seconds(path: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError as e:
        raise AppError("Die Mediendatei ist beschädigt.", r.stderr.strip()[-200:]) from e


class VideoPipe:
    """Schreibt BGR-Einzelbilder nach H.264. ffmpeg-Meldungen gehen in eine Datei, damit die Pipe nie blockiert."""

    def __init__(self, target: Path, w: int, h: int, fps: int, extra_in: list[str] | None = None, extra_out: list[str] | None = None, crf: int = 19, preset: str = "veryfast"):
        self.target, self.log = target, target.with_suffix(".log")
        self._err = open(self.log, "wb")
        cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-", *(extra_in or []), *(extra_out or []), "-c:v", "libx264", "-preset", preset, "-crf", str(crf), "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(target)]
        self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=self._err)

    def write(self, frame) -> None:
        try:
            self.p.stdin.write(frame.tobytes())
        except BrokenPipeError:
            self.close()

    def __enter__(self):
        return self

    def __exit__(self, kind, *_):
        if kind:
            self.p.kill()
            self.p.wait()
            self._err.close()
            self.target.unlink(missing_ok=True)
            self.log.unlink(missing_ok=True)
        else:
            self.close()

    def close(self) -> None:
        try:
            self.p.stdin.close()
        except BrokenPipeError:
            pass
        code = self.p.wait()
        self._err.close()
        note = self.log.read_text(errors="replace")[-300:]
        self.log.unlink(missing_ok=True)
        if code:
            raise AppError("Das Video konnte nicht kodiert werden.", note)
