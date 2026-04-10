from dataclasses import dataclass
import os

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class Settings:
    telegram_bot_token: str
    openrouter_api_key: str
    openrouter_model: str
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    openrouter_http_referer: str = ""
    openrouter_app_title: str = "telegram-bot-llm"


def get_settings() -> Settings:
    telegram_bot_token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    openrouter_api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    openrouter_model = os.getenv("OPENROUTER_MODEL", "").strip()
    openrouter_http_referer = os.getenv("OPENROUTER_HTTP_REFERER", "").strip()
    openrouter_app_title = os.getenv("OPENROUTER_APP_TITLE", "telegram-bot-llm").strip()

    if not telegram_bot_token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN is missing in .env")
    if not openrouter_api_key:
        raise RuntimeError("OPENROUTER_API_KEY is missing in .env")
    if not openrouter_model:
        raise RuntimeError("OPENROUTER_MODEL is missing in .env")

    return Settings(
        telegram_bot_token=telegram_bot_token,
        openrouter_api_key=openrouter_api_key,
        openrouter_model=openrouter_model,
        openrouter_http_referer=openrouter_http_referer,
        openrouter_app_title=openrouter_app_title,
    )


settings = get_settings()