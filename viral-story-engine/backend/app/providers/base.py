"""Gemeinsame Schnittstellen. Ein neuer Anbieter erfüllt eine dieser Klassen und wird in registry.py eingetragen."""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path

from pydantic import BaseModel


@dataclass
class LLMResult:
    data: BaseModel
    tokens_in: int = 0
    tokens_out: int = 0


@dataclass
class VoiceResult:
    seconds: float
    words: list[dict]  # [{text, start, end}] in Sekunden
    cost_chars: int = 0


@dataclass
class ClipRequest:
    image: Path
    target: Path
    seconds: float
    move: str
    intensity: str
    effects: list[str]
    instruction: str
    width: int
    height: int
    fps: int = 30
    seed: int = 1
    on_progress: object = None  # Callable[[float], None]


@dataclass
class ClipResult:
    billed_seconds: float = 0
    cost: float | None = None  # vom Anbieter gemeldeter Betrag in Dollar
    meta: dict = field(default_factory=dict)


class LLMProvider(ABC):
    name = ""
    paid = True

    @abstractmethod
    def generate(self, task: str, prompt: str, schema: type[BaseModel], context: dict) -> LLMResult:
        """task: ideas | script | judge | revise | scenes | hooks. context enthält die Eingaben als Struktur (für den Mock)."""


class ImageProvider(ABC):
    name = ""
    paid = True

    @abstractmethod
    def generate(self, prompt: str, target: Path, references: list[Path], context: dict) -> None:
        """Schreibt ein PNG in target."""


class VideoProvider(ABC):
    name = ""
    paid = True
    model = ""

    @abstractmethod
    def animate(self, r: ClipRequest) -> ClipResult: ...

    def billed_seconds(self, seconds: float) -> float:
        return 0.0


class TTSProvider(ABC):
    name = ""
    paid = True

    @abstractmethod
    def speak(self, text: str, target: Path, language: str, preset: str, voice_id: str, speed: float, tone: str, before: str, after: str) -> VoiceResult:
        """Schreibt WAV (48 kHz, mono) in target."""
