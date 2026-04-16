"""
utils/logger.py
Logger colorido para o motor MICA.
"""
import logging
import sys

COLORS = {
    "DEBUG":    "\033[36m", "INFO":     "\033[32m",
    "WARNING":  "\033[33m", "ERROR":    "\033[31m",
    "CRITICAL": "\033[35m", "RESET":    "\033[0m",
}

class ColorFormatter(logging.Formatter):
    def format(self, record):
        c = COLORS.get(record.levelname, COLORS["RESET"])
        r = COLORS["RESET"]
        record.levelname = f"{c}{record.levelname:8s}{r}"
        record.name      = f"\033[34m{record.name}{r}"
        return super().format(record)

def get_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    if not logger.handlers:
        h = logging.StreamHandler(sys.stdout)
        h.setFormatter(ColorFormatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%H:%M:%S"))
        logger.addHandler(h)
        logger.setLevel(logging.INFO)
    return logger
