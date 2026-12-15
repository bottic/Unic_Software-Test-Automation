"""Базовые тесты до рефакторинга и расширения тестового покрытия."""

from order_app.order_processor import OrderItem, OrderProcessor


def test_simple_order_without_promo() -> None:
    processor = OrderProcessor()
    items = [OrderItem(name="Клавиатура", price=2500.0, quantity=2)]
    assert processor.process_order(items) == 5000.0


def test_order_with_save10_promo() -> None:
    processor = OrderProcessor()
    items = [OrderItem(name="Мышь", price=1000.0, quantity=2)]
    assert processor.process_order(items, promo_code="SAVE10") == 1800.0
