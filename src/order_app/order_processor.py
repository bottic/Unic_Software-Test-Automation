"""Исходная (монолитная) версия модуля обработки заказов до рефакторинга."""

from dataclasses import dataclass


class OrderError(Exception):
    """Ошибка бизнес-логики при обработке заказа."""


@dataclass
class OrderItem:
    """Товарная позиция в заказе."""

    name: str
    price: float
    quantity: int

    def subtotal(self) -> float:
        if self.price <= 0:
            raise OrderError("Цена товара должна быть положительной")
        if self.quantity <= 0:
            raise OrderError("Количество товара должно быть положительным")
        return self.price * self.quantity


class PaymentGateway:
    """Реализация платёжного шлюза (жёстко связана с OrderProcessor)."""

    def charge(self, amount: float) -> bool:
        if amount <= 0:
            raise ValueError("Сумма списания должна быть больше нуля")
        return amount <= 100_000.0


class OrderProcessor:
    """Монолитный обработчик заказов: расчёт скидок и оплата объединены в одном классе."""

    def __init__(self) -> None:
        # Жёсткая зависимость: нельзя подменить шлюз в модульных тестах
        self.gateway = PaymentGateway()

    def process_order(self, items: list[OrderItem], promo_code: str | None = None) -> float:
        if not items:
            raise OrderError("Список товаров не может быть пустым")

        total = 0.0
        for item in items:
            total += item.subtotal()

        # Скидка за крупный заказ
        if total >= 10_000.0:
            total *= 0.95

        # Скидка по промокоду
        match promo_code:
            case None | "":
                discount = 0.0
            case "SAVE10":
                discount = 0.10
            case "SAVE20":
                discount = 0.20
            case "VIP":
                discount = 0.30
            case _:
                raise OrderError(f"Неизвестный промокод: {promo_code}")

        final_amount = round(total * (1.0 - discount), 2)

        try:
            paid = self.gateway.charge(final_amount)
        except Exception as exc:
            raise OrderError(f"Сбой платёжного шлюза: {exc}") from exc

        if not paid:
            raise OrderError("Платёж отклонён платёжным шлюзом")

        return final_amount
