"""
Телеграм-бот с анекдотами. Анекдоты берутся из jokes.json и выдаются по очереди.

Установка:
    pip install python-telegram-bot python-dotenv

Рядом с этим файлом нужны:
    .env        со строкой BOT_TOKEN=токен_от_BotFather
    jokes.json  список анекдотов

Запуск:
    python bot.py
"""

import asyncio
import json
import os
from pathlib import Path

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN", "").strip()

JOKES_FILE = Path(__file__).parent / "jokes.json"


def load_jokes() -> list[str]:
    """Читает анекдоты из JSON-файла."""
    if not JOKES_FILE.exists():
        raise SystemExit(f"Файл {JOKES_FILE.name} не найден рядом с bot.py")

    with JOKES_FILE.open(encoding="utf-8") as f:
        jokes = json.load(f)

    if not isinstance(jokes, list) or not jokes:
        raise SystemExit(f"{JOKES_FILE.name} должен содержать непустой список строк")

    return jokes


JOKES = load_jokes()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет! Я рассказываю анекдоты по порядку.\n"
        "/joke — следующий анекдот\n"
        "/reset — начать сначала\n"
        "/help — справка"
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    position = context.chat_data.get("joke_index", 0) % len(JOKES)
    await update.message.reply_text(
        "/joke — следующий анекдот\n"
        "/reset — начать сначала\n"
        "/start — приветствие\n"
        "/help — эта справка\n\n"
        f"Всего анекдотов: {len(JOKES)}\n"
        f"Следующий по счёту: {position + 1}"
    )


async def joke(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Выдаёт следующий анекдот по порядку. После последнего — снова первый."""
    index = context.chat_data.get("joke_index", 0)
    context.chat_data["joke_index"] = index + 1

    number = index % len(JOKES)
    text = JOKES[number]

    await update.message.reply_text(f"Анекдот {number + 1} из {len(JOKES)}\n\n{text}")


async def reset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.chat_data["joke_index"] = 0
    await update.message.reply_text("Счётчик сброшен. /joke — начнём с первого.")


def main():
    if not TOKEN:
        raise SystemExit("BOT_TOKEN не найден. Создай файл .env со строкой BOT_TOKEN=...")

    # Python 3.14 больше не создаёт event loop автоматически,
    # а run_polling() внутри вызывает asyncio.get_event_loop().
    asyncio.set_event_loop(asyncio.new_event_loop())

    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("joke", joke))
    app.add_handler(CommandHandler("reset", reset))

    print(f"Бот запущен. Загружено анекдотов: {len(JOKES)}. Ctrl+C для остановки.")
    app.run_polling()


if __name__ == "__main__":
    main()