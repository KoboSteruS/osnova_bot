"""
Обработчики команд клуба.

Содержит логику обработки команд для работы с клубом, подписками, отчетами и целями.
"""

from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, MessageHandler, CallbackQueryHandler, filters
from loguru import logger

from app.core.database import get_database
from app.services import (
    UserService, TelegramService, SubscriptionService, 
    ReportService, GoalService, PaymentService
)
from app.schemas.user import UserCreate


class ClubHandler:
    """Обработчики команд клуба."""
    
    # Callback query обработка перенесена в menu_handler.py
    # Этот метод оставлен для совместимости
    @staticmethod
    async def handle_callback_query(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Устаревший обработчик - используйте menu_handler."""
        from app.bot.handlers.menu_handler import MenuHandler
        await MenuHandler.handle_callback_query(update, context)
    
    @staticmethod
    async def _handle_subscription_check(user_id: int, chat_id: int, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Обработка проверки подписки."""
        try:
            async for session in get_database():
                subscription_service = SubscriptionService(session, context.bot)
                
                is_subscribed, message = await subscription_service.handle_subscription_check(user_id)
                
                if is_subscribed:
                    # Если подписан, показываем кнопку оплаты
                    keyboard = [
                        [InlineKeyboardButton("💳 Выбрать тариф", callback_data="choose_tariff")]
                    ]
                    reply_markup = InlineKeyboardMarkup(keyboard)
                    
                    await context.bot.send_message(
                        chat_id=chat_id,
                        text=message,
                        reply_markup=reply_markup
                    )
                else:
                    # Если не подписан, показываем кнопку повторной проверки
                    keyboard = [
                        [InlineKeyboardButton("🔄 Проверить снова", callback_data="check_subscription")]
                    ]
                    reply_markup = InlineKeyboardMarkup(keyboard)
                    
                    await context.bot.send_message(
                        chat_id=chat_id,
                        text=message,
                        reply_markup=reply_markup,
                        disable_web_page_preview=True
                    )
                
        except Exception as e:
            logger.error(f"Ошибка проверки подписки: {e}")
            await context.bot.send_message(
                chat_id=chat_id,
                text="❌ Ошибка при проверке подписки. Попробуйте позже."
            )
    
    @staticmethod
    async def _handle_tariff_selection(chat_id: int, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Обработка выбора тарифа."""
        try:
            telegram_service = TelegramService(context.bot)
            await telegram_service.send_tariff_selection(chat_id)
            
        except Exception as e:
            logger.error(f"Ошибка отправки тарифов: {e}")
            await context.bot.send_message(
                chat_id=chat_id,
                text="❌ Ошибка при загрузке тарифов. Попробуйте позже."
            )
    
    @staticmethod
    async def _handle_club_info(chat_id: int, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Обработка запроса информации о клубе."""
        try:
            telegram_service = TelegramService(context.bot)
            await telegram_service.send_club_info(chat_id)
            
        except Exception as e:
            logger.error(f"Ошибка отправки информации о клубе: {e}")
            await context.bot.send_message(
                chat_id=chat_id,
                text="❌ Ошибка при загрузке информации. Попробуйте позже."
            )
    
    @staticmethod
    async def _handle_payment_selection(callback_data: str, user_id: int, chat_id: int, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Обработка выбора платежа."""
        try:
            # Определяем тариф
            tariff_map = {
                "pay_1_month": "1_month",
                "pay_3_months": "3_months",
                "pay_subscription": "subscription"
            }
            
            tariff = tariff_map.get(callback_data)
            if not tariff:
                logger.error(f"Неизвестный тариф: {callback_data}")
                return
            
            async for session in get_database():
                user_service = UserService(session)
                payment_service = PaymentService(session)
                
                # Получаем или создаем пользователя
                user = await user_service.get_user_by_telegram_id(user_id)
                if not user:
                    # Получаем данные пользователя из Telegram
                    tg_user = await context.bot.get_chat(user_id)
                    user_data = UserCreate(
                        telegram_id=user_id,
                        username=tg_user.username,
                        first_name=tg_user.first_name,
                        last_name=tg_user.last_name
                    )
                    user = await user_service.create_user(user_data)
                
                # Пока что отправляем сообщение о том, что оплата будет добавлена позже
                await context.bot.send_message(
                    chat_id=chat_id,
                    text=(
                        f"💳 Вы выбрали тариф: {tariff}\n\n"
                        "🚧 Функция оплаты будет добавлена в следующих обновлениях.\n"
                        "Пока что этот функционал находится в разработке.\n\n"
                        "Для тестирования бота обратитесь к администратору."
                    )
                )
                
        except Exception as e:
            logger.error(f"Ошибка обработки платежа: {e}")
            await context.bot.send_message(
                chat_id=chat_id,
                text="❌ Ошибка при обработке платежа. Попробуйте позже."
            )
    
    @staticmethod
    async def _handle_back_to_main(user, chat_id: int, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Обработка возврата в главное меню."""
        try:
            telegram_service = TelegramService(context.bot)
            user_name = user.first_name or user.username or str(user.id)
            await telegram_service.send_welcome_message(chat_id, user_name)
            
        except Exception as e:
            logger.error(f"Ошибка возврата в главное меню: {e}")
            await context.bot.send_message(
                chat_id=chat_id,
                text="❌ Ошибка при загрузке главного меню. Попробуйте /start"
            )
    
    @staticmethod
    async def _handle_report_sent_button(user_id: int, chat_id: int, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Обработка кнопки 'Отчёт отправлен'."""
        try:
            async for session in get_database():
                user_service = UserService(session)
                report_service = ReportService(session)
                
                user = await user_service.get_user_by_telegram_id(user_id)
                if not user:
                    await context.bot.send_message(
                        chat_id=chat_id,
                        text="❌ Пользователь не найден. Выполните /start"
                    )
                    return
                
                # Отмечаем отчет как отправленный без текста
                today = datetime.now()
                report = await report_service.skip_report(user.id, today)
                
                await context.bot.send_message(
                    chat_id=chat_id,
                    text="✅ Спасибо! Отчёт засчитан. Продолжайте в том же духе! 💪"
                )
                
        except Exception as e:
            logger.error(f"Ошибка обработки кнопки отчета: {e}")
            await context.bot.send_message(
                chat_id=chat_id,
                text="❌ Ошибка при обработке отчета. Попробуйте позже."
            )
    
    @staticmethod
    async def _handle_report_skipped_button(user_id: int, chat_id: int, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Обработка кнопки 'Не готов делиться'."""
        try:
            async for session in get_database():
                user_service = UserService(session)
                report_service = ReportService(session)
                
                user = await user_service.get_user_by_telegram_id(user_id)
                if not user:
                    await context.bot.send_message(
                        chat_id=chat_id,
                        text="❌ Пользователь не найден. Выполните /start"
                    )
                    return
                
                # Отмечаем отчет как пропущенный
                today = datetime.now()
                report = await report_service.skip_report(user.id, today)
                
                await context.bot.send_message(
                    chat_id=chat_id,
                    text=(
                        "🧩 Понимаю, не всегда легко делиться.\n\n"
                        "Помните: рефлексия — это путь к росту. "
                        "Завтра будет новая возможность! 🌱"
                    )
                )
                
        except Exception as e:
            logger.error(f"Ошибка обработки пропуска отчета: {e}")
            await context.bot.send_message(
                chat_id=chat_id,
                text="❌ Ошибка при обработке запроса. Попробуйте позже."
            )
    
    @staticmethod
    async def handle_text_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """
        Обработчик текстовых сообщений.
        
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
            
            async for session in get_database():
                user_service = UserService(session)
                report_service = ReportService(session)
                goal_service = GoalService(session)
                
                db_user = await user_service.get_user_by_telegram_id(user.id)
                if not db_user:
                    # Если пользователь не найден, предлагаем выполнить /start
                    await update.message.reply_text(
                        "👋 Привет! Для начала работы выполните команду /start"
                    )
                    return
                
                # Определяем, что пользователь хочет отправить
                today = datetime.now()
                
                # Проверяем, есть ли ожидающий отчет на сегодня
                today_report = await report_service.get_report_by_date(db_user.id, today)
                if today_report and today_report.status.value == "pending":
                    # Это отчет
                    await report_service.submit_report(db_user.id, today, text)
                    await update.message.reply_text(
                        "📝 Спасибо за отчёт! Он сохранён.\n\n"
                        "Регулярная рефлексия поможет вам лучше понимать свой путь. 🌟"
                    )
                    return
                
                # Проверяем, есть ли ожидающая цель на эту неделю
                current_goal = await goal_service.get_current_goal(db_user.id)
                if current_goal and current_goal.status.value == "pending":
                    # Это цель
                    await goal_service.set_goal(db_user.id, today, text)
                    await update.message.reply_text(
                        "🎯 Отличная цель! Она зафиксирована на эту неделю.\n\n"
                        "Теперь сфокусируйтесь на её достижении. Удачи! 💪"
                    )
                    return
                
                # Если ничего не ожидается, просто благодарим
                await update.message.reply_text(
                    "📝 Спасибо за сообщение!\n\n"
                    "Если вы хотите отправить отчёт или поставить цель, "
                    "дождитесь соответствующего напоминания или используйте /start"
                )
                
        except Exception as e:
            logger.error(f"Ошибка обработки текстового сообщения: {e}")
            try:
                await update.message.reply_text(
                    "❌ Произошла ошибка при обработке сообщения. Попробуйте позже."
                )
            except Exception:
                pass


# Функции для регистрации в диспетчере
async def callback_query_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик callback query."""
    await ClubHandler.handle_callback_query(update, context)


async def text_message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик текстовых сообщений."""
    await ClubHandler.handle_text_message(update, context)
