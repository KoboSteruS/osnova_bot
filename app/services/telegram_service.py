"""
Сервис для работы с Telegram API.

Содержит бизнес-логику для взаимодействия с Telegram Bot API.
"""

from typing import Optional, List
from telegram import Bot, Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from loguru import logger

from app.core.config import settings
from app.core.exceptions import TelegramException


class TelegramService:
    """Сервис для работы с Telegram API."""
    
    def __init__(self, bot: Bot):
        self.bot = bot
    
    async def send_welcome_message(self, chat_id: int, user_name: str) -> bool:
        """
        Отправка приветственного сообщения.
        
        Args:
            chat_id: ID чата
            user_name: Имя пользователя
            
        Returns:
            bool: True если сообщение отправлено успешно
        """
        try:
            welcome_text = (
                f"👋 Привет, {user_name}!\n\n"
                "Добро пожаловать в бот для оплаты и вступления в группу.\n\n"
                "💰 Для вступления в группу необходимо произвести оплату.\n"
                "💳 Оплата производится через безопасную платежную систему FreeKassa.\n\n"
                "Нажмите кнопку ниже, чтобы начать процесс оплаты."
            )
            
            keyboard = [
                [InlineKeyboardButton("💳 Оплатить", callback_data="start_payment")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await self.bot.send_message(
                chat_id=chat_id,
                text=welcome_text,
                reply_markup=reply_markup,
                parse_mode="HTML"
            )
            
            logger.info(f"Отправлено приветственное сообщение пользователю {chat_id}")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка отправки приветственного сообщения пользователю {chat_id}: {e}")
            return False
    
    async def send_payment_message(self, chat_id: int, payment_url: str, amount: float) -> bool:
        """
        Отправка сообщения с ссылкой на оплату.
        
        Args:
            chat_id: ID чата
            payment_url: URL для оплаты
            amount: Сумма платежа
            
        Returns:
            bool: True если сообщение отправлено успешно
        """
        try:
            payment_text = (
                f"💳 <b>Оплата</b>\n\n"
                f"💰 Сумма к оплате: <b>{amount} RUB</b>\n\n"
                "Для завершения оплаты нажмите кнопку ниже.\n"
                "После успешной оплаты вы будете автоматически добавлены в группу."
            )
            
            keyboard = [
                [InlineKeyboardButton("💳 Перейти к оплате", url=payment_url)],
                [InlineKeyboardButton("🔄 Проверить статус", callback_data="check_payment")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await self.bot.send_message(
                chat_id=chat_id,
                text=payment_text,
                reply_markup=reply_markup,
                parse_mode="HTML"
            )
            
            logger.info(f"Отправлено сообщение с оплатой пользователю {chat_id}")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка отправки сообщения с оплатой пользователю {chat_id}: {e}")
            return False
    
    async def send_payment_success_message(self, chat_id: int) -> bool:
        """
        Отправка сообщения об успешной оплате.
        
        Args:
            chat_id: ID чата
            
        Returns:
            bool: True если сообщение отправлено успешно
        """
        try:
            success_text = (
                "✅ <b>Оплата прошла успешно!</b>\n\n"
                "🎉 Поздравляем! Вы были добавлены в группу.\n"
                "Теперь вы можете участвовать в обсуждениях и получать доступ к эксклюзивному контенту.\n\n"
                "Если у вас есть вопросы, обратитесь к администратору."
            )
            
            await self.bot.send_message(
                chat_id=chat_id,
                text=success_text,
                parse_mode="HTML"
            )
            
            logger.info(f"Отправлено сообщение об успешной оплате пользователю {chat_id}")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка отправки сообщения об успешной оплате пользователю {chat_id}: {e}")
            return False
    
    async def send_payment_failed_message(self, chat_id: int, reason: str = "Неизвестная ошибка") -> bool:
        """
        Отправка сообщения о неудачной оплате.
        
        Args:
            chat_id: ID чата
            reason: Причина неудачи
            
        Returns:
            bool: True если сообщение отправлено успешно
        """
        try:
            failed_text = (
                "❌ <b>Оплата не прошла</b>\n\n"
                f"Причина: {reason}\n\n"
                "Попробуйте еще раз или обратитесь к администратору для помощи."
            )
            
            keyboard = [
                [InlineKeyboardButton("🔄 Попробовать снова", callback_data="start_payment")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await self.bot.send_message(
                chat_id=chat_id,
                text=failed_text,
                reply_markup=reply_markup,
                parse_mode="HTML"
            )
            
            logger.info(f"Отправлено сообщение о неудачной оплате пользователю {chat_id}")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка отправки сообщения о неудачной оплате пользователю {chat_id}: {e}")
            return False
    
    async def add_user_to_group(self, user_id: int) -> bool:
        """
        Добавление пользователя в группу.
        
        Args:
            user_id: ID пользователя в Telegram
            
        Returns:
            bool: True если пользователь успешно добавлен
        """
        try:
            # Добавляем пользователя в группу
            await self.bot.promote_chat_member(
                chat_id=settings.telegram_group_id,
                user_id=user_id
            )
            
            logger.info(f"Пользователь {user_id} добавлен в группу {settings.telegram_group_id}")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка добавления пользователя {user_id} в группу: {e}")
            return False
    
    async def remove_user_from_group(self, user_id: int) -> bool:
        """
        Удаление пользователя из группы.
        
        Args:
            user_id: ID пользователя в Telegram
            
        Returns:
            bool: True если пользователь успешно удален
        """
        try:
            # Удаляем пользователя из группы
            await self.bot.ban_chat_member(
                chat_id=settings.telegram_group_id,
                user_id=user_id
            )
            
            logger.info(f"Пользователь {user_id} удален из группы {settings.telegram_group_id}")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка удаления пользователя {user_id} из группы: {e}")
            return False
    
    async def send_admin_notification(self, message: str) -> bool:
        """
        Отправка уведомления администратору.
        
        Args:
            message: Текст сообщения
            
        Returns:
            bool: True если сообщение отправлено успешно
        """
        try:
            # Здесь можно добавить логику отправки уведомлений администраторам
            # Пока просто логируем
            logger.info(f"Админ уведомление: {message}")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка отправки уведомления администратору: {e}")
            return False
    
    async def get_user_info(self, user_id: int) -> Optional[dict]:
        """
        Получение информации о пользователе.
        
        Args:
            user_id: ID пользователя в Telegram
            
        Returns:
            Optional[dict]: Информация о пользователе или None
        """
        try:
            user = await self.bot.get_chat(user_id)
            return {
                "id": user.id,
                "username": user.username,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "is_bot": user.is_bot
            }
        except Exception as e:
            logger.error(f"Ошибка получения информации о пользователе {user_id}: {e}")
            return None
