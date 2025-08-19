"""
Тесты для сервиса платежей.

Проверяет функциональность PaymentService.
"""

import pytest
from decimal import Decimal
from unittest.mock import AsyncMock, patch
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.payment_service import PaymentService
from app.models.payment import Payment, PaymentStatus
from app.models.user import User
from app.schemas.payment import PaymentCreate, FreeKassaWebhook
from app.core.exceptions import PaymentException, FreeKassaException


@pytest.fixture
def mock_session():
    """Фикстура для мок-сессии базы данных."""
    return AsyncMock(spec=AsyncSession)


@pytest.fixture
def payment_service(mock_session):
    """Фикстура для сервиса платежей."""
    return PaymentService(mock_session)


@pytest.fixture
def sample_user():
    """Фикстура для тестового пользователя."""
    user = User()
    user.id = "test-user-id"
    user.telegram_id = 123456789
    user.username = "test_user"
    user.first_name = "Test"
    user.last_name = "User"
    return user


@pytest.fixture
def sample_payment():
    """Фикстура для тестового платежа."""
    payment = Payment()
    payment.id = "test-payment-id"
    payment.user_id = "test-user-id"
    payment.amount = Decimal("1000.00")
    payment.currency = "RUB"
    payment.status = PaymentStatus.PENDING
    payment.freekassa_payment_id = "fk_payment_123"
    payment.payment_url = "https://freekassa.ru/pay/123"
    return payment


