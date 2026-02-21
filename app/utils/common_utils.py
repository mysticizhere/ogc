"""Common utilities."""

from __future__ import annotations

import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def json_file_to_dict(file: str) -> dict:
    """Load and parse a JSON file into a dict."""
    try:
        with open(file=file, encoding="utf-8") as config_file:
            return json.load(config_file)
    except (TypeError, FileNotFoundError, ValueError) as exception:
        logger.error("Failed to parse json file: %s", file, exc_info=True)
        raise exception


def _load_config() -> dict:
    """Load config from CONFIG_PATH env, or config.json in project root."""
    try:
        root = Path(__file__).resolve().parent.parent.parent
        return json_file_to_dict(str(root / "config.json"))
    except (TypeError, FileNotFoundError, ValueError):
        return {}


class CONFIG:
    """Application configuration holder."""

    config: dict = _load_config()

