# Telegram опрос-бот (Python)

Бот задает 3 вопроса по очереди, принимает ответы пользователя и в конце отправляет их краткое резюме + финальную мысль.

## Установка

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Запуск

Перед запуском установи токен в переменную окружения:

```bash
export TELEGRAM_BOT_TOKEN="PASTE_YOUR_TOKEN_HERE"
python bot.py
```

После запуска открой бота в Telegram и отправь `/start`.
