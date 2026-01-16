"""Logging configuration and utilities"""

import logging
import sys
from pathlib import Path
from loguru import logger as loguru_logger
from app.config import settings


def setup_logging():
    """Configure logging for the application"""

    # Remove default handler
    loguru_logger.remove()

    # Console handler
    loguru_logger.add(
        sys.stderr,
        format="<level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level=settings.log_level,
    )

    # File handler
    log_file = Path(settings.logs_dir) / "app.log"
    loguru_logger.add(
        str(log_file),
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level=settings.log_level,
        rotation="500 MB",  # Changed from f"{settings.max_log_file_size} bytes"
        retention=settings.backup_log_count,
    )

    # Also configure standard Python logging
    logging.basicConfig(
        level=getattr(logging, settings.log_level),
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

    return loguru_logger


# Initialize logger
logger = setup_logging()
