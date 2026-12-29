"""Einstellungen aus der Oberfläche; Startwerte kommen aus der Konfiguration."""
from sqlalchemy.orm import Session

from .. import brand
from ..config import get_settings
from ..models import Setting
from ..schemas import AppSettings

KEY = "app"


def load(db: Session) -> AppSettings:
    s = get_settings()
    base = {
        "providers": {"llm": s.llm_provider, "image": s.image_provider, "video": s.video_provider, "tts": s.tts_provider},
        "voices": {"de": {}, "en": {}},
        "prices": {"llm_input_per_mtok": s.price_llm_input_per_mtok, "llm_output_per_mtok": s.price_llm_output_per_mtok, "image": s.price_image, "video_second": s.price_video_second, "tts_per_1k_chars": s.price_tts_per_1k_chars},
        "max_cost_per_video": 5.0, "brand_name": brand.BRAND_NAME, "brand_style": brand.BRAND_STYLE,
    }
    row = db.get(Setting, KEY)
    return AppSettings.model_validate({**base, **(row.value if row else {})})


def save(db: Session, value: AppSettings) -> AppSettings:
    row = db.get(Setting, KEY) or Setting(key=KEY)
    row.value = value.model_dump()
    db.add(row)
    db.flush()
    return value
