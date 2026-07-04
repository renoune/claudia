from __future__ import annotations

import logging
import uuid

from aiogram import Bot, Dispatcher, F, Router
from aiogram.enums import ChatAction
from aiogram.filters import Command, CommandStart
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

from .agent import Agent
from .config import Config
from .memory import Memory
from .tools import pending
from .transcribe import Transcriber
from .userbot import Userbot

log = logging.getLogger(__name__)

TG_MESSAGE_LIMIT = 4096


def split_message(text: str, limit: int = TG_MESSAGE_LIMIT) -> list[str]:
    parts = []
    while len(text) > limit:
        cut = text.rfind("\n", 0, limit)
        if cut < limit // 2:
            cut = limit
        parts.append(text[:cut])
        text = text[cut:].lstrip("\n")
    parts.append(text)
    return parts


def build_dispatcher(cfg: Config, userbot: Userbot | None = None) -> Dispatcher:
    memory = Memory(cfg.db_path)
    agent = Agent(cfg, memory)
    transcriber = Transcriber(cfg.whisper_model)
    cfg.voice_tmp_dir.mkdir(exist_ok=True)

    router = Router()
    # Whitelist: ignore everyone except the owner(s)
    router.message.filter(F.from_user.id.in_(cfg.allowed_user_ids))
    router.callback_query.filter(F.from_user.id.in_(cfg.allowed_user_ids))

    @router.message(CommandStart())
    async def cmd_start(message: Message):
        await message.answer(
            "Привет, я Клаудия — твой секретарь. Пиши текстом или голосом.\n"
            "/reset — забыть историю разговора"
        )

    @router.message(Command("reset"))
    async def cmd_reset(message: Message):
        memory.reset(message.chat.id)
        await message.answer("История очищена.")

    async def answer_with_agent(message: Message, text: str):
        await message.bot.send_chat_action(message.chat.id, ChatAction.TYPING)
        try:
            reply = await agent.ask(message.chat.id, text)
        except Exception:
            log.exception("agent error")
            await message.answer("Что-то сломалось, посмотри логи.")
            return
        for part in split_message(reply):
            await message.answer(part)
        draft = pending.draft
        if draft is not None:
            kb = InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        InlineKeyboardButton(text="✅ Отправить", callback_data="send:yes"),
                        InlineKeyboardButton(text="❌ Отмена", callback_data="send:no"),
                    ]
                ]
            )
            await message.answer(
                f"📤 Черновик для «{draft.title}»:\n\n{draft.text}", reply_markup=kb
            )

    @router.callback_query(F.data.startswith("send:"))
    async def on_send_decision(cb: CallbackQuery):
        draft = pending.pop()
        if draft is None:
            await cb.answer("Черновик устарел.")
            await cb.message.edit_reply_markup(reply_markup=None)
            return
        if cb.data == "send:yes" and userbot is not None:
            try:
                await userbot.send(draft.entity, draft.text)
            except Exception:
                log.exception("send failed")
                await cb.message.edit_text(
                    f"⚠️ Не удалось отправить в «{draft.title}», посмотри логи."
                )
                await cb.answer()
                return
            await cb.message.edit_text(
                f"✅ Отправлено в «{draft.title}»:\n\n{draft.text}"
            )
        else:
            await cb.message.edit_text(f"❌ Отменено (черновик для «{draft.title}»).")
        await cb.answer()

    @router.message(F.voice)
    async def on_voice(message: Message, bot: Bot):
        path = cfg.voice_tmp_dir / f"{uuid.uuid4()}.ogg"
        try:
            await bot.download(message.voice, destination=path)
            await message.bot.send_chat_action(message.chat.id, ChatAction.TYPING)
            text = await transcriber.transcribe(path)
        finally:
            path.unlink(missing_ok=True)
        if not text:
            await message.answer("Не разобрала голосовое, попробуй ещё раз.")
            return
        await message.answer(f"🎙 «{text}»")
        await answer_with_agent(message, text)

    @router.message(F.text)
    async def on_text(message: Message):
        await answer_with_agent(message, message.text)

    dp = Dispatcher()
    dp.include_router(router)
    return dp
