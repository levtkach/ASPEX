import logging
import sys

from app.core.config import get_settings


class StructuredFormatter(logging.Formatter):
    def format(self, record):
        t = self.formatTime(record, self.datefmt)
        msg = self.formatMessage(record)
        if record.exc_info:
            msg += " " + self.formatException(record.exc_info)
        return f"[{t}] {record.levelname} {record.name}: {msg}"


def setup_logging(level=None, use_structured=True):
    settings = get_settings()
    log_level = level or (logging.DEBUG if settings.debug else logging.INFO)
    if isinstance(log_level, str):
        log_level = getattr(logging, log_level.upper(), logging.INFO)

    root = logging.getLogger()
    root.setLevel(log_level)
    if root.handlers:
        for h in root.handlers[:]:
            root.removeHandler(h)

    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(log_level)
    if use_structured:
        handler.setFormatter(StructuredFormatter())
    else:
        handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s"))
    root.addHandler(handler)

    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("uvicorn.error").setLevel(log_level)
