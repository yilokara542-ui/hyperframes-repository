import logging

from .config import get_settings


def setup() -> None:
    logging.basicConfig(level=get_settings().log_level.upper(), format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    for name in ("httpx", "httpcore", "httpx2", "httpcore2", "PIL"):
        logging.getLogger(name).setLevel(logging.WARNING)
