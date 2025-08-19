"""
Обработчики для платежей.

Обрабатывает команды и callback'и связанные с платежами.
"""

from telegram import Update
from telegram.ext import ContextTypes
from loguru import logger

from app.core.database import get_database
from app.core.config import settings
from app.services import UserService, PaymentService, TelegramService
from app.schemas.payment import PaymentCreate


async def payment_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Обработчик команды /payment.
    
    Args:
        update: Обновление от Telegram
        context: Контекст бота
    """
    try:
        # Получаем данные пользователя
        user = update.effective_user
        chat_id = update.effective_chat.id
        
        if not user:
            logger.error("Не удалось получить данные пользователя")
            return
        
        # Получаем сессию базы данных
        async for session in get_database():
            user_service = UserService(session)
            payment_service = PaymentService(session)
            telegram_service = TelegramService(context.bot)
            
            # Получаем пользователя из базы данных
            db_user = await user_service.get_user_by_telegram_id(user.id)
            
            if not db_user:
                await update.message.reply_text(
                    "❌ Пользователь не найден. Используйте команду /start для регистрации."
                )
                return
            
            # Проверяем, не оплатил ли уже пользователь
            if db_user.is_in_group:
                await update.message.reply_text(
                    "✅ Вы уже оплатили и добавлены в группу!"
                )
                return
            
            # Создаем платеж
            payment_data = PaymentCreate(
                user_id=str(db_user.id),
                amount=settings.payment_amount,
                currency=settings.payment_currency,
                description=f"Оплата за вступление в группу для пользователя {user.id}"
            )
            
            payment = await payment_service.create_payment(payment_data)
            
            if payment and payment.payment_url:
                # Отправляем сообщение с ссылкой на оплату
                await telegram_service.send_payment_message(
                    chat_id=chat_id,
                    payment_url=payment.payment_url,
                    amount=float(payment.amount)
                )
            else:
                await update.message.reply_text(
                    "❌ Не удалось создать платеж. Попробуйте позже или обратитесь к администратору."
                )
        
    except Exception as e:
        logger.error(f"Ошибка обработки команды /payment: {e}")
        
        # Отправляем сообщение об ошибке пользователю
        try:
            await update.message.reply_text(
                "❌ Произошла ошибка при создании платежа. Попробуйте позже или обратитесь к администратору."
            )
        except Exception as reply_error:
            logger.error(f"Ошибка отправки сообщения об ошибке: {reply_error}")


async def payment_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Обработчик callback'ов для платежей.
    
    Args:
        update: Обновление от Telegram
        context: Контекст бота
    """
    try:
        # Получаем данные callback'а
        query = update.callback_query
        user = update.effective_user
        chat_id = update.effective_chat.id
        
        if not query or not user:
            logger.error("Не удалось получить данные callback'а или пользователя")
            return
        
        # Отвечаем на callback
        await query.answer()
        
        # Получаем сессию базы данных
        async for session in get_database():
            user_service = UserService(session)
            payment_service = PaymentService(session)
            telegram_service = TelegramService(context.bot)
            
            # Получаем пользователя из базы данных
            db_user = await user_service.get_user_by_telegram_id(user.id)
            
            if not db_user:
                await query.edit_message_text(
                    "❌ Пользователь не найден. Используйте команду /start для регистрации."
                )
                return
            
            # Обрабатываем разные типы callback'ов
            if query.data == "start_payment":
                # Проверяем, не оплатил ли уже пользователь
                if db_user.is_in_group:
                    await query.edit_message_text(
                        "✅ Вы уже оплатили и добавлены в группу!"
                    )
                    return
                
                # Создаем платеж
                payment_data = PaymentCreate(
                    user_id=str(db_user.id),
                    amount=settings.payment_amount,
                    currency=settings.payment_currency,
                    description=f"Оплата за вступление в группу для пользователя {user.id}"
                )
                
                payment = await payment_service.create_payment(payment_data)
                
                if payment and payment.payment_url:
                    # Отправляем сообщение с ссылкой на оплату
                    await telegram_service.send_payment_message(
                        chat_id=chat_id,
                        payment_url=payment.payment_url,
                        amount=float(payment.amount)
                    )
                    
                    # Удаляем предыдущее сообщение
                    await query.delete_message()
                else:
                    await query.edit_message_text(
                        "❌ Не удалось создать платеж. Попробуйте позже или обратитесь к администратору."
                    )
            
            elif query.data == "check_payment":
                # Проверяем статус платежа
                # Получаем последний платеж пользователя
                payments = await payment_service.get_user_payments(str(db_user.id))
                
                if not payments:
                    await query.edit_message_text(
                        "❌ У вас нет активных платежей. Создайте новый платеж."
                    )
                    return
                
                latest_payment = payments[0]  # Последний платеж
                
                if latest_payment.status == "paid":
                    await query.edit_message_text(
                        "✅ Ваш платеж успешно обработан! Вы добавлены в группу."
                    )
                elif latest_payment.status == "pending":
                    await query.edit_message_text(
                        "⏳ Ваш платеж обрабатывается. Пожалуйста, подождите."
                    )
                else:
                    await query.edit_message_text(
                        "❌ Ваш платеж не прошел. Попробуйте создать новый платеж."
                    )
        
    except Exception as e:
        logger.error(f"Ошибка обработки callback'а платежа: {e}")
        
        # Отправляем сообщение об ошибке пользователю
        try:
            if update.callback_query:
                await update.callback_query.edit_message_text(
                    "❌ Произошла ошибка при обработке запроса. Попробуйте позже или обратитесь к администратору."
                )
        except Exception as reply_error:
            logger.error(f"Ошибка отправки сообщения об ошибке: {reply_error}")
