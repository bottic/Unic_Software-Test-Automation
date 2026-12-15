"""Доменные модели и исключения сервиса обработки заказов."""

from dataclasses import dataclass


class OrderError(Exception):
    """Базовое исключение бизнес-логики заказа."""


class PaymentError(OrderError):
    """Исключение, возникающее при ошибке или отклонении платежа."""


@dataclass(frozen=True)
class OrderItem:
    """Товарная позиция в заказе."""

    name: str
    price: float
    quantity: int

    def subtotal(self) -> float:
        """Вычисляет стоимость позиции с проверкой корректности данных."""
        if self.price <= 0:
            raise OrderError("Цена товара должна быть положительной")
        if self.quantity <= 0:
            raise OrderError("Количество товара должно быть положительным")
        return self.price * self.quantity


@dataclass(frozen=True)
class OrderResult:
    """Результат успешного оформления и оплаты заказа."""

    total: float
    paid: bool
    promo_code: str | None = None
