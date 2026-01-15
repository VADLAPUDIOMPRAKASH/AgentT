"""Utility functions for the AI Test Automation Agent."""

import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any
from enum import Enum

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


class ActionType(Enum):
    """Supported browser action types."""
    NAVIGATE = "navigate"
    CLICK = "click"
    TYPE = "type"
    SELECT = "select"
    WAIT = "wait"
    VERIFY = "verify"
    SCREENSHOT = "screenshot"
    HOVER = "hover"
    PRESS = "press"


def get_timestamp() -> str:
    """Get current timestamp as string."""
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def sanitize_filename(filename: str) -> str:
    """Sanitize filename by removing invalid characters."""
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    return filename


def save_action_log(actions: List[Dict[str, Any]], output_path: Path) -> None:
    """Save action log to file."""
    import json
    
    log_file = output_path / f"action_log_{get_timestamp()}.json"
    with open(log_file, 'w', encoding='utf-8') as f:
        json.dump(actions, f, indent=2)
    
    logger.info(f"Action log saved to {log_file}")


def format_code(code: str) -> str:
    """Format Python code (basic formatting)."""
    # Remove excessive blank lines
    lines = code.split('\n')
    formatted_lines = []
    prev_blank = False
    
    for line in lines:
        is_blank = line.strip() == ''
        if is_blank and prev_blank:
            continue
        formatted_lines.append(line)
        prev_blank = is_blank
    
    return '\n'.join(formatted_lines)


def validate_url(url: str) -> str:
    """Validate and normalize URL."""
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    return url
