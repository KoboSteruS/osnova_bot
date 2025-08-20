"""
Основные клавиатуры бота.

Содержит функции для создания inline клавиатур с улучшенным UX.
"""

from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def get_main_menu_keyboard() -> InlineKeyboardMarkup:
    """
    Создание основного меню.
    
    Returns:
        InlineKeyboardMarkup: Основное меню
    """
    keyboard = [
        [InlineKeyboardButton("✅ Проверить подписку", callback_data="check_subscription")],
        [InlineKeyboardButton("💳 Выбрать тариф", callback_data="choose_tariff")],
        [InlineKeyboardButton("📘 О клубе", callback_data="about_club")],
        [InlineKeyboardButton("📊 Мой прогресс", callback_data="my_progress")],
        [InlineKeyboardButton("🎯 Моя цель", callback_data="my_goal")]
    ]
    
    return InlineKeyboardMarkup(keyboard)


def get_subscription_keyboard() -> InlineKeyboardMarkup:
    """
    Создание клавиатуры для проверки подписки.
    
    Returns:
        InlineKeyboardMarkup: Клавиатура проверки подписки
    """
    keyboard = [
        [InlineKeyboardButton("🔄 Проверить снова", callback_data="check_subscription")],
        [InlineKeyboardButton("← Главное меню", callback_data="main_menu")]
    ]
    
    return InlineKeyboardMarkup(keyboard)


def get_tariff_keyboard() -> InlineKeyboardMarkup:
    """
    Создание клавиатуры выбора тарифа.
    
    Returns:
        InlineKeyboardMarkup: Клавиатура тарифов
    """
    keyboard = [
        [InlineKeyboardButton("📅 1 месяц — 1000 руб.", callback_data="pay_1_month")],
        [InlineKeyboardButton("📅 3 месяца — 2700 руб.", callback_data="pay_3_months")],
        [InlineKeyboardButton("📅 Год — 9000 руб.", callback_data="pay_subscription")],
        [InlineKeyboardButton("← Главное меню", callback_data="main_menu")]
    ]
    
    return InlineKeyboardMarkup(keyboard)


def get_report_keyboard() -> InlineKeyboardMarkup:
    """
    Создание клавиатуры для отчетов.
    
    Returns:
        InlineKeyboardMarkup: Клавиатура отчетов
    """
    keyboard = [
        [InlineKeyboardButton("📝 Отчёт отправлен", callback_data="report_sent")],
        [InlineKeyboardButton("🧩 Не готов делиться", callback_data="report_skipped")]
    ]
    
    return InlineKeyboardMarkup(keyboard)


def get_progress_keyboard() -> InlineKeyboardMarkup:
    """
    Создание клавиатуры прогресса.
    
    Returns:
        InlineKeyboardMarkup: Клавиатура прогресса
    """
    keyboard = [
        [InlineKeyboardButton("📈 Отчеты за неделю", callback_data="reports_week")],
        [InlineKeyboardButton("🎯 Мои цели", callback_data="my_goals")],
        [InlineKeyboardButton("📊 Общая статистика", callback_data="my_stats")],
        [InlineKeyboardButton("← Главное меню", callback_data="main_menu")]
    ]
    
    return InlineKeyboardMarkup(keyboard)


def get_club_info_keyboard() -> InlineKeyboardMarkup:
    """
    Создание клавиатуры информации о клубе.
    
    Returns:
        InlineKeyboardMarkup: Клавиатура информации о клубе
    """
    keyboard = [
        [InlineKeyboardButton("✅ Проверить подписку", callback_data="check_subscription")],
        [InlineKeyboardButton("💳 Выбрать тариф", callback_data="choose_tariff")],
        [InlineKeyboardButton("← Главное меню", callback_data="main_menu")]
    ]
    
    return InlineKeyboardMarkup(keyboard)


def get_admin_keyboard() -> InlineKeyboardMarkup:
    """
    Создание админской клавиатуры.
    
    Returns:
        InlineKeyboardMarkup: Админская клавиатура
    """
    keyboard = [
        [InlineKeyboardButton("👥 Пользователи", callback_data="admin_users")],
        [InlineKeyboardButton("💰 Платежи", callback_data="admin_payments")],
        [InlineKeyboardButton("📊 Статистика", callback_data="admin_stats")],
        [InlineKeyboardButton("⚙️ Настройки", callback_data="admin_settings")],
        [InlineKeyboardButton("← Главное меню", callback_data="main_menu")]
    ]
    
    return InlineKeyboardMarkup(keyboard)


def get_confirmation_keyboard(confirm_data: str, cancel_data: str = "main_menu") -> InlineKeyboardMarkup:
    """
    Создание клавиатуры подтверждения.
    
    Args:
        confirm_data: Callback data для подтверждения
        cancel_data: Callback data для отмены
        
    Returns:
        InlineKeyboardMarkup: Клавиатура подтверждения
    """
    keyboard = [
        [
            InlineKeyboardButton("✅ Подтвердить", callback_data=confirm_data),
            InlineKeyboardButton("❌ Отменить", callback_data=cancel_data)
        ]
    ]
    
    return InlineKeyboardMarkup(keyboard)


def get_back_keyboard(back_data: str = "main_menu") -> InlineKeyboardMarkup:
    """
    Создание клавиатуры с кнопкой "Назад".
    
    Args:
        back_data: Callback data для кнопки "Назад"
        
    Returns:
        InlineKeyboardMarkup: Клавиатура с кнопкой "Назад"
    """
    keyboard = [
        [InlineKeyboardButton("← Главное меню", callback_data=back_data)]
    ]
    
    return InlineKeyboardMarkup(keyboard)


# Для обратной совместимости
get_main_keyboard = get_main_menu_keyboard
get_payment_keyboard = get_tariff_keyboard
get_success_keyboard = get_back_keyboard
get_error_keyboard = get_back_keyboard