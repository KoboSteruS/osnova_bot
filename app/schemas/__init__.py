"""
Схемы данных.

Содержит все Pydantic модели для валидации данных.
"""

from .user import UserBase, UserCreate, UserUpdate, UserResponse, UserList
from .payment import (
    PaymentBase, 
    PaymentCreate, 
    PaymentUpdate, 
    PaymentResponse, 
    PaymentList
    # FreeKassaWebhook  # disabled for now
)
from .report import ReportCreate, ReportUpdate, ReportResponse
from .goal import GoalCreate, GoalUpdate, GoalResponse

__all__ = [
    "UserBase",
    "UserCreate", 
    "UserUpdate",
    "UserResponse",
    "UserList",
    "PaymentBase",
    "PaymentCreate",
    "PaymentUpdate", 
    "PaymentResponse",
    "PaymentList",
    # "FreeKassaWebhook",  # disabled for now
    "ReportCreate",
    "ReportUpdate",
    "ReportResponse",
    "GoalCreate",
    "GoalUpdate",
    "GoalResponse",
]
