"""Ein- und Ausgabeformate der API sowie die Strukturen, die das Sprachmodell liefern muss."""
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Genre = Literal["survival", "mystery", "psychothriller", "horror", "adventure", "disaster", "scifi", "crime", "social"]
Length = Literal[30, 60, 90, 120, 150, 180]
Tension = Literal["moderat", "hoch", "extrem"]
Structure = Literal["einzel", "zweiteiler", "dreiteiler", "serie"]
Perspective = Literal["du", "ich", "erzaehler", "wechselnd"]
Language = Literal["de", "en"]
Section = Literal["hook", "setup", "escalation", "twist", "cliffhanger", "payoff"]
Sound = Literal["schritte", "tuer", "wind", "regen", "herzschlag", "spannung", "atmosphaere", "schreck", "handy", "zug", "feuer", "wasser", "uhr", "glas", "alarm", "wald", "stadt"]
Mood = Literal["dunkel", "spannung", "geheimnis", "gefuehl", "hoffnung", "stille"]
Move = Literal["zoom_rein", "zoom_raus", "schwenk_links", "schwenk_rechts", "fahrt_hoch", "fahrt_runter", "handkamera", "ruhig"]
Effect = Literal["regen", "schnee", "nebel", "feuer", "staub", "lichtflackern", "blitz"]
Transition = Literal["schnitt", "blende", "schwarz", "weiss"]
VoicePreset = Literal["mann", "frau", "ruhig", "dramatisch", "emotional", "geheimnisvoll"]

GENRES = {"survival": "Survival", "mystery": "Mystery", "psychothriller": "Psychothriller", "horror": "Horror", "adventure": "Abenteuer", "disaster": "Katastrophe", "scifi": "Sci-Fi", "crime": "Krimi", "social": "Soziales Experiment"}


# ------------------------------------------------------------------ Ausgaben des Sprachmodells
class Idea(BaseModel):
    title: str
    hook: str = Field(description="Der erste gesprochene Satz, höchstens 14 Wörter")
    concept: str = Field(description="Die Geschichte in zwei bis drei Sätzen, ohne den Twist zu verraten")
    twist: str
    pattern: str = Field(description="Das Handlungsmuster in zwei bis fünf Wörtern, z. B. 'der Retter ist der Täter'")


class IdeaList(BaseModel):
    ideas: list[Idea]


class CharacterDraft(BaseModel):
    name: str
    age: str
    gender: str
    face: str
    hair_color: str
    hairstyle: str
    clothing: str
    build: str
    features: str
    personality: str
    voice: str
    backstory: str


class Beat(BaseModel):
    section: Section
    text: str = Field(description="Gesprochener Text dieses Abschnitts, vollständige Sätze, keine Regieanweisungen")


class Script(BaseModel):
    title: str
    description: str = Field(description="Kurzer Beschreibungstext für TikTok, ohne den Twist zu verraten")
    beats: list[Beat]
    characters: list[CharacterDraft]
    pattern: str
    twist_logic: str = Field(description="Warum der Twist nachvollziehbar ist: welche früheren Hinweise führen dorthin")
    open_question: str = Field(description="Offene Frage am Ende eines Teils, bei abgeschlossenen Geschichten leer")


class Scores(BaseModel):
    hook: int
    tension: int
    originality: int
    clarity: int
    emotion: int
    visual: int
    twist: int
    cliffhanger: int = Field(description="Bei abgeschlossenen Geschichten: wie stark das Ende nachwirkt")


class Judgement(BaseModel):
    scores: Scores
    strengths: list[str]
    problems: list[str] = Field(description="Konkrete Schwächen, wichtigste zuerst")


class SceneAnimation(BaseModel):
    move: Move
    intensity: Literal["leicht", "mittel", "stark"]
    effects: list[Effect]
    instruction: str = Field(description="Bewegung von Figur und Umgebung in einem Satz, auf Englisch, für ein Bild-zu-Video-Modell")


class SceneDraft(BaseModel):
    first_sentence: int = Field(description="Nummer des ersten Satzes dieser Szene")
    last_sentence: int = Field(description="Nummer des letzten Satzes dieser Szene")
    action: str
    image_description: str = Field(description="Was genau im Bild zu sehen ist, auf Englisch, ein einziger eingefrorener Moment")
    camera: str = Field(description="Einstellungsgröße und Perspektive, auf Englisch")
    characters: list[str] = Field(description="Namen der sichtbaren Figuren, nur aus der Figurenliste")
    emotion: str
    lighting: str = Field(description="Lichtstimmung, auf Englisch")
    background: str = Field(description="Ort und Hintergrund, auf Englisch, bei gleichem Ort wortgleich wiederholen")
    sounds: list[Sound]
    music_mood: Mood
    animation: SceneAnimation
    transition: Transition
    speech_speed: Literal["langsam", "normal", "schnell"]
    speech_tone: Literal["ruhig", "angespannt", "panisch", "traurig", "warm"]


class SceneList(BaseModel):
    scenes: list[SceneDraft]


class HookList(BaseModel):
    hooks: list[str]


