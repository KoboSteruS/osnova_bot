"""
Базовая модель для всех таблиц.

Содержит общие поля: UUID, created_at, updated_at.
"""

import uuid
from datetime import datetime
from sqlalchemy import DateTime, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

from app.core.database import Base


class BaseModel(Base):
    """Базовая модель с общими полями."""
    
    __abstract__ = True
    
    # Уникальный идентификатор
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True,
        doc="Уникальный идентификатор записи"
    )
    
    # Время создания записи
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        doc="Время создания записи"
    )
    
    # Время последнего обновления записи
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
        doc="Время последнего обновления записи"
    )
    
    def __repr__(self) -> str:
        """Строковое представление модели."""
        return f"<{self.__class__.__name__}(id={self.id})>"
