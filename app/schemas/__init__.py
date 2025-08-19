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
    PaymentList,
    FreeKassaWebhook
)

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
    "FreeKassaWebhook"
]
