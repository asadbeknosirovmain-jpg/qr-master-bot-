"""Configuration management for QR Master bot."""

from dataclasses import dataclass
import os
from pathlib import Path

from dotenv import load_dotenv

# Load environment variables from .env file in the project root
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


@dataclass(frozen=True)
class Config:
    """Application configuration loaded from environment variables."""

    bot_token: str
    db_path: Path
    log_level: str
    proxy_url: str | None = None
    default_lang: str = "en"
    default_fill_color: str = "#000000"
    default_back_color: str = "#FFFFFF"
    max_text_length: int = 2000
    history_page_size: int = 5


def load_config() -> Config:
    """Load and validate configuration from environment variables."""
    bot_token = os.getenv("BOT_TOKEN", "").strip()
    if not bot_token or bot_token == "your_telegram_bot_token_here":
        raise ValueError(
            "BOT_TOKEN is not set! Please copy .env.example to .env and "
            "add your Telegram bot token from @BotFather."
        )

    db_path_raw = os.getenv("DB_PATH", "qr_master.db").strip() or "qr_master.db"
    db_path = Path(db_path_raw)
    if not db_path.is_absolute():
        db_path = BASE_DIR / db_path

    log_level = os.getenv("LOG_LEVEL", "INFO").strip().upper() or "INFO"
    proxy_url = os.getenv("PROXY_URL", "").strip() or None

    return Config(
        bot_token=bot_token,
        db_path=db_path,
        log_level=log_level,
        proxy_url=proxy_url,
    )
