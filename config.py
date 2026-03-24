from dataclasses import dataclass
import os
import re

from dotenv import load_dotenv

# Telegram bot token: numeric_id:secret (no letters before the first digit)
_TOKEN_RE = re.compile(r"^\d+:[A-Za-z0-9_-]+$")


@dataclass(frozen=True)
class Settings:
    bot_token: str
    manager_chat_id: int


def load_settings() -> Settings:
    load_dotenv()
    token = os.getenv("BOT_TOKEN", "").strip()
    manager_chat_id_raw = os.getenv("MANAGER_CHAT_ID", "").strip()

    if not token:
        raise ValueError("В .env не задан BOT_TOKEN.")
    if not _TOKEN_RE.match(token):
        raise ValueError(
            "Неверный формат BOT_TOKEN. Скопируйте токен из @BotFather: "
            "цифры, двоеточие, секрет — без пробелов и лишних символов в начале."
        )
    if not manager_chat_id_raw:
        raise ValueError("В .env не задан MANAGER_CHAT_ID.")

    try:
        manager_chat_id = int(manager_chat_id_raw)
    except ValueError as exc:
        raise ValueError("MANAGER_CHAT_ID должен быть целым числом.") from exc

    return Settings(bot_token=token, manager_chat_id=manager_chat_id)
