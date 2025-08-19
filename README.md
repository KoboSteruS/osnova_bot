# OsnovaPutiBot - Telegram бот для приема платежей

Профессиональный Telegram бот для приема платежей через FreeKassa и управления участниками группы.

## Возможности

- ✅ Прием платежей через FreeKassa
- ✅ Автоматическое добавление участников в группу после оплаты
- ✅ Управление базой данных участников
- ✅ Безопасная обработка платежей
- ✅ Логирование всех операций
- ✅ Модульная архитектура

## Быстрый старт

### Вариант 1: Быстрое тестирование (SQLite)

1. **Клонируйте репозиторий:**
   ```bash
   git clone <repository-url>
   cd OsnovaPutiBot
   ```

2. **Установите зависимости:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Запустите тест структуры проекта:**
   ```bash
   python test_project.py
   ```

4. **Запустите бота для тестирования:**
   ```bash
   # Windows
   run_bot_test.bat
   
   # Linux/Mac
   python main.py
   ```

### Вариант 2: Полная настройка (PostgreSQL)

1. **Клонируйте репозиторий:**
   ```bash
   git clone <repository-url>
   cd OsnovaPutiBot
   ```

2. **Создайте виртуальное окружение:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   # или
   venv\Scripts\activate     # Windows
   ```

3. **Установите зависимости:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Настройте переменные окружения:**
   ```bash
   cp env.example .env
   # Отредактируйте .env файл с вашими настройками
   ```

5. **Настройте базу данных PostgreSQL:**
   ```bash
   # Создайте базу данных
   createdb osnovaputibot
   
   # Инициализируйте миграции
   alembic upgrade head
   ```

6. **Запустите бота:**
   ```bash
   python main.py
   ```

## Установка и настройка

### 1. Клонирование репозитория
```bash
git clone <repository-url>
cd OsnovaPutiBot
```

### 2. Создание виртуального окружения
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

### 3. Установка зависимостей
```bash
pip install -r requirements.txt
```

### 4. Настройка переменных окружения
Создайте файл `.env` в корне проекта:
```env
# Telegram Bot
TELEGRAM_BOT_TOKEN=your_bot_token_here
TELEGRAM_GROUP_ID=your_group_id_here

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/osnovaputi_bot

# FreeKassa
FREECASSA_SHOP_ID=your_shop_id
FREECASSA_SECRET_KEY=your_secret_key
FREECASSA_API_KEY=your_api_key

# Security
SECRET_KEY=your_secret_key_for_jwt
```

### 5. Настройка базы данных
```bash
# Создание миграций
alembic revision --autogenerate -m "Initial migration"

# Применение миграций
alembic upgrade head
```

### 6. Запуск бота
```bash
python main.py
```

## Структура проекта

```
OsnovaPutiBot/
├── app/
│   ├── __init__.py
│   ├── bot/
│   │   ├── __init__.py
│   │   ├── handlers/
│   │   │   ├── __init__.py
│   │   │   ├── start.py
│   │   │   ├── payment.py
│   │   │   └── admin.py
│   │   ├── keyboards/
│   │   │   ├── __init__.py
│   │   │   └── main.py
│   │   └── bot.py
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py
│   │   ├── database.py
│   │   └── exceptions.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── user.py
│   │   └── payment.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── payment_service.py
│   │   ├── user_service.py
│   │   └── telegram_service.py
│   └── schemas/
│       ├── __init__.py
│       ├── user.py
│       └── payment.py
├── alembic/
├── tests/
├── .env.example
├── requirements.txt
├── main.py
└── README.md
```

## API Endpoints

### Платежи
- `POST /api/payments/create` - Создание платежа
- `POST /api/payments/webhook` - Webhook от FreeKassa
- `GET /api/payments/{payment_id}` - Получение информации о платеже

### Пользователи
- `GET /api/users/{user_id}` - Получение информации о пользователе
- `GET /api/users/` - Список всех пользователей

## Тестирование

```bash
# Запуск всех тестов
pytest

# Запуск с покрытием
pytest --cov=app

# Запуск конкретного теста
pytest tests/test_payment_service.py
```

## Разработка

### Форматирование кода
```bash
# Форматирование с black
black app/

# Сортировка импортов
isort app/

# Проверка стиля
flake8 app/
```

## Безопасность

- Все платежи проверяются через FreeKassa API
- Используется JWT для авторизации
- Пароли хешируются с использованием bcrypt
- Все операции логируются

## Масштабирование

Архитектура позволяет легко масштабировать бота:
- Горизонтальное масштабирование через Redis
- Кэширование с помощью Redis
- Микросервисная архитектура
- Балансировка нагрузки

## Лицензия

MIT License
