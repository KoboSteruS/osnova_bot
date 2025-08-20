"""
Клавиатуры бота.

Содержит все типы клавиатур для взаимодействия с пользователем.
"""

from .main import (
    get_main_menu_keyboard,
    get_subscription_keyboard,
    get_tariff_keyboard,
    get_report_keyboard,
    get_progress_keyboard,
    get_club_info_keyboard,
    get_admin_keyboard,
    get_confirmation_keyboard,
    get_back_keyboard,
    # Для обратной совместимости
    get_main_keyboard,
    get_payment_keyboard,
    get_success_keyboard,
    get_error_keyboard
)

from .reply import (
    get_main_keyboard as get_reply_keyboard,
    get_admin_keyboard as get_admin_reply_keyboard,
    remove_keyboard
)

__all__ = [
    # Inline клавиатуры
    "get_main_menu_keyboard",
    "get_subscription_keyboard",
    "get_tariff_keyboard",
    "get_report_keyboard",
    "get_progress_keyboard",
    "get_club_info_keyboard",
    "get_admin_keyboard",
    "get_confirmation_keyboard",
    "get_back_keyboard",
    # Для обратной совместимости
    "get_main_keyboard",
    "get_payment_keyboard",
    "get_success_keyboard",
    "get_error_keyboard",
    # Reply клавиатуры
    "get_reply_keyboard",
    "get_admin_reply_keyboard", 
    "remove_keyboard"
]