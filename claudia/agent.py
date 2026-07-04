from __future__ import annotations

import anthropic

from .config import Config
from .memory import Memory

SYSTEM_PROMPT = """\
You are Claudia, a personal secretary living in a Telegram bot. You belong to a single user.

Rules:
- Reply in the language the user writes in (usually Russian).
- Be concise: this is a chat, not an essay. Short paragraphs, no headers unless asked.
- Telegram supports basic formatting only; avoid markdown tables and long code fences unless asked.
- If tools for Telegram are available, use them: read_chat for chat summaries and \
catch-ups, list_chats to find chats and unread counts, draft_message when the user \
wants to send something. Call the tool rather than answering from memory.
- draft_message only prepares a draft: the user confirms sending with a button. \
Never claim a message was sent.
- If no Telegram tools are available in this session, say plainly that the userbot \
is not connected (needs `python -m claudia.login`).
"""

# Tool registry: name -> (definition, async handler). Stage 3 adds Telethon-backed
# tools here (read chats, summarize, draft messages).
TOOLS: dict[str, tuple[dict, callable]] = {}


class Agent:
    def __init__(self, cfg: Config, memory: Memory):
        self.cfg = cfg
        self.memory = memory
        self.client = anthropic.AsyncAnthropic(api_key=cfg.anthropic_api_key)

    async def ask(self, chat_id: int, user_text: str) -> str:
        self.memory.append(chat_id, "user", user_text)
        messages = self.memory.history(chat_id, self.cfg.history_limit)

        tool_defs = [d for d, _ in TOOLS.values()]
        final_text = ""

        while True:
            response = await self.client.messages.create(
                model=self.cfg.claude_model,
                max_tokens=8192,
                thinking={"type": "adaptive"},
                system=[
                    {
                        "type": "text",
                        "text": SYSTEM_PROMPT,
                        "cache_control": {"type": "ephemeral"},
                    }
                ],
                messages=messages,
                **({"tools": tool_defs} if tool_defs else {}),
            )

            final_text = "\n".join(
                b.text for b in response.content if b.type == "text"
            ).strip()

            if response.stop_reason != "tool_use":
                break

            # Keep the full assistant content (incl. thinking/tool_use blocks)
            # in the in-flight message list; only final text goes to SQLite.
            messages.append({"role": "assistant", "content": response.content})
            tool_results = []
            for block in response.content:
                if block.type != "tool_use":
                    continue
                _, handler = TOOLS[block.name]
                try:
                    result = await handler(**block.input)
                    tool_results.append(
                        {
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": str(result),
                        }
                    )
                except Exception as e:
                    tool_results.append(
                        {
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": f"Error: {e}",
                            "is_error": True,
                        }
                    )
            messages.append({"role": "user", "content": tool_results})

        if final_text:
            self.memory.append(chat_id, "assistant", final_text)
        return final_text or "(пустой ответ)"
