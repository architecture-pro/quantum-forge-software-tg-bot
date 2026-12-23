import asyncio
import logging
import os
from pathlib import Path

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message
from dotenv import load_dotenv

from rag.pipeline import RAGPipeline


ROOT_DIR = Path(__file__).resolve().parent.parent

load_dotenv(ROOT_DIR / ".env")

TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]

dp = Dispatcher()
pipeline = RAGPipeline()


@dp.message(CommandStart())
async def start_handler(message: Message):
    await message.answer(
        "Привет! Я справочный бот по вселенной Astral Chronicles.\n"
        "Задай мне вопрос."
    )


@dp.message(F.text)
async def question_handler(message: Message):
    try:
        answer = await asyncio.to_thread(
            pipeline.ask,
            message.text
        )

        await message.answer(answer)

    except Exception:
        logging.exception("RAG pipeline error")
        await message.answer("Произошла ошибка при обработке запроса.")


async def main():
    logging.basicConfig(level=logging.INFO)

    bot = Bot(token=TOKEN)

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())