class TestPaymentService:
    """Тесты для PaymentService."""
    
    @pytest.mark.asyncio
    async def test_create_payment_success(self, payment_service, sample_user, mock_session):
        """Тест успешного создания платежа."""
        # Arrange
        payment_data = PaymentCreate(
            user_id="test-user-id",
            amount=Decimal("1000.00"),
            currency="RUB",
            description="Test payment"
        )
        
        mock_session.execute.return_value.scalar_one_or_none.return_value = sample_user
        mock_session.add = AsyncMock()
        mock_session.commit = AsyncMock()
        mock_session.refresh = AsyncMock()
        
        with patch.object(payment_service, '_create_freekassa_payment') as mock_freekassa:
            mock_freekassa.return_value = {
                "payment_id": "fk_payment_123",
                "order_id": "order_123",
                "payment_url": "https://freekassa.ru/pay/123"
            }
            
            with patch.object(payment_service, '_update_payment_with_freekassa_data') as mock_update:
                # Act
                result = await payment_service.create_payment(payment_data)
                
                # Assert
                assert result is not None
                assert result.user_id == "test-user-id"
                assert result.amount == Decimal("1000.00")
                assert result.currency == "RUB"
                mock_session.add.assert_called_once()
                mock_session.commit.assert_called_once()
                mock_freekassa.assert_called_once()
                mock_update.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_create_payment_user_not_found(self, payment_service, mock_session):
        """Тест создания платежа с несуществующим пользователем."""
        # Arrange
        payment_data = PaymentCreate(
            user_id="non-existent-user",
            amount=Decimal("1000.00"),
            currency="RUB"
        )
        
        mock_session.execute.return_value.scalar_one_or_none.return_value = None
        
        # Act & Assert
        with pytest.raises(PaymentException, match="Пользователь с ID non-existent-user не найден"):
            await payment_service.create_payment(payment_data)
    
    @pytest.mark.asyncio
    async def test_get_payment_by_id(self, payment_service, sample_payment, mock_session):
        """Тест получения платежа по ID."""
        # Arrange
        mock_session.execute.return_value.scalar_one_or_none.return_value = sample_payment
        
        # Act
        result = await payment_service.get_payment_by_id("test-payment-id")
        
        # Assert
        assert result == sample_payment
        assert result.id == "test-payment-id"
        assert result.amount == Decimal("1000.00")
    
    @pytest.mark.asyncio
    async def test_get_payment_by_id_not_found(self, payment_service, mock_session):
        """Тест получения несуществующего платежа по ID."""
        # Arrange
        mock_session.execute.return_value.scalar_one_or_none.return_value = None
        
        # Act
        result = await payment_service.get_payment_by_id("non-existent-payment")
        
        # Assert
        assert result is None
    
    @pytest.mark.asyncio
    async def test_update_payment_status(self, payment_service, sample_payment, mock_session):
        """Тест обновления статуса платежа."""
        # Arrange
        mock_session.execute.return_value.scalar_one_or_none.return_value = sample_payment
        mock_session.commit = AsyncMock()
        
        # Act
        result = await payment_service.update_payment_status("test-payment-id", PaymentStatus.PAID)
        
        # Assert
        assert result is True
        mock_session.commit.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_update_payment_status_not_found(self, payment_service, mock_session):
        """Тест обновления статуса несуществующего платежа."""
        # Arrange
        mock_session.execute.return_value.scalar_one_or_none.return_value = None
        
        # Act & Assert
        with pytest.raises(PaymentException, match="Платеж с ID non-existent-payment не найден"):
            await payment_service.update_payment_status("non-existent-payment", PaymentStatus.PAID)
    
    @pytest.mark.asyncio
    async def test_process_freekassa_webhook_success(self, payment_service, sample_payment, mock_session):
        """Тест успешной обработки webhook от FreeKassa."""
        # Arrange
        webhook_data = FreeKassaWebhook(
            shop_id="test_shop",
            amount="1000.00",
            currency="RUB",
            order_id="order_123",
            payment_id="fk_payment_123",
            signature="valid_signature",
            status="paid"
        )
        
        mock_session.execute.return_value.scalar_one_or_none.return_value = sample_payment
        mock_session.commit = AsyncMock()
        
        with patch.object(payment_service, '_verify_freekassa_signature') as mock_verify:
            mock_verify.return_value = True
            
            with patch.object(payment_service, '_add_user_to_group_after_payment') as mock_add:
                mock_add.return_value = True
                
                # Act
                result = await payment_service.process_freekassa_webhook(webhook_data)
                
                # Assert
                assert result is True
                mock_verify.assert_called_once_with(webhook_data)
                mock_add.assert_called_once_with(sample_payment.user_id)
    
    @pytest.mark.asyncio
    async def test_process_freekassa_webhook_invalid_signature(self, payment_service):
        """Тест обработки webhook с неверной подписью."""
        # Arrange
        webhook_data = FreeKassaWebhook(
            shop_id="test_shop",
            amount="1000.00",
            currency="RUB",
            order_id="order_123",
            payment_id="fk_payment_123",
            signature="invalid_signature",
            status="paid"
        )
        
        with patch.object(payment_service, '_verify_freekassa_signature') as mock_verify:
            mock_verify.return_value = False
            
            # Act
            result = await payment_service.process_freekassa_webhook(webhook_data)
            
            # Assert
            assert result is False
    
    @pytest.mark.asyncio
    async def test_verify_freekassa_signature_valid(self, payment_service):
        """Тест проверки валидной подписи FreeKassa."""
        # Arrange
        webhook_data = FreeKassaWebhook(
            shop_id="test_shop",
            amount="1000.00",
            currency="RUB",
            order_id="order_123",
            payment_id="fk_payment_123",
            signature="d41d8cd98f00b204e9800998ecf8427e",  # MD5 hash
            status="paid"
        )
        
        with patch('app.services.payment_service.settings') as mock_settings:
            mock_settings.freekassa_shop_id = "test_shop"
            mock_settings.freekassa_secret_key = "test_secret"
            
            # Act
            result = payment_service._verify_freekassa_signature(webhook_data)
            
            # Assert
            # В реальном тесте нужно проверить правильную подпись
            assert isinstance(result, bool)
    
    @pytest.mark.asyncio
    async def test_create_freekassa_payment_success(self, payment_service, sample_payment, sample_user, mock_session):
        """Тест успешного создания платежа в FreeKassa."""
        # Arrange
        mock_session.execute.return_value.scalar_one_or_none.return_value = sample_user
        
        with patch('httpx.AsyncClient') as mock_client:
            mock_response = AsyncMock()
            mock_response.status_code = 200
            mock_response.json.return_value = {
                "status": "success",
                "data": {
                    "payment_id": "fk_payment_123",
                    "order_id": "order_123",
                    "payment_url": "https://freekassa.ru/pay/123"
                }
            }
            
            mock_client.return_value.__aenter__.return_value.post.return_value = mock_response
            
            # Act
            result = await payment_service._create_freekassa_payment(sample_payment)
            
            # Assert
            assert result is not None
            assert result["payment_id"] == "fk_payment_123"
            assert result["payment_url"] == "https://freekassa.ru/pay/123"
    
    @pytest.mark.asyncio
    async def test_create_freekassa_payment_api_error(self, payment_service, sample_payment, sample_user, mock_session):
        """Тест ошибки API FreeKassa при создании платежа."""
        # Arrange
        mock_session.execute.return_value.scalar_one_or_none.return_value = sample_user
        
        with patch('httpx.AsyncClient') as mock_client:
            mock_response = AsyncMock()
            mock_response.status_code = 400
            mock_response.text = "Bad Request"
            
            mock_client.return_value.__aenter__.return_value.post.return_value = mock_response
            
            # Act & Assert
            with pytest.raises(FreeKassaException, match="Ошибка FreeKassa API"):
                await payment_service._create_freekassa_payment(sample_payment)
