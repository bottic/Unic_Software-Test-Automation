"""Сервис оформления заказов с внедрением зависимостей (Dependency Injection)."""

from order_app.calculator import PriceCalculator
from order_app.interfaces import PaymentGateway
from order_app.models import OrderItem, OrderResult, PaymentError


class OrderService:
    """Координирует расчёт стоимости и проведение оплаты через абстрактный шлюз."""

    def __init__(self, calculator: PriceCalculator, gateway: PaymentGateway) -> None:
        self._calculator = calculator
        self._gateway = gateway

    def checkout(self, items: list[OrderItem], promo_code: str | None = None) -> OrderResult:
        """Рассчитывает итог заказа и выполняет списание через платёжный шлюз."""
        total = self._calculator.calculate_total(items, promo_code=promo_code)

        try:
            paid = self._gateway.charge(total)
        except Exception as exc:
            raise PaymentError(f"Сбой платёжного шлюза: {exc}") from exc

        if not paid:
            raise PaymentError("Платёж отклонён платёжным шлюзом")

        return OrderResult(total=total, paid=True, promo_code=promo_code)
