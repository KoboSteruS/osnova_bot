"""
Тестовый скрипт для проверки структуры проекта.

Проверяет импорты и базовую функциональность без запуска бота.
"""

import sys
import os
from pathlib import Path

# Устанавливаем тестовые переменные окружения
os.environ.update({
    "TELEGRAM_BOT_TOKEN": "test_token",
    "TELEGRAM_GROUP_ID": "-1001234567890",
    "DATABASE_URL": "postgresql+asyncpg://test:test@localhost:5432/test",
    "FREECASSA_SHOP_ID": "test_shop",
    "FREECASSA_SECRET_KEY": "test_secret",
    "FREECASSA_API_KEY": "test_api_key",
    "SECRET_KEY": "test_secret_key_for_jwt_here_make_it_long_and_random",
    "DEBUG": "false",
    "LOG_LEVEL": "INFO",
    "PAYMENT_AMOUNT": "1000.0",
    "PAYMENT_CURRENCY": "RUB"
})

def test_project_structure():
    """Тестирование структуры проекта."""
    print("\n🔍 Тестирование структуры проекта...")
    
    required_files = [
        "app/__init__.py",
        "app/core/__init__.py",
        "app/core/config.py",
        "app/core/database.py",
        "app/core/exceptions.py",
        "app/models/__init__.py",
        "app/models/base.py",
        "app/models/user.py",
        "app/models/payment.py",
        "app/schemas/__init__.py",
        "app/schemas/user.py",
        "app/schemas/payment.py",
        "app/services/__init__.py",
        "app/services/user_service.py",
        "app/services/payment_service.py",
        "app/services/telegram_service.py",
        "app/bot/__init__.py",
        "app/bot/bot.py",
        "app/bot/handlers/__init__.py",
        "app/bot/handlers/start.py",
        "app/bot/handlers/payment.py",
        "app/bot/handlers/admin.py",
        "app/bot/keyboards/__init__.py",
        "app/bot/keyboards/main.py",
        "main.py",
        "requirements.txt",
        "README.md",
        "env.example",
        ".gitignore"
    ]
    
    missing_files = []
    for file_path in required_files:
        if not Path(file_path).exists():
            missing_files.append(file_path)
        else:
            print(f"✅ {file_path} - OK")
    
    if missing_files:
        print(f"\n❌ Отсутствующие файлы: {missing_files}")
        return False
    else:
        print("\n🎉 Все файлы проекта присутствуют!")
        return True


def test_config():
    """Тестирование конфигурации."""
    print("\n🔍 Тестирование конфигурации...")
    
    try:
        # Создаем настройки напрямую
        from app.core.config import Settings
        
        settings = Settings(
            telegram_bot_token="test_token",
            telegram_group_id=-1001234567890,
            database_url="postgresql+asyncpg://test:test@localhost:5432/test",
            freekassa_shop_id="test_shop",
            freekassa_secret_key="test_secret",
            freekassa_api_key="test_api_key",
            secret_key="test_secret_key_for_jwt_here_make_it_long_and_random",
            debug=False,
            log_level="INFO",
            payment_amount=1000.0,
            payment_currency="RUB"
        )
        
        # Проверяем основные настройки
        assert settings.telegram_bot_token == "test_token"
        assert settings.telegram_group_id == -1001234567890
        assert settings.database_url == "postgresql+asyncpg://test:test@localhost:5432/test"
        assert settings.freekassa_shop_id == "test_shop"
        assert settings.payment_amount == 1000.0
        assert settings.payment_currency == "RUB"
        assert settings.debug is False
        assert settings.log_level == "INFO"
        
        print("✅ Все настройки загружены корректно!")
        return True
        
    except Exception as e:
        print(f"❌ Ошибка конфигурации: {e}")
        return False


def test_imports():
    """Тестирование импортов."""
    print("\n🔍 Тестирование импортов...")
    
    try:
        # Тестируем основные модули
        from app.core.config import Settings
        print("✅ app.core.config - OK")
        
        from app.core.database import Base, get_database
        print("✅ app.core.database - OK")
        
        from app.core.exceptions import UserException, PaymentException
        print("✅ app.core.exceptions - OK")
        
        from app.models import User, Payment, UserStatus, PaymentStatus
        print("✅ app.models - OK")
        
        from app.schemas import UserCreate, PaymentCreate
        print("✅ app.schemas - OK")
        
        from app.services import UserService, PaymentService, TelegramService
        print("✅ app.services - OK")
        
        from app.bot import TelegramBot
        print("✅ app.bot - OK")
        
        from app.bot.keyboards import get_main_keyboard
        print("✅ app.bot.keyboards - OK")
        
        print("\n🎉 Все импорты работают корректно!")
        return True
        
    except Exception as e:
        print(f"❌ Ошибка импорта: {e}")
        return False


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
            last_name="User"
        )
        print("✅ Создание модели User - OK")
        
        # Тестируем создание платежа
        payment = Payment(
            user_id=str(user.id),
            amount=1000.0,
            currency="RUB",
            description="Test payment"
        )
        print("✅ Создание модели Payment - OK")
        
        # Тестируем enum'ы
        assert UserStatus.ACTIVE == "active"
        assert PaymentStatus.PENDING == "pending"
        print("✅ Enum'ы - OK")
        
        print("🎉 Все модели работают корректно!")
        return True
        
    except Exception as e:
        print(f"❌ Ошибка моделей: {e}")
        return False


def test_schemas():
    """Тестирование схем."""
    print("\n🔍 Тестирование схем...")
    
    try:
        from app.schemas import UserCreate, PaymentCreate
        
        # Тестируем создание схемы пользователя
        user_data = UserCreate(
            telegram_id=123456789,
            username="test_user",
            first_name="Test",
            last_name="User"
        )
        print("✅ Создание схемы UserCreate - OK")
        
        # Тестируем создание схемы платежа
        payment_data = PaymentCreate(
            user_id="test-user-id",
            amount=1000.0,
            currency="RUB",
            description="Test payment"
        )
        print("✅ Создание схемы PaymentCreate - OK")
        
        print("🎉 Все схемы работают корректно!")
        return True
        
    except Exception as e:
        print(f"❌ Ошибка схем: {e}")
        return False


def main():
    """Основная функция тестирования."""
    print("🚀 Тестирование структуры проекта OsnovaPutiBot")
    print("=" * 50)
    
    tests = [
        test_project_structure,
        test_config,
        test_imports,
        test_models,
        test_schemas
    ]
    
    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"❌ Критическая ошибка в тесте {test.__name__}: {e}")
            results.append(False)
    
    print("\n" + "=" * 50)
    print("📊 Результаты тестирования:")
    
    passed = sum(results)
    total = len(results)
    
    print(f"✅ Пройдено: {passed}/{total}")
    print(f"❌ Провалено: {total - passed}/{total}")
    
    if passed == total:
        print("\n🎉 Все тесты пройдены! Проект готов к работе.")
        print("\n📝 Следующие шаги:")
        print("1. Создайте файл .env с настройками")
        print("2. Настройте базу данных PostgreSQL")
        print("3. Получите токен бота у @BotFather")
        print("4. Настройте FreeKassa")
        print("5. Запустите бота командой: python main.py")
    else:
        print("\n⚠️  Некоторые тесты провалены. Проверьте структуру проекта.")
    
    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
