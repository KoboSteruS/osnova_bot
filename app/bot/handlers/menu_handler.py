"""
Обработчики меню и навигации бота.

Содержит логику обработки reply keyboard и улучшенной навигации.
"""

from datetime import datetime
from telegram import Update
from telegram.ext import ContextTypes
from loguru import logger

from app.core.database import get_database
from app.services import (
    UserService, TelegramService, SubscriptionService, 
    ReportService, GoalService
)
from app.bot.keyboards import (
    get_main_menu_keyboard, get_subscription_keyboard, 
    get_tariff_keyboard, get_progress_keyboard, get_club_info_keyboard,
    get_reply_keyboard
)


class MenuHandler:
    """Обработчики меню и навигации."""
    
    @staticmethod
    async def handle_reply_button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """
        Обработчик кнопок ReplyKeyboard.
        
        Args:
            update: Обновление от Telegram
            context: Контекст бота
        """
        try:
            user = update.effective_user
            chat_id = update.effective_chat.id
            text = update.message.text
            
            if not user or not text:
                return
            
            telegram_service = TelegramService(context.bot)
            user_name = user.first_name or user.username or str(user.id)
            
            # Маршрутизация по тексту кнопки
            if text == "📝 Главное меню":
                await telegram_service.send_main_menu(chat_id, user_name=user_name)
                
            elif text == "✅ Проверить подписку":
                await MenuHandler._handle_subscription_check_text(user.id, chat_id, context)
                
            elif text == "💳 Выбрать тариф":
                await MenuHandler._handle_tariff_selection_text(chat_id, context)
                
            elif text == "📘 О клубе":
                await MenuHandler._handle_club_info_text(chat_id, context)
                
            elif text == "📊 Мой прогресс":
                await MenuHandler._handle_progress_text(user.id, chat_id, context)
                
            elif text == "🎯 Моя цель":
                await MenuHandler._handle_goal_text(user.id, chat_id, context)
                
            else:
                # Неизвестная команда - показываем главное меню
                await telegram_service.send_main_menu(chat_id, user_name=user_name)
                
        except Exception as e:
            logger.error(f"Ошибка обработки reply кнопки: {e}")
    
    @staticmethod
    async def handle_callback_query(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """
        Улучшенный обработчик callback query с заменой сообщений.
        
        Args:
            update: Обновление от Telegram
            context: Контекст бота
        """
        try:
            query = update.callback_query
            await query.answer()
            
            callback_data = query.data
            user = query.from_user
            chat_id = query.message.chat_id
            message_id = query.message.message_id
            
            if not user:
                logger.error("Не удалось получить данные пользователя")
                return
            
            telegram_service = TelegramService(context.bot)
            user_name = user.first_name or user.username or str(user.id)
            
            # Маршрутизация по callback_data
            if callback_data == "main_menu":
                await telegram_service.send_main_menu(chat_id, message_id, user_name)
                
            elif callback_data == "check_subscription":
                await MenuHandler._handle_subscription_check(user.id, chat_id, message_id, context)
                
            elif callback_data == "choose_tariff":
                await MenuHandler._handle_tariff_selection(chat_id, message_id, context)
                
            elif callback_data == "about_club":
                await MenuHandler._handle_club_info(chat_id, message_id, context)
                
            elif callback_data == "my_progress":
                await MenuHandler._handle_progress(user.id, chat_id, message_id, context)
                
            elif callback_data == "my_goal":
                await MenuHandler._handle_goal(user.id, chat_id, message_id, context)
                
            elif callback_data.startswith("pay_"):
                await MenuHandler._handle_payment_selection(callback_data, user.id, chat_id, message_id, context)
                
            elif callback_data == "report_sent":
                await MenuHandler._handle_report_sent_button(user.id, chat_id, message_id, context)
                
            elif callback_data == "report_skipped":
                await MenuHandler._handle_report_skipped_button(user.id, chat_id, message_id, context)
                
            else:
                logger.warning(f"Неизвестный callback_data: {callback_data}")
                await telegram_service.send_main_menu(chat_id, message_id, user_name)
                
        except Exception as e:
            logger.error(f"Ошибка обработки callback query: {e}")
    
    @staticmethod
    async def _handle_subscription_check(user_id: int, chat_id: int, message_id: int, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Обработка проверки подписки с заменой сообщения."""
        try:
            async for session in get_database():
                subscription_service = SubscriptionService(session, context.bot)
                telegram_service = TelegramService(context.bot)
                
                is_subscribed, message = await subscription_service.handle_subscription_check(user_id)
                
                if is_subscribed:
                    keyboard = get_tariff_keyboard()
                else:
                    keyboard = get_subscription_keyboard()
                
                await telegram_service.edit_or_send_message(
                    chat_id=chat_id,
                    message_id=message_id,
                    text=message,
                    reply_markup=keyboard,
                    parse_mode="HTML",
                    disable_web_page_preview=True
                )
                
        except Exception as e:
            logger.error(f"Ошибка проверки подписки: {e}")
    
    @staticmethod
    async def _handle_subscription_check_text(user_id: int, chat_id: int, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Обработка проверки подписки из reply keyboard."""
        await MenuHandler._handle_subscription_check(user_id, chat_id, None, context)
    
    @staticmethod
    async def _handle_tariff_selection(chat_id: int, message_id: int, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Обработка выбора тарифа."""
        try:
            from app.core.config import settings
            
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
            
            keyboard = get_tariff_keyboard()
            telegram_service = TelegramService(context.bot)
            
            await telegram_service.edit_or_send_message(
                chat_id=chat_id,
                message_id=message_id,
                text=tariff_text,
                reply_markup=keyboard,
                parse_mode="HTML"
            )
            
        except Exception as e:
            logger.error(f"Ошибка отправки тарифов: {e}")
    
    @staticmethod
    async def _handle_tariff_selection_text(chat_id: int, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Обработка выбора тарифа из reply keyboard."""
        await MenuHandler._handle_tariff_selection(chat_id, None, context)
    
    @staticmethod
    async def _handle_club_info(chat_id: int, message_id: int, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Обработка информации о клубе."""
        try:
            from app.core.config import settings
            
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
            
            keyboard = get_club_info_keyboard()
            telegram_service = TelegramService(context.bot)
            
            await telegram_service.edit_or_send_message(
                chat_id=chat_id,
                message_id=message_id,
                text=club_info,
                reply_markup=keyboard,
                parse_mode="HTML"
            )
            
        except Exception as e:
            logger.error(f"Ошибка отправки информации о клубе: {e}")
    
    @staticmethod
    async def _handle_club_info_text(chat_id: int, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Обработка информации о клубе из reply keyboard."""
        await MenuHandler._handle_club_info(chat_id, None, context)
    
    @staticmethod
    async def _handle_progress(user_id: int, chat_id: int, message_id: int, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Обработка прогресса пользователя."""
        try:
            async for session in get_database():
                user_service = UserService(session)
                report_service = ReportService(session)
                goal_service = GoalService(session)
                
                user = await user_service.get_user_by_telegram_id(user_id)
                if not user:
                    await context.bot.edit_message_text(
                        chat_id=chat_id,
                        message_id=message_id,
                        text="❌ Пользователь не найден. Выполните /start"
                    )
                    return
                
                # Получаем статистику
                from datetime import timedelta
                week_start = datetime.now() - timedelta(days=7)
                reports = await report_service.get_user_reports_for_week(user.id, week_start)
                current_goal = await goal_service.get_current_goal(user.id)
                
                progress_text = (
                    f"📊 <b>Ваш прогресс, {user.display_name}</b>\n\n"
                    f"📈 <b>Отчеты за неделю:</b> {len(reports)}\n"
                    f"🎯 <b>Текущая цель:</b> {'Установлена' if current_goal and current_goal.goal_text else 'Не установлена'}\n"
                    f"📅 <b>Дата регистрации:</b> {user.created_at.strftime('%d.%m.%Y')}\n\n"
                    "Выберите детали:"
                )
                
                keyboard = get_progress_keyboard()
                telegram_service = TelegramService(context.bot)
                
                await telegram_service.edit_or_send_message(
                    chat_id=chat_id,
                    message_id=message_id,
                    text=progress_text,
                    reply_markup=keyboard,
                    parse_mode="HTML"
                )
                
        except Exception as e:
            logger.error(f"Ошибка отображения прогресса: {e}")
    
    @staticmethod
    async def _handle_progress_text(user_id: int, chat_id: int, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Обработка прогресса из reply keyboard."""
        await MenuHandler._handle_progress(user_id, chat_id, None, context)
    
    @staticmethod
    async def _handle_goal(user_id: int, chat_id: int, message_id: int, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Обработка цели пользователя."""
        try:
            async for session in get_database():
                user_service = UserService(session)
                goal_service = GoalService(session)
                
                user = await user_service.get_user_by_telegram_id(user_id)
                if not user:
                    await context.bot.edit_message_text(
                        chat_id=chat_id,
                        message_id=message_id,
                        text="❌ Пользователь не найден. Выполните /start"
                    )
                    return
                
                current_goal = await goal_service.get_current_goal(user.id)
                
                if current_goal and current_goal.goal_text:
                    goal_text = (
                        f"🎯 <b>Ваша цель на эту неделю:</b>\n\n"
                        f'"{current_goal.goal_text}"\n\n'
                        f"📅 Установлена: {current_goal.created_at.strftime('%d.%m.%Y %H:%M') if current_goal.created_at else 'Недавно'}\n\n"
                        "Продолжайте работать над её достижением! 💪"
                    )
                else:
                    goal_text = (
                        "🎯 <b>У вас пока нет цели на эту неделю</b>\n\n"
                        "Цель поможет вам сфокусироваться и достичь большего.\n\n"
                        "Напишите свою цель текстом, и она будет зафиксирована."
                    )
                
                from app.bot.keyboards import get_back_keyboard
                keyboard = get_back_keyboard()
                telegram_service = TelegramService(context.bot)
                
                await telegram_service.edit_or_send_message(
                    chat_id=chat_id,
                    message_id=message_id,
                    text=goal_text,
                    reply_markup=keyboard,
                    parse_mode="HTML"
                )
                
        except Exception as e:
            logger.error(f"Ошибка отображения цели: {e}")
    
    @staticmethod
    async def _handle_goal_text(user_id: int, chat_id: int, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Обработка цели из reply keyboard."""
        await MenuHandler._handle_goal(user_id, chat_id, None, context)
    
    @staticmethod
    async def _handle_payment_selection(callback_data: str, user_id: int, chat_id: int, message_id: int, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Обработка выбора платежа."""
        try:
            tariff_map = {
                "pay_1_month": "1 месяц",
                "pay_3_months": "3 месяца", 
                "pay_subscription": "годовую подписку"
            }
            
            tariff = tariff_map.get(callback_data, "неизвестный тариф")
            
            payment_text = (
                f"💳 <b>Вы выбрали: {tariff}</b>\n\n"
                "🚧 Функция оплаты находится в разработке.\n\n"
                "Для получения доступа к клубу обратитесь к администратору.\n\n"
                "📝 В данный момент доступны:\n"
                "• Проверка подписки на канал\n"
                "• Ежедневные отчеты\n"
                "• Еженедельные цели\n"
                "• Анализ активности"
            )
            
            from app.bot.keyboards import get_back_keyboard
            keyboard = get_back_keyboard()
            telegram_service = TelegramService(context.bot)
            
            await telegram_service.edit_or_send_message(
                chat_id=chat_id,
                message_id=message_id,
                text=payment_text,
                reply_markup=keyboard,
                parse_mode="HTML"
            )
            
        except Exception as e:
            logger.error(f"Ошибка обработки платежа: {e}")
    
    @staticmethod
    async def _handle_report_sent_button(user_id: int, chat_id: int, message_id: int, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Обработка кнопки 'Отчёт отправлен'."""
        try:
            async for session in get_database():
                user_service = UserService(session)
                report_service = ReportService(session)
                
                user = await user_service.get_user_by_telegram_id(user_id)
                if not user:
                    await context.bot.edit_message_text(
                        chat_id=chat_id,
                        message_id=message_id,
                        text="❌ Пользователь не найден. Выполните /start"
                    )
                    return
                
                today = datetime.now()
                await report_service.submit_report(user.id, today, "✅ Отчёт засчитан (кнопка)")
                
                success_text = (
                    "✅ <b>Спасибо!</b>\n\n"
                    "Отчёт засчитан. Продолжайте в том же духе! 💪\n\n"
                    "Регулярность — ключ к прогрессу."
                )
                
                from app.bot.keyboards import get_back_keyboard
                keyboard = get_back_keyboard()
                telegram_service = TelegramService(context.bot)
                
                await telegram_service.edit_or_send_message(
                    chat_id=chat_id,
                    message_id=message_id,
                    text=success_text,
                    reply_markup=keyboard,
                    parse_mode="HTML"
                )
                
        except Exception as e:
            logger.error(f"Ошибка обработки кнопки отчета: {e}")
    
    @staticmethod
    async def _handle_report_skipped_button(user_id: int, chat_id: int, message_id: int, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Обработка кнопки 'Не готов делиться'."""
        try:
            async for session in get_database():
                user_service = UserService(session)
                report_service = ReportService(session)
                
                user = await user_service.get_user_by_telegram_id(user_id)
                if not user:
                    await context.bot.edit_message_text(
                        chat_id=chat_id,
                        message_id=message_id,
                        text="❌ Пользователь не найден. Выполните /start"
                    )
                    return
                
                today = datetime.now()
                await report_service.skip_report(user.id, today)
                
                skip_text = (
                    "🧩 <b>Понимаю</b>\n\n"
                    "Не всегда легко делиться. Это нормально.\n\n"
                    "Помните: рефлексия — это путь к росту. "
                    "Завтра будет новая возможность! 🌱"
                )
                
                from app.bot.keyboards import get_back_keyboard
                keyboard = get_back_keyboard()
                telegram_service = TelegramService(context.bot)
                
                await telegram_service.edit_or_send_message(
                    chat_id=chat_id,
                    message_id=message_id,
                    text=skip_text,
                    reply_markup=keyboard,
                    parse_mode="HTML"
                )
                
        except Exception as e:
            logger.error(f"Ошибка обработки пропуска отчета: {e}")


# Функции для регистрации в диспетчере
async def handle_reply_keyboard(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик reply keyboard."""
    await MenuHandler.handle_reply_button(update, context)


async def handle_callback_query(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик callback query."""
    await MenuHandler.handle_callback_query(update, context)
