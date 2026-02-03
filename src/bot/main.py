"""Точка входа для запуска Telegram-бота."""

import asyncio
import logging
import os
import sys

from dotenv import load_dotenv
from aiogram import Bot, Dispatcher

from .handlers import router, set_yandex_client
from .yandex import YandexMusicClient


def main() -> None:
    """Запускает бота."""
    # Загружаем переменные окружения
    load_dotenv()

    bot_token = os.getenv("BOT_TOKEN")
    yandex_token = os.getenv("YANDEX_TOKEN")

    if not bot_token:
        print("[ERROR] Не указан BOT_TOKEN в .env файле")
        sys.exit(1)

    if not yandex_token:
        print("[ERROR] Не указан YANDEX_TOKEN в .env файле")
        sys.exit(1)

    # Настраиваем логирование
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

    # Инициализируем клиент Яндекс.Музыки
    yandex_client = YandexMusicClient(yandex_token)
    set_yandex_client(yandex_client)

    # Создаём бота и диспетчер
    bot = Bot(token=bot_token)
    dp = Dispatcher()
    dp.include_router(router)

    print("[OK] Бот запущен!")

    # Запускаем polling
    asyncio.run(dp.start_polling(bot))


if __name__ == "__main__":
    main()
