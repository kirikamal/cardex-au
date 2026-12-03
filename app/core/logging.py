"""Structured logging configuration."""

from __future__ import annotations

import logging
import sys
from typing import Any


class StructuredFormatter(logging.Formatter):
    """Emit log records as key=value pairs for easy parsing."""

    def format(self, record: logging.LogRecord) -> str:
        base = (
            f"timestamp={self.formatTime(record, self.datefmt)} "
            f"level={record.levelname} "
            f"logger={record.name} "
            f"message={record.getMessage()!r}"
        )
        extras: list[str] = []
        reserved = {
            "name",
            "msg",
            "args",
            "levelname",
            "levelno",
            "pathname",
            "filename",
            "module",
            "exc_info",
            "exc_text",
            "stack_info",
            "lineno",
            "funcName",
            "created",
            "msecs",
            "relativeCreated",
            "thread",
            "threadName",
            "processName",
            "process",
            "message",
            "taskName",
        }
        for key, value in record.__dict__.items():
            if key not in reserved and value is not None:
                extras.append(f"{key}={value!r}")
        if extras:
            return f"{base} {' '.join(extras)}"
        return base


def configure_logging(level: str = "INFO") -> None:
    """Configure root logging with a structured formatter."""
    root = logging.getLogger()
    root.handlers.clear()
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(
        StructuredFormatter(datefmt="%Y-%m-%dT%H:%M:%S"),
    )
    root.addHandler(handler)
    root.setLevel(level.upper())

    # Keep third-party loggers quieter by default.
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)


def get_logger(name: str, **context: Any) -> logging.LoggerAdapter[logging.Logger]:
    """Return a logger adapter with optional structured context."""
    return logging.LoggerAdapter(logging.getLogger(name), extra=context)
