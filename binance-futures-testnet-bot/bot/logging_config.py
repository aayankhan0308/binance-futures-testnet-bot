"""Logging setup helpers."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any


def configure_logging(log_file: str) -> logging.Logger:
    """Configure a logger that writes to both stdout and a file."""
    log_path = Path(log_file)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("trading_bot")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")

    if logger.handlers:
        logger.handlers.clear()

    file_handler = logging.FileHandler(log_path, encoding="utf-8")
    file_handler.setFormatter(formatter)

    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(stream_handler)

    return logger


def log_event(logger: logging.Logger, event: str, **payload: Any) -> None:
    """Write a structured JSON log event."""
    message = json.dumps({"event": event, **payload}, default=str, sort_keys=True)
    logger.info(message)
