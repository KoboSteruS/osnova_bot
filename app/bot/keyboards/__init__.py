"""
Клавиатуры бота.

Содержит все клавиатуры для Telegram бота.
"""

from .main import get_main_keyboard, get_payment_keyboard, get_admin_keyboard

__all__ = [
    "get_main_keyboard",
    "get_payment_keyboard", 
    "get_admin_keyboard"
]
