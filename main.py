"""
Основной файл приложения.

Точка входа для запуска Telegram бота.
"""

import asyncio
import sys
from dotenv import load_dotenv
from loguru import logger

# Загружаем переменные окружения из .env файла
load_dotenv()

from app.bot import TelegramBot
from app.core.config import settings


def setup_logging() -> None:
    """Настройка логирования."""
    logger.remove()  # Удаляем стандартный обработчик
    
    # Добавляем обработчик для консоли
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level=settings.log_level,
        colorize=True
    )
    
    # Добавляем обработчик для файла
    logger.add(
        "logs/bot.log",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level=settings.log_level,
        rotation="1 day",
        retention="30 days",
        compression="zip"
    )


async def main() -> None:
    """Основная функция приложения."""
    try:
        # Настраиваем логирование
        setup_logging()
        
        logger.info("Запуск OsnovaPutiBot...")
        logger.info(f"Версия: {settings.debug}")
        logger.info(f"Режим отладки: {settings.debug}")
        
        # Создаем и запускаем бота
        bot = TelegramBot()
        
        # Получаем информацию о боте
        bot_info = await bot.get_me()
        if bot_info:
            logger.info(f"Бот: @{bot_info.get('username')} ({bot_info.get('first_name')})")
        
        # Запускаем бота
        await bot.start()
        
    except KeyboardInterrupt:
        logger.info("Получен сигнал остановки")
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}")
        sys.exit(1)


if __name__ == "__main__":
    # Запускаем приложение
    asyncio.run(main())
