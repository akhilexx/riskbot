"""
Logging configuration using loguru
"""
import sys
from pathlib import Path
from loguru import logger
from src.utils.config_loader import config

# Create logs directory
log_dir = Path(config.get('logging.log_path', 'logs'))
log_dir.mkdir(exist_ok=True)

# Remove default handler
logger.remove()

# Add console handler
logger.add(
    sys.stderr,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> | <level>{message}</level>",
    level=config.get('logging.level', 'INFO'),
    colorize=True
)

# Add file handler
logger.add(
    log_dir / "riskbot_{time}.log",
    rotation=f"{config.get('logging.max_file_size_mb', 10)} MB",
    retention=f"{config.get('logging.backup_count', 5)} days",
    compression="zip",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function} | {message}",
    level=config.get('logging.level', 'INFO')
)

def get_logger(name: str):
    """Get a logger instance with the given name"""
    return logger.bind(name=name) 