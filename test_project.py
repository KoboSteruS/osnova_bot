#!/usr/bin/env python3
"""
Тестирование структуры проекта.

Проверяет импорты и базовую функциональность без запуска бота.
"""

import os
import sys
from dotenv import load_dotenv

# Устанавливаем тестовые переменные окружения
os.environ.update({
    'TELEGRAM_BOT_TOKEN': 'test_token',
    'TELEGRAM_GROUP_ID': '-1001234567890',
    'DATABASE_URL': 'sqlite+aiosqlite:///./test_project.db',
    'FREEKASSA_SHOP_ID': 'test',
    'FREEKASSA_SECRET_KEY': 'test',
    'FREEKASSA_API_KEY': 'test',
    'FREEKASSA_WEBHOOK_URL': 'http://localhost:8000/webhook/freekassa',
    'SECRET_KEY': 'test_secret_key_for_testing',
    'DEBUG': 'true',
    'LOG_LEVEL': 'INFO',
    'PAYMENT_AMOUNT': '1000',
    'PAYMENT_CURRENCY': 'RUB',
    'PAYMENT_DESCRIPTION': 'Доступ к группе OsnovaPuti'
})

# Загружаем переменные окружения
load_dotenv()


def test_imports():
    """Тестирование импортов."""
    print("🔍 Тестирование импортов...")
    
    try:
        from app.core.config import settings
        print("✅ Конфигурация загружена успешно")
        print(f"   - Debug режим: {settings.debug}")
        print(f"   - Уровень логирования: {settings.log_level}")
        print(f"   - Сумма платежа: {settings.payment_amount}")
    except Exception as e:
        print(f"❌ Ошибка загрузки конфигурации: {e}")
        return False
    
    try:
        from app.models import User, Payment, UserStatus, PaymentStatus
        print("✅ Модели базы данных импортированы успешно")
    except Exception as e:
        print(f"❌ Ошибка импорта моделей: {e}")
        return False
    
    try:
        from app.schemas import UserCreate, PaymentCreate, FreeKassaWebhook
        print("✅ Схемы данных импортированы успешно")
    except Exception as e:
        print(f"❌ Ошибка импорта схем: {e}")
        return False
    
    try:
        from app.services import UserService, PaymentService, TelegramService
        print("✅ Сервисы импортированы успешно")
    except Exception as e:
        print(f"❌ Ошибка импорта сервисов: {e}")
        return False
    
    try:
        from app.bot import TelegramBot
        print("✅ Telegram бот импортирован успешно")
    except Exception as e:
        print(f"❌ Ошибка импорта бота: {e}")
        return False
    
    return True


def test_models():
    """Тестирование моделей."""
    print("\n🔍 Тестирование моделей...")
    
    try:
        from app.models import User, Payment, UserStatus, PaymentStatus
        
        # Тестируем создание пользователя
        user = User(
            telegram_id=123456789,
            username="test_user",
            first_name="Test",
            last_name="User",
            status=UserStatus.PENDING
        )
        print("✅ Модель пользователя создана успешно")
        print(f"   - ID: {user.id}")
        print(f"   - Telegram ID: {user.telegram_id}")
        print(f"   - Статус: {user.status}")
        print(f"   - Полное имя: {user.full_name}")
        print(f"   - Отображаемое имя: {user.display_name}")
        
        # Тестируем создание платежа
        payment = Payment(
            user_id=str(user.id),
            amount=1000.00,
            currency="RUB",
            status=PaymentStatus.PENDING,
            description="Тестовый платеж"
        )
        print("✅ Модель платежа создана успешно")
        print(f"   - ID: {payment.id}")
        print(f"   - Сумма: {payment.amount} {payment.currency}")
        print(f"   - Статус: {payment.status}")
        
    except Exception as e:
        print(f"❌ Ошибка тестирования моделей: {e}")
        return False
    
    return True


def test_schemas():
    """Тестирование схем."""
    print("\n🔍 Тестирование схем...")
    
    try:
        from app.schemas import UserCreate, PaymentCreate, FreeKassaWebhook
        
        # Тестируем схему создания пользователя
        user_data = {
            "telegram_id": 123456789,
            "username": "test_user",
            "first_name": "Test",
            "last_name": "User"
        }
        user_schema = UserCreate(**user_data)
        print("✅ Схема создания пользователя валидна")
        print(f"   - Telegram ID: {user_schema.telegram_id}")
        print(f"   - Имя пользователя: {user_schema.username}")
        
        # Тестируем схему создания платежа
        payment_data = {
            "user_id": "test-user-id",
            "amount": 1000.00,
            "currency": "RUB",
            "description": "Тестовый платеж"
        }
        payment_schema = PaymentCreate(**payment_data)
        print("✅ Схема создания платежа валидна")
        print(f"   - Сумма: {payment_schema.amount} {payment_schema.currency}")
        
        # Тестируем схему webhook FreeKassa
        webhook_data = {
            "shop_id": "test_shop",
            "amount": "1000.00",
            "currency": "RUB",
            "order_id": "test_order_123",
            "payment_id": "test_payment_456",
            "signature": "test_signature",
            "status": "paid"
        }
        webhook_schema = FreeKassaWebhook(**webhook_data)
        print("✅ Схема webhook FreeKassa валидна")
        print(f"   - ID заказа: {webhook_schema.order_id}")
        print(f"   - Статус: {webhook_schema.status}")
        
    except Exception as e:
        print(f"❌ Ошибка тестирования схем: {e}")
        return False
    
    return True


def test_database_connection():
    """Тестирование подключения к базе данных."""
    print("\n🔍 Тестирование подключения к базе данных...")
    
    try:
        import asyncio
        from app.core.database import init_database, close_database
        
        async def test_db():
            await init_database()
            print("✅ База данных инициализирована успешно")
            await close_database()
            print("✅ Соединение с базой данных закрыто")
        
        asyncio.run(test_db())
        
    except Exception as e:
        print(f"❌ Ошибка подключения к базе данных: {e}")
        return False
    
    return True


def main():
    """Основная функция тестирования."""
    print("🚀 Тестирование структуры проекта OsnovaPutiBot")
    print("=" * 50)
    
    tests = [
        ("Импорты", test_imports),
        ("Модели", test_models),
        ("Схемы", test_schemas),
        ("База данных", test_database_connection),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
            else:
                print(f"❌ Тест '{test_name}' не пройден")
        except Exception as e:
            print(f"❌ Критическая ошибка в тесте '{test_name}': {e}")
    
    print("\n" + "=" * 50)
    print(f"📊 Результаты тестирования: {passed}/{total} тестов пройдено")
    
    if passed == total:
        print("🎉 Все тесты пройдены успешно!")
        print("✅ Проект готов к работе")
        return True
    else:
        print("⚠️  Некоторые тесты не пройдены")
        print("🔧 Требуется исправление ошибок")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
