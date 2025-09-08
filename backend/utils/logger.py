import logging, json
from datetime import datetime

# create logger
logger = logging.getLogger("mini-rag")
logger.setLevel(logging.INFO)

# avoid duplicate handlers
if not logger.handlers:
    h = logging.StreamHandler()
    h.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(h)

def _entry(level: str, event: str, **kwargs):
    """Helper to structure logs in JSON format."""
    obj = {
        "timestamp": datetime.utcnow().isoformat(),
        "level": level.upper(),
        "event": event,
        **kwargs
    }
    if level.upper() == "INFO":
        logger.info(json.dumps(obj))
    else:
        logger.error(json.dumps(obj))

def log_info(event: str, **kwargs):
    """Log info level event"""
    _entry("INFO", event, **kwargs)

def log_error(event: str, **kwargs):
    """Log error level event"""
    _entry("ERROR", event, **kwargs)
