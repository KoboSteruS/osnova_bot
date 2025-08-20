"""
Обработчики команд бота.

Содержит все обработчики для команд и callback'ов бота.
"""

from telegram import Update
from telegram.ext import Application

from .start import start_handler
from .payment import payment_handler, payment_callback_handler
from .admin import admin_handler
from .club_handler import callback_query_handler, text_message_handler


def register_handlers(application: Application) -> None:
    """
    Регистрация всех обработчиков команд и callback'ов.
    
    Args:
        application: Экземпляр приложения Telegram
    """
    # Регистрируем обработчики команд
    application.add_handler(start_handler)
    application.add_handler(payment_handler)
    application.add_handler(admin_handler)
    
    # Регистрируем обработчики callback'ов
    application.add_handler(payment_callback_handler)


__all__ = [
    "start_handler",
    "payment_handler",
    "payment_callback_handler", 
    "admin_handler",
    "callback_query_handler",
    "text_message_handler",
    "register_handlers"
]
