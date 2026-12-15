"""Модуль расчёта итоговой стоимости заказа и скидок."""

from order_app.models import OrderError, OrderItem


class PriceCalculator:
    """Выполняет расчёт суммы заказа с учётом объёмной скидки и промокодов."""

    BULK_THRESHOLD: float = 10_000.0
    BULK_DISCOUNT_FACTOR: float = 0.95

    def get_promo_discount(self, promo_code: str | None) -> float:
        """Возвращает размер скидки (долю от 0.0 до 0.3) по коду купона."""
        match promo_code:
            case None | "":
                return 0.0
            case "SAVE10":
                return 0.10
            case "SAVE20":
                return 0.20
            case "VIP":
                return 0.30
            case _:
                raise OrderError(f"Неизвестный промокод: {promo_code}")

    def calculate_total(self, items: list[OrderItem], promo_code: str | None = None) -> float:
        """Вычисляет итоговую стоимость заказа после применения всех скидок."""
        if not items:
            raise OrderError("Список товаров не может быть пустым")

        subtotal = 0.0
        for item in items:
            subtotal += item.subtotal()

        if subtotal >= self.BULK_THRESHOLD:
            subtotal *= self.BULK_DISCOUNT_FACTOR

        discount = self.get_promo_discount(promo_code)
        return round(subtotal * (1.0 - discount), 2)
