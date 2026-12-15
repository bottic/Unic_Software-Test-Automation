"""Модульные тесты для моделей заказа и калькулятора стоимости (PriceCalculator)."""

import pytest

from order_app.calculator import PriceCalculator
from order_app.models import OrderError, OrderItem


class TestOrderItem:
    """Тесты валидации и расчёта позиции заказа."""

    def test_subtotal_valid(self) -> None:
        item = OrderItem(name="Монитор", price=15000.0, quantity=2)
        assert item.subtotal() == 30000.0

    @pytest.mark.parametrize("invalid_price", [0.0, -500.0])
    def test_subtotal_raises_on_non_positive_price(self, invalid_price: float) -> None:
        item = OrderItem(name="Товар", price=invalid_price, quantity=1)
        with pytest.raises(OrderError, match="Цена товара должна быть положительной"):
            item.subtotal()

    @pytest.mark.parametrize("invalid_qty", [0, -3])
    def test_subtotal_raises_on_non_positive_quantity(self, invalid_qty: int) -> None:
        item = OrderItem(name="Товар", price=100.0, quantity=invalid_qty)
        with pytest.raises(OrderError, match="Количество товара должно быть положительным"):
            item.subtotal()


class TestPriceCalculator:
    """Тесты всех ветвей расчёта стоимости и промокодов."""

    @pytest.fixture
    def calculator(self) -> PriceCalculator:
        return PriceCalculator()

    def test_empty_items_raises_order_error(self, calculator: PriceCalculator) -> None:
        with pytest.raises(OrderError, match="Список товаров не может быть пустым"):
            calculator.calculate_total([])

    @pytest.mark.parametrize(
        ("promo_code", "expected_discount"),
        [
            (None, 0.0),
            ("", 0.0),
            ("SAVE10", 0.10),
            ("SAVE20", 0.20),
            ("VIP", 0.30),
        ],
    )
    def test_valid_promo_discounts(
        self,
        calculator: PriceCalculator,
        promo_code: str | None,
        expected_discount: float,
    ) -> None:
        assert calculator.get_promo_discount(promo_code) == expected_discount

    def test_unknown_promo_code_raises_error(self, calculator: PriceCalculator) -> None:
        with pytest.raises(OrderError, match="Неизвестный промокод: BADCODE"):
            calculator.get_promo_discount("BADCODE")

    def test_calculate_total_without_bulk_discount(self, calculator: PriceCalculator) -> None:
        items = [
            OrderItem(name="Клавиатура", price=2500.0, quantity=2),
            OrderItem(name="Мышь", price=1000.0, quantity=1),
        ]
        # Сумма = 6000 (< 10000), скидка по промокоду SAVE10 = 10% -> 5400.0
        assert calculator.calculate_total(items, promo_code="SAVE10") == 5400.0

    def test_calculate_total_with_bulk_discount_and_vip(self, calculator: PriceCalculator) -> None:
        items = [OrderItem(name="Ноутбук", price=20000.0, quantity=1)]
        # Объёмная скидка 5% -> 19000.0; промокод VIP (-30%) -> 13300.0
        assert calculator.calculate_total(items, promo_code="VIP") == 13300.0
