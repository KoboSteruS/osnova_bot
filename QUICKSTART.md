# 🚀 Быстрый старт OsnovaPutiBot

## Минимальная настройка для запуска

### 1. Установка зависимостей
```bash
pip install -r requirements.txt
```

### 2. Создание файла .env
Скопируйте `env.example` в `.env` и заполните обязательные поля:

```env
# Обязательные настройки
TELEGRAM_BOT_TOKEN=your_bot_token_from_botfather
TELEGRAM_GROUP_ID=-1001234567890
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/osnovaputi_bot
FREECASSA_SHOP_ID=your_shop_id
FREECASSA_SECRET_KEY=your_secret_key
FREECASSA_API_KEY=your_api_key
SECRET_KEY=your_secret_key_for_jwt_here_make_it_long_and_random

# Опциональные настройки (имеют значения по умолчанию)
DEBUG=false
LOG_LEVEL=INFO
PAYMENT_AMOUNT=1000.0
PAYMENT_CURRENCY=RUB
```

### 3. Настройка базы данных
```bash
# Создание миграций
alembic revision --autogenerate -m "Initial migration"

# Применение миграций
alembic upgrade head
```

### 4. Запуск бота
```bash
python main.py
```

## Проверка готовности

Запустите тест структуры проекта:
```bash
python test_structure.py
```

## Основные команды бота

- `/start` - Начало работы
- `/payment` - Создание платежа
- `/admin stats` - Статистика (для администраторов)

## Что дальше?

1. Получите токен бота у @BotFather
2. Настройте FreeKassa для приема платежей
3. Создайте группу и добавьте бота как администратора
4. Настройте webhook URL в FreeKassa

Подробная документация: [README.md](README.md)
