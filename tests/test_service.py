"""Модульные тесты для OrderService (с mock-объектами) и DefaultPaymentGateway."""

from unittest.mock import Mock

import pytest

from order_app.calculator import PriceCalculator
from order_app.interfaces import DefaultPaymentGateway, PaymentGateway
from order_app.models import OrderError, OrderItem, PaymentError
from order_app.service import OrderService


class TestDefaultPaymentGateway:
    """Тесты базовой реализации платёжного шлюза."""

    def test_charge_within_limit_returns_true(self) -> None:
        gateway = DefaultPaymentGateway(max_limit=50_000.0)
        assert gateway.charge(25_000.0) is True

    def test_charge_over_limit_returns_false(self) -> None:
        gateway = DefaultPaymentGateway(max_limit=50_000.0)
        assert gateway.charge(75_000.0) is False

    @pytest.mark.parametrize("bad_amount", [0.0, -10.0])
    def test_charge_non_positive_amount_raises_value_error(self, bad_amount: float) -> None:
        gateway = DefaultPaymentGateway()
        with pytest.raises(ValueError, match="Сумма списания должна быть больше нуля"):
            gateway.charge(bad_amount)


class TestOrderServiceWithMocks:
    """Тесты сервиса заказов с подменой PaymentGateway через mock-объект."""

    def test_checkout_success_calls_gateway_once(self) -> None:
        mock_gateway = Mock(spec=PaymentGateway)
        mock_gateway.charge.return_value = True

        service = OrderService(PriceCalculator(), mock_gateway)
        items = [OrderItem(name="Наушники", price=4000.0, quantity=1)]

        result = service.checkout(items, promo_code="SAVE20")

        assert result.total == 3200.0
        assert result.paid is True
        assert result.promo_code == "SAVE20"
        mock_gateway.charge.assert_called_once_with(3200.0)

    def test_checkout_raises_payment_error_when_declined(self) -> None:
        mock_gateway = Mock(spec=PaymentGateway)
        mock_gateway.charge.return_value = False

        service = OrderService(PriceCalculator(), mock_gateway)
        items = [OrderItem(name="Сервер", price=5000.0, quantity=1)]

        with pytest.raises(PaymentError, match="Платёж отклонён платёжным шлюзом"):
            service.checkout(items)

        mock_gateway.charge.assert_called_once_with(5000.0)

    def test_checkout_wraps_gateway_exception_into_payment_error(self) -> None:
        mock_gateway = Mock(spec=PaymentGateway)
        mock_gateway.charge.side_effect = RuntimeError("timeout")

        service = OrderService(PriceCalculator(), mock_gateway)
        items = [OrderItem(name="SSD", price=3000.0, quantity=2)]

        with pytest.raises(PaymentError, match="Сбой платёжного шлюза: timeout"):
            service.checkout(items)

        mock_gateway.charge.assert_called_once_with(6000.0)

    def test_checkout_does_not_call_gateway_on_invalid_order(self) -> None:
        mock_gateway = Mock(spec=PaymentGateway)
        service = OrderService(PriceCalculator(), mock_gateway)

        with pytest.raises(OrderError, match="Список товаров не может быть пустым"):
            service.checkout([])

        mock_gateway.charge.assert_not_called()
