"""Configuration settings for the AI Test Automation Agent."""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file if it exists
load_dotenv()

# Ollama Configuration
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "phi3:mini")

# Browser Configuration
DEFAULT_BROWSER = os.getenv("DEFAULT_BROWSER", "chromium")  # chromium, firefox, webkit
HEADLESS_MODE = os.getenv("HEADLESS_MODE", "false").lower() == "true"
BROWSER_TIMEOUT = int(os.getenv("BROWSER_TIMEOUT", "30000"))  # 30 seconds

# Output Configuration
OUTPUT_DIR = Path(os.getenv("OUTPUT_DIR", "output"))
SCREENSHOTS_DIR = OUTPUT_DIR / "screenshots"
GENERATED_CODE_DIR = OUTPUT_DIR / "generated_tests"

# Create output directories
OUTPUT_DIR.mkdir(exist_ok=True)
SCREENSHOTS_DIR.mkdir(exist_ok=True)
GENERATED_CODE_DIR.mkdir(exist_ok=True)

# Logging Configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
