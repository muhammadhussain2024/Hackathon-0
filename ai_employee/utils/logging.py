"""Structured JSON logging configuration and helpers."""

import logging
import json


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        base = {
            "timestamp": self.formatTime(record, self.datefmt),
            "level": record.levelname,
            "module": record.module,
            "message": record.getMessage(),
        }
        if record.exc_info:
            base["exc_info"] = self.formatException(record.exc_info)
        return json.dumps(base)


def setup_logging(level: str = "INFO") -> None:
    """Configure root logger with JSON output and console + file handlers.

    Logs are written to console and additionally to a file under LOG_DIR if
    configured. The directory will be created automatically.
    """
    from .config import LOG_DIR
    import os

    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    handlers = [handler]

    # ensure log directory exists
    try:
        if LOG_DIR:
            os.makedirs(LOG_DIR, exist_ok=True)
            file_path = os.path.join(LOG_DIR, "ai_employee.log")
            file_handler = logging.FileHandler(file_path)
            file_handler.setFormatter(JsonFormatter())
            handlers.append(file_handler)
    except Exception:
        # if we cannot write to disk, continue with console only
        pass

    root = logging.getLogger()
    root.setLevel(level)
    root.handlers = handlers
