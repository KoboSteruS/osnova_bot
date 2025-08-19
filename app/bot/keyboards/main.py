"""
Основные клавиатуры бота.

Содержит функции для создания inline клавиатур.
"""

from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def get_main_keyboard() -> InlineKeyboardMarkup:
    """
    Основная клавиатура бота.
    
    Returns:
        InlineKeyboardMarkup: Клавиатура с основными кнопками
    """
    keyboard = [
        [
            InlineKeyboardButton("💳 Оплатить", callback_data="start_payment"),
            InlineKeyboardButton("ℹ️ Информация", callback_data="info")
        ],
        [
            InlineKeyboardButton("📞 Поддержка", callback_data="support"),
            InlineKeyboardButton("📊 Статистика", callback_data="stats")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)


def get_payment_keyboard(payment_url: str) -> InlineKeyboardMarkup:
    """
    Клавиатура для оплаты.
    
    Args:
        payment_url: URL для оплаты
        
    Returns:
        InlineKeyboardMarkup: Клавиатура с кнопками оплаты
    """
    keyboard = [
        [
            InlineKeyboardButton("💳 Перейти к оплате", url=payment_url),
            InlineKeyboardButton("🔄 Проверить статус", callback_data="check_payment")
        ],
        [
            InlineKeyboardButton("❌ Отменить", callback_data="cancel_payment"),
            InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)


def get_admin_keyboard() -> InlineKeyboardMarkup:
    """
    Административная клавиатура.
    
    Returns:
        InlineKeyboardMarkup: Клавиатура с административными функциями
    """
    keyboard = [
        [
            InlineKeyboardButton("📊 Статистика", callback_data="admin_stats"),
            InlineKeyboardButton("👥 Пользователи", callback_data="admin_users")
        ],
        [
            InlineKeyboardButton("💳 Платежи", callback_data="admin_payments"),
            InlineKeyboardButton("⚙️ Настройки", callback_data="admin_settings")
        ],
        [
            InlineKeyboardButton("➕ Добавить пользователя", callback_data="admin_add_user"),
            InlineKeyboardButton("➖ Удалить пользователя", callback_data="admin_remove_user")
        ],
        [
            InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)


def get_success_keyboard() -> InlineKeyboardMarkup:
    """
    Клавиатура для успешной оплаты.
    
    Returns:
        InlineKeyboardMarkup: Клавиатура после успешной оплаты
    """
    keyboard = [
        [
            InlineKeyboardButton("🎉 Перейти в группу", callback_data="join_group"),
            InlineKeyboardButton("📞 Поддержка", callback_data="support")
        ],
        [
            InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)


def get_error_keyboard() -> InlineKeyboardMarkup:
    """
    Клавиатура для ошибок.
    
    Returns:
        InlineKeyboardMarkup: Клавиатура при ошибках
    """
    keyboard = [
        [
            InlineKeyboardButton("🔄 Попробовать снова", callback_data="start_payment"),
            InlineKeyboardButton("📞 Поддержка", callback_data="support")
        ],
        [
            InlineKeyboardButton("🏠 Главное меню", callback_data="main_menu")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)
