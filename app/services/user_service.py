"""
Сервис для работы с пользователями.

Содержит бизнес-логику для управления пользователями.
"""

from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from sqlalchemy.orm import selectinload
from loguru import logger

from app.models.user import User, UserStatus
from app.schemas.user import UserCreate, UserUpdate
from app.core.exceptions import UserException


class UserService:
    """Сервис для работы с пользователями."""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create_user(self, user_data: UserCreate) -> User:
        """
        Создание нового пользователя.
        
        Args:
            user_data: Данные для создания пользователя
            
        Returns:
            User: Созданный пользователь
            
        Raises:
            UserException: Если пользователь уже существует
        """
        try:
            # Проверяем, существует ли пользователь
            existing_user = await self.get_user_by_telegram_id(user_data.telegram_id)
            if existing_user:
                raise UserException(f"Пользователь с Telegram ID {user_data.telegram_id} уже существует")
            
            # Создаем нового пользователя
            user = User(**user_data.dict())
            self.session.add(user)
            await self.session.commit()
            await self.session.refresh(user)
            
            logger.info(f"Создан новый пользователь: {user.telegram_id}")
            return user
            
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Ошибка создания пользователя: {e}")
            raise UserException(f"Не удалось создать пользователя: {e}")
    
    async def get_user_by_id(self, user_id: str) -> Optional[User]:
        """
        Получение пользователя по ID.
        
        Args:
            user_id: ID пользователя
            
        Returns:
            Optional[User]: Пользователь или None
        """
        try:
            result = await self.session.execute(
                select(User).where(User.id == user_id)
            )
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Ошибка получения пользователя по ID {user_id}: {e}")
            return None
    
    async def get_user_by_telegram_id(self, telegram_id: int) -> Optional[User]:
        """
        Получение пользователя по Telegram ID.
        
        Args:
            telegram_id: Telegram ID пользователя
            
        Returns:
            Optional[User]: Пользователь или None
        """
        try:
            result = await self.session.execute(
                select(User).where(User.telegram_id == telegram_id)
            )
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Ошибка получения пользователя по Telegram ID {telegram_id}: {e}")
            return None
    
    async def update_user(self, user_id: str, user_data: UserUpdate) -> Optional[User]:
        """
        Обновление пользователя.
        
        Args:
            user_id: ID пользователя
            user_data: Данные для обновления
            
        Returns:
            Optional[User]: Обновленный пользователь или None
        """
        try:
            # Получаем пользователя
            user = await self.get_user_by_id(user_id)
            if not user:
                raise UserException(f"Пользователь с ID {user_id} не найден")
            
            # Обновляем только переданные поля
            update_data = user_data.dict(exclude_unset=True)
            if update_data:
                await self.session.execute(
                    update(User).where(User.id == user_id).values(**update_data)
                )
                await self.session.commit()
                await self.session.refresh(user)
                
                logger.info(f"Обновлен пользователь: {user_id}")
            
            return user
            
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Ошибка обновления пользователя {user_id}: {e}")
            raise UserException(f"Не удалось обновить пользователя: {e}")
    
    async def get_users(
        self, 
        skip: int = 0, 
        limit: int = 100,
        status: Optional[UserStatus] = None
    ) -> List[User]:
        """
        Получение списка пользователей с пагинацией.
        
        Args:
            skip: Количество записей для пропуска
            limit: Максимальное количество записей
            status: Фильтр по статусу
            
        Returns:
            List[User]: Список пользователей
        """
        try:
            query = select(User)
            
            if status:
                query = query.where(User.status == status)
            
            query = query.offset(skip).limit(limit)
            result = await self.session.execute(query)
            
            return result.scalars().all()
            
        except Exception as e:
            logger.error(f"Ошибка получения списка пользователей: {e}")
            return []
    
    async def add_user_to_group(self, user_id: str) -> bool:
        """
        Добавление пользователя в группу.
        
        Args:
            user_id: ID пользователя
            
        Returns:
            bool: True если успешно добавлен
        """
        try:
            user = await self.get_user_by_id(user_id)
            if not user:
                raise UserException(f"Пользователь с ID {user_id} не найден")
            
            if user.is_in_group:
                logger.warning(f"Пользователь {user_id} уже в группе")
                return True
            
            # Обновляем статус пользователя
            await self.update_user(user_id, UserUpdate(
                status=UserStatus.ACTIVE,
                is_in_group=True
            ))
            
            logger.info(f"Пользователь {user_id} добавлен в группу")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка добавления пользователя {user_id} в группу: {e}")
            return False
    
    async def remove_user_from_group(self, user_id: str) -> bool:
        """
        Удаление пользователя из группы.
        
        Args:
            user_id: ID пользователя
            
        Returns:
            bool: True если успешно удален
        """
        try:
            user = await self.get_user_by_id(user_id)
            if not user:
                raise UserException(f"Пользователь с ID {user_id} не найден")
            
            if not user.is_in_group:
                logger.warning(f"Пользователь {user_id} не в группе")
                return True
            
            # Обновляем статус пользователя
            await self.update_user(user_id, UserUpdate(
                status=UserStatus.INACTIVE,
                is_in_group=False
            ))
            
            logger.info(f"Пользователь {user_id} удален из группы")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка удаления пользователя {user_id} из группы: {e}")
            return False
    
    async def ban_user(self, user_id: str) -> bool:
        """
        Бан пользователя.
        
        Args:
            user_id: ID пользователя
            
        Returns:
            bool: True если успешно забанен
        """
        try:
            user = await self.get_user_by_id(user_id)
            if not user:
                raise UserException(f"Пользователь с ID {user_id} не найден")
            
            # Обновляем статус пользователя
            await self.update_user(user_id, UserUpdate(
                status=UserStatus.BANNED,
                is_in_group=False
            ))
            
            logger.info(f"Пользователь {user_id} забанен")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка бана пользователя {user_id}: {e}")
            return False
