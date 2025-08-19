"""
Telegram бот.

Содержит основную логику бота и обработчики команд.
"""

from .bot import TelegramBot
from .handlers import register_handlers

__all__ = [
    "TelegramBot",
    "register_handlers"
]