# ------------------------------------------------------------------ API-Eingaben
class StoryParams(BaseModel):
    idea: str = Field("", max_length=2000)
    genre: Genre = "mystery"
    length_s: Length = 60
    tension: Tension = "hoch"
    structure: Structure = "einzel"
    perspective: Perspective = "du"
    language: Language = "de"
    character_ids: list[str] = Field(default_factory=list, max_length=6)


class IdeaRequest(StoryParams):
    count: int = Field(5, ge=1, le=8)


class StoryCreate(StoryParams):
    title: str = Field("", max_length=200)
    hook: str = Field("", max_length=400)
    concept: str = Field("", max_length=2000)
    twist: str = Field("", max_length=1000)
    pattern: str = Field("", max_length=120)
    template_id: str | None = None


class SubtitleStyle(BaseModel):
    size: int = Field(74, ge=40, le=120)
    max_words: int = Field(3, ge=1, le=6)
    position: float = Field(0.66, ge=0.2, le=0.78, description="Höhe im Bild, 0 = oben")
    highlight: bool = True
    uppercase: bool = False


class StoryOptions(BaseModel):
    voice: VoicePreset = "mann"
    speed: float = Field(1.0, ge=0.7, le=1.2)
    music: bool = True
    music_volume: float = Field(0.5, ge=0, le=1)
    sounds: bool = True
    subtitles: bool = True
    subtitle_style: SubtitleStyle = Field(default_factory=SubtitleStyle)
    thumbnail_text: str = Field("", max_length=80)
    music_asset_id: str | None = None
    llm_provider: str | None = None
    image_provider: str | None = None
    video_provider: str | None = None
    tts_provider: str | None = None


class StoryPatch(BaseModel):
    title: str | None = Field(None, min_length=1, max_length=200)
    description: str | None = Field(None, max_length=2200)
    beats: list[Beat] | None = None
    options: StoryOptions | None = None


class ScenePatch(BaseModel):
    voice_over: str | None = Field(None, max_length=2000)
    action: str | None = None
    image_description: str | None = None
    camera: str | None = Field(None, max_length=200)
    character_ids: list[str] | None = None
    emotion: str | None = Field(None, max_length=80)
    lighting: str | None = Field(None, max_length=200)
    background: str | None = None
    sounds: list[Sound] | None = None
    music_mood: Mood | None = None
    animation: SceneAnimation | None = None
    transition: Transition | None = None
    speech: dict | None = None


class ProduceRequest(BaseModel):
    mode: Literal["vorschau", "final"] = "final"
    accept_cost: float | None = Field(None, description="Vom Nutzer bestätigte Obergrenze in Dollar")


class ImproveRequest(BaseModel):
    focus: Literal["gesamt", "hook", "spannung", "twist", "ende"] = "gesamt"
    note: str = Field("", max_length=800)


class VariantRequest(BaseModel):
    genre: Genre


class AbTestRequest(BaseModel):
    kind: Literal["hook", "anfang", "untertitel", "vorschaubild", "tempo"]


class CharacterIn(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    age: str = Field("", max_length=40)
    gender: str = Field("", max_length=40)
    face: str = ""
    hair_color: str = Field("", max_length=80)
    hairstyle: str = Field("", max_length=120)
    clothing: str = ""
    build: str = Field("", max_length=120)
    features: str = ""
    personality: str = ""
    voice: str = Field("", max_length=80)
    backstory: str = ""


class TemplateIn(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    description: str = ""
    params: StoryParams


class StatIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    story_id: str | None = None
    title: str = Field(min_length=1, max_length=300)
    genre: str = Field("", max_length=40)
    hook: str = ""
    published_at: datetime | None = None
    views: int = Field(0, ge=0)
    likes: int = Field(0, ge=0)
    comments: int = Field(0, ge=0)
    shares: int = Field(0, ge=0)
    saves: int = Field(0, ge=0)
    length_s: float | None = Field(None, gt=0)
    avg_watch_s: float | None = Field(None, ge=0)
    completion_rate: float | None = Field(None, ge=0, le=100)
    retention_3s: float | None = Field(None, ge=0, le=100)
    new_followers: int = Field(0, ge=0)


class ProviderChoice(BaseModel):
    llm: str = "auto"
    image: str = "auto"
    video: str = "local"
    tts: str = "auto"


class VoiceMap(BaseModel):
    """ElevenLabs-Stimmen-IDs je Stimmtyp und Sprache, z. B. {"de": {"mann": "abc"}}."""

    de: dict[VoicePreset, str] = Field(default_factory=dict)
    en: dict[VoicePreset, str] = Field(default_factory=dict)


class Prices(BaseModel):
    llm_input_per_mtok: float = Field(ge=0)
    llm_output_per_mtok: float = Field(ge=0)
    image: float = Field(ge=0)
    video_second: float = Field(ge=0)
    tts_per_1k_chars: float = Field(ge=0)


class AppSettings(BaseModel):
    providers: ProviderChoice
    voices: VoiceMap
    prices: Prices
    max_cost_per_video: float = Field(5.0, ge=0)
    brand_name: str = Field(max_length=80)
    brand_style: str = Field(max_length=2000)
