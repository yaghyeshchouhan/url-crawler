"""Configuration loader."""

import os

from brightedge_part1.models import AppConfig


def _read_int_env(name: str, fallback: int) -> int:
    raw_value = os.getenv(name)
    if raw_value is None:
        return fallback
    return int(raw_value)


def _read_float_env(name: str, fallback: float) -> float:
    raw_value = os.getenv(name)
    if raw_value is None:
        return fallback
    return float(raw_value)


def _read_text_env(name: str, fallback: str) -> str:
    raw_value = os.getenv(name)
    if raw_value is None:
        return fallback
    if raw_value.strip() == "":
        raise ValueError(f"Environment variable '{name}' cannot be empty.")
    return raw_value


def load_app_config() -> AppConfig:
    return AppConfig(
        request_timeout_seconds=_read_float_env(name="REQUEST_TIMEOUT_SECONDS", fallback=12.0),
        max_response_bytes=_read_int_env(name="MAX_RESPONSE_BYTES", fallback=12_000_000),
        user_agent=_read_text_env(
            name="USER_AGENT",
            fallback="brightedge-part1-assignment/0.1 (local-dev)",
        ),
        max_topics=_read_int_env(name="MAX_TOPICS", fallback=8),
        min_token_length=_read_int_env(name="MIN_TOKEN_LENGTH", fallback=3),
        body_text_limit=_read_int_env(name="BODY_TEXT_LIMIT", fallback=12000),
    )
