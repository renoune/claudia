import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


@dataclass
class Config:
    telegram_bot_token: str = os.environ["TELEGRAM_BOT_TOKEN"]
    anthropic_api_key: str = os.environ["ANTHROPIC_API_KEY"]
    allowed_user_ids: frozenset[int] = field(
        default_factory=lambda: frozenset(
            int(x) for x in os.environ["ALLOWED_USER_IDS"].split(",") if x.strip()
        )
    )
    claude_model: str = os.environ.get("CLAUDE_MODEL", "claude-opus-4-8")
    whisper_model: str = os.environ.get("WHISPER_MODEL", "small")
    db_path: Path = Path(os.environ.get("CLAUDIA_DB", "claudia.db"))
    voice_tmp_dir: Path = Path(os.environ.get("CLAUDIA_VOICE_TMP", "voice_tmp"))
    # How many past messages to send back to Claude per chat
    history_limit: int = int(os.environ.get("CLAUDIA_HISTORY_LIMIT", "40"))
