"""One-time interactive Telethon login: python -m claudia.login

Asks for phone number and the code Telegram sends you, then saves the session
file. The main bot reuses it without any interaction.
"""

from telethon.sync import TelegramClient

from .config import Config


def main():
    cfg = Config()
    if not (cfg.tg_api_id and cfg.tg_api_hash):
        raise SystemExit(
            "Заполни TG_API_ID и TG_API_HASH в .env (получить: https://my.telegram.org)"
        )
    with TelegramClient(cfg.telethon_session, cfg.tg_api_id, cfg.tg_api_hash) as client:
        me = client.get_me()
        print(f"Готово: вошли как {me.first_name} (@{me.username}).")
        print(f"Сессия сохранена в {cfg.telethon_session}.session — не коммить этот файл.")


if __name__ == "__main__":
    main()
