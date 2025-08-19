"""
Обработчики для административных команд.

Обрабатывает команды доступные только администраторам.
"""

from telegram import Update
from telegram.ext import ContextTypes
from loguru import logger

from app.core.database import get_database
from app.services import UserService, PaymentService


async def admin_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Обработчик административных команд.
    
    Args:
        update: Обновление от Telegram
        context: Контекст бота
    """
    try:
        # Получаем данные пользователя
        user = update.effective_user
        message_text = update.message.text
        
        if not user:
            logger.error("Не удалось получить данные пользователя")
            return
        
        # Проверяем, является ли пользователь администратором
        # Здесь можно добавить проверку по списку администраторов
        admin_ids = [123456789]  # Замените на реальные ID администраторов
        
        if user.id not in admin_ids:
            await update.message.reply_text(
                "❌ У вас нет прав для выполнения административных команд."
            )
            return
        
        # Разбираем команду
        parts = message_text.split()
        if len(parts) < 2:
            await update.message.reply_text(
                "📋 Доступные команды:\n"
                "/admin stats - Статистика\n"
                "/admin users - Список пользователей\n"
                "/admin payments - Список платежей\n"
                "/admin add_user <user_id> - Добавить пользователя в группу\n"
                "/admin remove_user <user_id> - Удалить пользователя из группы"
            )
            return
        
        command = parts[1]
        
        # Получаем сессию базы данных
        async for session in get_database():
            user_service = UserService(session)
            payment_service = PaymentService(session)
            
            if command == "stats":
                await _handle_stats_command(update, user_service, payment_service)
            
            elif command == "users":
                await _handle_users_command(update, user_service, parts)
            
            elif command == "payments":
                await _handle_payments_command(update, payment_service, parts)
            
            elif command == "add_user":
                if len(parts) < 3:
                    await update.message.reply_text("❌ Укажите ID пользователя")
                    return
                await _handle_add_user_command(update, user_service, parts[2])
            
            elif command == "remove_user":
                if len(parts) < 3:
                    await update.message.reply_text("❌ Укажите ID пользователя")
                    return
                await _handle_remove_user_command(update, user_service, parts[2])
            
            else:
                await update.message.reply_text("❌ Неизвестная команда")
        
    except Exception as e:
        logger.error(f"Ошибка обработки административной команды: {e}")
        
        # Отправляем сообщение об ошибке пользователю
        try:
            await update.message.reply_text(
                "❌ Произошла ошибка при выполнении команды. Попробуйте позже."
            )
        except Exception as reply_error:
            logger.error(f"Ошибка отправки сообщения об ошибке: {reply_error}")


async def _handle_stats_command(update: Update, user_service: UserService, payment_service: PaymentService) -> None:
    """Обработка команды статистики."""
    try:
        # Получаем статистику
        total_users = len(await user_service.get_users())
        active_users = len(await user_service.get_users(status="active"))
        pending_users = len(await user_service.get_users(status="pending"))
        
        # Получаем статистику платежей
        total_payments = len(await payment_service.get_payments())
        paid_payments = len(await payment_service.get_payments(status="paid"))
        
        stats_text = (
            "📊 <b>Статистика бота</b>\n\n"
            f"👥 <b>Пользователи:</b>\n"
            f"   • Всего: {total_users}\n"
            f"   • Активных: {active_users}\n"
            f"   • Ожидающих: {pending_users}\n\n"
            f"💳 <b>Платежи:</b>\n"
            f"   • Всего: {total_payments}\n"
            f"   • Успешных: {paid_payments}\n"
            f"   • Конверсия: {(paid_payments/total_payments*100):.1f}%" if total_payments > 0 else "   • Конверсия: 0%"
        )
        
        await update.message.reply_text(stats_text, parse_mode="HTML")
        
    except Exception as e:
        logger.error(f"Ошибка получения статистики: {e}")
        await update.message.reply_text("❌ Ошибка получения статистики")


async def _handle_users_command(update: Update, user_service: UserService, parts: list) -> None:
    """Обработка команды списка пользователей."""
    try:
        limit = 10
        if len(parts) > 2:
            try:
                limit = int(parts[2])
                limit = min(limit, 50)  # Максимум 50 пользователей
            except ValueError:
                limit = 10
        
        users = await user_service.get_users(limit=limit)
        
        if not users:
            await update.message.reply_text("📝 Пользователей не найдено")
            return
        
        users_text = f"👥 <b>Последние {len(users)} пользователей:</b>\n\n"
        
        for user in users:
            status_emoji = {
                "active": "✅",
                "pending": "⏳", 
                "inactive": "❌",
                "banned": "🚫"
            }.get(user.status, "❓")
            
            users_text += (
                f"{status_emoji} <b>{user.display_name}</b>\n"
                f"   ID: {user.telegram_id}\n"
                f"   Статус: {user.status}\n"
                f"   В группе: {'Да' if user.is_in_group else 'Нет'}\n\n"
            )
        
        await update.message.reply_text(users_text, parse_mode="HTML")
        
    except Exception as e:
        logger.error(f"Ошибка получения списка пользователей: {e}")
        await update.message.reply_text("❌ Ошибка получения списка пользователей")


async def _handle_payments_command(update: Update, payment_service: PaymentService, parts: list) -> None:
    """Обработка команды списка платежей."""
    try:
        limit = 10
        if len(parts) > 2:
            try:
                limit = int(parts[2])
                limit = min(limit, 50)  # Максимум 50 платежей
            except ValueError:
                limit = 10
        
        payments = await payment_service.get_payments(limit=limit)
        
        if not payments:
            await update.message.reply_text("💳 Платежей не найдено")
            return
        
        payments_text = f"💳 <b>Последние {len(payments)} платежей:</b>\n\n"
        
        for payment in payments:
            status_emoji = {
                "paid": "✅",
                "pending": "⏳",
                "failed": "❌",
                "cancelled": "🚫"
            }.get(payment.status, "❓")
            
            payments_text += (
                f"{status_emoji} <b>Платеж {payment.id[:8]}...</b>\n"
                f"   Сумма: {payment.amount} {payment.currency}\n"
                f"   Статус: {payment.status}\n"
                f"   Дата: {payment.created_at.strftime('%d.%m.%Y %H:%M')}\n\n"
            )
        
        await update.message.reply_text(payments_text, parse_mode="HTML")
        
    except Exception as e:
        logger.error(f"Ошибка получения списка платежей: {e}")
        await update.message.reply_text("❌ Ошибка получения списка платежей")


async def _handle_add_user_command(update: Update, user_service: UserService, user_id_str: str) -> None:
    """Обработка команды добавления пользователя в группу."""
    try:
        try:
            user_id = int(user_id_str)
        except ValueError:
            await update.message.reply_text("❌ Неверный формат ID пользователя")
            return
        
        # Получаем пользователя по Telegram ID
        user = await user_service.get_user_by_telegram_id(user_id)
        
        if not user:
            await update.message.reply_text(f"❌ Пользователь с ID {user_id} не найден")
            return
        
        # Добавляем пользователя в группу
        success = await user_service.add_user_to_group(str(user.id))
        
        if success:
            await update.message.reply_text(f"✅ Пользователь {user.display_name} добавлен в группу")
        else:
            await update.message.reply_text(f"❌ Ошибка добавления пользователя {user.display_name} в группу")
        
    except Exception as e:
        logger.error(f"Ошибка добавления пользователя в группу: {e}")
        await update.message.reply_text("❌ Ошибка добавления пользователя в группу")


async def _handle_remove_user_command(update: Update, user_service: UserService, user_id_str: str) -> None:
    """Обработка команды удаления пользователя из группы."""
    try:
        try:
            user_id = int(user_id_str)
        except ValueError:
            await update.message.reply_text("❌ Неверный формат ID пользователя")
            return
        
        # Получаем пользователя по Telegram ID
        user = await user_service.get_user_by_telegram_id(user_id)
        
        if not user:
            await update.message.reply_text(f"❌ Пользователь с ID {user_id} не найден")
            return
        
        # Удаляем пользователя из группы
        success = await user_service.remove_user_from_group(str(user.id))
        
        if success:
            await update.message.reply_text(f"✅ Пользователь {user.display_name} удален из группы")
        else:
            await update.message.reply_text(f"❌ Ошибка удаления пользователя {user.display_name} из группы")
        
    except Exception as e:
        logger.error(f"Ошибка удаления пользователя из группы: {e}")
        await update.message.reply_text("❌ Ошибка удаления пользователя из группы")
