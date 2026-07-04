import asyncio
import logging

from aiogram import Bot

from .bot import build_dispatcher
from .config import Config

log = logging.getLogger(__name__)


async def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    cfg = Config()

    userbot = None
    if cfg.tg_api_id and cfg.tg_api_hash:
        from .tools import register_tools
        from .userbot import Userbot

        userbot = Userbot(cfg.telethon_session, cfg.tg_api_id, cfg.tg_api_hash)
        if await userbot.connect():
            register_tools(userbot)
            log.info("Telegram tools enabled")
        else:
            log.warning(
                "Telethon session is not authorized — chat tools disabled. "
                "Run: python -m claudia.login"
            )
            userbot = None
    else:
        log.info("TG_API_ID/TG_API_HASH not set — running without chat tools")

    bot = Bot(token=cfg.telegram_bot_token)
    dp = build_dispatcher(cfg, userbot=userbot)
    log.info("Claudia is up")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
