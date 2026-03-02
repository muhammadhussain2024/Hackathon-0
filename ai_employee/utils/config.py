"""Configuration helper using environment variables loaded from .env."""

import os
from pathlib import Path
from dotenv import load_dotenv

# load .env from project root if present
base_dir = Path(__file__).parent.parent
dotenv_path = base_dir / ".env"
if dotenv_path.exists():
    load_dotenv(dotenv_path)

VAULT_PATH = Path(os.getenv("VAULT_PATH", base_dir / "AI_Employee_Vault"))
DRY_RUN = os.getenv("DRY_RUN", "false").lower() == "true"
CLAUDE_API_KEY = os.getenv("CLAUDE_API_KEY")
GMAIL_CREDENTIALS = os.getenv("GMAIL_CREDENTIALS")
WHATSAPP_CREDENTIALS = os.getenv("WHATSAPP_CREDENTIALS")

# if Claude key missing, we default to dry-run mode for safety
if not CLAUDE_API_KEY:
    DRY_RUN = True
    # set a placeholder to avoid None checks later
    CLAUDE_API_KEY = os.getenv("CLAUDE_API_KEY", "dummy_test_key")

# Rate limiting settings
RATE_LIMIT_PER_MIN = int(os.getenv("RATE_LIMIT_PER_MIN", "60"))

# Logging configuration
LOG_DIR = VAULT_PATH / "Logs"

# Test mode indicator (used internally by __main__.py)
TEST_MODE = os.getenv("TEST_MODE", "false").lower() == "true"
