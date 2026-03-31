from __future__ import annotations
import os
import secrets
from dotenv import load_dotenv

load_dotenv()


def _env_str(key: str, default: str) -> str:
    val = os.getenv(key)
    return (val or default).strip()


def _env_int(key: str, default: int) -> int:
    raw = os.getenv(key)
    if raw is None:
        return default
    try:
        return int(raw.strip())
    except Exception:
        return default


def _env_bool(key: str, default: bool) -> bool:
    raw = os.getenv(key)
    if raw is None:
        return default
    val = raw.strip().lower()
    if val in {"1", "true", "yes", "on"}:
        return True
    if val in {"0", "false", "no", "off"}:
        return False
    return default


class Config:
    SECRET_KEY = os.getenv("FLASK_SECRET_KEY") or secrets.token_hex(32)

    APP_NAME = _env_str("APP_NAME", "Firetop: Reawakened")

    CHAT_MODEL = _env_str("CHAT_MODEL", "gpt-4o-mini")
    IMAGE_MODEL = _env_str("IMAGE_MODEL", "gpt-image-1")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

    STYLE_PROMPT = _env_str(
        "STYLE_PROMPT",
        (
            "Black-and-white dark fantasy illustration, pen-and-ink line art, "
            "heavy cross-hatching, high contrast, gritty 1980s gamebook interior art, "
            "detailed figures, dramatic lighting, smoke and mist, no color, no cartoon, no anime"
        ),
    )

    INTRO = _env_str(
        "INTRO",
        (
            "You stand at the mouth of a tight cavern carved into the black rock of Firetop Mountain. "
            "A cold wind carries the tang of iron and the whisper of distant footsteps."
        ),
    )

    LEVEL_UP_INTERVAL = _env_int("LEVEL_UP_INTERVAL", 4)

    IMAGE_SIZE = _env_str("IMAGE_SIZE", "1024x1024")
    if IMAGE_SIZE not in {"1024x1024", "1024x1536", "1536x1024", "auto"}:
        IMAGE_SIZE = "1024x1024"

    IMAGE_ENABLED = _env_bool("IMAGE_ENABLED", True)