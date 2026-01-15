import os
import logging
import asyncio

import requests
from aiogram import Bot, Dispatcher, types
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import Command
from dotenv import load_dotenv

load_dotenv()

# Настройка логирования
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# Токен бота из переменной окружения
BOT_TOKEN = os.getenv("BOT_TOKEN")
TAROT_API_URL = "https://tarotapi.dev/api/v1/cards/random"

bot: Bot | None = None
dp = Dispatcher()


@dp.message(Command("start"))
async def cmd_start(message: types.Message) -> None:
    """Обработчик команды /start"""
    await message.answer(
        "🔮 Добро пожаловать в бота предсказаний Таро!\n\n"
        "Используйте /card для получения случайной карты Таро."
    )


@dp.message(Command("card"))
async def cmd_card(message: types.Message) -> None:
    """Обработчик команды /card - получает случайную карту Таро"""
    try:
        response = requests.get(TAROT_API_URL, timeout=10)
        response.raise_for_status()
        data = response.json()

        # tarotapi.dev возвращает объект с ключом "cards"
        cards = data.get("cards") or []
        if not cards:
            await message.answer(
                "❌ Не удалось получить карту. Попробуйте еще раз чуть позже."
            )
            return

        card = cards[0]

        # Формируем сообщение с информацией о карте
        name = card.get("name", "Неизвестная карта")
        message_text = f"🃏 <b>{name}</b>\n\n"

        card_type = card.get("type")
        if card_type:
            message_text += f"📋 Тип: {card_type}\n"

        suit = card.get("suit")
        if suit:
            message_text += f"🎴 Масть: {suit}\n"

        meaning_up = card.get("meaning_up")
        if meaning_up:
            message_text += f"\n✨ Прямое значение:\n{meaning_up}\n"

        meaning_rev = card.get("meaning_rev")
        if meaning_rev:
            message_text += f"\n🔄 Перевернутое значение:\n{meaning_rev}\n"

        desc = card.get("desc")
        if desc:
            message_text += f"\n📖 Описание:\n{desc}\n"

        await message.answer(message_text, parse_mode=ParseMode.HTML)

    except requests.exceptions.RequestException as e:
        logger.error(f"Ошибка при запросе к API: {e}")
        await message.answer(
            "❌ Произошла ошибка при получении карты. Попробуйте позже."
        )
    except Exception as e:
        logger.error(f"Неожиданная ошибка: {e}")
        await message.answer(
            "❌ Произошла неожиданная ошибка. Попробуйте позже."
        )


async def main() -> None:
    """Запуск бота на aiogram (совместим с Python 3.13)"""
    global bot

    if not BOT_TOKEN:
        logger.error(
            "BOT_TOKEN не установлен! Установите переменную окружения BOT_TOKEN."
        )
        return

    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )

    logger.info("Бот запущен...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

