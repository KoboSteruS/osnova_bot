"""
Обработчики команд бота.

Содержит все обработчики для команд и callback'ов бота.
"""

from .start import start_handler
from .payment import payment_handler, payment_callback_handler
from .admin import admin_handler

__all__ = [
    "start_handler",
    "payment_handler",
    "payment_callback_handler", 
    "admin_handler"
]
