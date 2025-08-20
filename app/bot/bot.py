"""
Основной класс Telegram бота.

Содержит инициализацию и настройку бота.
"""

import asyncio
from telegram import Bot
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters
from loguru import logger

from app.core.config import settings
from app.core.database import init_database, close_database
from app.services.scheduler_service import SchedulerService
from app.bot.handlers import (
    start_handler,
    payment_handler,
    payment_callback_handler,
    admin_handler
)
from app.bot.handlers.club_handler import text_message_handler
from app.bot.handlers.menu_handler import handle_callback_query, handle_reply_keyboard


class TelegramBot:
    """Основной класс Telegram бота."""
    
    def __init__(self):
        """Инициализация бота."""
        self.bot = Bot(token=settings.telegram_bot_token)
        self.application = Application.builder().token(settings.telegram_bot_token).build()
        self.scheduler = SchedulerService(self.bot)
        self._setup_handlers()
    
    def _setup_handlers(self) -> None:
        """Настройка обработчиков команд."""
        # Команды
        self.application.add_handler(CommandHandler("start", start_handler))
        self.application.add_handler(CommandHandler("payment", payment_handler))
        self.application.add_handler(CommandHandler("admin", admin_handler))
        
        # Callback'и для новой функциональности клуба
        self.application.add_handler(CallbackQueryHandler(handle_callback_query))
        
        # Обработчик reply keyboard
        self.application.add_handler(MessageHandler(
            filters.TEXT & ~filters.COMMAND & filters.Regex(r"^(📝 Главное меню|✅ Проверить подписку|💳 Выбрать тариф|📘 О клубе|📊 Мой прогресс|🎯 Моя цель)$"), 
            handle_reply_keyboard
        ))
        
        # Обработчик текстовых сообщений (отчеты, цели)
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_message_handler))
        
        logger.info("Обработчики команд настроены")
    
    async def start(self) -> None:
        """Запуск бота."""
        try:
            # Инициализируем базу данных
            await init_database()
            logger.info("База данных инициализирована")
            
            # Запускаем планировщик
            self.scheduler.start()
            logger.info("Планировщик задач запущен")
            
            # Запускаем бота
            logger.info("Запуск Telegram бота...")
            await self.application.initialize()
            await self.application.start()
            await self.application.updater.start_polling()
            
            logger.info("Telegram бот успешно запущен")
            
            # Держим бота запущенным
            try:
                await asyncio.Event().wait()
            except KeyboardInterrupt:
                logger.info("Получен сигнал остановки")
            finally:
                await self.stop()
                
        except Exception as e:
            logger.error(f"Ошибка запуска бота: {e}")
            raise
    
    async def stop(self) -> None:
        """Остановка бота."""
        try:
            logger.info("Остановка Telegram бота...")
            
            # Останавливаем планировщик
            self.scheduler.stop()
            
            # Останавливаем бота
            await self.application.updater.stop()
            await self.application.stop()
            await self.application.shutdown()
            
            # Закрываем соединение с базой данных
            await close_database()
            
            logger.info("Telegram бот успешно остановлен")
            
        except Exception as e:
            logger.error(f"Ошибка остановки бота: {e}")
    
    async def get_me(self) -> dict:
        """
        Получение информации о боте.
        
        Returns:
            dict: Информация о боте
        """
        try:
            bot_info = await self.bot.get_me()
            return {
                "id": bot_info.id,
                "username": bot_info.username,
                "first_name": bot_info.first_name,
                "can_join_groups": bot_info.can_join_groups,
                "can_read_all_group_messages": bot_info.can_read_all_group_messages,
                "supports_inline_queries": bot_info.supports_inline_queries
            }
        except Exception as e:
            logger.error(f"Ошибка получения информации о боте: {e}")
            return {}
    
    async def send_message_to_user(self, user_id: int, text: str, **kwargs) -> bool:
        """
        Отправка сообщения пользователю.
        
        Args:
            user_id: ID пользователя
            text: Текст сообщения
            **kwargs: Дополнительные параметры
            
        Returns:
            bool: True если сообщение отправлено успешно
        """
        try:
            await self.bot.send_message(chat_id=user_id, text=text, **kwargs)
            logger.info(f"Сообщение отправлено пользователю {user_id}")
            return True
        except Exception as e:
            logger.error(f"Ошибка отправки сообщения пользователю {user_id}: {e}")
            return False
    
    async def send_message_to_group(self, text: str, **kwargs) -> bool:
        """
        Отправка сообщения в группу.
        
        Args:
            text: Текст сообщения
            **kwargs: Дополнительные параметры
            
        Returns:
            bool: True если сообщение отправлено успешно
        """
        try:
            await self.bot.send_message(chat_id=settings.telegram_group_id, text=text, **kwargs)
            logger.info(f"Сообщение отправлено в группу {settings.telegram_group_id}")
            return True
        except Exception as e:
            logger.error(f"Ошибка отправки сообщения в группу: {e}")
            return False
