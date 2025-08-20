# 🚀 Быстрый запуск бота «ОСНОВА ПУТИ»

## Минимальная настройка для тестирования

### 1. Создайте .env файл
```bash
# Telegram Bot (обязательно заполнить!)
TELEGRAM_BOT_TOKEN=ваш_токен_от_BotFather
TELEGRAM_GROUP_ID=-1001234567890
TELEGRAM_CHANNEL_ID=-1001234567891

# Database (для тестирования)
DATABASE_URL=sqlite+aiosqlite:///./test.db

# Остальные поля можно оставить по умолчанию
SECRET_KEY=test_secret_key
DEBUG=true
LOG_LEVEL=INFO
```

### 2. Установите зависимости
```bash
pip install -r requirements.txt
```

### 3. Запустите бота
```bash
python run_bot.py
```

## 🧪 Что можно протестировать

### ✅ Работает сейчас:
- `/start` - Приветствие и главное меню
- ✅ Проверка подписки на канал (нужен настоящий канал)
- 📝 Ежедневные отчеты (текстовые сообщения)
- 🎯 Еженедельные цели (текстовые сообщения)
- 📊 Планировщик задач (в фоне)

### 🚧 Временно отключено:
- 💳 Оплата (показывает сообщение о том, что в разработке)
- 🔗 Реальные платежные системы

## 📋 Что нужно настроить для продакшена

1. **Получить токен бота** от @BotFather
2. **Использовать канал [@osnovaputi](https://t.me/osnovaputi)** или создать свой
3. **Создать группу** для участников и получить её ID  
4. **Настроить PostgreSQL** (вместо SQLite)
5. **Добавить бота как админа** в канал и группу
6. **Настроить платежную систему** (когда будет готова)

## 🔧 Полезные команды

```bash
# Проверка импортов
python -c "from app.models import User, Report, Goal; print('✅ OK')"

# Проверка сервисов  
python -c "from app.services import ReportService, GoalService; print('✅ OK')"

# Проверка конфигурации
python -c "from app.core.config import settings; print(f'Debug: {settings.debug}')"
```

## 💡 Полезные ссылки

- [Создание бота](https://t.me/BotFather)
- [Получение ID канала/группы](https://gist.github.com/MrArashAzizi/6ee69a85e66b21c7e75d0b0d689b41f5)
- [Документация python-telegram-bot](https://docs.python-telegram-bot.org/)

---

**Готово к тестированию!** 🎉  
Бот имеет все основные функции согласно ТЗ, кроме реальных платежей.