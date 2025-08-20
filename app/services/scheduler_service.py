"""
Сервис планировщика задач.

Содержит логику планирования и выполнения автоматических задач.
"""

from datetime import datetime, timedelta
from typing import List
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
from telegram import Bot
from sqlalchemy.ext.asyncio import AsyncSession
from loguru import logger

from app.core.config import settings
from app.core.database import get_database
from app.services.report_service import ReportService
from app.services.goal_service import GoalService
from app.services.telegram_service import TelegramService


class SchedulerService:
    """Сервис планировщика задач."""
    
    def __init__(self, bot: Bot):
        """
        Инициализация сервиса.
        
        Args:
            bot: Экземпляр Telegram бота
        """
        self.bot = bot
        self.scheduler = AsyncIOScheduler()
        self._setup_jobs()
    
    def _setup_jobs(self) -> None:
        """Настройка планируемых задач."""
        try:
            # Ежедневное напоминание об отчете в 21:00
            self.scheduler.add_job(
                self.send_daily_report_reminders,
                CronTrigger(
                    hour=settings.report_time_hour,
                    minute=settings.report_time_minute
                ),
                id='daily_report_reminders',
                name='Ежедневные напоминания об отчетах'
            )
            
            # Еженедельное напоминание о постановке цели (воскресенье в 10:00)
            self.scheduler.add_job(
                self.send_weekly_goal_reminders,
                CronTrigger(
                    day_of_week=settings.goal_day_of_week,
                    hour=10,
                    minute=0
                ),
                id='weekly_goal_reminders',
                name='Еженедельные напоминания о целях'
            )
            
            # Еженедельный анализ активности (воскресенье в 22:00)
            self.scheduler.add_job(
                self.send_weekly_activity_analysis,
                CronTrigger(
                    day_of_week=settings.analytics_day_of_week,
                    hour=22,
                    minute=0
                ),
                id='weekly_activity_analysis',
                name='Еженедельный анализ активности'
            )
            
            # Отметка пропущенных отчетов (каждый день в 6:00)
            self.scheduler.add_job(
                self.mark_missed_reports,
                CronTrigger(hour=6, minute=0),
                id='mark_missed_reports',
                name='Отметка пропущенных отчетов'
            )
            
            # Напоминание о продлении подписки (каждый день в 12:00)
            self.scheduler.add_job(
                self.send_subscription_reminders,
                CronTrigger(hour=12, minute=0),
                id='subscription_reminders',
                name='Напоминания о продлении подписки'
            )
            
            logger.info("Планировщик задач настроен")
            
        except Exception as e:
            logger.error(f"Ошибка настройки планировщика: {e}")
    
    async def send_daily_report_reminders(self) -> None:
        """Отправка ежедневных напоминаний об отчетах."""
        try:
            logger.info("Начинаем отправку напоминаний об отчетах")
            
            async for session in get_database():
                report_service = ReportService(session)
                telegram_service = TelegramService(self.bot)
                
                # Получаем пользователей для напоминания
                users = await report_service.get_users_for_report_reminder()
                
                count = 0
                for user in users:
                    try:
                        # Создаем запрос на отчет
                        today = datetime.now()
                        await report_service.create_report_request(user.id, today)
                        
                        # Отправляем напоминание
                        success = await telegram_service.send_report_reminder(user.telegram_id)
                        if success:
                            count += 1
                        
                    except Exception as e:
                        logger.error(f"Ошибка отправки напоминания пользователю {user.telegram_id}: {e}")
                
                logger.info(f"Отправлено {count} напоминаний об отчетах")
                
        except Exception as e:
            logger.error(f"Ошибка при отправке напоминаний об отчетах: {e}")
    
    async def send_weekly_goal_reminders(self) -> None:
        """Отправка еженедельных напоминаний о постановке целей."""
        try:
            logger.info("Начинаем отправку напоминаний о целях")
            
            async for session in get_database():
                goal_service = GoalService(session)
                telegram_service = TelegramService(self.bot)
                
                # Получаем пользователей для напоминания
                users = await goal_service.get_users_for_goal_reminder()
                
                count = 0
                for user in users:
                    try:
                        # Создаем запрос на цель
                        today = datetime.now()
                        await goal_service.create_goal_request(user.id, today)
                        
                        # Отправляем напоминание
                        success = await telegram_service.send_goal_reminder(user.telegram_id)
                        if success:
                            count += 1
                        
                    except Exception as e:
                        logger.error(f"Ошибка отправки напоминания о цели пользователю {user.telegram_id}: {e}")
                
                logger.info(f"Отправлено {count} напоминаний о целях")
                
        except Exception as e:
            logger.error(f"Ошибка при отправке напоминаний о целях: {e}")
    
    async def send_weekly_activity_analysis(self) -> None:
        """Отправка еженедельного анализа активности."""
        try:
            logger.info("Начинаем анализ активности")
            
            async for session in get_database():
                report_service = ReportService(session)
                telegram_service = TelegramService(self.bot)
                
                # Получаем статистику за прошедшую неделю
                week_start = datetime.now() - timedelta(days=7)
                stats = await report_service.get_weekly_activity_stats(week_start)
                
                # Отправляем отчет админу
                await telegram_service.send_admin_activity_report(stats)
                
                # Отправляем публичный отчет в группу
                await telegram_service.send_public_activity_report(stats)
                
                logger.info("Анализ активности завершен")
                
        except Exception as e:
            logger.error(f"Ошибка при анализе активности: {e}")
    
    async def mark_missed_reports(self) -> None:
        """Отметка пропущенных отчетов."""
        try:
            logger.info("Отмечаем пропущенные отчеты")
            
            async for session in get_database():
                report_service = ReportService(session)
                
                # Отмечаем как пропущенные отчеты старше 24 часов
                cutoff_date = datetime.now() - timedelta(hours=24)
                missed_count = await report_service.mark_missed_reports(cutoff_date)
                
                if missed_count > 0:
                    logger.info(f"Отмечено {missed_count} пропущенных отчетов")
                
        except Exception as e:
            logger.error(f"Ошибка при отметке пропущенных отчетов: {e}")
    
    async def send_subscription_reminders(self) -> None:
        """Отправка напоминаний о продлении подписки."""
        try:
            logger.info("Проверяем истекающие подписки")
            
            async for session in get_database():
                telegram_service = TelegramService(self.bot)
                
                # Находим пользователей с подпиской, истекающей через 3 дня
                from sqlalchemy import select, and_
                from app.models import User
                
                today = datetime.now().date()
                reminder_date = today + timedelta(days=3)
                
                stmt = select(User).where(
                    and_(
                        User.subscription_until.isnot(None),
                        User.subscription_until.cast(
                            User.subscription_until.type.python_type
                        ).between(
                            datetime.combine(reminder_date, datetime.min.time()),
                            datetime.combine(reminder_date, datetime.max.time())
                        )
                    )
                )
                
                result = await session.execute(stmt)
                users_to_remind = result.scalars().all()
                
                count = 0
                for user in users_to_remind:
                    try:
                        success = await telegram_service.send_subscription_renewal_reminder(
                            user.telegram_id,
                            user.subscription_days_left
                        )
                        if success:
                            count += 1
                        
                    except Exception as e:
                        logger.error(f"Ошибка отправки напоминания о подписке пользователю {user.telegram_id}: {e}")
                
                if count > 0:
                    logger.info(f"Отправлено {count} напоминаний о продлении подписки")
                
        except Exception as e:
            logger.error(f"Ошибка при отправке напоминаний о подписке: {e}")
    
    def start(self) -> None:
        """Запуск планировщика."""
        try:
            self.scheduler.start()
            logger.info("Планировщик задач запущен")
        except Exception as e:
            logger.error(f"Ошибка запуска планировщика: {e}")
    
    def stop(self) -> None:
        """Остановка планировщика."""
        try:
            self.scheduler.shutdown()
            logger.info("Планировщик задач остановлен")
        except Exception as e:
            logger.error(f"Ошибка остановки планировщика: {e}")
    
    def get_jobs_status(self) -> List[dict]:
        """
        Получение статуса всех задач.
        
        Returns:
            List[dict]: Список информации о задачах
        """
        jobs_info = []
        for job in self.scheduler.get_jobs():
            jobs_info.append({
                'id': job.id,
                'name': job.name,
                'next_run': job.next_run_time.isoformat() if job.next_run_time else None,
                'trigger': str(job.trigger)
            })
        return jobs_info
