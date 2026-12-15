"""Базовые тесты после рефакторинга (до расширения покрытия до 100%)."""

from order_app import DefaultPaymentGateway, OrderItem, OrderService, PriceCalculator


def test_simple_order_without_promo() -> None:
    service = OrderService(PriceCalculator(), DefaultPaymentGateway())
    items = [OrderItem(name="Клавиатура", price=2500.0, quantity=2)]
    result = service.checkout(items)
    assert result.total == 5000.0
    assert result.paid is True


def test_order_with_save10_promo() -> None:
    service = OrderService(PriceCalculator(), DefaultPaymentGateway())
    items = [OrderItem(name="Мышь", price=1000.0, quantity=2)]
    result = service.checkout(items, promo_code="SAVE10")
    assert result.total == 1800.0
    assert result.paid is True
