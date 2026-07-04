import logging

from telethon import TelegramClient, utils

log = logging.getLogger(__name__)


class ChatNotFound(Exception):
    pass


class Userbot:
    """Telethon client on the user's own account: read dialogs, send messages."""

    def __init__(self, session: str, api_id: int, api_hash: str):
        self.client = TelegramClient(session, api_id, api_hash)

    async def connect(self) -> bool:
        await self.client.connect()
        if not await self.client.is_user_authorized():
            return False
        me = await self.client.get_me()
        log.info("userbot connected as %s (@%s)", me.first_name, me.username)
        return True

    async def resolve(self, query: str):
        """Find a dialog by @username, exact title, or unique title substring."""
        q = query.lstrip("@").strip().lower()
        partial = []
        async for d in self.client.iter_dialogs(limit=300):
            username = (getattr(d.entity, "username", None) or "").lower()
            name = (d.name or "").lower()
            if q == username or q == name:
                return d.entity
            if q in name:
                partial.append(d)
        if len(partial) == 1:
            return partial[0].entity
        if not partial:
            raise ChatNotFound(f"Чат «{query}» не найден среди диалогов.")
        names = "; ".join(d.name for d in partial[:10])
        raise ChatNotFound(f"Несколько совпадений для «{query}»: {names}. Уточни название.")

    async def list_chats(self, limit: int = 20) -> str:
        lines = []
        async for d in self.client.iter_dialogs(limit=limit):
            unread = f" | непрочитано: {d.unread_count}" if d.unread_count else ""
            username = getattr(d.entity, "username", None)
            uname = f" (@{username})" if username else ""
            when = d.date.astimezone().strftime("%d.%m %H:%M") if d.date else ""
            lines.append(f"{d.name}{uname} | последнее: {when}{unread}")
        return "\n".join(lines) or "Диалогов нет."

    async def read_chat(self, chat: str, limit: int = 30) -> str:
        entity = await self.resolve(chat)
        limit = max(1, min(int(limit), 200))
        messages = await self.client.get_messages(entity, limit=limit)
        lines = []
        for m in reversed(messages):
            text = m.text or ("[медиа]" if m.media else "")
            if not text:
                continue
            sender = utils.get_display_name(m.sender) if m.sender else "?"
            ts = m.date.astimezone().strftime("%d.%m %H:%M")
            lines.append(f"[{ts}] {sender}: {text}")
        title = utils.get_display_name(entity)
        header = f"Чат «{title}», последние {len(lines)} сообщений:"
        return header + "\n" + ("\n".join(lines) or "(пусто)")

    async def send(self, entity, text: str) -> None:
        await self.client.send_message(entity, text)
