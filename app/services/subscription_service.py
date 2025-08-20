"""
Сервис для работы с подписками на канал.

Содержит логику проверки подписки пользователей на основной канал.
"""

from datetime import datetime, timedelta
from typing import Optional
from telegram import Bot
from telegram.error import TelegramError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from loguru import logger

from app.models import User
from app.core.config import settings


class SubscriptionService:
    """Сервис для работы с подписками."""
    
    def __init__(self, session: AsyncSession, bot: Bot):
        """
        Инициализация сервиса.
        
        Args:
            session: Асинхронная сессия базы данных
            bot: Экземпляр Telegram бота
        """
        self.session = session
        self.bot = bot
    
    async def check_channel_subscription(self, user_id: int) -> bool:
        """
        Проверка подписки пользователя на канал.
        
        Args:
            user_id: Telegram ID пользователя
            
        Returns:
            bool: True если пользователь подписан
        """
        try:
            # Получаем информацию о пользователе в канале
            chat_member = await self.bot.get_chat_member(
                chat_id=settings.telegram_channel_id,
                user_id=user_id
            )
            
            # Проверяем статус пользователя
            # member, administrator, creator - подписан
            # left, kicked - не подписан
            is_subscribed = chat_member.status in ['member', 'administrator', 'creator']
            
            logger.info(f"Пользователь {user_id} {'подписан' if is_subscribed else 'не подписан'} на канал")
            return is_subscribed
            
        except TelegramError as e:
            logger.error(f"Ошибка проверки подписки для пользователя {user_id}: {e}")
            # Если произошла ошибка, считаем что не подписан
            return False
        except Exception as e:
            logger.error(f"Неожиданная ошибка при проверке подписки: {e}")
            return False
    
    async def update_user_subscription_status(self, user_id: int) -> Optional[User]:
        """
        Обновление статуса подписки пользователя в базе данных.
        
        Args:
            user_id: Telegram ID пользователя
            
        Returns:
            Optional[User]: Обновленный пользователь или None
        """
        try:
            # Находим пользователя в базе данных
            stmt = select(User).where(User.telegram_id == user_id)
            result = await self.session.execute(stmt)
            user = result.scalar_one_or_none()
            
            if not user:
                logger.warning(f"Пользователь {user_id} не найден в базе данных")
                return None
            
            # Проверяем подписку
            is_subscribed = await self.check_channel_subscription(user_id)
            
            # Обновляем статус в базе данных
            user.is_subscribed_to_channel = is_subscribed
            user.last_subscription_check = datetime.now()
            
            await self.session.commit()
            await self.session.refresh(user)
            
            logger.info(f"Обновлен статус подписки для пользователя {user_id}: {is_subscribed}")
            return user
            
        except Exception as e:
            logger.error(f"Ошибка обновления статуса подписки: {e}")
            await self.session.rollback()
            return None
    
    async def is_subscription_check_needed(self, user_id: int) -> bool:
        """
        Проверка, нужно ли обновлять статус подписки.
        
        Args:
            user_id: Telegram ID пользователя
            
        Returns:
            bool: True если нужно проверить подписку
        """
        try:
            stmt = select(User).where(User.telegram_id == user_id)
            result = await self.session.execute(stmt)
            user = result.scalar_one_or_none()
            
            if not user:
                return True
            
            # Если никогда не проверяли - нужно проверить
            if not user.last_subscription_check:
                return True
            
            # Если проверяли более часа назад - нужно проверить снова
            time_diff = datetime.now() - user.last_subscription_check
            return time_diff > timedelta(hours=1)
            
        except Exception as e:
            logger.error(f"Ошибка проверки необходимости обновления статуса: {e}")
            return True
    
    async def get_channel_invite_link(self) -> Optional[str]:
        """
        Получение ссылки-приглашения на канал.
        
        Returns:
            Optional[str]: Ссылка на канал или None
        """
        try:
            # Пытаемся получить информацию о канале
            chat = await self.bot.get_chat(settings.telegram_channel_id)
            
            # Если у канала есть username, формируем ссылку
            if chat.username:
                return f"https://t.me/{chat.username}"
            
            # Иначе пытаемся создать invite link
            invite_link = await self.bot.create_chat_invite_link(
                chat_id=settings.telegram_channel_id,
                name="Основной канал клуба",
                creates_join_request=False
            )
            
            return invite_link.invite_link
            
        except TelegramError as e:
            logger.error(f"Ошибка получения ссылки на канал: {e}")
            # Возвращаем реальную ссылку на канал
            return "https://t.me/osnovaputi"
        except Exception as e:
            logger.error(f"Неожиданная ошибка при получении ссылки: {e}")
            return None
    
    async def send_subscription_reminder(self, user_id: int) -> bool:
        """
        Отправка напоминания о подписке.
        
        Args:
            user_id: Telegram ID пользователя
            
        Returns:
            bool: True если сообщение отправлено успешно
        """
        try:
            channel_link = await self.get_channel_invite_link()
            
            message = (
                "🔔 Для участия в клубе «ОСНОВА ПУТИ» необходимо быть подписанным на основной канал.\n\n"
                f"📺 Подпишитесь на канал: {channel_link}\n\n"
                "После подписки нажмите кнопку ниже для проверки."
            )
            
            # Создаем клавиатуру с кнопкой проверки
            from telegram import InlineKeyboardButton, InlineKeyboardMarkup
            
            keyboard = [
                [InlineKeyboardButton("✅ Я подписался", callback_data="check_subscription")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await self.bot.send_message(
                chat_id=user_id,
                text=message,
                reply_markup=reply_markup,
                disable_web_page_preview=True
            )
            
            logger.info(f"Отправлено напоминание о подписке пользователю {user_id}")
            return True
            
        except TelegramError as e:
            logger.error(f"Ошибка отправки напоминания о подписке: {e}")
            return False
        except Exception as e:
            logger.error(f"Неожиданная ошибка при отправке напоминания: {e}")
            return False
    
    async def handle_subscription_check(self, user_id: int) -> tuple[bool, str]:
        """
        Обработка проверки подписки.
        
        Args:
            user_id: Telegram ID пользователя
            
        Returns:
            tuple[bool, str]: (подписан ли, сообщение для пользователя)
        """
        try:
            # Обновляем статус подписки
            user = await self.update_user_subscription_status(user_id)
            
            if not user:
                return False, "❌ Ошибка при проверке подписки. Попробуйте позже."
            
            if user.is_subscribed_to_channel:
                return True, "✅ Отлично! Вы подписаны на канал. Добро пожаловать в клуб!"
            else:
                channel_link = await self.get_channel_invite_link()
                return False, (
                    "❌ Вы ещё не подписаны на канал.\n\n"
                    f"📺 Подпишитесь на канал: {channel_link}\n\n"
                    "После подписки нажмите кнопку снова."
                )
                
        except Exception as e:
            logger.error(f"Ошибка обработки проверки подписки: {e}")
            return False, "❌ Произошла ошибка при проверке. Попробуйте позже."
