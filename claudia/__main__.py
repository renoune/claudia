import asyncio
import logging

from aiogram import Bot

from .bot import build_dispatcher
from .config import Config


async def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    cfg = Config()
    bot = Bot(token=cfg.telegram_bot_token)
    dp = build_dispatcher(cfg)
    logging.getLogger(__name__).info("Claudia is up")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
