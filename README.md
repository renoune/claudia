# Claudia

Личный секретарь в Telegram: пишешь текстом или голосом — отвечает Claude.

## Возможности

- ✅ Текстовый диалог с Claude (память разговора в SQLite)
- ✅ Голосовые сообщения — локальная транскрипция через faster-whisper (бесплатно, без внешних API)
- 🔜 Userbot (Telethon): саммари по чатам, отправка сообщений от твоего имени
- 🔜 Расписание: утренний дайджест, напоминания

## Установка

```bash
git clone https://github.com/renoune/claudia
cd claudia
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# заполни .env — см. комментарии внутри
```

Что нужно в `.env`:

| Переменная | Где взять |
|---|---|
| `TELEGRAM_BOT_TOKEN` | создай бота у [@BotFather](https://t.me/BotFather) |
| `ANTHROPIC_API_KEY` | [console.anthropic.com](https://console.anthropic.com) |
| `ALLOWED_USER_IDS` | твой ID — спроси у [@userinfobot](https://t.me/userinfobot) |

## Запуск

```bash
python -m claudia
```

Первое голосовое сообщение скачает модель Whisper (~500 МБ для `small`) — это разово.

## Автозапуск (systemd, Linux)

`/etc/systemd/system/claudia.service`:

```ini
[Unit]
Description=Claudia Telegram bot
After=network-online.target

[Service]
WorkingDirectory=/path/to/claudia
ExecStart=/path/to/claudia/.venv/bin/python -m claudia
Restart=on-failure
User=youruser

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable --now claudia
```

## Стоимость

- Whisper — локально, бесплатно.
- Claude API — по умолчанию `claude-opus-4-8`; для экономии поставь `CLAUDE_MODEL=claude-haiku-4-5` в `.env`.
