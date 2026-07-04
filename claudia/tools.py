from __future__ import annotations

from dataclasses import dataclass

from telethon import utils

from .agent import TOOLS
from .userbot import Userbot


@dataclass
class Draft:
    entity: object
    title: str
    text: str


class PendingSend:
    """Single-slot outbox: the agent drafts, the user confirms with a button.

    Single-user bot, so one pending draft at a time is enough.
    """

    def __init__(self):
        self.draft: Draft | None = None

    def set(self, draft: Draft) -> None:
        self.draft = draft

    def pop(self) -> Draft | None:
        draft, self.draft = self.draft, None
        return draft


pending = PendingSend()


def register_tools(userbot: Userbot) -> None:
    async def list_chats(limit: int = 20) -> str:
        return await userbot.list_chats(limit)

    async def read_chat(chat: str, limit: int = 30) -> str:
        return await userbot.read_chat(chat, limit)

    async def draft_message(chat: str, text: str) -> str:
        entity = await userbot.resolve(chat)
        title = utils.get_display_name(entity)
        pending.set(Draft(entity=entity, title=title, text=text))
        return (
            f"Черновик для «{title}» подготовлен. Сообщение НЕ отправлено — "
            "пользователь увидит кнопку подтверждения под твоим ответом. "
            "Не утверждай, что сообщение отправлено."
        )

    TOOLS["list_chats"] = (
        {
            "name": "list_chats",
            "description": (
                "List the user's recent Telegram dialogs with unread counts and "
                "last-activity time. Use to find a chat or see what needs attention."
            ),
            "input_schema": {
                "type": "object",
                "properties": {
                    "limit": {"type": "integer", "description": "Max dialogs, default 20"}
                },
                "required": [],
            },
        },
        list_chats,
    )
    TOOLS["read_chat"] = (
        {
            "name": "read_chat",
            "description": (
                "Read the last messages of one Telegram chat. Call this when the user "
                "asks to summarize a chat or catch up on it. `chat` is a @username, "
                "an exact dialog title, or a unique part of the title."
            ),
            "input_schema": {
                "type": "object",
                "properties": {
                    "chat": {"type": "string", "description": "Chat to read"},
                    "limit": {
                        "type": "integer",
                        "description": "How many messages, default 30, max 200",
                    },
                },
                "required": ["chat"],
            },
        },
        read_chat,
    )
    TOOLS["draft_message"] = (
        {
            "name": "draft_message",
            "description": (
                "Prepare a message to be sent from the user's own Telegram account. "
                "Call this when the user asks to write or send something to someone. "
                "The message is NOT sent immediately — the user confirms it with a button."
            ),
            "input_schema": {
                "type": "object",
                "properties": {
                    "chat": {"type": "string", "description": "Recipient chat"},
                    "text": {"type": "string", "description": "Message text to send"},
                },
                "required": ["chat", "text"],
            },
        },
        draft_message,
    )
