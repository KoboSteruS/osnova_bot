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
    
    async def send_welcome_message(self, chat_id: int, user_name: str, with_reply_keyboard: bool = True) -> bool:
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
                "🔥 Добро пожаловать в Telegram-бот клуба «ОСНОВА ПУТИ»!\n\n"
                "Здесь мы создаем сообщество людей, которые живут осознанно, "
                "ставят цели и регулярно анализируют свой путь.\n\n"
                "<b>В клубе тебя ждет:</b>\n"
                "📈 Ежедневная отчетность\n"
                "🎯 Еженедельная постановка целей\n"
                "👥 Сообщество единомышленников\n"
                "📊 Анализ твоего прогресса\n\n"
                "<b>Для участия необходимо:</b>\n"
                "✅ Быть подписанным на основной канал\n"
                "💳 Оплатить доступ к клубу\n\n"
                "Выберите действие:"
            )
            
            from app.bot.keyboards import get_main_menu_keyboard, get_reply_keyboard
            
            # Inline клавиатура для интерактивности
            inline_keyboard = get_main_menu_keyboard()
            
            # Reply клавиатура для быстрого доступа
            reply_keyboard = get_reply_keyboard() if with_reply_keyboard else None
            
            await self.bot.send_message(
                chat_id=chat_id,
                text=welcome_text,
                reply_markup=inline_keyboard,
                parse_mode="HTML"
            )
            
            # Отправляем reply клавиатуру отдельным сообщением если нужно
            if with_reply_keyboard:
                await self.bot.send_message(
                    chat_id=chat_id,
                    text="🔥 Используйте кнопки ниже для быстрого доступа:",
                    reply_markup=reply_keyboard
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
    
    async def send_club_info(self, chat_id: int) -> bool:
        """
        Отправка информации о клубе.
        
        Args:
            chat_id: ID чата
            
        Returns:
            bool: True если сообщение отправлено успешно
        """
        try:
            club_info = (
                "📘 <b>О клубе «ОСНОВА ПУТИ»</b>\n\n"
                "🎯 <b>Для тех, кто не ищет мотивацию.</b>\n"
                "Кто знает, что время пришло.\n"
                "Кто хочет опереться на себя, собрать силу и пойти по своему пути.\n\n"
                "⚡ <b>Здесь — дисциплина. Энергия. Движение.</b>\n"
                "Без воды. Без гуру. Без масок.\n"
                "Только ты, реальность и направление.\n\n"
                "📈 <b>Что мы делаем:</b>\n"
                "• Ежедневные отчеты о прожитом дне\n"
                "• Еженедельная постановка целей\n"
                "• Анализ активности и прогресса\n"
                "• Поддержка единомышленников\n\n"
                "💰 <b>Тарифы:</b>\n"
                f"• 1 месяц — {settings.one_month_price} руб.\n"
                f"• 3 месяца — {settings.three_months_price} руб. (скидка 10%)\n"
                f"• Годовая подписка — {settings.subscription_price} руб. (скидка 25%)\n\n"
                "🕘 <b>Режим работы:</b>\n"
                "• Напоминания об отчетах каждый день в 21:00\n"
                "• Постановка целей каждое воскресенье\n"
                "• Анализ активности еженедельно\n\n"
                "Готовы присоединиться?"
            )
            
            keyboard = [
                [InlineKeyboardButton("✅ Проверить подписку", callback_data="check_subscription")],
                [InlineKeyboardButton("💳 Выбрать тариф", callback_data="choose_tariff")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await self.bot.send_message(
                chat_id=chat_id,
                text=club_info,
                reply_markup=reply_markup,
                parse_mode="HTML"
            )
            
            logger.info(f"Отправлена информация о клубе пользователю {chat_id}")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка отправки информации о клубе пользователю {chat_id}: {e}")
            return False
    
    async def send_tariff_selection(self, chat_id: int) -> bool:
        """
        Отправка сообщения с выбором тарифа.
        
        Args:
            chat_id: ID чата
            
        Returns:
            bool: True если сообщение отправлено успешно
        """
        try:
            tariff_text = (
                "💳 <b>Выберите тариф подписки:</b>\n\n"
                f"📅 <b>1 месяц</b> — {settings.one_month_price} руб.\n"
                "Попробуйте клуб в течение месяца\n\n"
                f"📅 <b>3 месяца</b> — {settings.three_months_price} руб.\n"
                f"<i>Экономия {3 * settings.one_month_price - settings.three_months_price} руб. (10% скидка)</i>\n\n"
                f"📅 <b>Годовая подписка</b> — {settings.subscription_price} руб.\n"
                f"<i>Экономия {12 * settings.one_month_price - settings.subscription_price} руб. (25% скидка)</i>\n\n"
                "Выберите подходящий вариант:"
            )
            
            keyboard = [
                [InlineKeyboardButton(f"📅 1 месяц — {settings.one_month_price} руб.", callback_data="pay_1_month")],
                [InlineKeyboardButton(f"📅 3 месяца — {settings.three_months_price} руб.", callback_data="pay_3_months")],
                [InlineKeyboardButton(f"📅 Год — {settings.subscription_price} руб.", callback_data="pay_subscription")],
                [InlineKeyboardButton("← Назад", callback_data="back_to_main")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await self.bot.send_message(
                chat_id=chat_id,
                text=tariff_text,
                reply_markup=reply_markup,
                parse_mode="HTML"
            )
            
            logger.info(f"Отправлен выбор тарифа пользователю {chat_id}")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка отправки выбора тарифа пользователю {chat_id}: {e}")
            return False
    
    async def send_report_reminder(self, chat_id: int) -> bool:
        """
        Отправка напоминания об отчете.
        
        Args:
            chat_id: ID чата
            
        Returns:
            bool: True если сообщение отправлено успешно
        """
        try:
            reminder_text = (
                "📝 <b>Время подвести итоги дня!</b>\n\n"
                "Напиши, что прожил, что понял, где дотянул, где сдался.\n\n"
                "Это поможет тебе лучше понимать свой путь и видеть прогресс.\n\n"
                "Можешь отправить текст или выбрать одну из опций:"
            )
            
            from app.bot.keyboards import get_report_keyboard
            reply_markup = get_report_keyboard()
            
            await self.bot.send_message(
                chat_id=chat_id,
                text=reminder_text,
                reply_markup=reply_markup,
                parse_mode="HTML"
            )
            
            logger.info(f"Отправлено напоминание об отчете пользователю {chat_id}")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка отправки напоминания об отчете пользователю {chat_id}: {e}")
            return False
    
    async def send_goal_reminder(self, chat_id: int) -> bool:
        """
        Отправка напоминания о постановке цели.
        
        Args:
            chat_id: ID чата
            
        Returns:
            bool: True если сообщение отправлено успешно
        """
        try:
            goal_text = (
                "🎯 <b>Фиксируем цель на неделю!</b>\n\n"
                "Напиши, что ты хочешь прожить, прочувствовать, сделать "
                "в ближайшие 7 дней.\n\n"
                "Четкая цель поможет тебе сфокусироваться и двигаться "
                "в нужном направлении.\n\n"
                "Просто напиши свою цель текстом 👇"
            )
            
            await self.bot.send_message(
                chat_id=chat_id,
                text=goal_text,
                parse_mode="HTML"
            )
            
            logger.info(f"Отправлено напоминание о цели пользователю {chat_id}")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка отправки напоминания о цели пользователю {chat_id}: {e}")
            return False
    
    async def send_subscription_renewal_reminder(self, chat_id: int, days_left: int) -> bool:
        """
        Отправка напоминания о продлении подписки.
        
        Args:
            chat_id: ID чата
            days_left: Дней до окончания подписки
            
        Returns:
            bool: True если сообщение отправлено успешно
        """
        try:
            reminder_text = (
                f"⚠️ <b>Подписка заканчивается через {days_left} дня(ей)!</b>\n\n"
                "Чтобы продолжить участие в клубе «ОСНОВА ПУТИ», "
                "не забудьте продлить подписку.\n\n"
                "Выберите тариф для продления:"
            )
            
            keyboard = [
                [InlineKeyboardButton("💳 Продлить подписку", callback_data="choose_tariff")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await self.bot.send_message(
                chat_id=chat_id,
                text=reminder_text,
                reply_markup=reply_markup,
                parse_mode="HTML"
            )
            
            logger.info(f"Отправлено напоминание о продлении подписки пользователю {chat_id}")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка отправки напоминания о продлении подписки пользователю {chat_id}: {e}")
            return False
    
    async def send_admin_activity_report(self, stats: dict) -> bool:
        """
        Отправка отчета об активности администратору.
        
        Args:
            stats: Статистика активности
            
        Returns:
            bool: True если сообщение отправлено успешно
        """
        try:
            # Здесь должен быть ID администратора из настроек
            # Пока используем логирование
            
            week_start = stats['week_start'].strftime('%d.%m.%Y')
            week_end = stats['week_end'].strftime('%d.%m.%Y')
            
            report_text = (
                f"📊 <b>Отчет об активности за неделю {week_start} - {week_end}</b>\n\n"
                f"📈 <b>Активные участники ({len(stats['active_users'])}):</b>\n"
            )
            
            for user in stats['active_users']:
                username = f"@{user['username']}" if user['username'] else user['first_name']
                report_text += f"• {username} — {user['report_count']} отчетов\n"
            
            report_text += f"\n📉 <b>Неактивные участники ({len(stats['inactive_users'])}):</b>\n"
            
            for user in stats['inactive_users']:
                username = f"@{user['username']}" if user['username'] else user['first_name']
                report_text += f"• {username} — {user['report_count']} отчетов\n"
            
            report_text += f"\n📝 <b>Всего отчетов за неделю:</b> {stats['total_reports']}"
            
            logger.info(f"Отчет об активности: {report_text}")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка отправки отчета об активности: {e}")
            return False
    
    async def send_public_activity_report(self, stats: dict) -> bool:
        """
        Отправка публичного отчета об активности в группу.
        
        Args:
            stats: Статистика активности
            
        Returns:
            bool: True если сообщение отправлено успешно
        """
        try:
            active_users = stats['active_users'][:3]  # Топ 3
            inactive_users = stats['inactive_users'][:3]  # Первые 3 неактивных
            
            report_text = "📊 <b>Итоги недели в клубе «ОСНОВА ПУТИ»</b>\n\n"
            
            if active_users:
                report_text += "🔥 <b>Топ включённых:</b>\n"
                for user in active_users:
                    username = f"@{user['username']}" if user['username'] else user['first_name']
                    report_text += f"• {username}\n"
                report_text += "\n"
            
            if inactive_users:
                report_text += "💪 <b>Подключаемся:</b>\n"
                for user in inactive_users:
                    username = f"@{user['username']}" if user['username'] else user['first_name']
                    report_text += f"• {username}\n"
                report_text += "\n"
            
            report_text += "Помните: регулярность — ключ к прогрессу! 🚀"
            
            await self.bot.send_message(
                chat_id=settings.telegram_group_id,
                text=report_text,
                parse_mode="HTML"
            )
            
            logger.info(f"Отправлен публичный отчет об активности в группу")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка отправки публичного отчета об активности: {e}")
            return False
    
    async def edit_or_send_message(self, chat_id: int, message_id: int = None, text: str = None, reply_markup = None, **kwargs) -> bool:
        """
        Редактирование существующего сообщения или отправка нового.
        
        Args:
            chat_id: ID чата
            message_id: ID сообщения для редактирования (если None - отправляем новое)
            text: Текст сообщения
            reply_markup: Клавиатура
            **kwargs: Дополнительные параметры
            
        Returns:
            bool: True если сообщение отправлено/отредактировано успешно
        """
        try:
            if message_id:
                # Пытаемся отредактировать существующее сообщение
                try:
                    await self.bot.edit_message_text(
                        chat_id=chat_id,
                        message_id=message_id,
                        text=text,
                        reply_markup=reply_markup,
                        **kwargs
                    )
                    return True
                except Exception as edit_error:
                    logger.warning(f"Не удалось отредактировать сообщение {message_id}: {edit_error}")
                    # Если не удалось отредактировать, отправляем новое
            
            # Отправляем новое сообщение
            await self.bot.send_message(
                chat_id=chat_id,
                text=text,
                reply_markup=reply_markup,
                **kwargs
            )
            return True
            
        except Exception as e:
            logger.error(f"Ошибка при отправке/редактировании сообщения: {e}")
            return False
    
    async def delete_message_safe(self, chat_id: int, message_id: int) -> bool:
        """
        Безопасное удаление сообщения.
        
        Args:
            chat_id: ID чата
            message_id: ID сообщения
            
        Returns:
            bool: True если сообщение удалено успешно
        """
        try:
            await self.bot.delete_message(chat_id=chat_id, message_id=message_id)
            return True
        except Exception as e:
            logger.warning(f"Не удалось удалить сообщение {message_id}: {e}")
            return False
    
    async def send_main_menu(self, chat_id: int, message_id: int = None, user_name: str = "пользователь") -> bool:
        """
        Отправка главного меню.
        
        Args:
            chat_id: ID чата
            message_id: ID сообщения для редактирования
            user_name: Имя пользователя
            
        Returns:
            bool: True если сообщение отправлено успешно
        """
        try:
            from app.bot.keyboards import get_main_menu_keyboard
            
            menu_text = (
                f"📋 <b>Главное меню клуба «ОСНОВА ПУТИ»</b>\n\n"
                f"Привет, {user_name}! 👋\n\n"
                "Выберите действие:"
            )
            
            keyboard = get_main_menu_keyboard()
            
            return await self.edit_or_send_message(
                chat_id=chat_id,
                message_id=message_id,
                text=menu_text,
                reply_markup=keyboard,
                parse_mode="HTML"
            )
            
        except Exception as e:
            logger.error(f"Ошибка отправки главного меню: {e}")
            return False
