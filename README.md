# Claudia

Личный секретарь в Telegram: пишешь текстом или голосом — отвечает Claude.

## Возможности

- ✅ Текстовый диалог с Claude (память разговора в SQLite)
- ✅ Голосовые сообщения — локальная транскрипция через faster-whisper (бесплатно, без внешних API)
- ✅ Userbot (Telethon): «сделай саммари по чату X», «что непрочитанного», список чатов
- ✅ Отправка сообщений от твоего имени — всегда через кнопку подтверждения, без авто-отправки
- 🔜 Расписание: утренний дайджест, напоминания

## Установка

Нужен Python 3.9+.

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

## Userbot (доступ к твоим чатам)

Без этого бот отвечает на вопросы, но не видит твои чаты. Чтобы включить:

1. Зайди на [my.telegram.org](https://my.telegram.org) → API development tools → создай приложение, получи `api_id` и `api_hash`.
2. Впиши их в `.env` (`TG_API_ID`, `TG_API_HASH`).
3. Один раз залогинься (спросит телефон и код из Telegram):

```bash
python -m claudia.login
```

Появится файл `claudia_user.session` — **это полный доступ к твоему аккаунту**: не коммить, не копировать никуда (он уже в `.gitignore`).

Отправка сообщений от твоего имени всегда идёт через черновик: Claude готовит текст, бот показывает кнопки «Отправить / Отмена» — без твоего нажатия ничего не уходит.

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
