@echo off
REM Установка переменных окружения для тестирования
set TELEGRAM_BOT_TOKEN=test_token
set TELEGRAM_GROUP_ID=-1001234567890
set DATABASE_URL=postgresql+asyncpg://test:test@localhost:5432/test
set FREEKASSA_SHOP_ID=test
set FREEKASSA_SECRET_KEY=test
set FREEKASSA_API_KEY=test
set FREEKASSA_WEBHOOK_URL=http://localhost:8000/webhook/freekassa
set SECRET_KEY=test_secret_key_for_testing
set DEBUG=true
set LOG_LEVEL=INFO
set PAYMENT_AMOUNT=1000
set PAYMENT_CURRENCY=RUB
set PAYMENT_DESCRIPTION=Доступ к группе OsnovaPuti

REM Запуск бота
python main.py
